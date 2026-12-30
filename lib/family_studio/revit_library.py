"""Revit host for Refresh Library (FSP-006 stage 1). Revit only.

Implements the host contract described in ``family_studio.refresh`` with
the Revit API. It must run on Revit's main thread: from the command script,
or from an ``ExternalEvent`` handler when called from the modeless window.

Techniques proven in FSP-002 and the FSP-006 Part Atom check:

- ``BasicFileInfo.Extract`` reads a file's saved version without opening it.
  ``SavedInVersion`` does not exist in 2024-2027; use ``Format``.
- Library files open in the background, detached from any central model.
- Opening an older library runs an upgrade whose warnings dialog stopped the
  spike script until dismissed. While a library opens, failures are handled
  here (warnings deleted, errors resolved) and any dialog Revit still shows
  is answered with its default, then listed in ``dismissed``.
- ``ExtractPartAtomFromFamilyFile`` reads an ``.rfa`` family's details
  without opening it.
"""
import os
import tempfile

from Autodesk.Revit import DB

from family_studio import part_atom, versions
from family_studio.models import (
    DRAFTING_VIEW, FAMILY, LEGEND, SCHEDULE, SHEET, SOURCE_RVT, LibraryItem)


class RevitLibraryHost(object):
    """Refresh host backed by the Revit API.

    Attributes:
        running_version: The running Revit year.
        dismissed: Dialogs and failures handled automatically during the
            last ``open_library`` call, as text, for logs and reports.
    """

    def __init__(self, ui_application, confirm=None):
        """
        Args:
            ui_application: The ``UIApplication`` (pyRevit ``__revit__``).
            confirm: Callable taking a message and returning True to open an
                older library. Defaults to never opening one.
        """
        self._ui_application = ui_application
        self._application = ui_application.Application
        self._confirm = confirm or (lambda message: False)
        self.running_version = int(self._application.VersionNumber)
        self.dismissed = []

    # Versions -----------------------------------------------------------------

    def read_saved_version(self, path):
        info = DB.BasicFileInfo.Extract(path)
        year = versions.parse_version_year(getattr(info, 'Format', None))
        return year, bool(info.IsWorkshared)

    def confirm_older(self, message):
        return bool(self._confirm(message))

    # Library documents --------------------------------------------------------

    def open_library(self, path, is_workshared):
        model_path = DB.ModelPathUtils.ConvertUserVisiblePathToModelPath(path)
        options = DB.OpenOptions()
        if is_workshared:
            options.DetachFromCentralOption = \
                DB.DetachFromCentralOption.DetachAndPreserveWorksets
            options.SetOpenWorksetsConfiguration(DB.WorksetConfiguration(
                DB.WorksetConfigurationOption.OpenAllWorksets))
        self.dismissed = []
        self._application.FailuresProcessing += self._on_failures
        self._ui_application.DialogBoxShowing += self._on_dialog
        try:
            return self._application.OpenDocumentFile(model_path, options)
        finally:
            self._application.FailuresProcessing -= self._on_failures
            self._ui_application.DialogBoxShowing -= self._on_dialog

    def save_upgraded_copy(self, document, copy_path):
        options = DB.SaveAsOptions()
        options.OverwriteExistingFile = True
        options.Compact = True
        if document.IsWorkshared:
            # COMPAT: a workshared document can only be saved as a central
            # model. The copy is local and is opened detached later.
            sharing = DB.WorksharingSaveAsOptions()
            sharing.SaveAsCentral = True
            options.SetWorksharingOptions(sharing)
        document.SaveAs(copy_path, options)

    def close_library(self, document):
        document.Close(False)

    def _on_failures(self, sender, args):
        accessor = args.GetFailuresAccessor()
        resolved = False
        for message in accessor.GetFailureMessages():
            severity = message.GetSeverity()
            text = message.GetDescriptionText()
            if severity == DB.FailureSeverity.Warning:
                accessor.DeleteWarning(message)
                self.dismissed.append('Warning: {}'.format(text))
            elif message.HasResolutions():
                accessor.ResolveFailure(message)
                resolved = True
                self.dismissed.append('Resolved: {}'.format(text))
        # Resolving an error needs another processing pass; deleted warnings
        # do not.
        args.SetProcessingResult(
            DB.FailureProcessingResult.ProceedWithCommit if resolved
            else DB.FailureProcessingResult.Continue)

    def _on_dialog(self, sender, args):
        dialog_id = getattr(args, 'DialogId', '') or type(args).__name__
        message = getattr(args, 'Message', '') or ''
        # 1 is IDOK for message boxes and the default button otherwise.
        if args.OverrideResult(1):
            self.dismissed.append('Dialog {}: {}'.format(dialog_id, message))

    # Items --------------------------------------------------------------------

    def extract_items(self, document, path, saved_version):
        items = []
        for view in DB.FilteredElementCollector(document).OfClass(DB.View):
            item = _view_item(view, path, saved_version)
            if item is not None:
                items.append(item)
        for family in DB.FilteredElementCollector(document).OfClass(DB.Family):
            item = _family_item(document, family, path, saved_version)
            if item is not None:
                items.append(item)
        return items

    # Families -----------------------------------------------------------------

    def read_family_details(self, path):
        handle, xml_path = tempfile.mkstemp(prefix='fs_partatom_',
                                            suffix='.xml')
        os.close(handle)
        try:
            os.remove(xml_path)
            self._application.ExtractPartAtomFromFamilyFile(path, xml_path)
            with open(xml_path, 'rb') as stream:
                return part_atom.parse(stream.read())
        finally:
            if os.path.exists(xml_path):
                try:
                    os.remove(xml_path)
                except OSError:
                    pass


def _view_kind(view):
    if view.IsTemplate:
        return None
    if isinstance(view, DB.ViewSchedule):
        if view.IsTitleblockRevisionSchedule or \
                getattr(view, 'IsInternalKeynoteSchedule', False):
            return None
        return SCHEDULE
    if isinstance(view, DB.ViewSheet):
        return SHEET
    if view.ViewType == DB.ViewType.DraftingView:
        return DRAFTING_VIEW
    if view.ViewType == DB.ViewType.Legend:
        return LEGEND
    return None


def _view_item(view, path, saved_version):
    try:
        kind = _view_kind(view)
        if kind is None:
            return None
        parameters = {}
        if kind == SHEET:
            name = u'{} - {}'.format(view.SheetNumber, view.Name)
            parameters['Sheet Number'] = view.SheetNumber
            parameters['Sheet Name'] = view.Name
        else:
            name = view.Name
        if kind in (DRAFTING_VIEW, LEGEND) and view.Scale:
            parameters['View Scale'] = u'1:{}'.format(view.Scale)
        return LibraryItem(kind, name, path, SOURCE_RVT,
                           identity=view.UniqueId, parameters=parameters,
                           saved_version=saved_version,
                           element_id=_id_value(view.Id))
    except Exception:
        return None


def _family_item(document, family, path, saved_version):
    try:
        if family.IsInPlace or not family.IsEditable:
            return None
        category = family.FamilyCategory.Name if family.FamilyCategory else ''
        type_names = []
        for symbol_id in family.GetFamilySymbolIds():
            symbol = document.GetElement(symbol_id)
            if symbol is not None:
                type_names.append(DB.Element.Name.GetValue(symbol))
        type_names.sort(key=lambda value: value.lower())
        return LibraryItem(FAMILY, family.Name, path, SOURCE_RVT,
                           identity=family.UniqueId, category=category,
                           type_names=type_names, saved_version=saved_version,
                           element_id=_id_value(family.Id))
    except Exception:
        return None


def _id_value(element_id):
    # COMPAT: ElementId.IntegerValue was removed in Revit 2026; Value exists
    # from 2024.
    return int(element_id.Value)
