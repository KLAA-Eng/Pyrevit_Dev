# -*- coding: utf-8 -*-
"""Parse RISA A-beam "Detail Export" rows and format their parameter values.

The Dynamo source reads the worksheet, drops a fixed number of header rows and
uses fixed column positions: 0 mark, 1 shape, 2 studs, 3 camber, 4 left
reaction, 5 right reaction, 6 left torsion, 7 right torsion and 8 D/C flag.
"""
from __future__ import unicode_literals

try:
    STRING_TYPES = (basestring,)  # noqa: F821 - IronPython 2.7 name.
except NameError:
    STRING_TYPES = (str,)

try:
    TEXT_TYPE = unicode  # noqa: F821 - IronPython 2.7 name.
except NameError:
    TEXT_TYPE = str


# Column layout and parameter targets
# ------------------------------------------------------------------
COLUMN_FIELDS = (
    'mark', 'shape', 'studs', 'camber', 'left_rxn', 'right_rxn',
    'left_tors', 'right_tors', 'dc_flag',
)
NUMERIC_FIELDS = ('studs', 'camber', 'left_rxn', 'right_rxn', 'left_tors',
                  'right_tors')

# Header text found in the sample export, used only for a layout warning.
EXPECTED_HEADERS = (
    ('beam tag', 'mark', 'beam mark', 'label'),
    ('shape', 'size', 'section'),
    ('studs',),
    ('camber',),
    ('left rxn',),
    ('right rxn',),
    ('left tors rxn', 'left tors'),
    ('right tors rxn', 'right tors'),
    ('dc-flag', 'd/c flag', 'dc flag'),
)

# Instance parameters written by the Dynamo graph, in its write order.
PARAMETER_TARGETS = (
    ('studs', 'Number of studs'),
    ('camber', 'Camber Size'),
    ('left_rxn', 'Start Reaction - Total'),
    ('right_rxn', 'End Reaction - Total'),
    ('left_tors', 'Axial Start Reaction'),
    ('right_tors', 'Axial End Reaction'),
    ('dc_flag', 'Comments'),
)

# Spreadsheet units used when a target parameter stores a number. Each tuple is
# tried in order; the command converts with the first unit valid for the
# parameter's spec. Torsion lands in "Axial" force parameters in the graph, so
# kips is the fallback for those columns.
FIELD_UNITS = {
    'camber': ('inches',),
    'left_rxn': ('kips',),
    'right_rxn': ('kips',),
    'left_tors': ('kip_feet', 'kips'),
    'right_tors': ('kip_feet', 'kips'),
}


class BeamRow(object):
    """One parsed spreadsheet row.

    Attributes:
        row_number: One-based worksheet row number for reports.
        mark: Normalized beam mark used for matching.
        raw_mark: Mark text as found in the cell.
        shape: Shape text, for example ``A12x108``.
        studs, camber, left_rxn, right_rxn, left_tors, right_tors: Floats or
            ``None`` when the cell is blank.
        dc_flag: D/C flag text, empty when blank.
        issues: List of human-readable data warnings for this row.
    """

    def __init__(self, row_number, raw_mark, values, issues):
        self.row_number = row_number
        self.raw_mark = raw_mark
        self.mark = normalize_mark(raw_mark)
        self.shape = values.get('shape', '')
        self.studs = values.get('studs')
        self.camber = values.get('camber')
        self.left_rxn = values.get('left_rxn')
        self.right_rxn = values.get('right_rxn')
        self.left_tors = values.get('left_tors')
        self.right_tors = values.get('right_tors')
        self.dc_flag = values.get('dc_flag', '')
        self.issues = list(issues)

    def value(self, field):
        """Return the parsed value for a COLUMN_FIELDS name."""
        return getattr(self, field)


# Cell normalization
# ------------------------------------------------------------------
def cell_text(value):
    """Return trimmed text for an Excel cell value.

    Whole-number floats render without a decimal so a numeric mark such as
    ``12.0`` matches the Revit mark ``12``.

    Args:
        value: Excel ``Value2`` cell value (text, number, bool or ``None``).

    Returns:
        Unicode text, empty for blank cells.
    """
    if value is None:
        return ''
    if isinstance(value, bool):
        return TEXT_TYPE(value)
    if isinstance(value, float):
        if value == int(value):
            return TEXT_TYPE(int(value))
        return TEXT_TYPE(repr(value))
    if isinstance(value, int):
        return TEXT_TYPE(value)
    try:
        return TEXT_TYPE(value).strip()
    except Exception:
        return ''


def normalize_mark(value):
    """Return the matching key for a mark.

    The graph matched the first space-separated token of each Revit Mark
    against the spreadsheet mark. The same rule is applied to both sides so a
    RISA label such as ``B1 (4)`` also matches ``B1``.

    Args:
        value: Mark cell value or Revit Mark text.

    Returns:
        First whitespace-delimited token, or an empty string.
    """
    text = cell_text(value)
    parts = text.split()
    return parts[0] if parts else ''


def parse_number(value):
    """Parse a numeric cell value.

    Args:
        value: Excel cell value.

    Returns:
        A tuple ``(number, ok)``. ``number`` is a float or ``None`` for a blank
        cell; ``ok`` is ``False`` only for non-blank text that is not numeric.
        The literal text ``null`` (seen in Dynamo string exports) is blank.
    """
    if value is None or isinstance(value, bool):
        return None, value is None
    if isinstance(value, (int, float)):
        return float(value), True
    text = cell_text(value)
    if not text or text.lower() == 'null':
        return None, True
    try:
        return float(text.replace(',', '')), True
    except ValueError:
        return None, False


# Worksheet parsing
# ------------------------------------------------------------------
def header_warnings(grid, header_rows):
    """Compare the last skipped header row with the expected column names.

    Args:
        grid: List of row lists from the worksheet, starting at row 1.
        header_rows: Number of rows to skip before data.

    Returns:
        A list of warning strings; empty when the header looks right or when
        there is no header row to compare.
    """
    if header_rows <= 0 or len(grid) < header_rows:
        return []
    header = grid[header_rows - 1]
    warnings = []
    for index, accepted in enumerate(EXPECTED_HEADERS):
        text = cell_text(header[index]).lower() if index < len(header) else ''
        if text not in accepted:
            warnings.append(
                'Header row {} column {} is "{}"; expected "{}". Check the sheet '
                'name and header rows to skip.'.format(
                    header_rows, _column_letter(index), text, accepted[0]))
    return warnings


def parse_detail_rows(grid, header_rows):
    """Parse data rows below the header rows.

    Rows whose mark cell is blank are skipped and counted, matching the
    Dynamo graph where such rows could never match a beam.

    Args:
        grid: List of row lists; ``grid[0]`` is worksheet row 1.
        header_rows: Number of leading rows to skip.

    Returns:
        A tuple ``(rows, blank_row_numbers)`` where ``rows`` is a list of
        BeamRow objects in sheet order and ``blank_row_numbers`` lists skipped
        one-based row numbers with a blank mark but other data.
    """
    rows = []
    blank_rows = []
    for offset, cells in enumerate(grid[header_rows:]):
        row_number = header_rows + offset + 1
        cells = list(cells or [])
        cells.extend([None] * (len(COLUMN_FIELDS) - len(cells)))
        raw_mark = cell_text(cells[0])
        if not normalize_mark(raw_mark):
            if any(cell_text(cell) for cell in cells[1:len(COLUMN_FIELDS)]):
                blank_rows.append(row_number)
            continue
        values = {'shape': cell_text(cells[1]),
                  'dc_flag': cell_text(cells[8])}
        if values['dc_flag'].lower() == 'null':
            values['dc_flag'] = ''
        issues = []
        for index, field in enumerate(COLUMN_FIELDS):
            if field not in NUMERIC_FIELDS:
                continue
            number, ok = parse_number(cells[index])
            if not ok:
                issues.append('{} "{}" is not a number; it is treated as '
                              'blank.'.format(field, cell_text(cells[index])))
            values[field] = number
        rows.append(BeamRow(row_number, raw_mark, values, issues))
    return rows, blank_rows


def _column_letter(index):
    """Return the Excel column letter for a zero-based index below 26."""
    return 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'[index]


# Value formatting
# ------------------------------------------------------------------
def format_number(value, decimals=2):
    """Format a number compactly for a text parameter.

    Args:
        value: Float or ``None``.
        decimals: Maximum decimal places.

    Returns:
        Text such as ``69`` or ``10.2``; empty for ``None``.
    """
    if value is None:
        return ''
    text = ('%.' + str(int(decimals)) + 'f') % float(value)
    if '.' in text:
        text = text.rstrip('0').rstrip('.')
    if text in ('-0', ''):
        text = '0'
    return text


def format_studs(value):
    """Return stud-count text; the graph blanks zero and empty values."""
    if value is None or int(round(value)) == 0:
        return ''
    return TEXT_TYPE(int(round(value)))


_QUARTER_TEXT = {0: '', 1: '1/4', 2: '1/2', 3: '3/4'}


def format_camber(value):
    """Format camber inches as whole inches and quarter fractions.

    The graph turned ``1.25`` into ``1 1/4``, ``0.75`` into ``3/4`` and blanked
    zero. Values that are not quarter-inch multiples are rounded to the
    nearest quarter and flagged.

    Args:
        value: Camber in inches, or ``None``.

    Returns:
        A tuple ``(text, rounded)`` where ``rounded`` is ``True`` when the
        value was not already a quarter-inch multiple.
    """
    if value is None:
        return '', False
    quarters = int(round(abs(value) * 4.0))
    rounded = abs(abs(value) * 4.0 - quarters) > 0.04
    if quarters == 0:
        return '', rounded
    whole, part = divmod(quarters, 4)
    pieces = []
    if whole:
        pieces.append(TEXT_TYPE(whole))
    if part:
        pieces.append(_QUARTER_TEXT[part])
    text = ' '.join(pieces)
    if value < 0:
        text = '-' + text
    return text, rounded


def parameter_values(row):
    """Return the text and numeric forms of each target parameter value.

    The command chooses the form that matches each Revit parameter's storage
    type: text parameters receive ``text``; numeric parameters receive
    ``number`` (``None`` means leave the parameter unchanged).

    Args:
        row: BeamRow to convert.

    Returns:
        A list of dictionaries with ``field``, ``parameter``, ``text``,
        ``number`` and ``warning`` keys, in PARAMETER_TARGETS order.
    """
    result = []
    for field, parameter in PARAMETER_TARGETS:
        warning = ''
        number = None
        if field == 'dc_flag':
            text = row.dc_flag
        elif field == 'studs':
            text = format_studs(row.studs)
            number = 0.0 if row.studs is None else row.studs
        elif field == 'camber':
            text, rounded = format_camber(row.camber)
            number = row.camber
            if rounded:
                warning = ('Camber {} in. is not a 1/4 in. multiple; text written '
                           'as "{}".'.format(format_number(row.camber, 3), text))
        else:
            number = row.value(field)
            text = format_number(number)
        result.append({'field': field, 'parameter': parameter, 'text': text,
                       'number': number, 'warning': warning})
    return result



def anchor_grid(rows, first_row, first_column):
    """Pad a UsedRange grid so ``grid[0][0]`` is worksheet cell A1.

    Excel's UsedRange can start below row 1 or right of column A; header rows
    and column positions are defined relative to A1, as in Dynamo's
    Data.ImportExcel.

    Args:
        rows: List of row lists read from the UsedRange.
        first_row: One-based worksheet row of the UsedRange.
        first_column: One-based worksheet column of the UsedRange.

    Returns:
        A new list of row lists anchored at A1.
    """
    lead_rows = max(int(first_row) - 1, 0)
    lead_columns = max(int(first_column) - 1, 0)
    grid = [[] for _ in range(lead_rows)]
    for row in rows:
        grid.append([None] * lead_columns + list(row))
    return grid
