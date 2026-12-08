# -*- coding: utf-8 -*-
"""Host-independent planning for the Import Smart Hangers command.

The hanger schedule workbook has a sheet (``RVT_out`` by default) with a
header row and one hanger per row. The ``Mark`` column names the smart hanger
family type; every header names a type parameter to fill. This module turns
the sheet's cells into hanger rows and decides which family types to create,
update, delete or keep. It has no Revit or Excel dependency.
"""

import re


FAMILY_PREFIX = 'Hangers_Clever_KLAA'
DEFAULT_SHEET = 'RVT_out'
TEMPLATE_TYPE = 'H_Dummy'
MARK_HEADER = 'Mark'

# Characters Revit refuses in a type name.
INVALID_NAME_CHARS = u'\\:{}[]|;<>?`~'
YES_TEXT = ('yes', 'y', 'true', 'x')
NO_TEXT = ('no', 'n', 'false', '')

_DIGITS = re.compile(r'(\d+)')


class ScheduleError(ValueError):
    """The sheet cannot be read as a hanger schedule."""


def cell_text(value):
    """A cell value as the text written to Revit (1430.0 -> '1430')."""
    if value is None:
        return u''
    if isinstance(value, bool):
        return u'Yes' if value else u'No'
    if isinstance(value, float):
        if value == int(value):
            return u'%d' % int(value)
        return u'%.10g' % value
    if isinstance(value, int):
        return u'%d' % value
    try:
        text = u'%s' % value
    except Exception:
        text = u''
    return text.strip()


def natural_key(text):
    """Sort key putting H2 before H10."""
    return [int(part) if part.isdigit() else part.lower()
            for part in _DIGITS.split(text or u'')]


def invalid_name_chars(name):
    """The characters in name that Revit refuses in a type name."""
    return u''.join(sorted(set(c for c in name if c in INVALID_NAME_CHARS)))


def read_schedule(grid):
    """Hanger rows from a sheet's cells (rows of values starting at A1).

    The first non-blank row is the header. Returns a dict with ``headers``
    (parameter names, in sheet order), ``rows`` (each ``{'row': Excel row
    number, 'mark': type name, 'values': [(parameter, text), ...]}``) and
    ``warnings`` (text). Rows without a Mark are skipped; a repeated Mark
    keeps its first row. Raises ScheduleError without a Mark column.
    """
    warnings = []
    texts = [[cell_text(value) for value in row] for row in grid]
    header_index = None
    for index, row in enumerate(texts):
        if any(row):
            header_index = index
            break
    if header_index is None:
        raise ScheduleError('The sheet is empty.')

    columns = []
    seen = set()
    for column, header in enumerate(texts[header_index]):
        if not header:
            continue
        if header.lower() in seen:
            warnings.append(u'Column "{}" appears more than once; the first is used.'
                            .format(header))
            continue
        seen.add(header.lower())
        columns.append((column, header))
    mark_column = None
    for column, header in columns:
        if header.lower() == MARK_HEADER.lower():
            mark_column = column
            break
    if mark_column is None:
        raise ScheduleError(u'No "{}" column in the header row (row {}).'
                            .format(MARK_HEADER, header_index + 1))

    rows = []
    marks = {}
    for index in range(header_index + 1, len(texts)):
        row = texts[index]
        excel_row = index + 1
        cells = dict((column, row[column] if column < len(row) else u'')
                     for column, _ in columns)
        mark = cells[mark_column]
        if not mark:
            if any(cells.values()):
                warnings.append(u'Row {} has values but no {}; skipped.'
                                .format(excel_row, MARK_HEADER))
            continue
        bad = invalid_name_chars(mark)
        if bad:
            warnings.append(u'Row {}: "{}" has characters Revit refuses in a type name '
                            u'({}); skipped.'.format(excel_row, mark, bad))
            continue
        first = marks.get(mark.lower())
        if first is not None:
            warnings.append(u'Row {}: {} "{}" repeats row {}; the first row is used.'
                            .format(excel_row, MARK_HEADER, mark, first))
            continue
        marks[mark.lower()] = excel_row
        rows.append({'row': excel_row, 'mark': mark,
                     'values': [(header, cells[column]) for column, header in columns]})
    return {'headers': [header for _, header in columns], 'rows': rows,
            'warnings': warnings}


def plan_sync(rows, existing, template=TEMPLATE_TYPE):
    """Decide what happens to each family type.

    ``existing`` maps each current type name to its placed instance count.
    Names match without regard to case (Revit refuses names that differ only
    by case); an update keeps the type's current name.

    Returns a dict:
      ``create`` rows whose Mark has no type (duplicated from the template);
      ``update`` (type name, row) pairs whose type exists;
      ``delete`` names not in the sheet, not placed, not the template;
      ``keep`` (name, placed count) pairs not in the sheet but placed;
      ``warnings`` text (rows naming the template are skipped).
    """
    by_lower = dict((name.lower(), name) for name in existing)
    template_lower = (template or u'').lower()
    plan = {'create': [], 'update': [], 'delete': [], 'keep': [], 'warnings': []}
    in_sheet = set()
    for row in rows:
        lower = row['mark'].lower()
        if lower == template_lower:
            plan['warnings'].append(u'Row {}: "{}" is the template type and is never '
                                    u'changed; skipped.'.format(row['row'], row['mark']))
            continue
        in_sheet.add(lower)
        name = by_lower.get(lower)
        if name is None:
            plan['create'].append(row)
        else:
            plan['update'].append((name, row))
    for name in sorted(existing, key=natural_key):
        lower = name.lower()
        if lower in in_sheet or lower == template_lower:
            continue
        if existing[name]:
            plan['keep'].append((name, existing[name]))
        else:
            plan['delete'].append(name)
    plan['create'].sort(key=lambda row: natural_key(row['mark']))
    plan['update'].sort(key=lambda pair: natural_key(pair[0]))
    return plan


def number_value(text):
    """A plain number from text ('1,430' -> 1430.0), else None."""
    try:
        return float((text or u'').replace(u',', u'').strip())
    except ValueError:
        return None


def integer_value(text):
    """An integer or Yes/No parameter value from text, else None."""
    lowered = (text or u'').strip().lower()
    if lowered in YES_TEXT:
        return 1
    if lowered in NO_TEXT:
        return 0
    number = number_value(lowered)
    if number is None or number != int(number):
        return None
    return int(number)


def plan_summary(plan):
    """One-line counts for the confirmation prompt."""
    return '{} new, {} updated, {} to delete, {} kept (placed, not in sheet)'.format(
        len(plan['create']), len(plan['update']), len(plan['delete']), len(plan['keep']))
