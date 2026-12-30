"""On-demand previews for the selected item (FSP-006 stage 2).

Host-independent parts of previewing: the preview result, schedule table
data, the rule for which families can be previewed, a pool that keeps a few
library documents open between previews, and the session folder where
exported images go. The Revit work is in ``revit_previews``.

Techniques proven in FSP-002 test 03 (Revit 2024 to 2027):

- Drafting views, legends, and sheets export with ``ExportImage``.
- Schedules cannot be exported as images; their table is read cell by cell.
- A family inside a library ``.rvt`` is previewed by placing one instance in
  a temporary drafting view inside a transaction group that is rolled back.
  Tags need a host and other placement types are not previewable yet.

Previews are made when an item is selected and kept for the session only
(owner decision 2026-12-24); nothing is exported up front.
"""
import os
import shutil
import tempfile

# Preview kinds.
IMAGE = 'image'
TABLE = 'table'
NONE = 'none'

NO_PREVIEW_TEXT = 'No preview is available'

# Family placement types (``FamilyPlacementType`` names) that can be placed
# in a drafting view for a preview.
PREVIEWABLE_PLACEMENTS = ('ViewBased', 'CurveBasedDetail')


HEADER = 'header'
BODY = 'body'


class TableCell(object):
    """One shown cell: its text and how many rows and columns it covers."""

    def __init__(self, text, row_span=1, column_span=1):
        self.text = text
        self.row_span = row_span
        self.column_span = column_span

    def __repr__(self):
        return 'TableCell({!r}, {}, {})'.format(
            self.text, self.row_span, self.column_span)


class ScheduleTable(object):
    """The visible text of a schedule, for a table preview.

    Many title-block style schedules (design criteria, general notes) keep
    all their content in the header section with merged cells, so the
    header is read in full (up to a limit) and merges are kept.

    Attributes:
        header_rows: Rows from the header section (title and column heads).
        body_rows: Up to ``limit`` rows from the body.
        total_rows: Body rows in the whole schedule.
        header_total: Header rows in the whole schedule.
        merges: ``(section, row, column, row_span, column_span)`` for each
            merged region, with row and column counted from 0 within the
            section's shown rows and visible columns.
    """

    def __init__(self, header_rows, body_rows, total_rows, header_total=None,
                 merges=()):
        self.header_rows = [list(row) for row in header_rows]
        self.body_rows = [list(row) for row in body_rows]
        self.total_rows = total_rows
        self.header_total = (len(self.header_rows) if header_total is None
                             else header_total)
        self.merges = list(merges)

    @property
    def truncated(self):
        return (self.total_rows > len(self.body_rows)
                or self.header_total > len(self.header_rows))

    def layout(self, section):
        """Rows of ``TableCell`` for ``section``, skipping covered cells.

        Spans are clipped to the shown rows and columns, so a merge that
        runs past a truncated section still lays out cleanly.
        """
        rows = self.header_rows if section == HEADER else self.body_rows
        spans = {}
        covered = set()
        for merge_section, row, column, row_span, column_span in self.merges:
            if merge_section != section or row >= len(rows):
                continue
            width = len(rows[row])
            row_span = max(1, min(row_span, len(rows) - row))
            column_span = max(1, min(column_span, width - column))
            if (row, column) in covered or column >= width:
                continue
            spans[(row, column)] = (row_span, column_span)
            for r in range(row, row + row_span):
                for c in range(column, column + column_span):
                    if (r, c) != (row, column):
                        covered.add((r, c))
        laid_out = []
        for r, row in enumerate(rows):
            cells = []
            for c, text in enumerate(row):
                if (r, c) in covered:
                    continue
                row_span, column_span = spans.get((r, c), (1, 1))
                cells.append(TableCell(text, row_span, column_span))
            laid_out.append(cells)
        return laid_out

    def positioned(self, section):
        """``(row, column, TableCell)`` for each shown cell of ``section``.

        Columns account for cells covered by merges from the left or above,
        so a WPF Grid can place each cell with its row and column spans.
        """
        placed = []
        taken = set()
        for r, cells in enumerate(self.layout(section)):
            column = 0
            for cell in cells:
                while (r, column) in taken:
                    column += 1
                placed.append((r, column, cell))
                for dr in range(cell.row_span):
                    for dc in range(cell.column_span):
                        taken.add((r + dr, column + dc))
                column += cell.column_span
        return placed

    @property
    def column_count(self):
        rows = self.header_rows + self.body_rows
        return max([len(row) for row in rows]) if rows else 0

    @property
    def summary(self):
        """Text such as "Showing 30 of 120 rows" or "12 rows"."""
        if self.header_total > len(self.header_rows):
            return 'Showing the first {} of {} header rows'.format(
                len(self.header_rows), self.header_total)
        if self.total_rows == 0 and self.header_rows:
            return '{} header rows, no data rows'.format(self.header_total)
        if self.truncated:
            return 'Showing {} of {} rows'.format(len(self.body_rows),
                                                  self.total_rows)
        return '{} row{}'.format(self.total_rows,
                                 '' if self.total_rows == 1 else 's')


class Preview(object):
    """What the preview pane shows for one item.

    Attributes:
        kind: ``IMAGE``, ``TABLE``, or ``NONE``.
        image_path: PNG file for an image preview.
        table: ``ScheduleTable`` for a table preview.
        reason: Why there is no preview, for ``NONE``.
        seconds: Time taken to make it.
    """

    def __init__(self, kind, image_path=None, table=None, reason='',
                 seconds=0.0):
        self.kind = kind
        self.image_path = image_path
        self.table = table
        self.reason = reason
        self.seconds = seconds

    @classmethod
    def image(cls, path, seconds=0.0):
        return cls(IMAGE, image_path=path, seconds=seconds)

    @classmethod
    def of_table(cls, table, seconds=0.0):
        return cls(TABLE, table=table, seconds=seconds)

    @classmethod
    def none(cls, reason, seconds=0.0):
        return cls(NONE, reason=reason, seconds=seconds)

    @property
    def text(self):
        """Pane text for a missing preview."""
        return NO_PREVIEW_TEXT if self.kind == NONE else ''


def family_preview_blocker(is_tag_category, placement_type_name):
    """Return why a family cannot be previewed, or '' when it can.

    Args:
        is_tag_category: True when the family's category is a tag category.
        placement_type_name: ``str(family.FamilyPlacementType)``.
    """
    if is_tag_category:
        return 'Tags need a host element to display.'
    if placement_type_name not in PREVIEWABLE_PLACEMENTS:
        return 'Families placed as {} cannot be previewed yet.'.format(
            placement_type_name or 'unknown')
    return ''


class DocumentPool(object):
    """Keep a few library documents open between previews and copies.

    Opening a library takes several seconds, so Refresh hands its open
    documents to the pool instead of closing them. When more than ``limit``
    are open, the least recently used one is closed; asking for it again
    reopens it with the arguments it was first opened with.
    """

    def __init__(self, open_document, close_document, limit=2):
        """
        Args:
            open_document: Callable ``(open_path, is_workshared)`` returning
                a document (the host's ``open_library``).
            close_document: Callable taking a document (the host's
                ``close_library``).
            limit: Most documents kept open at once.
        """
        if limit < 1:
            raise ValueError('The pool needs room for one document.')
        self._open = open_document
        self._close = close_document
        self.limit = limit
        self._documents = {}
        self._arguments = {}
        self._order = []

    def __contains__(self, key):
        return key.lower() in self._arguments

    @property
    def open_keys(self):
        """Keys of the documents open now, least recently used first."""
        return list(self._order)

    def adopt(self, key, document, open_path, is_workshared=False):
        """Take ownership of a document that is already open.

        Args:
            key: The library path the user picked (the catalog source).
            document: The open document.
            open_path: The file it was opened from (the library or its
                upgraded copy), used to reopen it.
            is_workshared: Passed back to ``open_document`` on reopen.
        """
        folded = key.lower()
        previous = self._documents.get(folded)
        if previous is not None and previous is not document:
            self._close_quietly(previous)
        self._documents[folded] = document
        self._arguments[folded] = (open_path, is_workshared)
        self._touch(folded)
        self._evict()

    def get(self, key):
        """Return the open document for a library, reopening it if needed.

        Raises:
            KeyError: The library was never adopted.
        """
        folded = key.lower()
        if folded not in self._arguments:
            raise KeyError(key)
        document = self._documents.get(folded)
        if document is None:
            open_path, is_workshared = self._arguments[folded]
            document = self._open(open_path, is_workshared)
            self._documents[folded] = document
        self._touch(folded)
        self._evict(keep=folded)
        return document

    def close_all(self):
        """Close every open document. Returns how many were closed."""
        closed = 0
        for folded in list(self._order):
            document = self._documents.pop(folded, None)
            if document is not None:
                self._close_quietly(document)
                closed += 1
        self._order = []
        return closed

    def _touch(self, folded):
        if folded in self._order:
            self._order.remove(folded)
        self._order.append(folded)

    def _evict(self, keep=None):
        while len(self._order) > self.limit:
            victim = self._order[0]
            if victim == keep:
                victim = self._order[1]
            self._order.remove(victim)
            document = self._documents.pop(victim, None)
            if document is not None:
                self._close_quietly(document)

    def _close_quietly(self, document):
        try:
            self._close(document)
        except Exception:
            pass


class PreviewStore(object):
    """Session folder for exported preview images, and a memo of previews.

    Each export gets its own empty folder, so the exported PNG is simply the
    one file in it (``ExportImage`` chooses the file name itself).
    """

    def __init__(self, root=None):
        self.root = root or tempfile.mkdtemp(prefix='KLCode_FamilyStudio_')
        if not os.path.isdir(self.root):
            os.makedirs(self.root)
        self._previews = {}
        self._count = 0

    def get(self, key):
        """Return a preview made earlier this session, or None."""
        return self._previews.get(key)

    def remember(self, key, preview):
        self._previews[key] = preview
        return preview

    def forget(self, key):
        self._previews.pop(key, None)

    def new_export_folder(self):
        """Create and return an empty folder for one export."""
        self._count += 1
        folder = os.path.join(self.root, 'p{:05d}'.format(self._count))
        os.makedirs(folder)
        return folder

    @staticmethod
    def exported_image(folder):
        """Return the PNG an export wrote into ``folder``, or None."""
        images = sorted(name for name in os.listdir(folder)
                        if name.lower().endswith('.png'))
        return os.path.join(folder, images[0]) if images else None

    def clear(self):
        """Delete every exported image and forget all previews."""
        self._previews = {}
        shutil.rmtree(self.root, ignore_errors=True)
