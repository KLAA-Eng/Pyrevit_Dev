"""Revit host for inserting library views and sheets (FSP-006 stage 4).

Implements the host contract of ``family_studio.copying.copy_items`` and
the idle-time tab closer. Revit only; run on Revit's main thread. The
caller's script must keep its engine alive (pyRevit
``__persistentengine__ = True``) for the tab closer to run after it returns.

Techniques proven in FSP-002 test 04:

1. Drafting views and legends are copied together with their owned
   elements in ONE document-to-document copy; copying the view and then its
   contents creates a second view.
2. Legend reference planes can arrive as model planes; they are deleted
   and re-created as view-specific planes.
3. Sheets are assembled in phase B: create the sheet, copy sheet-owned
   elements, and place viewports and schedules at library coordinates with
   the viewport type, rotation, detail number, and label offset.
4. A failures preprocessor records warnings and rolls back errors, so no
   Revit failure dialog appears.
5. Every Commit status is checked.
6. An Idling handler closes the tabs Revit opens for created views, using
   ``RequestViewChange`` to leave an imported active view.
"""
from System import EventHandler, Int64
from System.Collections.Generic import List

from Autodesk.Revit import DB
from Autodesk.Revit.UI.Events import IdlingEventArgs

from family_studio.copying import CopiedView, TabCloser
from family_studio.naming import NameAllocator

TRANSACTION_PREFIX = 'Family Studio: '


class _KeepProjectTypes(DB.IDuplicateTypeNamesHandler):
    """When a copied type name already exists, use the project's type."""

    def __init__(self):
        self.calls = 0

    def OnDuplicateTypeNamesFound(self, args):
        self.calls += 1
        return DB.DuplicateTypeAction.UseDestinationTypes


class _QuietFailures(DB.IFailuresPreprocessor):
    """Deletes warnings and rolls back on errors, so no dialog appears."""

    def __init__(self, warnings, errors):
        self.warnings = warnings
        self.errors = errors

    def PreprocessFailures(self, accessor):
        has_error = False
        for message in accessor.GetFailureMessages():
            text = message.GetDescriptionText()
            if message.GetSeverity() == DB.FailureSeverity.Warning:
                self.warnings.append(text)
                accessor.DeleteWarning(message)
            else:
                self.errors.append(text)
                has_error = True
        if has_error:
            return DB.FailureProcessingResult.ProceedWithRollBack
        return DB.FailureProcessingResult.Continue


class RevitCopyHost(object):
    """Copies library items into the active project.

    Attributes:
        warnings: Revit warnings dismissed during the last import.
        errors: Revit errors that rolled back a phase.
        duplicate_type_calls: Times copied type names matched project types.
    """

    def __init__(self, ui_application, documents):
        """
        Args:
            ui_application: The ``UIApplication`` (pyRevit ``__revit__``).
            documents: ``previews.DocumentPool`` holding open libraries.
        """
        self._ui_application = ui_application
        self._documents = documents
        self._group = None
        self._transaction = None
        self.warnings = []
        self.errors = []
        self.open_before = []

    @property
    def duplicate_type_calls(self):
        return self._types.calls

    # Group and phases --------------------------------------------------------

    def start(self, name):
        self.document = self._ui_application.ActiveUIDocument.Document
        document = self.document
        del self.warnings[:]
        del self.errors[:]
        self._types = _KeepProjectTypes()
        self._options = DB.CopyPasteOptions()
        self._options.SetDuplicateTypeNamesHandler(self._types)
        # Owner rule: a clashing name gets " copy1", " copy2", ...
        self._view_names = NameAllocator(
            [v.Name for v in _collect(document, DB.View)])
        self._sheet_numbers = NameAllocator(
            [s.SheetNumber for s in _collect(document, DB.ViewSheet)])
        self._plane_names = NameAllocator(
            [p.Name for p in _collect(document, DB.ReferencePlane) if p.Name])
        self.open_before = [_id_value(v.ViewId) for v in
                            self._ui_application.ActiveUIDocument
                            .GetOpenUIViews()]
        self._group = DB.TransactionGroup(document, TRANSACTION_PREFIX + name)
        self._group.Start()

    def begin_phase(self, name):
        transaction = DB.Transaction(self.document, TRANSACTION_PREFIX + name)
        options = transaction.GetFailureHandlingOptions()
        options.SetFailuresPreprocessor(
            _QuietFailures(self.warnings, self.errors))
        options.SetClearAfterRollback(True)
        transaction.SetFailureHandlingOptions(options)
        transaction.Start()
        self._transaction = transaction

    def end_phase(self):
        transaction, self._transaction = self._transaction, None
        status = transaction.Commit()
        if status != DB.TransactionStatus.Committed:
            raise RuntimeError(u'Revit did not complete the import ({}). {}'
                               .format(status, ' '.join(self.errors)))

    def finish(self):
        self._group.Assimilate()
        self._group = None

    def roll_back(self):
        if self._transaction is not None:
            _end(self._transaction)
            self._transaction = None
        if self._group is not None:
            _end(self._group)
            self._group = None

    # Views -------------------------------------------------------------------

    def copy_view(self, source_path, identity):
        library = self._documents.get(source_path)
        source = library.GetElement(identity)
        if source is None:
            raise RuntimeError('The view is no longer in the library.')
        return _isolated(self.document,
                         lambda: self._copy_view(library, source))

    def _copy_view(self, library, source):
        notes = []
        if isinstance(source, DB.ViewSchedule):
            new_view = self._copy_whole(library, source.Id)
        elif source.ViewType in (DB.ViewType.DraftingView,
                                 DB.ViewType.Legend):
            new_view = self._copy_with_contents(library, source, notes)
        else:
            raise RuntimeError(u'{} views depend on the model and cannot be '
                               u'inserted.'.format(source.ViewType))
        wanted = self._view_names.allocate(source.Name)
        if new_view.Name != wanted:
            new_view.Name = wanted
        return CopiedView(new_view.Id, wanted, wanted != source.Name, notes)

    def _copy_whole(self, library, view_id):
        for new_id in DB.ElementTransformUtils.CopyElements(
                library, List[DB.ElementId]([view_id]), self.document,
                DB.Transform.Identity, self._options):
            element = self.document.GetElement(new_id)
            if isinstance(element, DB.View):
                return element
        raise RuntimeError('Revit copied no view.')

    def _copy_with_contents(self, library, source, notes):
        document = self.document
        owned = _owned(library, source.Id)
        ids = List[DB.ElementId]([source.Id] + [e.Id for e in owned])
        copied = list(DB.ElementTransformUtils.CopyElements(
            library, ids, document, DB.Transform.Identity, self._options))
        document.Regenerate()
        new_views = [document.GetElement(i) for i in copied
                     if isinstance(document.GetElement(i), DB.View)]
        if not new_views:
            raise RuntimeError('Revit copied no view.')
        new_view = new_views[0]
        model_planes = [document.GetElement(i) for i in copied
                        if isinstance(document.GetElement(i), DB.ReferencePlane)
                        and document.GetElement(i).OwnerViewId
                        == DB.ElementId.InvalidElementId]
        if model_planes:
            document.Delete(List[DB.ElementId]([p.Id for p in model_planes]))
            source_planes = [e for e in owned
                             if isinstance(e, DB.ReferencePlane)]
            self._recreate_planes(source_planes, new_view, notes)
        return new_view

    def _recreate_planes(self, planes, view, notes):
        failed = 0
        for plane in planes:
            try:
                new_plane = self.document.Create.NewReferencePlane(
                    plane.BubbleEnd, plane.FreeEnd, view.ViewDirection, view)
                if plane.Name:
                    new_plane.Name = self._plane_names.allocate(plane.Name)
            except Exception:
                failed += 1
        if failed:
            notes.append(u'{} reference plane{} could not be re-created.'
                         .format(failed, '' if failed == 1 else 's'))

    # Sheets ------------------------------------------------------------------

    def sheet_views(self, item):
        library = self._documents.get(item.source_path)
        sheet = library.GetElement(item.identity)
        if sheet is None:
            raise RuntimeError('The sheet is no longer in the library.')
        viewports, schedules = _sheet_parts(library, sheet)
        identities = [library.GetElement(vp.ViewId).UniqueId
                      for vp in viewports]
        identities.extend(library.GetElement(s.ScheduleId).UniqueId
                          for s in schedules)
        return identities

    def assemble_sheet(self, item, view_ids):
        library = self._documents.get(item.source_path)
        sheet = library.GetElement(item.identity)
        return _isolated(self.document, lambda: self._assemble(
            library, sheet, view_ids))

    def _assemble(self, library, source, view_ids):
        document = self.document
        notes = []
        number = self._sheet_numbers.allocate(source.SheetNumber)
        new_sheet = DB.ViewSheet.Create(document, DB.ElementId.InvalidElementId)
        new_sheet.SheetNumber = number
        new_sheet.Name = source.Name

        viewports, schedules = _sheet_parts(library, source)
        skip = set(_id_value(e.Id) for e in viewports + schedules)
        elements, planes = [], []
        for element in _owned(library, source.Id):
            if _id_value(element.Id) in skip:
                continue
            (planes if isinstance(element, DB.ReferencePlane)
             else elements).append(element)
        if elements:
            self._copy_into_view(source, elements, new_sheet, notes)
        if planes:
            self._recreate_planes(planes, new_sheet, notes)
        document.Regenerate()

        for viewport in viewports:
            view = library.GetElement(viewport.ViewId)
            new_view_id = view_ids.get(view.UniqueId)
            if new_view_id is None:
                notes.append(u'{} was not placed: it was not copied.'.format(
                    view.Name))
                continue
            try:
                center = viewport.GetBoxCenter()
                new_viewport = DB.Viewport.Create(document, new_sheet.Id,
                                                  new_view_id, center)
                if new_viewport is None:
                    raise RuntimeError('Revit could not place the view.')
                self._match_viewport(library, viewport, new_viewport, notes)
                document.Regenerate()
                new_viewport.SetBoxCenter(center)
            except Exception as error:
                notes.append(u'{} was not placed: {}'.format(
                    view.Name, _first_line(error)))
        for instance in schedules:
            schedule = library.GetElement(instance.ScheduleId)
            new_view_id = view_ids.get(schedule.UniqueId)
            if new_view_id is None:
                notes.append(u'{} was not placed: it was not copied.'.format(
                    schedule.Name))
                continue
            try:
                DB.ScheduleSheetInstance.Create(document, new_sheet.Id,
                                                new_view_id, instance.Point)
            except Exception as error:
                notes.append(u'{} was not placed: {}'.format(
                    schedule.Name, _first_line(error)))
        label = u'{} - {}'.format(number, source.Name)
        return CopiedView(new_sheet.Id, label, number != source.SheetNumber,
                          notes)

    def _copy_into_view(self, source_view, elements, target_view, notes):
        ids = List[DB.ElementId]([e.Id for e in elements])
        try:
            DB.ElementTransformUtils.CopyElements(
                source_view, ids, target_view, DB.Transform.Identity,
                self._options)
            return
        except Exception:
            pass  # copy one by one and report what failed
        failed = 0
        for element in elements:
            try:
                DB.ElementTransformUtils.CopyElements(
                    source_view, List[DB.ElementId]([element.Id]), target_view,
                    DB.Transform.Identity, self._options)
            except Exception:
                failed += 1
        if failed:
            notes.append(u'{} sheet element{} could not be copied.'.format(
                failed, '' if failed == 1 else 's'))

    def _match_viewport(self, library, source, target, notes):
        try:
            target.ChangeTypeId(self._matching_type(library,
                                                    source.GetTypeId()))
        except Exception as error:
            notes.append(u'Viewport type: {}'.format(_first_line(error)))
        try:
            if target.Rotation != source.Rotation:
                target.Rotation = source.Rotation
        except Exception as error:
            notes.append(u'Viewport rotation: {}'.format(_first_line(error)))
        try:
            number = source.get_Parameter(
                DB.BuiltInParameter.VIEWPORT_DETAIL_NUMBER).AsString()
            parameter = target.get_Parameter(
                DB.BuiltInParameter.VIEWPORT_DETAIL_NUMBER)
            if number and parameter is not None and not parameter.IsReadOnly:
                parameter.Set(number)
        except Exception as error:
            notes.append(u'Detail number: {}'.format(_first_line(error)))
        try:
            # COMPAT: LabelOffset and LabelLineLength exist in Revit 2022+.
            target.LabelOffset = source.LabelOffset
            target.LabelLineLength = source.LabelLineLength
        except Exception as error:
            notes.append(u'Viewport title: {}'.format(_first_line(error)))

    def _matching_type(self, library, source_type_id):
        source_type = library.GetElement(source_type_id)
        name = element_name(source_type)
        family = getattr(source_type, 'FamilyName', None)
        for candidate in _collect(self.document, DB.ElementType):
            if element_name(candidate) == name and \
                    getattr(candidate, 'FamilyName', None) == family:
                return candidate.Id
        return list(DB.ElementTransformUtils.CopyElements(
            library, List[DB.ElementId]([source_type_id]), self.document,
            DB.Transform.Identity, self._options))[0]

    # Tabs --------------------------------------------------------------------

    def close_new_tabs(self, created_ids, on_done=None):
        """Close the tabs Revit opens for ``created_ids`` once idle."""
        if not created_ids:
            return None
        closer = _IdleTabCloser(self._ui_application,
                                [_id_value(i) for i in created_ids],
                                self.open_before, on_done)
        closer.start()
        return closer


class _IdleTabCloser(object):
    """Runs ``copying.TabCloser`` on Revit's Idling event, then unsubscribes."""

    def __init__(self, ui_application, created_ids, open_before, on_done):
        self._ui_application = ui_application
        self.rules = TabCloser(created_ids, open_before)
        self.closed = []
        self.errors = []
        self._on_done = on_done
        self._handler = EventHandler[IdlingEventArgs](self._on_idle)

    def start(self):
        self._ui_application.Idling += self._handler

    def _note(self, where, error):
        text = u'{}: {}'.format(where, _first_line(error))
        if text not in self.errors:
            self.errors.append(text)

    def _on_idle(self, sender, args):
        try:
            ui_document = sender.ActiveUIDocument
            document = ui_document.Document
            active = ui_document.ActiveView
            ui_views = dict((_id_value(v.ViewId), v)
                            for v in ui_document.GetOpenUIViews())
            close_ids, switch_to = self.rules.tick(
                list(ui_views), _id_value(active.Id) if active else None)
            if switch_to is not None:
                try:
                    if switch_to in ui_views:
                        element_id = ui_views[switch_to].ViewId
                    else:
                        # COMPAT: the Int64 constructor exists from 2024.
                        element_id = DB.ElementId(Int64(switch_to))
                    ui_document.RequestViewChange(
                        document.GetElement(element_id))
                except Exception as error:
                    self._note('view change', error)
            for view_id in close_ids:
                try:
                    ui_views[view_id].Close()
                    self.closed.append(view_id)
                except Exception as error:
                    self._note('close', error)
        except Exception as error:
            self._note('idle', error)
            self.rules.tick([], None)
        if self.rules.done:
            sender.Idling -= self._handler
            if self._on_done is not None:
                try:
                    self._on_done(self)
                except Exception:
                    pass


def element_name(element):
    """``Element.Name`` for any element.

    COMPAT: in IronPython, ElementType subclasses can hide the inherited
    Name property (FSP-002 round 5), so read it through ``Element``.
    """
    try:
        return DB.Element.Name.GetValue(element)
    except Exception:
        parameter = element.get_Parameter(
            DB.BuiltInParameter.SYMBOL_NAME_PARAM)
        return parameter.AsString() if parameter is not None else None


def _sheet_parts(library, sheet):
    viewports = [library.GetElement(i) for i in sheet.GetAllViewports()]
    schedules = [e for e in _owned(library, sheet.Id)
                 if isinstance(e, DB.ScheduleSheetInstance)
                 and not e.IsTitleblockRevisionSchedule]
    return viewports, schedules


def _owned(document, view_id):
    return list(DB.FilteredElementCollector(document).WherePasses(
        DB.ElementOwnerViewFilter(view_id)))


def _collect(document, element_class):
    return list(DB.FilteredElementCollector(document).OfClass(element_class))


def _isolated(document, work):
    """Run ``work`` in a SubTransaction; undo just this item on failure."""
    sub = DB.SubTransaction(document)
    sub.Start()
    try:
        value = work()
        sub.Commit()
        return value
    except Exception:
        if sub.HasStarted() and not sub.HasEnded():
            sub.RollBack()
        raise


def _end(transaction):
    if transaction.HasStarted() and not transaction.HasEnded():
        transaction.RollBack()


def _id_value(element_id):
    # COMPAT: ElementId.IntegerValue was removed in Revit 2026; Value exists
    # from 2024.
    return int(element_id.Value)


def _first_line(error):
    return u'{}'.format(error).split('\n')[0]
