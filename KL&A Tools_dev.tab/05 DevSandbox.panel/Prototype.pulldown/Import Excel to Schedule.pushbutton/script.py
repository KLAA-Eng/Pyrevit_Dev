# -*- coding: utf-8 -*-
from __future__ import print_function

__title__ = "Import Excel to Schedule"
__version__ = "v0.0"

# ╦╔╦╗╔═╗╔═╗╦═╗╔╦╗╔═╗
# ║║║║╠═╝║ ║╠╦╝ ║ ╚═╗
# ╩╩ ╩╩  ╚═╝╩╚═ ╩ ╚═╝ IMPORTS
#==================================================
import os
import traceback
import uuid

import clr
import System

from pyrevit import DB, forms, revit, script

from GUI.forms import select_from_dict
from excel_com import (
    close_excel_application, collection_count, create_excel_application,
    get_item, get_property, open_workbook, worksheet_collection,
)
from excel_schedule_import.grid import default_sheet_name, normalize_grid
from excel_schedule_import.mapping import (
    ScheduleFieldInfo, build_header_mapping,
    key_column_options, mapping_table_rows, problem_columns, unmatched_fields,
)
from excel_schedule_import.plan import Issue, build_import_plan, removal_preview
from excel_schedule_import.values import (
    KIND_INTEGER, KIND_MEASURE, KIND_NUMBER, KIND_TEXT,
    KIND_UNSUPPORTED, KIND_YESNO, convert_cell,
)


# ╦  ╦╔═╗╦═╗╦╔═╗╔╗ ╦  ╔═╗╔═╗
# ╚╗╔╝╠═╣╠╦╝║╠═╣╠╩╗║  ║╣ ╚═╗
#  ╚╝ ╩ ╩╩╚═╩╩ ╩╚═╝╩═╝╚═╝╚═╝ SETUP
#==================================================
COMMAND_TITLE = 'Import Excel to Schedule'
VERSION_LABEL = 'DevSandbox Prototype'
EXCEL_FILTER = 'Excel Workbooks (*.xlsx;*.xlsm;*.xls)|*.xlsx;*.xlsm;*.xls'
REMOVE_SWITCH = 'Remove keys not in the worksheet'
# A sheet formatted to the last Excel row would make Value2 enormous; stop
# with a message instead of freezing Revit.
MAX_CELLS = 250000
TEMP_KEY_PREFIX = '~klxl-'


def _stop(message):
    forms.alert(message, title=COMMAND_TITLE, warn_icon=True)
    script.exit()


def _element_id_value(element_id):
    """Return an ElementId's integer value across Revit 2024+ builds."""
    if element_id is None:
        return None
    for property_name in ('Value', 'IntegerValue'):
        try:
            return int(getattr(element_id, property_name))
        except Exception:
            pass
    return None


# ╔═╗╔═╗╦ ╦╔═╗╔╦╗╦ ╦╦  ╔═╗
# ╚═╗║  ╠═╣║╣  ║║║ ║║  ║╣
# ╚═╝╚═╝╩ ╩╚═╝═╩╝╚═╝╩═╝╚═╝ SCHEDULE
#==================================================
def _is_key_schedule(view):
    """Return True for a non-template, ordinary key schedule view."""
    if not isinstance(view, DB.ViewSchedule) or view.IsTemplate:
        return False
    for flag in ('IsTitleblockRevisionSchedule', 'IsInternalKeynoteSchedule'):
        if getattr(view, flag, False):
            return False
    try:
        return bool(view.Definition.IsKeySchedule)
    except Exception:
        return False


def _category_name(document, schedule):
    try:
        category = DB.Category.GetCategory(document, schedule.Definition.CategoryId)
        return category.Name if category is not None else 'No category'
    except Exception:
        return 'Unknown category'


def _select_schedule(document, config):
    """Ask for one key schedule; preselect the active or last-used one."""
    schedules = [view for view in DB.FilteredElementCollector(document)
                 .OfClass(DB.ViewSchedule) if _is_key_schedule(view)]
    if not schedules:
        _stop('No key schedules were found in this model.\n\n'
              'Insert the "Excel to Revit" key schedule (Insert > Insert from '
              'File > Insert Views from File) or create a key schedule first.')
    options = {}
    preselect = None
    active_id = _element_id_value(getattr(document.ActiveView, "Id", None))
    remembered = config.get_option('last_schedule_uid', '')
    for schedule in schedules:
        label = '{} [{}]'.format(schedule.Name, _category_name(document, schedule))
        if label in options:
            label = '{} (Id {})'.format(label, _element_id_value(schedule.Id))
        options[label] = schedule
        if _element_id_value(schedule.Id) == active_id:
            preselect = label
        elif preselect is None and schedule.UniqueId == remembered:
            preselect = label
    selected = select_from_dict(
        options, title=COMMAND_TITLE, label='Select the key schedule to fill:',
        button_name='Use Schedule', version=VERSION_LABEL, SelectMultiple=False,
        initial_checked_names=[preselect] if preselect else None)
    if isinstance(selected, list):
        selected = selected[0] if selected else None
    return selected


def _kind_for_spec(spec):
    """Map a field spec to a value kind, or None when unknown."""
    if spec is None or not spec.TypeId:
        return None
    for text_spec in (DB.SpecTypeId.String.Text, DB.SpecTypeId.String.MultilineText,
                      DB.SpecTypeId.String.Url):
        if spec.Equals(text_spec):
            return KIND_TEXT
    if spec.Equals(DB.SpecTypeId.Int.Integer):
        return KIND_INTEGER
    if spec.Equals(DB.SpecTypeId.Boolean.YesNo):
        return KIND_YESNO
    if spec.Equals(DB.SpecTypeId.Number):
        return KIND_NUMBER
    if DB.UnitUtils.IsMeasurableSpec(spec):
        return KIND_MEASURE
    return KIND_UNSUPPORTED


def _kind_for_storage(parameter):
    """Fallback kind from an existing key's parameter storage type."""
    if parameter is None:
        return None
    storage = parameter.StorageType
    if storage == DB.StorageType.String:
        return KIND_TEXT
    if storage == DB.StorageType.Integer:
        return KIND_INTEGER
    if storage == DB.StorageType.Double:
        return KIND_NUMBER
    return KIND_UNSUPPORTED


def _parameters_by_id(element):
    """Return ``{parameter id value: Parameter}`` for one key element."""
    parameters = {}
    for parameter in element.Parameters:
        parameters.setdefault(_element_id_value(parameter.Id), parameter)
    return parameters


def _key_elements(document, schedule):
    """Return the key elements (rows) that belong to a key schedule."""
    return list(DB.FilteredElementCollector(document, schedule.Id)
                .WhereElementIsNotElementType().ToElements())


def _key_name(element):
    parameter = element.get_Parameter(DB.BuiltInParameter.REF_TABLE_ELEM_NAME)
    return parameter.AsString() if parameter is not None else None


def _schedule_fields(schedule, sample_key):
    """Describe each schedule field as a ScheduleFieldInfo with a host token.

    A sample key element, when available, confirms read-only parameters and
    supplies a storage-type fallback for specs this command does not know.
    """
    definition = schedule.Definition
    key_name_id = _element_id_value(DB.ElementId(DB.BuiltInParameter.REF_TABLE_ELEM_NAME))
    sample_parameters = _parameters_by_id(sample_key) if sample_key is not None else {}
    fields = []
    for field_id in definition.GetFieldOrder():
        field = definition.GetField(field_id)
        name = field.GetName()
        heading = field.ColumnHeading
        parameter_id = _element_id_value(field.ParameterId)
        if parameter_id == key_name_id:
            fields.append(ScheduleFieldInfo(name, heading, KIND_TEXT, is_key_name=True,
                                            token={'parameter_id': parameter_id}))
            continue
        if field.FieldType != DB.ScheduleFieldType.Instance:
            fields.append(ScheduleFieldInfo(
                name, heading, KIND_UNSUPPORTED, writable=False,
                reason='Calculated or count field ({}).'.format(field.FieldType)))
            continue
        try:
            spec = field.GetSpecTypeId()
        except Exception:
            spec = None
        sample_parameter = sample_parameters.get(parameter_id)
        kind = _kind_for_spec(spec)
        if kind in (None, KIND_UNSUPPORTED):
            kind = _kind_for_storage(sample_parameter) or KIND_UNSUPPORTED
        writable, reason = True, ''
        if kind == KIND_UNSUPPORTED:
            writable = False
            reason = 'Field type is not supported (only text, integer, number, ' \
                     'number with units and Yes/No).'
        elif sample_parameter is not None and sample_parameter.IsReadOnly:
            writable, reason = False, 'Parameter is read-only.'
        fields.append(ScheduleFieldInfo(
            name, heading, kind, writable, reason,
            token={'parameter_id': parameter_id, 'spec': spec}))
    return fields


# ╔═╗═╗ ╦╔═╗╔═╗╦
# ║╣ ╔╩╦╝║  ║╣ ║
# ╚═╝╩ ╚═╚═╝╚═╝╩═╝ EXCEL
#==================================================
def _pick_workbook(config):
    init_dir = config.get_option('last_folder', '')
    if init_dir and not os.path.isdir(init_dir):
        init_dir = ''
    path = forms.pick_file(files_filter=EXCEL_FILTER, init_dir=init_dir,
                           title='Select the Excel workbook to import')
    if path:
        config.last_folder = os.path.dirname(path)
        script.save_config()
    return path


def _com_values_to_rows(values, row_count, column_count):
    """Convert a ``Range.Value2`` result into a list of Python rows."""
    if row_count == 1 and column_count == 1:
        return [[values]]
    row_base = int(values.GetLowerBound(0))
    column_base = int(values.GetLowerBound(1))
    rows = []
    for row_offset in range(row_count):
        row = []
        for column_offset in range(column_count):
            value = values.GetValue(row_base + row_offset, column_base + column_offset)
            row.append(None if isinstance(value, System.DBNull) else value)
        rows.append(row)
    return rows


def _choose_sheet(names, config):
    default = default_sheet_name(names, config.get_option('last_sheet', ''))
    if len(names) == 1:
        return default
    options = dict((name, name) for name in names)
    selected = select_from_dict(
        options, title=COMMAND_TITLE, label='Select the worksheet to import:',
        button_name='Use Worksheet', version=VERSION_LABEL, SelectMultiple=False,
        initial_checked_names=[default])
    if isinstance(selected, list):
        selected = selected[0] if selected else None
    return selected


def _read_worksheet(path, config):
    """Read one worksheet read-only and always close Excel.

    Returns:
        dict or None: ``sheet``, ``grid``, ``first_row``, ``first_column``;
        None when the user cancels the sheet choice.
    """
    excel = create_excel_application()
    workbook = None
    failed = False
    try:
        workbook = open_workbook(excel, path, update_links=0, read_only=True)
        sheets = worksheet_collection(workbook)
        names = [get_property(get_item(sheets, index), 'Name')
                 for index in range(1, collection_count(sheets) + 1)]
        if not names:
            raise ValueError('The workbook has no worksheets.')
        sheet_name = _choose_sheet(names, config)
        if not sheet_name:
            return None
        worksheet = get_item(sheets, names.index(sheet_name) + 1)
        used = get_property(worksheet, 'UsedRange')
        row_count = int(get_property(get_property(used, 'Rows'), 'Count'))
        column_count = int(get_property(get_property(used, 'Columns'), 'Count'))
        if row_count * column_count > MAX_CELLS:
            raise ValueError(
                'Worksheet "{}" uses {} rows x {} columns, more than this tool reads '
                '({} cells). Clear unused formatted rows/columns and try again.'.format(
                    sheet_name, row_count, column_count, MAX_CELLS))
        values = get_property(used, 'Value2')
        return {
            'sheet': sheet_name,
            'grid': normalize_grid(_com_values_to_rows(values, row_count, column_count)),
            'first_row': int(get_property(used, 'Row')),
            'first_column': int(get_property(used, 'Column')),
        }
    except Exception:
        failed = True
        raise
    finally:
        close_excel_application(excel, workbook, suppress_errors=failed)


# ╦  ╦╔═╗╦  ╦ ╦╔═╗╔═╗
# ╚╗╔╝╠═╣║  ║ ║║╣ ╚═╗
#  ╚╝ ╩ ╩╩═╝╚═╝╚═╝╚═╝ VALUES
#==================================================
def _make_converter(document):
    """Return ``(raw, field) -> CellResult`` using the project's units."""
    units = document.GetUnits()

    def to_internal_for(spec):
        unit_id = units.GetFormatOptions(spec).GetUnitTypeId()
        return lambda number: DB.UnitUtils.ConvertToInternalUnits(number, unit_id)

    def parse_for(spec):
        def parse(text):
            parsed = clr.Reference[System.Double]()
            if DB.UnitFormatUtils.TryParse(units, spec, text, parsed):
                return parsed.Value
            return None
        return parse

    def convert(raw, field):
        if field.kind == KIND_MEASURE:
            spec = field.token['spec']
            return convert_cell(raw, field.kind, parse_for(spec), to_internal_for(spec))
        return convert_cell(raw, field.kind)
    return convert


# ╦═╗╔═╗╔═╗╔═╗╦═╗╔╦╗
# ╠╦╝║╣ ╠═╝║ ║╠╦╝ ║
# ╩╚═╚═╝╩  ╚═╝╩╚═ ╩ REPORT
#==================================================
def _print_mapping(output, mapping, workbook_info, fields):
    output.print_md('### Column mapping: worksheet "{}"'.format(workbook_info['sheet']))
    output.print_table(
        mapping_table_rows(mapping, workbook_info['first_column']),
        columns=['Column', 'Header', 'Result', 'Schedule field', 'Storage type', 'Note'])
    missing = unmatched_fields(mapping, fields)
    if missing:
        output.print_md('Schedule fields with no worksheet column (left unchanged): '
                        + ', '.join('`{}`'.format(field.name) for field in missing))


def _confirm_columns(mapping):
    """Stop or ask before importing when some columns cannot be written."""
    writable = [column for column in mapping if column.is_writable]
    problems = problem_columns(mapping)
    if not writable:
        _stop('No worksheet header matches a writable field of this key schedule.\n\n'
              'The first worksheet row must contain the schedule parameter names '
              '(for the template: C1, C2, ...). See the output window for details.')
    if problems:
        listed = '\n'.join('- {}: {}'.format(column.header or '(blank)', column.message)
                           for column in problems[:25])
        if not forms.alert(
                '{} column(s) will NOT be imported:\n\n{}\n\nContinue with the {} '
                'matched column(s)?'.format(len(problems), listed, len(writable)),
                title=COMMAND_TITLE, yes=True, no=True, warn_icon=True):
            script.exit()


def _choose_key_mode(mapping):
    """Ask how rows match keys and whether to remove keys missing from Excel."""
    options = key_column_options(mapping)
    labels = []
    by_label = {}
    for position, (label, index) in enumerate(options):
        display = label + ('  (recommended)' if position == 0 else '')
        labels.append(display)
        by_label[display] = index
    result = forms.CommandSwitchWindow.show(
        labels, switches={REMOVE_SWITCH: False},
        message='Match worksheet rows to existing keys by:',
        recognize_access_key=False)
    choice, switches = result if result else (None, {})
    if not choice:
        script.exit()
    return by_label[choice], bool(switches.get(REMOVE_SWITCH))


def _print_issues(output, title, issues):
    if issues:
        output.print_md('### {} ({})'.format(title, len(issues)))
        output.print_table([issue.as_row() for issue in issues],
                           columns=['Cell/Row', 'Key Name', 'Field', 'Value', 'Reason'])


# ╦ ╦╦═╗╦╔╦╗╔═╗
# ║║║╠╦╝║ ║ ║╣
# ╚╩╝╩╚═╩ ╩ ╚═╝ WRITE
#==================================================
def _insert_index(body):
    """Return the body row indexes Revit may accept for a new key row."""
    candidates = []
    for index in (body.LastRowNumber, body.FirstRowNumber + 1, body.FirstRowNumber):
        if index not in candidates and body.CanInsertRow(index):
            candidates.append(index)
    return candidates


def _create_keys(document, schedule, count, known_ids):
    """Insert ``count`` key rows and return the new key elements.

    The new elements are found by diffing the schedule's elements before and
    after insertion, so they never depend on Revit's row ordering.

    Raises:
        RuntimeError: If Revit does not create exactly ``count`` keys.
    """
    if count == 0:
        return []
    body = schedule.GetTableData().GetSectionData(DB.SectionType.Body)
    for index in _insert_index(body):
        body.InsertRow(index)
        created = [element for element in _key_elements(document, schedule)
                   if _element_id_value(element.Id) not in known_ids]
        if len(created) != 1:
            continue
        for _ in range(count - 1):
            body.InsertRow(index)
        created = [element for element in _key_elements(document, schedule)
                   if _element_id_value(element.Id) not in known_ids]
        if len(created) != count:
            raise RuntimeError('Revit created {} key rows instead of {}.'.format(
                len(created), count))
        return created
    raise RuntimeError('Revit did not accept a new row in this key schedule.')


def _set_parameter(parameters, write):
    """Write one value and return an error message, or None on success."""
    parameter = parameters.get(write.field.token['parameter_id'])
    if parameter is None:
        return 'Parameter not found on this key.'
    if parameter.IsReadOnly:
        return 'Parameter is read-only.'
    value = write.value
    if write.field.kind in (KIND_INTEGER, KIND_YESNO):
        value = int(value)
    elif write.field.kind in (KIND_NUMBER, KIND_MEASURE):
        value = float(value)
    try:
        if not parameter.Set(value):
            return 'Revit rejected the value.'
    except Exception as error:
        return 'Revit rejected the value: {}'.format(error)
    return None


def _write_keys(document, schedule, plan, removals, known_ids, failures):
    """Perform every model change of the import inside an open transaction."""
    created = _create_keys(document, schedule, len(plan.creates), known_ids)
    # Revit names new keys itself; park them on unique temporary names
    # first so final names cannot collide with an auto-generated one.
    run_id = uuid.uuid4().hex[:8]
    for index, element in enumerate(created):
        element.get_Parameter(DB.BuiltInParameter.REF_TABLE_ELEM_NAME).Set(
            '{}{}-{}'.format(TEMP_KEY_PREFIX, run_id, index))
    for row_plan, element in zip(plan.creates, created):
        row_plan.token = element.Id
        if not element.get_Parameter(
                DB.BuiltInParameter.REF_TABLE_ELEM_NAME).Set(row_plan.key):
            raise RuntimeError('Could not set Key Name "{}".'.format(row_plan.key))
    for row_plan in plan.creates + plan.updates:
        element = document.GetElement(row_plan.token)
        parameters = _parameters_by_id(element)
        for write in row_plan.writes:
            reason = _set_parameter(parameters, write)
            if reason:
                failures.append(Issue(write.address, row_plan.key,
                                      write.field.name, write.raw_text, reason))
    if removals:
        ids = System.Collections.Generic.List[DB.ElementId](
            [token for _, token in removals])
        document.Delete(ids)


def _apply_plan(document, schedule, plan, removals):
    """Create, update and optionally remove keys in one transaction.

    Returns:
        list[Issue]: Values Revit rejected; the rest of the import is kept.
    """
    failures = []
    known_ids = set(_element_id_value(element.Id)
                    for element in _key_elements(document, schedule))
    transaction = DB.Transaction(document, COMMAND_TITLE)
    transaction.Start()
    try:
        _write_keys(document, schedule, plan, removals, known_ids, failures)
        status = transaction.Commit()
    except Exception:
        if transaction.HasStarted() and not transaction.HasEnded():
            transaction.RollBack()
        raise
    finally:
        transaction.Dispose()
    if status != DB.TransactionStatus.Committed:
        raise RuntimeError('Revit did not commit the import (status: {}).'.format(status))
    return failures


# ╔╦╗╔═╗╦╔╗╔
# ║║║╠═╣║║║║
# ╩ ╩╩ ╩╩╝╚╝ MAIN
#==================================================
def main():
    document = revit.doc
    if document is None or document.IsFamilyDocument:
        _stop('Open a project model; key schedules are not available in families.')
    config = script.get_config()
    output = script.get_output()

    schedule = _select_schedule(document, config)
    if schedule is None:
        return
    path = _pick_workbook(config)
    if not path:
        return
    try:
        workbook_info = _read_worksheet(path, config)
    except Exception as error:
        _stop('Could not read the workbook:\n{}\n\n{}'.format(path, error))
    if workbook_info is None:
        return
    grid = workbook_info['grid']
    if len(grid) < 1:
        _stop('Worksheet "{}" is empty.'.format(workbook_info['sheet']))

    keys = _key_elements(document, schedule)
    fields = _schedule_fields(schedule, keys[0] if keys else None)
    headers, data_rows = grid[0], grid[1:]
    mapping = build_header_mapping(headers, fields, data_rows)

    output.print_md('## {}'.format(COMMAND_TITLE))
    output.print_md('Schedule: {} {} | Workbook: `{}`'.format(
        schedule.Name, output.linkify(schedule.Id), path))
    _print_mapping(output, mapping, workbook_info, fields)
    _confirm_columns(mapping)
    key_index, remove_missing = _choose_key_mode(mapping)

    existing = [(_key_name(element) or '', element.Id) for element in keys]
    plan = build_import_plan(
        data_rows, mapping, key_index, existing, _make_converter(document),
        first_data_row_number=workbook_info['first_row'] + 1,
        first_column_number=workbook_info['first_column'])
    _print_issues(output, 'Rows skipped', plan.row_issues)
    _print_issues(output, 'Cells not written (conversion errors)', plan.cell_issues)

    if not plan.creates and not plan.updates and not (remove_missing and plan.missing):
        _stop('Nothing to import: no worksheet row produced a key. '
              'See the output window for skipped rows.')
    summary = ('Create {} new key(s) and update {} existing key(s) in "{}", '
               'writing {} value(s).'.format(len(plan.creates), len(plan.updates),
                                             schedule.Name, plan.write_count))
    problems = len(plan.row_issues) + len(plan.cell_issues)
    if problems:
        summary += ('\n\n{} row/cell problem(s) will be skipped; they are listed in '
                    'the output window.'.format(problems))
    if not forms.alert(summary + '\n\nProceed?', title=COMMAND_TITLE,
                       yes=True, no=True, warn_icon=bool(problems)):
        return

    removals = []
    if remove_missing and plan.missing:
        answer = forms.alert(
            'Delete these {} key(s) that are not in the worksheet?\n\n{}\n\n'
            'Elements that use a deleted key lose their key value. You can '
            'undo the whole import with Ctrl+Z.'.format(
                len(plan.missing), removal_preview([name for name, _ in plan.missing])),
            title=COMMAND_TITLE, warn_icon=True,
            options=['Delete listed keys', 'Keep them', 'Cancel import'])
        if not answer or answer == 'Cancel import':
            return
        if answer == 'Delete listed keys':
            removals = plan.missing

    try:
        failures = _apply_plan(document, schedule, plan, removals)
    except Exception as error:
        output.print_md('**Import failed; no changes were kept.** {}'.format(error))
        print(traceback.format_exc())
        _stop('The import failed and was rolled back:\n{}'.format(error))

    config.last_schedule_uid = schedule.UniqueId
    config.last_sheet = workbook_info['sheet']
    script.save_config()

    output.print_md('### Result')
    output.print_md(
        '- Keys created: **{}**\n- Keys updated: **{}**\n- Keys removed: **{}**\n'
        '- Values written: **{}**\n- Blank non-text cells left unchanged: {}\n'
        '- Blank rows ignored: {}'.format(
            len(plan.creates), len(plan.updates), len(removals),
            plan.write_count - len(failures), plan.blank_cells, plan.blank_rows))
    if plan.missing and not removals:
        output.print_md('Existing keys not in the worksheet (kept): ' + ', '.join(
            '`{}`'.format(name) for name, _ in plan.missing[:100]))
    _print_issues(output, 'Values Revit rejected', failures)


if __name__ == '__main__':
    main()
