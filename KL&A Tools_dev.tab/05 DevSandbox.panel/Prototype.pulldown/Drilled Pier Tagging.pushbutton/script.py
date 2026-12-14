# -*- coding: utf-8 -*-
from __future__ import print_function

__title__ = "Drilled Pier Tagging"
__version__ = "v0.0"

# ╦╔╦╗╔═╗╔═╗╦═╗╔╦╗╔═╗
# ║║║║╠═╝║ ║╠╦╝ ║ ╚═╗
# ╩╩ ╩╩  ╚═╝╩╚═ ╩ ╚═╝
# ==================================================================
# Imports
# ------------------------------------------------------------------
import os
import traceback

from System import Guid
from pyrevit import DB, forms, revit, script

from GUI.forms import select_from_dict
from excel_com import (
    close_excel_application,
    collection_count,
    create_excel_application,
    get_item,
    get_property,
    open_workbook,
    range_at,
    worksheet_collection,
)
from drilled_pier_tagging.ordering import (
    DEFAULT_TOLERANCE_FT,
    NEAR_COLUMN_WARNING_FT,
    SOURCE_ETABS,
    SOURCE_RAM,
    Pier,
    find_ambiguities,
    format_feet,
    match_rows,
    order_piers,
    parse_tolerance,
)
from drilled_pier_tagging.workbook import (
    SHEET_NAME,
    WorkbookLayoutError,
    column_letter,
    find_sheet_name,
    parse_rows,
)


# ╦  ╦╔═╗╦═╗╦╔═╗╔╗ ╦  ╔═╗╔═╗
# ╚╗╔╝╠═╣╠╦╝║╠═╣╠╩╗║  ║╣ ╚═╗
#  ╚╝ ╩ ╩╩╚═╩╩ ╩╚═╝╩═╝╚═╝╚═╝
# ==================================================================
# Constants
# ------------------------------------------------------------------
COMMAND_TITLE = __title__
MINIMUM_REVIT_VERSION = 2024
FLAG_PARAMETER = 'Import Loads from RAM SS'
MAP_PARAMETER = ('dp_Analysis Map', '1fac5751-884d-49af-b8a8-41067948d1d2')
LOAD_PARAMETERS = (
    ('compression', 'dp_Compression Load', '9e85e099-b1a4-4c04-98b5-e3268d93ab33'),
    ('tension', 'dp_Tension Load', '4425ed52-f508-42b2-9fb3-0434405efdb8'),
    ('shear', 'dp_Shear Load', 'a4c159d1-2b96-418b-8f0b-ecc2bb12d2d2'),
)
SOURCE_CHOICES = {
    'RAM SS / RAM Concept - number by X, then Y within each column': SOURCE_RAM,
    'ETABS - number by X only (Dynamo ETABS rule)': SOURCE_ETABS,
}
NO_TAGS_CHOICE = '(No tags - write parameters only)'
WRITE_OPTION = 'Write to model'
TOLERANCE_OPTION = 'Change column tolerance'
CANCEL_OPTION = 'Cancel'
WORKBOOK_FILTER = 'Excel workbooks (*.xls;*.xlsx;*.xlsm)|*.xls;*.xlsx;*.xlsm'
YES_TEXT = ('YES', 'Y', 'TRUE', '1')


# ╔═╗╦ ╦╔╗╔╔═╗╔╦╗╦╔═╗╔╗╔╔═╗
# ╠╣ ║ ║║║║║   ║ ║║ ║║║║╚═╗
# ╚  ╚═╝╝╚╝╚═╝ ╩ ╩╚═╝╝╚╝╚═╝
# ==================================================================
# Functions
# ------------------------------------------------------------------
def _stop(message):
    forms.alert(message, title=COMMAND_TITLE, warn_icon=True)
    script.exit()


def _id_value(element_id):
    """Return an ElementId integer on Revit 2024 (IntegerValue) and 2026 (Value)."""
    # COMPAT: ElementId.IntegerValue was removed in Revit 2026.
    for name in ('Value', 'IntegerValue'):
        try:
            return int(getattr(element_id, name))
        except Exception:
            pass
    return None


def _element_name(element):
    try:
        return DB.Element.Name.GetValue(element)
    except Exception:
        return '<unnamed>'


def _parameter(element, name, guid=None):
    """Return an element parameter by shared GUID first, then by name."""
    if guid:
        try:
            parameter = element.get_Parameter(Guid(guid))
            if parameter is not None:
                return parameter
        except Exception:
            pass
    return element.LookupParameter(name)


def _flag_state(document, element):
    """Return True/False for the import flag, or None when it is absent.

    The family's checkbox may be an instance or type parameter; a text
    parameter reading YES (any case) is also accepted.
    """
    parameter = element.LookupParameter(FLAG_PARAMETER)
    if parameter is None:
        symbol = document.GetElement(element.GetTypeId())
        if symbol is not None:
            parameter = symbol.LookupParameter(FLAG_PARAMETER)
    if parameter is None:
        return None
    if parameter.StorageType == DB.StorageType.Integer:
        return parameter.AsInteger() == 1
    text = parameter.AsString() or parameter.AsValueString() or ''
    return text.strip().upper() in YES_TEXT


def _collect_piers(document):
    """Collect drilled pier instances carrying the import flag parameter.

    Returns:
        ``(flagged, flagged_elements, not_flagged_count, no_location,
        all_piers)``. ``flagged`` is a list of ordering ``Pier`` records;
        both element maps are keyed by ElementId integer, and ``all_piers``
        also holds piers whose flag is No (they are still tagged).
    """
    flagged = []
    elements = {}
    not_flagged = 0
    no_location = []
    all_piers = {}
    collector = (DB.FilteredElementCollector(document)
                 .OfCategory(DB.BuiltInCategory.OST_StructuralFoundation)
                 .WhereElementIsNotElementType())
    for element in collector:
        if not isinstance(element, DB.FamilyInstance):
            continue
        state = _flag_state(document, element)
        if state is None:
            continue
        element_id = _id_value(element.Id)
        all_piers[element_id] = element
        if not state:
            not_flagged += 1
            continue
        location = element.Location
        if not isinstance(location, DB.LocationPoint):
            no_location.append(element)
            continue
        point = location.Point
        flagged.append(Pier(element_id, point.X, point.Y))
        elements[element_id] = element
    return flagged, elements, not_flagged, no_location, all_piers


def _missing_parameters(elements):
    """Return ``(element, [names])`` for flagged piers lacking writable targets."""
    problems = []
    for element in elements.values():
        missing = []
        targets = [MAP_PARAMETER] + [(name, guid) for _f, name, guid in LOAD_PARAMETERS]
        for name, guid in targets:
            parameter = _parameter(element, name, guid)
            if parameter is None:
                missing.append(name + ' (missing)')
            elif parameter.IsReadOnly:
                missing.append(name + ' (read-only)')
        if missing:
            problems.append((element, missing))
    return problems


def _pick_workbook(config):
    last_folder = config.get_option('last_folder', '')
    if last_folder and not os.path.isdir(last_folder):
        last_folder = ''
    path = forms.pick_file(files_filter=WORKBOOK_FILTER, init_dir=last_folder,
                           title='Select the drilled pier spreadsheet')
    if not path:
        return None
    config.last_folder = os.path.dirname(path)
    return path


def _single_choice(choices, title, label, button, initial):
    selected = select_from_dict(choices, title=title, label=label,
                                button_name=button, version=__version__,
                                SelectMultiple=False,
                                initial_checked_names=[initial] if initial else None)
    return selected[0] if selected else None


def _choose_source(config):
    last = config.get_option('source', SOURCE_RAM)
    initial = None
    for label, value in SOURCE_CHOICES.items():
        if value == last:
            initial = label
    return _single_choice(SOURCE_CHOICES, COMMAND_TITLE,
                          'Analysis program that numbered the piers:',
                          'Use Source', initial)


def _plan_views(document):
    views = []
    allowed = (DB.ViewType.FloorPlan, DB.ViewType.EngineeringPlan)
    for view in DB.FilteredElementCollector(document).OfClass(DB.ViewPlan):
        if view.IsTemplate or view.ViewType not in allowed:
            continue
        views.append(view)
    return views


def _choose_view(document, config, active_view):
    """Return the tag view, the string ``'NONE'``, or None when cancelled."""
    choices = {NO_TAGS_CHOICE: 'NONE'}
    labels = {}
    for view in _plan_views(document):
        label = '{} [{}]'.format(view.Name, view.ViewType)
        if label in choices:
            label = '{} [Id {}]'.format(label, _id_value(view.Id))
        choices[label] = view
        labels[view.UniqueId] = label
    initial = None
    if active_view is not None and active_view.UniqueId in labels:
        initial = labels[active_view.UniqueId]
    elif config.get_option('view_uid', '') in labels:
        initial = labels[config.get_option('view_uid', '')]
    selected = _single_choice(choices, COMMAND_TITLE,
                              'Plan view for pier tags (default: active plan):',
                              'Use View', initial)
    if selected is not None and selected != 'NONE':
        config.view_uid = selected.UniqueId
    return selected


def _com_grid(values, row_count, column_count):
    """Convert an Excel ``Value2`` result into a list of row lists."""
    if row_count == 1 and column_count == 1:
        return [[values]]
    # COMPAT: Excel COM arrays can use a lower bound other than 1.
    row_base = column_base = 1
    try:
        row_base = int(values.GetLowerBound(0))
        column_base = int(values.GetLowerBound(1))
    except Exception:
        pass
    grid = []
    for row_index in range(row_count):
        row = []
        for column_index in range(column_count):
            try:
                row.append(values.GetValue(row_base + row_index, column_base + column_index))
            except Exception:
                row.append(None)
        grid.append(row)
    return grid


def _read_workbook(path):
    """Read the pier import worksheet read-only and return ``(sheet, grid)``.

    Excel is always closed without saving. When the expected tab is missing
    the user may pick another tab instead of the command guessing.
    """
    excel = create_excel_application()
    workbook = None
    failed = False
    try:
        workbook = open_workbook(excel, path, update_links=0, read_only=True)
        sheets = worksheet_collection(workbook)
        by_name = {}
        for index in range(1, collection_count(sheets) + 1):
            worksheet = get_item(sheets, index)
            by_name['{}'.format(get_property(worksheet, 'Name'))] = worksheet
        sheet_name = find_sheet_name(list(by_name), SHEET_NAME)
        if sheet_name is None:
            sheet_name = _single_choice(
                dict((name, name) for name in by_name), COMMAND_TITLE,
                'Tab "{}" not found. Pick the pier load tab:'.format(SHEET_NAME),
                'Use Tab', None)
            if sheet_name is None:
                return None, None
        worksheet = by_name[sheet_name]
        used = get_property(worksheet, 'UsedRange')
        last_row = (int(get_property(used, 'Row')) +
                    int(get_property(get_property(used, 'Rows'), 'Count')) - 1)
        last_column = (int(get_property(used, 'Column')) +
                       int(get_property(get_property(used, 'Columns'), 'Count')) - 1)
        address = 'A1:{}{}'.format(column_letter(last_column - 1), last_row)
        values = get_property(range_at(worksheet, address), 'Value2')
        return sheet_name, _com_grid(values, last_row, last_column)
    except Exception:
        failed = True
        raise
    finally:
        close_excel_application(excel, workbook, suppress_errors=failed)


def _ask_tolerance(current):
    text = forms.ask_for_string(
        default='{}'.format(current), title=COMMAND_TITLE,
        prompt='Column grouping tolerance in feet (Revit internal units). '
               'Default {} ft matches the Dynamo graph rounding.'.format(
                   DEFAULT_TOLERANCE_FT))
    if text is None:
        return current
    value, problem = parse_tolerance(text)
    if problem:
        forms.alert(problem, title=COMMAND_TITLE, warn_icon=True)
        return current
    return value


def _existing_tagged_ids(document, view):
    tagged = set()
    for tag in DB.FilteredElementCollector(document, view.Id).OfClass(DB.IndependentTag):
        try:
            for element_id in tag.GetTaggedLocalElementIds():
                tagged.add(_id_value(element_id))
        except Exception:
            pass
    return tagged


def _tag_plan(document, view, all_piers):
    """Return ``(to_tag, already_tagged_count, tag_type_loaded)`` for a view."""
    visible = set()
    collector = (DB.FilteredElementCollector(document, view.Id)
                 .OfCategory(DB.BuiltInCategory.OST_StructuralFoundation)
                 .WhereElementIsNotElementType())
    for element in collector:
        element_id = _id_value(element.Id)
        if element_id in all_piers:
            visible.add(element_id)
    tagged = _existing_tagged_ids(document, view)
    tag_types = (DB.FilteredElementCollector(document).OfClass(DB.FamilySymbol)
                 .OfCategory(DB.BuiltInCategory.OST_StructuralFoundationTags)
                 .GetElementCount())
    to_tag = sorted(visible - tagged)
    return to_tag, len(visible & tagged), tag_types > 0


def _print_preview(output, context):
    """Print the matched/unmatched/ambiguous preview before any write."""
    parsed = context['parsed']
    result = context['result']
    output.print_md('## Preview (nothing has been written yet)')
    output.print_md('Workbook: `{}` - tab `{}`'.format(context['path'], context['sheet']))
    output.print_md('Columns: {} - rows keyed by {}.'.format(
        ', '.join('{} {}'.format(field, column_letter(column))
                  for field, column in sorted(parsed.layout.load_columns.items())),
        'column {} (dp_Analysis Map)'.format(column_letter(parsed.layout.key_column))
        if parsed.layout.key_column is not None else 'row position (row 2 = pier 1)'))
    for warning in parsed.layout.warnings:
        output.print_md('- **Note:** {}'.format(warning))
    output.print_md(
        'Source: **{}**; column tolerance **{} ft** ({:.4f} in); coordinates '
        'are Revit internal feet.'.format(context['source'], context['tolerance'],
                                          context['tolerance'] * 12.0))
    output.print_table([
        ['Flagged piers numbered', len(context['ordered'])],
        ['Piers matched to a row', len(result.matches)],
        ['Piers with no row (loads left unchanged)', len(result.unmatched_piers)],
        ['Rows with loads but no pier', len(result.unmatched_rows)],
        ['All-zero rows beyond the pier count (ignored)', result.zero_rows_beyond],
        ['Rows refused (see below)', len(parsed.problems)],
        ['Blank rows ignored', parsed.blank_row_count],
        ['Piers with import flag = No (not numbered)', context['not_flagged']],
        ['Location warnings', len(context['ambiguities'])],
        ['Tags to place', len(context['to_tag'])],
    ], columns=['Check', 'Count'])

    if result.unmatched_piers:
        output.print_md('### Piers with no worksheet row')
        output.print_table([[pier.number, output.linkify(context['all_piers'][pier.element_id].Id),
                             format_feet(pier.x), format_feet(pier.y)]
                            for pier in result.unmatched_piers],
                           columns=['Map #', 'Element', 'X', 'Y'])
    if result.unmatched_rows:
        output.print_md('### Worksheet rows with no pier')
        output.print_table([[row.sheet_row, row.key, row.compression, row.tension, row.shear]
                            for row in result.unmatched_rows],
                           columns=['Sheet row', 'Map #', 'Compression', 'Tension', 'Shear'])
    if parsed.problems:
        output.print_md('### Rows refused')
        for problem in parsed.problems:
            output.print_md('- Row {}: {}'.format(problem.sheet_row, problem.message))
    warned = [(pier, row) for pier, row in result.matches if row.warnings]
    if warned:
        output.print_md('### Row cells left unchanged')
        for pier, row in warned:
            output.print_md('- Row {} (map {}): {}'.format(
                row.sheet_row, pier.number, '; '.join(row.warnings)))
    if context['ambiguities']:
        output.print_md('### Location warnings (check the map against the analysis model)')
        for finding in context['ambiguities']:
            output.print_md('- {} - {}'.format(
                finding.message,
                ' '.join(output.linkify(context['all_piers'][element_id].Id)
                         for element_id in finding.element_ids)))
    for element in context['no_location']:
        output.print_md('- Skipped (no insertion point): {}'.format(output.linkify(element.Id)))
    if context['tag_note']:
        output.print_md('- **Tags:** {}'.format(context['tag_note']))


def _set_load(parameter, kips):
    """Write a kip value to a Number (raw) or Force (converted) parameter."""
    spec = parameter.Definition.GetDataType()
    spec_id = (spec.TypeId or '').split('-')[0]
    if spec_id == DB.SpecTypeId.Number.TypeId.split('-')[0]:
        return parameter.Set(float(kips))
    if spec_id == DB.SpecTypeId.Force.TypeId.split('-')[0]:
        return parameter.Set(DB.UnitUtils.ConvertToInternalUnits(
            float(kips), DB.UnitTypeId.Kips))
    raise ValueError('unsupported parameter type {}'.format(spec_id))


def _set_map(parameter, number):
    if parameter.StorageType == DB.StorageType.String:
        return parameter.Set(str(number))
    if parameter.StorageType == DB.StorageType.Integer:
        return parameter.Set(int(number))
    raise ValueError('dp_Analysis Map is not a text or integer parameter')


def _tag_point(element, view):
    """Mirror Dynamo Tag.ByElement Left/Middle: left edge, mid-height of the box."""
    box = element.get_BoundingBox(view)
    if box is None:
        return element.Location.Point
    return DB.XYZ(box.Min.X, (box.Min.Y + box.Max.Y) / 2.0, (box.Min.Z + box.Max.Z) / 2.0)


def _write(document, context):
    """Write map numbers, loads and tags in one transaction.

    Per-element failures are collected and reported; an unexpected exception
    rolls the whole transaction back.

    Returns:
        ``(counts, failures)`` where failures is a list of
        ``(element_id, message)``.
    """
    elements = context['elements']
    failures = []
    counts = {'map': 0, 'loads': 0, 'tags': 0}
    transaction = DB.Transaction(document, COMMAND_TITLE)
    transaction.Start()
    try:
        for pier in context['ordered']:
            element = elements[pier.element_id]
            try:
                if _set_map(_parameter(element, *MAP_PARAMETER), pier.number):
                    counts['map'] += 1
                else:
                    failures.append((pier.element_id, 'dp_Analysis Map was not set'))
            except Exception as error:
                failures.append((pier.element_id, 'dp_Analysis Map: {}'.format(error)))
        for pier, row in context['result'].matches:
            element = elements[pier.element_id]
            written = False
            for field, name, guid in LOAD_PARAMETERS:
                value = getattr(row, field)
                if value is None:
                    continue
                try:
                    if _set_load(_parameter(element, name, guid), value):
                        written = True
                    else:
                        failures.append((pier.element_id, '{} was not set'.format(name)))
                except Exception as error:
                    failures.append((pier.element_id, '{}: {}'.format(name, error)))
            if written:
                counts['loads'] += 1
        view = context['view']
        for element_id in context['to_tag']:
            element = context['all_piers'][element_id]
            try:
                DB.IndependentTag.Create(
                    document, view.Id, DB.Reference(element), True,
                    DB.TagMode.TM_ADDBY_CATEGORY, DB.TagOrientation.Horizontal,
                    _tag_point(element, view))
                counts['tags'] += 1
            except Exception as error:
                failures.append((element_id, 'tag: {}'.format(error)))
        status = transaction.Commit()
        if status != DB.TransactionStatus.Committed:
            raise RuntimeError('Revit did not commit the transaction ({}).'.format(status))
    except Exception:
        if transaction.HasStarted() and not transaction.HasEnded():
            transaction.RollBack()
        raise
    return counts, failures


# ╔╦╗╔═╗╦╔╗╔
# ║║║╠═╣║║║║
# ╩ ╩╩ ╩╩╝╚╝
# ==================================================================
# Main
# ------------------------------------------------------------------
def main():
    document = revit.doc
    if document is None or document.IsFamilyDocument:
        _stop('Open a Revit project (not a family) and run again.')
    try:
        if int(document.Application.VersionNumber) < MINIMUM_REVIT_VERSION:
            _stop('This command supports Revit {} and later.'.format(MINIMUM_REVIT_VERSION))
    except ValueError:
        pass

    flagged, elements, not_flagged, no_location, all_piers = _collect_piers(document)
    if not flagged:
        _stop('No structural foundation instances have "{}" set to Yes. Load the '
              'Drilled_Pier_KLAA family and check its import flag.'.format(FLAG_PARAMETER))
    missing = _missing_parameters(elements)
    if missing:
        output = script.get_output()
        output.print_md('# {} - missing parameters'.format(COMMAND_TITLE))
        for element, names in missing:
            output.print_md('- {} ({}): {}'.format(
                output.linkify(element.Id), _element_name(element), ', '.join(names)))
        _stop('{} flagged pier(s) lack writable dp_ parameters. Nothing was changed; '
              'see the output window.'.format(len(missing)))

    config = script.get_config()
    path = _pick_workbook(config)
    if not path:
        return
    source = _choose_source(config)
    if not source:
        return
    view = _choose_view(document, config, revit.active_view)
    if view is None:
        return
    config.source = source
    script.save_config()

    try:
        sheet_name, grid = _read_workbook(path)
    except Exception as error:
        _stop('Could not read the workbook:\n{}\n\nClose it in Excel if it is open '
              'and check that Excel is installed.'.format(error))
    if grid is None:
        return
    try:
        parsed = parse_rows(grid)
    except WorkbookLayoutError as error:
        _stop('Worksheet "{}": {}'.format(sheet_name, error))

    to_tag = []
    tag_note = ''
    if view == 'NONE':
        tag_note = 'no tag view selected; tags are not placed.'
    else:
        to_tag, already, has_tag_type = _tag_plan(document, view, all_piers)
        if not has_tag_type:
            to_tag = []
            tag_note = ('no Structural Foundation Tag family is loaded; load one to '
                        'place tags. Parameters are still written.')
        else:
            tag_note = '{} new tag(s) in "{}"; {} pier(s) already tagged there are skipped.'.format(
                len(to_tag), view.Name, already)

    tolerance, _problem = parse_tolerance(
        config.get_option('tolerance_ft', DEFAULT_TOLERANCE_FT))
    if tolerance is None:
        tolerance = DEFAULT_TOLERANCE_FT
    output = script.get_output()
    while True:
        ordered = order_piers(flagged, source, tolerance)
        context = {
            'path': path, 'sheet': sheet_name, 'source': source,
            'tolerance': tolerance, 'parsed': parsed, 'ordered': ordered,
            'result': match_rows(ordered, parsed.rows),
            'ambiguities': find_ambiguities(ordered, source, tolerance,
                                            NEAR_COLUMN_WARNING_FT),
            'elements': elements, 'all_piers': all_piers,
            'not_flagged': not_flagged,
            'no_location': no_location, 'view': view, 'to_tag': to_tag,
            'tag_note': tag_note,
        }
        output.print_md('# {}'.format(COMMAND_TITLE))
        _print_preview(output, context)
        result = context['result']
        choice = forms.alert(
            'Number {} pier(s), write loads to {}, place {} tag(s)?'.format(
                len(ordered), len(result.matches), len(to_tag)),
            sub_msg='{} pier(s) without a row, {} row(s) without a pier, {} location '
                    'warning(s). Review the output window first.'.format(
                        len(result.unmatched_piers), len(result.unmatched_rows),
                        len(context['ambiguities'])),
            title=COMMAND_TITLE, warn_icon=False,
            options=[WRITE_OPTION, TOLERANCE_OPTION, CANCEL_OPTION])
        if choice == TOLERANCE_OPTION:
            tolerance = _ask_tolerance(tolerance)
            config.tolerance_ft = tolerance
            script.save_config()
            continue
        if choice != WRITE_OPTION:
            output.print_md('**Cancelled - the model was not changed.**')
            return
        break

    try:
        counts, failures = _write(document, context)
    except Exception as error:
        output.print_md('**Write failed and was rolled back:** {}'.format(error))
        output.print_code(traceback.format_exc())
        _stop('Writing failed and every change was rolled back. See the output window.')

    output.print_md('## Result')
    output.print_md('Analysis map numbers written: **{}**; piers with loads: **{}**; '
                    'tags placed: **{}**.'.format(counts['map'], counts['loads'], counts['tags']))
    if failures:
        output.print_md('### Element failures (other changes were kept)')
        for element_id, message in failures:
            output.print_md('- {}: {}'.format(
                output.linkify(all_piers[element_id].Id), message))
    output.print_md('Compare the analysis map in the plan with the analysis model '
                    'and spot-check loads against the spreadsheet.')


if __name__ == '__main__':
    main()
