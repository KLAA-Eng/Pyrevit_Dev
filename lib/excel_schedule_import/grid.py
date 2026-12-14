# -*- coding: utf-8 -*-
"""Normalize worksheet grids read through Excel COM ``Value2``.

The functions here accept plain Python values (``None``, strings, floats,
booleans and integers) so they run under IronPython 2.7 and CPython 3.
"""
from __future__ import unicode_literals

try:
    STRING_TYPES = (str, unicode)  # noqa: F821 - IronPython/Python 2 only.
except NameError:
    STRING_TYPES = (str,)

# The Dynamo graph read the worksheet with this exact name.
TEMPLATE_SHEET_NAME = 'Excel to Revit'

# ``Range.Value2`` returns a cell error as the Int32 form of its CVErr code.
EXCEL_ERROR_CODES = {
    -2146826288: '#NULL!',
    -2146826281: '#DIV/0!',
    -2146826273: '#VALUE!',
    -2146826265: '#REF!',
    -2146826259: '#NAME?',
    -2146826252: '#NUM!',
    -2146826246: '#N/A',
    -2146826245: '#GETTING_DATA',
}


def is_string(value):
    """Return True for a Python 2 or 3 text value."""
    return isinstance(value, STRING_TYPES)


def excel_error_text(value):
    """Return the Excel error literal for a COM error value, else None.

    Args:
        value: Raw cell value from ``Range.Value2``.

    Returns:
        str or None: For example ``'#N/A'``; None for ordinary values.
    """
    if isinstance(value, bool) or not isinstance(value, int):
        try:
            # Python 2 ``long`` values are possible from some COM wrappers.
            if isinstance(value, long):  # noqa: F821 - Python 2 only.
                value = int(value)
            else:
                return None
        except NameError:
            return None
    return EXCEL_ERROR_CODES.get(value)


def is_blank(value):
    """Return True for an empty cell (None or whitespace-only text)."""
    if value is None:
        return True
    if is_string(value):
        return not value.strip()
    return False


def column_letter(column_number):
    """Return the Excel column letters for a one-based column number.

    Args:
        column_number (int): One-based column index, for example 28.

    Returns:
        str: Column letters, for example ``'AB'``.

    Raises:
        ValueError: If ``column_number`` is less than 1.
    """
    if column_number < 1:
        raise ValueError('Column numbers start at 1.')
    letters = ''
    remaining = column_number
    while remaining:
        remaining, remainder = divmod(remaining - 1, 26)
        letters = chr(ord('A') + remainder) + letters
    return letters


def cell_address(row_number, column_number):
    """Return an A1-style address for one-based worksheet coordinates."""
    return '{}{}'.format(column_letter(column_number), row_number)


def normalize_grid(rows):
    """Return a rectangular grid with trailing blank rows and columns removed.

    ``UsedRange`` often includes formatted but empty cells. Interior blank
    rows and columns are preserved so cell addresses stay correct.

    Args:
        rows (list): Sequence of row sequences of raw cell values.

    Returns:
        list[list]: Rectangular grid; an empty list when no cell has a value.
    """
    materialized = [list(row) for row in rows]
    last_row = -1
    last_column = -1
    for row_index, row in enumerate(materialized):
        for column_index, value in enumerate(row):
            if not is_blank(value):
                last_row = max(last_row, row_index)
                last_column = max(last_column, column_index)
    if last_row < 0:
        return []
    grid = []
    for row in materialized[:last_row + 1]:
        padded = row[:last_column + 1]
        padded.extend([None] * (last_column + 1 - len(padded)))
        grid.append(padded)
    return grid


def default_sheet_name(sheet_names, remembered_name=None):
    """Choose the worksheet to preselect.

    Preference order: the remembered sheet, the template's
    ``Excel to Revit`` sheet (case-insensitive), then the first sheet.

    Args:
        sheet_names (list[str]): Worksheet names in workbook order.
        remembered_name (str): Last sheet used, if any.

    Returns:
        str or None: Name to preselect; None when there are no sheets.
    """
    if not sheet_names:
        return None
    for preferred in (remembered_name, TEMPLATE_SHEET_NAME):
        if not preferred:
            continue
        for name in sheet_names:
            if name.strip().lower() == preferred.strip().lower():
                return name
    return sheet_names[0]
