"""Revit host for loading and placing families (FSP-006 stage 3). Revit only.

Implements the host contract of ``family_studio.loading.load_family``, plus
duplicate type, rename type, and placement. Run it on Revit's main thread:
from the command script, or from an ``ExternalEvent`` handler when called
from the modeless window.

Techniques proven in FSP-002 test 05:

- An ``.rfa`` loads with ``Document.LoadFamily``; picked catalog types load
  one by one with ``LoadFamilySymbol`` (technique 7).
- When an identical family is already loaded, ``LoadFamily`` returns no
  family and asks nothing; the existing family is used.
- A family inside a library ``.rvt`` loads through ``EditFamily`` and the
  family document's ``LoadFamily(project, options)``.
- ``IFamilyLoadOptions`` is called once per loaded type; the answer comes
  from ``loading.ReplaceDecision``, which asks at most once.
- Type names are read from ``SYMBOL_NAME_PARAM`` (``Element.Name`` is not
  reliable on ``FamilySymbol`` under IronPython).
"""
import clr

from Autodesk.Revit import DB
from Autodesk.Revit.Exceptions import OperationCanceledException

from family_studio.loading import LoadCancelled, project_family_name
from family_studio.models import SOURCE_RFA, SOURCE_RVT

TRANSACTION_PREFIX = 'Family Studio: '


class _LoadOptions(DB.IFamilyLoadOptions):
    """Bridges Revit's load questions to a ``loading.ReplaceDecision``."""

    def __init__(self, decision):
        self.decision = decision

    def OnFamilyFound(self, familyInUse, overwriteParameterValues):
        proceed, overwrite = self.decision.decide(familyInUse)
        overwriteParameterValues.Value = overwrite
        return proceed

    def OnSharedFamilyFound(self, sharedFamily, familyInUse, source,
                            overwriteParameterValues):
        proceed, overwrite = self.decision.decide(familyInUse)
        source.Value = DB.FamilySource.Family
        overwriteParameterValues.Value = overwrite
        return proceed


class _QuietFailures(DB.IFailuresPreprocessor):
    """Deletes warnings and rolls back on errors, so no dialog appears."""

    def __init__(self, log):
        self.log = log

    def PreprocessFailures(self, accessor):
        has_error = False
        for message in accessor.GetFailureMessages():
            text = message.GetDescriptionText()
            if message.GetSeverity() == DB.FailureSeverity.Warning:
                self.log.append(u'Warning: {}'.format(text))
                accessor.DeleteWarning(message)
            else:
                self.log.append(u'Error: {}'.format(text))
                has_error = True
        if has_error:
            return DB.FailureProcessingResult.ProceedWithRollBack
        return DB.FailureProcessingResult.Continue


class RevitLoadHost(object):
    """Load, place, duplicate, and rename families in the active project.

    Attributes:
        failures: Warnings and errors handled during the last operation.
    """

    def __init__(self, ui_application, documents=None, read_details=None):
        """
        Args:
            ui_application: The ``UIApplication`` (pyRevit ``__revit__``).
            documents: ``previews.DocumentPool`` holding open libraries, for
                families inside a library ``.rvt``.
            read_details: ``read_details(path)`` returning Part Atom details
                with a ``category``, for an ``.rfa`` whose category is not
                known yet (``RevitLibraryHost.read_family_details``).
        """
        self._ui_application = ui_application
        self._documents = documents
        self._read_details = read_details
        self.failures = []

    @property
    def document(self):
        return self._ui_application.ActiveUIDocument.Document

    # Reading the project ------------------------------------------------------

    def family_category(self, item):
        if item.source_kind == SOURCE_RFA and self._read_details is not None:
            return self._read_details(item.source_path).category
        if item.source_kind == SOURCE_RVT and self._documents is not None:
            family = self._library_family(item)
            if family.FamilyCategory is not None:
                return family.FamilyCategory.Name
        return ''

    def project_families(self):
        rows = []
        for family in DB.FilteredElementCollector(self.document).OfClass(
                DB.Family):
            category = family.FamilyCategory
            rows.append((family.Id, family.Name,
                         category.Name if category is not None else ''))
        return rows

    def project_types(self, category):
        rows = []
        for symbol in DB.FilteredElementCollector(self.document).OfClass(
                DB.FamilySymbol):
            symbol_category = symbol.Category
            name = symbol_category.Name if symbol_category is not None else ''
            if name != category:
                continue
            rows.append((symbol.Id, type_name(symbol), symbol.Family.Id,
                         symbol.Family.Name, name))
        return rows

    def family_types(self, family_id):
        family = self.document.GetElement(family_id)
        if family is None:
            return []
        return [(symbol_id, type_name(self.document.GetElement(symbol_id)))
                for symbol_id in family.GetFamilySymbolIds()]

    # Loading -----------------------------------------------------------------

    def load(self, item, type_names, decision):
        del self.failures[:]
        if item.source_kind == SOURCE_RVT:
            return self._load_from_library(item, decision)
        return self._load_from_rfa(item, type_names, decision)

    def _load_from_rfa(self, item, type_names, decision):
        document = self.document
        options = _LoadOptions(decision)
        transaction = self._start(document, u'Load {}'.format(
            project_family_name(item)))
        try:
            family = None
            if type_names is None:
                family_ref = clr.Reference[DB.Family]()
                document.LoadFamily(item.source_path, options, family_ref)
                family = family_ref.Value
            else:
                for name in type_names:
                    symbol_ref = clr.Reference[DB.FamilySymbol]()
                    document.LoadFamilySymbol(item.source_path, name, options,
                                              symbol_ref)
                    if decision.cancelled:
                        break
                    if symbol_ref.Value is not None:
                        family = symbol_ref.Value.Family
            if decision.cancelled:
                transaction.RollBack()
                raise LoadCancelled()
            if family is None and type_names is None:
                # Identical family already loaded: nothing changed.
                transaction.RollBack()
                return None
            self._commit(transaction)
            return family.Id if family is not None else None
        except Exception:
            _roll_back(transaction)
            raise

    def _load_from_library(self, item, decision):
        # COMPAT: the family document's LoadFamily(project) makes its own
        # transaction in the project, so no outer transaction is open here.
        library_family = self._library_family(item)
        family_document = library_family.Document.EditFamily(library_family)
        try:
            family = family_document.LoadFamily(self.document,
                                                _LoadOptions(decision))
        finally:
            family_document.Close(False)
        if decision.cancelled:
            raise LoadCancelled()
        return family.Id if family is not None else None

    def _library_family(self, item):
        if self._documents is None or item.source_path not in self._documents:
            raise RuntimeError('Refresh the library first.')
        library = self._documents.get(item.source_path)
        family = library.GetElement(item.identity)
        if family is None:
            raise RuntimeError(u'{} is no longer in {}.'.format(
                item.name, item.source_name))
        return family

    # Types -------------------------------------------------------------------

    def duplicate_type(self, type_id, new_name):
        """Duplicate a type under ``new_name``; returns the new type id."""
        document = self.document
        symbol = document.GetElement(type_id)
        transaction = self._start(document, u'Duplicate type {}'.format(
            type_name(symbol)))
        try:
            new_symbol = symbol.Duplicate(new_name)
            self._commit(transaction)
            return new_symbol.Id
        except Exception:
            _roll_back(transaction)
            raise

    def rename_type(self, type_id, new_name):
        document = self.document
        symbol = document.GetElement(type_id)
        transaction = self._start(document, u'Rename type {}'.format(
            type_name(symbol)))
        try:
            symbol.Name = new_name
            self._commit(transaction)
        except Exception:
            _roll_back(transaction)
            raise

    def type_names_of_family(self, type_id):
        """All type names in the family that owns ``type_id``."""
        symbol = self.document.GetElement(type_id)
        return [name for _, name in self.family_types(symbol.Family.Id)]

    # Placement ---------------------------------------------------------------

    def placement_info(self, type_id):
        """``(family name, placement type name, active view type name)``."""
        ui_document = self._ui_application.ActiveUIDocument
        symbol = ui_document.Document.GetElement(type_id)
        family = symbol.Family
        view = ui_document.ActiveView
        return (family.Name, str(family.FamilyPlacementType),
                str(view.ViewType) if view is not None else '')

    def place(self, type_id):
        """Let the user place instances until Esc; returns how many."""
        ui_document = self._ui_application.ActiveUIDocument
        document = ui_document.Document
        symbol = document.GetElement(type_id)
        if not symbol.IsActive:
            transaction = self._start(document, u'Activate {}'.format(
                type_name(symbol)))
            try:
                symbol.Activate()
                self._commit(transaction)
            except Exception:
                _roll_back(transaction)
                raise
        before = _instance_count(document, symbol.Id)
        try:
            ui_document.PromptForFamilyInstancePlacement(symbol)
        except OperationCanceledException:
            pass  # Esc ends placement, as in native Revit
        return _instance_count(document, symbol.Id) - before

    # Transactions ------------------------------------------------------------

    def _start(self, document, name):
        transaction = DB.Transaction(document, TRANSACTION_PREFIX + name)
        options = transaction.GetFailureHandlingOptions()
        options.SetFailuresPreprocessor(_QuietFailures(self.failures))
        options.SetClearAfterRollback(True)
        transaction.SetFailureHandlingOptions(options)
        transaction.Start()
        return transaction

    def _commit(self, transaction):
        status = transaction.Commit()
        if status != DB.TransactionStatus.Committed:
            raise RuntimeError(u'Revit did not save the change ({}). {}'.format(
                status, ' '.join(self.failures)))


def type_name(symbol):
    parameter = symbol.get_Parameter(DB.BuiltInParameter.SYMBOL_NAME_PARAM)
    return parameter.AsString() if parameter is not None else ''


def _instance_count(document, symbol_id):
    count = 0
    for instance in DB.FilteredElementCollector(document).OfClass(
            DB.FamilyInstance):
        if instance.GetTypeId() == symbol_id:
            count += 1
    return count


def _roll_back(transaction):
    if transaction.HasStarted() and not transaction.HasEnded():
        transaction.RollBack()
