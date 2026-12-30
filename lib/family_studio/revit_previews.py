"""Revit previews for the selected item (FSP-006 stage 2). Revit only.

Makes a ``previews.Preview`` for one catalog item. Run it on Revit's main
thread (from the command, or an ``ExternalEvent`` handler).

- Drafting views, legends, and sheets in a library: ``ExportImage`` from the
  library document held open by the ``DocumentPool``.
- Schedules: the table text, read cell by cell.
- Families in a library: one instance placed in a temporary drafting view
  inside a transaction group that is always rolled back (FSP-002 test 03).
- ``.rfa`` families: the family file is opened in the background, its
  preview view (or first printable view) is exported, and the file is closed
  without saving.
"""
import os
import time

from System.Collections.Generic import List

from Autodesk.Revit import DB

from family_studio import previews
from family_studio.models import (
    DRAFTING_VIEW, FAMILY, LEGEND, SCHEDULE, SHEET, SOURCE_RFA, SOURCE_RVT)

VIEW_PIXELS = 512
FAMILY_PIXELS = 256
SCHEDULE_ROWS = 30
SCHEDULE_HEADER_ROWS = 150


class RevitPreviewer(object):
    """Make and remember previews for catalog items."""

    def __init__(self, host, store, documents):
        """
        Args:
            host: ``revit_library.RevitLibraryHost``; its ``open_library``
                and ``close_library`` open ``.rfa`` files with failures and
                dialogs handled.
            store: ``previews.PreviewStore`` for this session.
            documents: ``previews.DocumentPool`` holding library documents.
        """
        self._host = host
        self._store = store
        self._documents = documents

    def preview(self, item):
        """Return the item's ``Preview``, making it on first request."""
        remembered = self._store.get(item.key)
        if remembered is not None:
            return remembered
        started = time.time()
        try:
            preview = self._make(item)
        except Exception as error:
            preview = previews.Preview.none(
                'The preview could not be made: {}'.format(error))
        preview.seconds = round(time.time() - started, 3)
        return self._store.remember(item.key, preview)

    def _make(self, item):
        if item.source_kind == SOURCE_RFA:
            return self._rfa_family(item.source_path)
        if item.source_kind != SOURCE_RVT:
            return previews.Preview.none(
                'Items from the active project are not previewed yet.')
        if item.source_path not in self._documents:
            return previews.Preview.none(
                'The library is not open. Refresh the library first.')
        document = self._documents.get(item.source_path)
        element = document.GetElement(item.identity)
        if element is None:
            return previews.Preview.none(
                'The item was not found in the library. Refresh the library.')
        if item.kind == SCHEDULE:
            return previews.Preview.of_table(read_schedule_table(element))
        if item.kind in (DRAFTING_VIEW, LEGEND, SHEET):
            return self._export(document, element.Id, VIEW_PIXELS)
        if item.kind == FAMILY:
            return self._library_family(document, element)
        return previews.Preview.none('This kind of item has no preview.')

    def _export(self, document, view_id, pixels):
        folder = self._store.new_export_folder()
        export_image(document, view_id, folder, pixels)
        image = self._store.exported_image(folder)
        if image is None:
            return previews.Preview.none('The export produced no image.')
        return previews.Preview.image(image)

    def _library_family(self, document, family):
        category = family.FamilyCategory
        blocker = previews.family_preview_blocker(
            bool(category is not None and
                 getattr(category, 'IsTagCategory', False)),
            str(family.FamilyPlacementType))
        if blocker:
            return previews.Preview.none(blocker)
        symbols = [document.GetElement(symbol_id)
                   for symbol_id in family.GetFamilySymbolIds()]
        symbols = [symbol for symbol in symbols if symbol is not None]
        if not symbols:
            return previews.Preview.none('The family has no types.')
        symbols.sort(key=lambda symbol:
                     DB.Element.Name.GetValue(symbol).lower())
        drafting_type = _drafting_view_type(document)
        if drafting_type is None:
            return previews.Preview.none(
                'The library has no drafting view type.')

        group = DB.TransactionGroup(document, 'Family Studio preview')
        group.Start()
        try:
            transaction = DB.Transaction(document, 'Temporary placement')
            transaction.Start()
            try:
                view = DB.ViewDrafting.Create(document, drafting_type.Id)
                symbol = symbols[0]
                if not symbol.IsActive:
                    symbol.Activate()
                if family.FamilyPlacementType == \
                        DB.FamilyPlacementType.CurveBasedDetail:
                    # Internal units are feet: a 4 ft run.
                    line = DB.Line.CreateBound(DB.XYZ.Zero,
                                               DB.XYZ(4.0, 0.0, 0.0))
                    document.Create.NewFamilyInstance(line, symbol, view)
                else:
                    document.Create.NewFamilyInstance(DB.XYZ.Zero, symbol,
                                                      view)
                transaction.Commit()
            except Exception as error:
                if transaction.HasStarted() and not transaction.HasEnded():
                    transaction.RollBack()
                return previews.Preview.none(
                    'The family could not be placed for a preview: '
                    '{}'.format(error))
            return self._export(document, view.Id, FAMILY_PIXELS)
        finally:
            # Always roll back: the library is never changed.
            if group.HasStarted() and not group.HasEnded():
                group.RollBack()

    def _rfa_family(self, path):
        document = self._host.open_library(path, False)
        try:
            view_id = _family_preview_view_id(document)
            if view_id is None:
                return previews.Preview.none(
                    'The family has no view that can be shown.')
            return self._export(document, view_id, FAMILY_PIXELS)
        finally:
            self._host.close_library(document)


def export_image(document, view_id, folder, pixels):
    """Export one view as a PNG into ``folder`` (FSP-002 test 03 settings)."""
    options = DB.ImageExportOptions()
    options.ExportRange = DB.ExportRange.SetOfViews
    options.SetViewsAndSheets(List[DB.ElementId]([view_id]))
    options.FilePath = os.path.join(folder, 'preview')
    options.ZoomType = DB.ZoomFitType.FitToPage
    options.FitDirection = DB.FitDirectionType.Horizontal
    options.PixelSize = pixels
    options.ImageResolution = DB.ImageResolution.DPI_150
    options.HLRandWFViewsFileType = DB.ImageFileType.PNG
    options.ShadowViewsFileType = DB.ImageFileType.PNG
    document.ExportImage(options)


def read_schedule_table(schedule, max_rows=SCHEDULE_ROWS):
    """Return a ``previews.ScheduleTable`` with the schedule's text."""
    table = schedule.GetTableData()
    merges = []

    def read_section(section_type, section_name, limit):
        section = table.GetSectionData(section_type)
        if section is None:
            return [], 0
        first_row = section.FirstRowNumber
        last_row = section.LastRowNumber
        columns = [column for column in range(section.FirstColumnNumber,
                                              section.LastColumnNumber + 1)
                   if not _column_hidden(section, column)]
        shown = {column: index for index, column in enumerate(columns)}
        total = max(0, last_row - first_row + 1)
        rows = []
        seen = set()
        for row in range(first_row, min(last_row, first_row + limit - 1) + 1):
            rows.append([schedule.GetCellText(section_type, row, column)
                         for column in columns])
            for column in columns:
                merged = _merged_region(section, row, column)
                if merged is None or merged in seen:
                    continue
                seen.add(merged)
                top, left, bottom, right = merged
                visible = [c for c in columns if left <= c <= right]
                if (bottom > top or len(visible) > 1) and visible:
                    merges.append((section_name, top - first_row,
                                   shown[visible[0]], bottom - top + 1,
                                   len(visible)))
        return rows, total

    try:
        header_rows, header_total = read_section(
            DB.SectionType.Header, previews.HEADER, SCHEDULE_HEADER_ROWS)
    except Exception:
        header_rows, header_total = [], 0  # COMPAT: hidden header section
    body_rows, total = read_section(DB.SectionType.Body, previews.BODY,
                                    max_rows)
    return previews.ScheduleTable(header_rows, body_rows, total,
                                  header_total, merges)


def _column_hidden(section, column):
    try:
        return bool(section.IsColumnHidden(column))
    except Exception:
        return False  # COMPAT: older API or a section without the method


def _merged_region(section, row, column):
    """``(top, left, bottom, right)`` of the region holding the cell."""
    try:
        merged = section.GetMergedCell(row, column)
    except Exception:
        return None
    if merged is None:
        return None
    return (merged.Top, merged.Left, merged.Bottom, merged.Right)


def _drafting_view_type(document):
    for view_type in DB.FilteredElementCollector(document).OfClass(
            DB.ViewFamilyType):
        if view_type.ViewFamily == DB.ViewFamily.Drafting:
            return view_type
    return None


def _family_preview_view_id(document):
    """The family's saved preview view, else its first printable view."""
    try:
        settings = document.GetDocumentPreviewSettings()
        view_id = settings.PreviewViewId
        if view_id is not None and view_id != DB.ElementId.InvalidElementId:
            return view_id
    except Exception:
        pass
    preferred = (DB.ViewType.FloorPlan, DB.ViewType.DraftingView,
                 DB.ViewType.Elevation, DB.ViewType.ThreeD,
                 DB.ViewType.CeilingPlan)
    candidates = []
    for view in DB.FilteredElementCollector(document).OfClass(DB.View):
        try:
            if view.IsTemplate or not view.CanBePrinted:
                continue
            if view.ViewType in preferred:
                candidates.append((preferred.index(view.ViewType), view.Name,
                                   view.Id))
        except Exception:
            continue
    if not candidates:
        return None
    candidates.sort(key=lambda entry: (entry[0], entry[1].lower()))
    return candidates[0][2]
