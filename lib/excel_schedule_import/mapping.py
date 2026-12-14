# -*- coding: utf-8 -*-
"""Match worksheet header cells to key-schedule fields.

The command describes each schedule field with :class:`ScheduleFieldInfo`
(plain values only) and this module decides, before any model change, which
worksheet columns can be written and why the others cannot.
"""
from __future__ import unicode_literals

import re

from .grid import column_letter, is_blank
from .values import KIND_LABELS, KIND_TEXT, KIND_INTEGER, cell_text

STATUS_MATCHED = 'matched'
STATUS_KEY_NAME = 'key name'
STATUS_UNMATCHED = 'unmatched'
STATUS_DUPLICATE = 'duplicate'
STATUS_BLANK_HEADER = 'blank header'
STATUS_NOT_WRITABLE = 'not writable'

STATUS_LABELS = {
    STATUS_MATCHED: 'Matched',
    STATUS_KEY_NAME: 'Matched (Key Name)',
    STATUS_UNMATCHED: 'No matching field',
    STATUS_DUPLICATE: 'Duplicate header',
    STATUS_BLANK_HEADER: 'Blank header',
    STATUS_NOT_WRITABLE: 'Field not writable',
}

KEY_NAME_FIELD = 'Key Name'
ROW_NUMBER_OPTION = 'Row number (1, 2, 3 ...)'


class ScheduleFieldInfo(object):
    """Plain description of one key-schedule field.

    Attributes:
        name (str): Parameter/field name (``ScheduleField.GetName()``).
        heading (str): Column heading shown in the schedule.
        kind (str): A ``values.KIND_*`` constant.
        writable (bool): False for calculated, count or read-only fields.
        reason (str): Why the field cannot be written, when not writable.
        is_key_name (bool): True for the built-in Key Name field.
        token: Opaque host object (for example a parameter id) for the caller.
    """

    def __init__(self, name, heading='', kind=KIND_TEXT, writable=True,
                 reason='', is_key_name=False, token=None):
        self.name = name
        self.heading = heading or ''
        self.kind = kind
        self.writable = writable
        self.reason = reason
        self.is_key_name = is_key_name
        self.token = token


class ColumnMapping(object):
    """Mapping result for one worksheet column.

    Attributes:
        index (int): Zero-based column index within the grid.
        header (str): Header text as read.
        status (str): A ``STATUS_*`` constant.
        field (ScheduleFieldInfo): Matched field, or None.
        message (str): Explanation for non-matched columns.
    """

    def __init__(self, index, header, status, field=None, message=''):
        self.index = index
        self.header = header
        self.status = status
        self.field = field
        self.message = message

    @property
    def is_writable(self):
        """Return True when values in this column are written to parameters."""
        return self.status == STATUS_MATCHED


def normalize_name(text):
    """Return a case-insensitive, whitespace-collapsed comparison key."""
    return re.sub(r'\s+', ' ', cell_text(text)).strip().lower()


def _field_lookup(fields):
    """Index fields by normalized name, then by unique normalized heading."""
    by_name = {}
    heading_counts = {}
    for field in fields:
        by_name.setdefault(normalize_name(field.name), field)
        heading = normalize_name(field.heading)
        if heading:
            heading_counts.setdefault(heading, []).append(field)
    by_heading = dict(
        (heading, matches[0]) for heading, matches in heading_counts.items()
        if len(matches) == 1)
    return by_name, by_heading


def _column_is_empty(rows, index):
    """Return True when no row has a value at ``index``."""
    for row in rows:
        if index < len(row) and not is_blank(row[index]):
            return False
    return True


def build_header_mapping(headers, fields, data_rows=None):
    """Map each worksheet header to a schedule field.

    Headers match a field's parameter name first, then a unique column
    heading, ignoring case and repeated whitespace. A header named
    ``Key Name`` maps to the built-in key name even when it is not a field.

    Args:
        headers (list): Raw header-row cell values in column order.
        fields (list[ScheduleFieldInfo]): Fields of the target key schedule.
        data_rows (list[list]): Optional data rows; a blank-header column
            with no data in them is omitted instead of reported.

    Returns:
        list[ColumnMapping]: One entry per reported column, in order.
    """
    by_name, by_heading = _field_lookup(fields)
    key_field = None
    for field in fields:
        if field.is_key_name:
            key_field = field
    if key_field is None:
        key_field = ScheduleFieldInfo(KEY_NAME_FIELD, KEY_NAME_FIELD,
                                      is_key_name=True)
    mapping = []
    used = {}
    for index, raw_header in enumerate(headers):
        header = cell_text(raw_header).strip()
        key = normalize_name(header)
        if not key:
            if data_rows is not None and _column_is_empty(data_rows, index):
                continue
            mapping.append(ColumnMapping(
                index, header, STATUS_BLANK_HEADER,
                message='Column has data but no header; it is ignored.'))
            continue
        field = by_name.get(key) or by_heading.get(key)
        if field is None and key == normalize_name(KEY_NAME_FIELD):
            field = key_field
        if field is None:
            mapping.append(ColumnMapping(
                index, header, STATUS_UNMATCHED,
                message='No schedule field has this name or heading.'))
            continue
        field_key = normalize_name(field.name)
        if field_key in used:
            mapping.append(ColumnMapping(
                index, header, STATUS_DUPLICATE, field,
                'Column {} already maps to "{}".'.format(
                    column_letter(used[field_key] + 1), field.name)))
            continue
        used[field_key] = index
        if field.is_key_name:
            mapping.append(ColumnMapping(index, header, STATUS_KEY_NAME, field))
        elif not field.writable:
            mapping.append(ColumnMapping(
                index, header, STATUS_NOT_WRITABLE, field,
                field.reason or 'The field cannot be written.'))
        else:
            mapping.append(ColumnMapping(index, header, STATUS_MATCHED, field))
    return mapping


def unmatched_fields(mapping, fields):
    """Return writable schedule fields that no worksheet column supplies."""
    mapped = set(normalize_name(column.field.name) for column in mapping
                 if column.field is not None and column.status in
                 (STATUS_MATCHED, STATUS_KEY_NAME))
    return [field for field in fields
            if field.writable and not field.is_key_name
            and normalize_name(field.name) not in mapped]


def problem_columns(mapping):
    """Return columns that will not be imported, in column order."""
    return [column for column in mapping
            if column.status not in (STATUS_MATCHED, STATUS_KEY_NAME)]


def key_column_options(mapping):
    """Return the ordered key-matching choices for the worksheet.

    The first option is the recommended default: a ``Key Name`` column when
    present, otherwise worksheet row numbers (the Dynamo graph's behavior of
    one new key per row with Revit-style numeric names).

    Args:
        mapping (list[ColumnMapping]): Result of :func:`build_header_mapping`.

    Returns:
        list[tuple[str, int or None]]: ``(label, column index)`` pairs;
        the row-number option uses ``None``.
    """
    key_columns = []
    other_columns = []
    for column in mapping:
        label = 'Column {}: {}'.format(column_letter(column.index + 1), column.header)
        if column.status == STATUS_KEY_NAME:
            key_columns.append((label, column.index))
        elif column.status == STATUS_MATCHED and column.field.kind in (
                KIND_TEXT, KIND_INTEGER):
            other_columns.append((label, column.index))
    return key_columns + [(ROW_NUMBER_OPTION, None)] + other_columns


def mapping_table_rows(mapping, first_column_number=1):
    """Return report rows: column, header, result, field, storage type, note.

    Args:
        mapping (list[ColumnMapping]): Header mapping.
        first_column_number (int): Worksheet column number of grid column 0.

    Returns:
        list[list[str]]: Rows for a pyRevit output table.
    """
    rows = []
    for column in mapping:
        field = column.field
        rows.append([
            column_letter(first_column_number + column.index),
            column.header or '(blank)',
            STATUS_LABELS.get(column.status, column.status),
            field.name if field is not None else '',
            KIND_LABELS.get(field.kind, field.kind) if field is not None else '',
            column.message,
        ])
    return rows
