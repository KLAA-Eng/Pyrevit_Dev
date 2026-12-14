# -*- coding: utf-8 -*-
"""Diff worksheet rows against existing key-schedule keys.

The plan is computed completely before the command opens a transaction, so
every create, update, removal candidate and bad cell is known up front.
"""
from __future__ import unicode_literals

from .grid import cell_address, excel_error_text, is_blank
from .mapping import STATUS_MATCHED
from .values import STATUS_BLANK, STATUS_ERROR, STATUS_OK, cell_text


class CellWrite(object):
    """One converted value to write to a key's parameter.

    Attributes:
        address (str): Worksheet cell address, for example ``'C4'``.
        field: ``mapping.ScheduleFieldInfo`` for the target parameter.
        value: Converted storage value for ``Parameter.Set``.
        raw_text (str): Cell text as read, for reports.
    """

    def __init__(self, address, field, value, raw_text):
        self.address = address
        self.field = field
        self.value = value
        self.raw_text = raw_text


class RowPlan(object):
    """Planned action for one worksheet row.

    Attributes:
        row_number (int): Worksheet row number.
        key (str): Key Name the row creates or updates.
        token: Existing key's host token for updates; None for creates.
        writes (list[CellWrite]): Values to write.
    """

    def __init__(self, row_number, key, token=None):
        self.row_number = row_number
        self.key = key
        self.token = token
        self.writes = []


class Issue(object):
    """A reported problem with a row or a cell.

    Attributes:
        address (str): Cell address, or ``'Row N'`` for a row-level problem.
        key (str): Key Name of the row, when known.
        field_name (str): Target field name for cell problems.
        raw_text (str): Offending cell text.
        message (str): Human-readable reason.
    """

    def __init__(self, address, key, field_name, raw_text, message):
        self.address = address
        self.key = key
        self.field_name = field_name
        self.raw_text = raw_text
        self.message = message

    def as_row(self):
        """Return report columns: address, key, field, value, reason."""
        return [self.address, self.key, self.field_name, self.raw_text, self.message]


class ImportPlan(object):
    """Complete set of changes and problems for one import.

    Attributes:
        creates (list[RowPlan]): Rows whose key does not exist yet.
        updates (list[RowPlan]): Rows that update an existing key.
        missing (list[tuple[str, object]]): Existing ``(key, token)`` pairs
            absent from the worksheet; candidates for optional removal.
        row_issues (list[Issue]): Rows skipped entirely.
        cell_issues (list[Issue]): Cells not written because conversion failed.
        blank_rows (int): Fully blank data rows ignored.
        blank_cells (int): Blank non-text cells left unchanged.
    """

    def __init__(self):
        self.creates = []
        self.updates = []
        self.missing = []
        self.row_issues = []
        self.cell_issues = []
        self.blank_rows = 0
        self.blank_cells = 0

    @property
    def write_count(self):
        """Return the number of parameter values that will be written."""
        return sum(len(row.writes) for row in self.creates + self.updates)


def _row_is_blank(row):
    for value in row:
        if not is_blank(value):
            return False
    return True


def _existing_index(existing_keys):
    """Return ``(name -> token, ambiguous names)`` for existing keys."""
    index = {}
    ambiguous = set()
    for name, token in existing_keys:
        name = cell_text(name).strip()
        if name in index:
            ambiguous.add(name)
        else:
            index[name] = token
    return index, ambiguous


def build_import_plan(data_rows, mapping, key_index, existing_keys, converter,
                      first_data_row_number=2, first_column_number=1):
    """Plan creates, updates and removal candidates for a key schedule.

    Rows are matched to existing keys by exact Key Name (surrounding spaces
    ignored). With ``key_index`` None the key is the data-row ordinal, so
    worksheet row 2 is key ``1``; this reproduces the Dynamo graph's numbered
    keys while letting a re-run update instead of duplicate them.

    Args:
        data_rows (list[list]): Worksheet rows below the header row.
        mapping (list[mapping.ColumnMapping]): Header mapping.
        key_index (int or None): Grid column holding key names, or None for
            row numbers.
        existing_keys (list[tuple[str, object]]): ``(Key Name, token)`` for
            each key already in the schedule.
        converter (callable): ``(raw value, ScheduleFieldInfo) ->
            values.CellResult``; normally wraps ``values.convert_cell``.
        first_data_row_number (int): Worksheet row number of ``data_rows[0]``.
        first_column_number (int): Worksheet column number of grid column 0.

    Returns:
        ImportPlan: The complete plan; no host objects are modified.
    """
    plan = ImportPlan()
    existing, ambiguous = _existing_index(existing_keys)
    seen = {}
    writable = [column for column in mapping if column.status == STATUS_MATCHED]
    for offset, row in enumerate(data_rows):
        row_number = first_data_row_number + offset
        if _row_is_blank(row):
            plan.blank_rows += 1
            continue
        row_label = 'Row {}'.format(row_number)
        if key_index is None:
            key = '{}'.format(offset + 1)
        else:
            raw_key = row[key_index] if key_index < len(row) else None
            error_text = excel_error_text(raw_key)
            key = '' if error_text else cell_text(raw_key).strip()
            if not key:
                reason = ('Key cell contains the error {}.'.format(error_text)
                          if error_text else 'Key cell is blank.')
                plan.row_issues.append(Issue(
                    cell_address(row_number, first_column_number + key_index),
                    '', '', error_text or '', reason + ' Row skipped.'))
                continue
        if key in seen:
            plan.row_issues.append(Issue(
                row_label, key, '', '',
                'Key duplicates row {}; row skipped.'.format(seen[key])))
            continue
        seen[key] = row_number
        if key in ambiguous:
            plan.row_issues.append(Issue(
                row_label, key, '', '',
                'Several existing keys share this name; row skipped.'))
            continue
        row_plan = RowPlan(row_number, key, existing.get(key))
        for column in writable:
            raw = row[column.index] if column.index < len(row) else None
            address = cell_address(row_number, first_column_number + column.index)
            raw_text = cell_text(raw)
            result = converter(raw, column.field)
            if result.status == STATUS_OK:
                row_plan.writes.append(CellWrite(address, column.field, result.value, raw_text))
            elif result.status == STATUS_BLANK:
                plan.blank_cells += 1
            elif result.status == STATUS_ERROR:
                plan.cell_issues.append(Issue(
                    address, key, column.field.name, raw_text, result.message))
        if row_plan.token is None:
            plan.creates.append(row_plan)
        else:
            plan.updates.append(row_plan)
    for name, token in existing_keys:
        if cell_text(name).strip() not in seen:
            plan.missing.append((cell_text(name).strip(), token))
    return plan


def removal_preview(names, limit=40):
    """Return confirmation text that lists keys proposed for removal.

    Args:
        names (list[str]): Key Names that would be deleted.
        limit (int): Maximum names listed before summarizing the rest.

    Returns:
        str: One name per line, ending with ``... and N more`` when truncated.
    """
    shown = ['- {}'.format(name or '(blank Key Name)') for name in names[:limit]]
    if len(names) > limit:
        shown.append('... and {} more'.format(len(names) - limit))
    return '\n'.join(shown)
