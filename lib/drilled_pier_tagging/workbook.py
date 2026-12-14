# -*- coding: utf-8 -*-
"""Parse the "Drilled Pier Dynamo Import" worksheet into pier load rows.

The pyRevit command reads the worksheet through ``lib/excel_com.py`` and
passes a plain grid (a list of row lists, header first) to these helpers.
Nothing here imports Revit, pyRevit, or Excel, so it runs under IronPython 2.7
and CPython 3 tests alike.

Loads are kips, exactly as the KL&A drilled pier spreadsheet reports them. The
worksheet carries no coordinates; rows pair with piers through the analysis
map number (see ``ordering.match_rows``).
"""
from collections import namedtuple

try:
    _INTEGER_TYPES = (int, long)  # noqa: F821 (IronPython 2 has long)
except NameError:
    _INTEGER_TYPES = (int,)


SHEET_NAME = 'Drilled Pier Dynamo Import'

KEY_HEADER = 'dp_Analysis Map'
LOAD_HEADERS = (
    ('compression', 'dp_Compression Load'),
    ('tension', 'dp_Tension Load'),
    ('shear', 'dp_Shear Load'),
)
LOAD_FIELDS = tuple(field for field, _header in LOAD_HEADERS)

# The Dynamo graph ignored headers and read zero-based columns 2, 4 and 6
# (C, E and G) for compression, tension and shear. Keep it as the fallback.
LEGACY_LOAD_COLUMNS = {'compression': 2, 'tension': 4, 'shear': 6}

# Excel COM ``Value2`` returns error cells as Int32 HRESULT-style codes.
EXCEL_ERROR_CODES = {
    -2146826281: '#DIV/0!',
    -2146826246: '#N/A',
    -2146826259: '#NAME?',
    -2146826288: '#NULL!',
    -2146826252: '#NUM!',
    -2146826265: '#REF!',
    -2146826273: '#VALUE!',
}

SheetLayout = namedtuple('SheetLayout', 'load_columns key_column source warnings')
LoadRow = namedtuple('LoadRow', 'sheet_row key compression tension shear warnings')
RowProblem = namedtuple('RowProblem', 'sheet_row message')
ParsedSheet = namedtuple('ParsedSheet', 'layout rows problems blank_row_count')


class WorkbookLayoutError(ValueError):
    """Raised when the worksheet columns cannot be identified safely."""


def column_letter(index):
    """Return the Excel column letter for a zero-based column index."""
    index = int(index)
    letters = ''
    index += 1
    while index > 0:
        index, remainder = divmod(index - 1, 26)
        letters = chr(65 + remainder) + letters
    return letters


def _text(value):
    if value is None:
        return ''
    try:
        return '{}'.format(value).strip()
    except Exception:
        return ''


def _normalized_header(value):
    return ' '.join(_text(value).lower().split())


def excel_error_text(value):
    """Return the Excel error label for a COM error value, else None."""
    if isinstance(value, bool):
        return None
    if isinstance(value, _INTEGER_TYPES):
        return EXCEL_ERROR_CODES.get(int(value))
    text = _text(value)
    if text in EXCEL_ERROR_CODES.values():
        return text
    return None


def to_number(value):
    """Convert one worksheet cell to a float.

    Args:
        value: Cell value from Excel ``Value2`` or a test grid.

    Returns:
        ``(number, problem)``. ``number`` is a float or None. ``problem`` is
        None for a valid number or a blank cell, else a short reason.
    """
    if value is None:
        return None, None
    if isinstance(value, bool):
        return None, 'not a number ({})'.format(value)
    error = excel_error_text(value)
    if error:
        return None, 'Excel error {}'.format(error)
    if isinstance(value, float):
        return value, None
    if isinstance(value, _INTEGER_TYPES):
        return float(value), None
    text = _text(value)
    if not text:
        return None, None
    try:
        return float(text.replace(',', '')), None
    except ValueError:
        return None, 'not a number ("{}")'.format(text)


def find_sheet_name(sheet_names, wanted=SHEET_NAME):
    """Return the workbook sheet name matching *wanted*, ignoring case/spaces."""
    target = _normalized_header(wanted)
    for name in sheet_names:
        if _normalized_header(name) == target:
            return name
    return None


def detect_layout(header_row):
    """Identify the load and analysis-map columns from the header row.

    All three load headers present selects them by name. None present falls
    back to the Dynamo graph's fixed C/E/G columns. A partial set is refused
    because guessing the missing column could write the wrong load type.

    Args:
        header_row: First worksheet row as a list of cell values.

    Returns:
        A ``SheetLayout``.

    Raises:
        WorkbookLayoutError: When only some load headers are present or two
            columns share a load header.
    """
    positions = {}
    duplicates = []
    for index, value in enumerate(header_row or []):
        label = _normalized_header(value)
        if not label:
            continue
        if label in positions:
            duplicates.append(label)
        else:
            positions[label] = index

    found = {}
    for field, header in LOAD_HEADERS:
        index = positions.get(_normalized_header(header))
        if index is not None:
            found[field] = index
    for _field, header in LOAD_HEADERS:
        if _normalized_header(header) in duplicates:
            raise WorkbookLayoutError(
                'More than one column is headed "{}".'.format(header))

    key_column = positions.get(_normalized_header(KEY_HEADER))
    warnings = []
    if len(found) == len(LOAD_HEADERS):
        return SheetLayout(found, key_column, 'headers', warnings)
    if found:
        missing = [header for field, header in LOAD_HEADERS if field not in found]
        raise WorkbookLayoutError(
            'Row 1 has some load headers but is missing: {}. Restore the '
            'headers or remove them all to use the Dynamo C/E/G layout.'.format(
                ', '.join(missing)))
    warnings.append(
        'Load headers not found in row 1; using the Dynamo graph columns '
        'C (compression), E (tension), and G (shear).')
    return SheetLayout(dict(LEGACY_LOAD_COLUMNS), key_column, 'legacy', warnings)


def _cell(row, index):
    if index is None or index >= len(row):
        return None
    return row[index]


def parse_rows(grid, layout=None):
    """Parse worksheet rows below the header into ``LoadRow`` records.

    Keys come from the ``dp_Analysis Map`` column when present; otherwise a
    row's key is its position below the header (sheet row 2 is pier 1), which
    is the Dynamo graph's rule. Rows with no key and no load values are blank
    and only counted. Rows whose loads are all unreadable, or that repeat a
    key, are reported as problems and not written.

    Args:
        grid: Worksheet values, header row first, as lists of cell values.
        layout: Optional ``SheetLayout``; detected from row 1 when omitted.

    Returns:
        A ``ParsedSheet``.
    """
    grid = list(grid or [])
    if layout is None:
        layout = detect_layout(grid[0] if grid else [])
    rows = []
    problems = []
    blank_count = 0
    for offset, row in enumerate(grid[1:]):
        row = list(row or [])
        sheet_row = offset + 2
        values = {}
        row_warnings = []
        unreadable = []
        for field in LOAD_FIELDS:
            column = layout.load_columns[field]
            number, problem = to_number(_cell(row, column))
            values[field] = number
            if problem:
                unreadable.append('{} {}: {}'.format(
                    field, column_letter(column), problem))
        key_value = _cell(row, layout.key_column)
        has_loads = any(values[field] is not None for field in LOAD_FIELDS)
        key_blank = layout.key_column is None or _text(key_value) == ''
        if not has_loads and not unreadable and key_blank:
            blank_count += 1
            continue

        if layout.key_column is None:
            key = sheet_row - 1
        else:
            number, problem = to_number(key_value)
            if number is None or problem or number != int(number) or number < 1:
                if not has_loads and not unreadable:
                    blank_count += 1
                    continue
                problems.append(RowProblem(sheet_row, 'analysis map value "{}" is not a positive whole number'.format(
                    _text(key_value))))
                continue
            key = int(number)

        if not has_loads:
            if unreadable:
                problems.append(RowProblem(sheet_row, 'no readable loads ({})'.format(
                    '; '.join(unreadable))))
            else:
                blank_count += 1
            continue
        for message in unreadable:
            row_warnings.append(message + ' - left unchanged')
        for field in LOAD_FIELDS:
            if values[field] is None and not any(
                    message.startswith(field + ' ') for message in unreadable):
                row_warnings.append('{} blank - left unchanged'.format(field))
        rows.append(LoadRow(sheet_row, key, values['compression'],
                            values['tension'], values['shear'],
                            tuple(row_warnings)))

    # Duplicate keys make the pairing ambiguous: refuse every copy.
    counts = {}
    for load_row in rows:
        counts[load_row.key] = counts.get(load_row.key, 0) + 1
    unique_rows = []
    for load_row in rows:
        if counts[load_row.key] > 1:
            problems.append(RowProblem(
                load_row.sheet_row,
                'analysis map {} appears on {} rows; none of them are written'.format(
                    load_row.key, counts[load_row.key])))
        else:
            unique_rows.append(load_row)
    problems.sort(key=lambda problem: problem.sheet_row)
    return ParsedSheet(layout, unique_rows, problems, blank_count)
