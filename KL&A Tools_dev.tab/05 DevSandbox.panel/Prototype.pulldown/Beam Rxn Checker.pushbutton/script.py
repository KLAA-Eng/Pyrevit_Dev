# -*- coding: utf-8 -*-
from __future__ import print_function

__title__ = "Beam Rxn Checker"
__version__ = "v0.0"

# ╦╔╦╗╔═╗╔═╗╦═╗╔╦╗╔═╗
# ║║║║╠═╝║ ║╠╦╝ ║ ╚═╗
# ╩╩ ╩╩  ╚═╝╩╚═ ╩ ╚═╝
# ==================================================================
# Imports
# ------------------------------------------------------------------
import os
import sys
import traceback

from pyrevit import DB, forms, revit, script
from System import Uri, UriKind
from System.Collections.Generic import List
from System.Windows.Media.Imaging import BitmapCacheOption, BitmapCreateOptions, BitmapImage
import wpf


def _extension_root(path):
    current = os.path.abspath(path)
    while True:
        if current.lower().endswith('.extension'):
            return current
        parent = os.path.dirname(current)
        if parent == current:
            return os.path.abspath(path)
        current = parent


EXTENSION_ROOT = _extension_root(__file__)
LIB_DIR = os.path.join(EXTENSION_ROOT, 'lib')
if LIB_DIR not in sys.path:
    sys.path.insert(0, LIB_DIR)

from GUI.forms import my_WPF  # noqa: E402
from beam_rxn_checker.capacity import (  # noqa: E402
    ASD, CONNECTION_TYPES, LRFD, SHEAR_TAB, size_index,
)
from beam_rxn_checker.checker import (  # noqa: E402
    ALL_VIEW_TYPES, END_TAG_FAMILY, START, START_TAG_FAMILY, STATUS_COLORS,
    STATUS_CUSTOM, STATUS_LABELS, STATUS_NO_SUPPORT, STATUS_NOT_CHECKED,
    STATUS_OK, SUPPORT_BEAM, SUPPORT_COLUMN, beam_rejection_reason,
    default_view_type, evaluate_end, is_support_column, parse_reaction_text,
    reaction_parameter_name, report_sort_key, summarize, tag_end, view_matches,
)
from beam_rxn_checker.geometry import (  # noqa: E402
    SegmentIndex, shift_z, trim_segment, z_offset_shift,
)


# ╦  ╦╔═╗╦═╗╦╔═╗╔╗ ╦  ╔═╗╔═╗
# ╚╗╔╝╠═╣╠╦╝║╠═╣╠╩╗║  ║╣ ╚═╗
#  ╚╝ ╩ ╩╩╚═╩╩ ╩╚═╝╩═╝╚═╝╚═╝
# ==================================================================
# Setup
# ------------------------------------------------------------------
COMMAND_TITLE = 'Beam Rxn Checker'
ACTION_CHECK = 'check'
ACTION_RESET = 'reset'
LENGTH_PARAMETER_NAMES = ('Length', 'System Length')
Z_OFFSET_PARAMETER_NAME = 'z Offset Value'


# ╔═╗╦ ╦╔╗╔╔═╗╔╦╗╦╔═╗╔╗╔╔═╗
# ╠╣ ║ ║║║║║   ║ ║║ ║║║║╚═╗
# ╚  ╚═╝╝╚╝╚═╝ ╩ ╩╚═╝╝╚╝╚═╝
# ==================================================================
# Revit value helpers
# ------------------------------------------------------------------
def _stop(message):
    forms.alert(message, title=COMMAND_TITLE, warn_icon=True)
    script.exit()


def _id_value(element_id):
    """Return an ElementId integer on Revit 2024 (IntegerValue) and 2026+ (Value)."""
    if element_id is None:
        return None
    # COMPAT: ElementId.IntegerValue is removed in Revit 2026; Value exists from 2024.
    for name in ('Value', 'IntegerValue'):
        try:
            return int(getattr(element_id, name))
        except Exception:
            pass
    return None


def _element_name(element):
    if element is None:
        return ''
    try:
        return DB.Element.Name.GetValue(element) or ''
    except Exception:
        pass
    try:
        return element.Name or ''
    except Exception:
        return ''


def _type_info(document, element, cache):
    """Return (family name, type name) for an element's type, cached by type id."""
    type_id = element.GetTypeId()
    key = _id_value(type_id)
    if key not in cache:
        element_type = document.GetElement(type_id)
        family_name = ''
        if element_type is not None:
            try:
                family_name = element_type.FamilyName or ''
            except Exception:
                family_name = ''
        cache[key] = (family_name, _element_name(element_type))
    return cache[key]


def _parameter(element, built_in, names=()):
    """Return a parameter by built-in id first, then by display name."""
    if built_in is not None:
        try:
            parameter = element.get_Parameter(built_in)
            if parameter is not None:
                return parameter
        except Exception:
            pass
    for name in names:
        parameter = element.LookupParameter(name)
        if parameter is not None:
            return parameter
    return None


def _double(parameter, default=None):
    if parameter is None or parameter.StorageType != DB.StorageType.Double:
        return default
    return parameter.AsDouble()


def _member_length(element):
    # The Revit 2026 graph reads "System Length"; the built-in id is stable.
    return _double(_parameter(element, DB.BuiltInParameter.INSTANCE_LENGTH_PARAM,
                              LENGTH_PARAMETER_NAMES))


def _structural_usage(element):
    parameter = _parameter(element, DB.BuiltInParameter.INSTANCE_STRUCT_USAGE_PARAM)
    if parameter is not None and parameter.StorageType == DB.StorageType.Integer:
        return parameter.AsInteger()
    try:
        return int(element.StructuralUsage)
    except Exception:
        return None


def _xyz(point):
    return (point.X, point.Y, point.Z)


def _display_value(document, parameter, value):
    """Convert an internal double to kips (force) or the document display unit."""
    try:
        spec = parameter.Definition.GetDataType()
    except Exception:
        return value
    try:
        if spec == DB.SpecTypeId.Force:
            return DB.UnitUtils.ConvertFromInternalUnits(value, DB.UnitTypeId.Kips)
        if DB.UnitUtils.IsMeasurableSpec(spec):
            unit = document.GetUnits().GetFormatOptions(spec).GetUnitTypeId()
            return DB.UnitUtils.ConvertFromInternalUnits(value, unit)
    except Exception:
        pass
    return value


def _reaction_kips(document, beam, name):
    """Return (reaction in kips or None, reason when None)."""
    parameter = beam.LookupParameter(name)
    if parameter is None:
        return None, 'Beam has no "{}" parameter'.format(name)
    if not parameter.HasValue:
        return None, '"{}" has no value'.format(name)
    storage = parameter.StorageType
    if storage == DB.StorageType.Double:
        return _display_value(document, parameter, parameter.AsDouble()), None
    if storage == DB.StorageType.Integer:
        return float(parameter.AsInteger()), None
    if storage == DB.StorageType.String:
        value = parse_reaction_text(parameter.AsString())
        if value is None:
            return None, '"{}" is not a number'.format(name)
        return value, None
    return None, '"{}" is not a numeric parameter'.format(name)


# Model collection
# ------------------------------------------------------------------
def _beam_records(document):
    """Read every structural-framing instance into plain records.

    Returns:
        Dict of beam id -> record. Qualifying records carry shifted end points
        and a trimmed support segment; others carry the rejection reason.
    """
    type_cache = {}
    records = {}
    collector = DB.FilteredElementCollector(document).OfCategory(
        DB.BuiltInCategory.OST_StructuralFraming).WhereElementIsNotElementType()
    for beam in collector:
        beam_id = _id_value(beam.Id)
        family_name, type_name = _type_info(document, beam, type_cache)
        record = {'element': beam, 'id': beam_id, 'type_name': type_name,
                  'size_index': size_index(type_name), 'reason': None}
        records[beam_id] = record
        location = beam.Location
        if not isinstance(location, DB.LocationCurve):
            record['reason'] = 'Beam has no location line'
            continue
        record['reason'] = beam_rejection_reason(
            family_name, type_name, _structural_usage(beam), _member_length(beam))
        if record['reason']:
            continue
        curve = location.Curve
        start, end = _xyz(curve.GetEndPoint(0)), _xyz(curve.GetEndPoint(1))
        z_offset = _double(_parameter(beam, DB.BuiltInParameter.Z_OFFSET_VALUE,
                                      (Z_OFFSET_PARAMETER_NAME,)), 0.0)
        shift = z_offset_shift(start, end, z_offset)
        if shift is None:
            record['reason'] = 'Vertical framing cannot be checked'
            continue
        record['start'] = shift_z(start, shift)
        record['end'] = shift_z(end, shift)
        record['support_segment'] = trim_segment(record['start'], record['end'])
    return records


def _column_records(document):
    """Return (support column records, count of columns without usable extents)."""
    type_cache = {}
    records = {}
    unusable = 0
    collector = DB.FilteredElementCollector(document).OfCategory(
        DB.BuiltInCategory.OST_StructuralColumns).WhereElementIsNotElementType()
    for column in collector:
        family_name, type_name = _type_info(document, column, type_cache)
        length = _member_length(column)
        if not is_support_column(family_name, length):
            continue
        location = column.Location
        segment = None
        if isinstance(location, DB.LocationCurve):
            curve = location.Curve
            segment = (_xyz(curve.GetEndPoint(0)), _xyz(curve.GetEndPoint(1)))
        elif isinstance(location, DB.LocationPoint):
            # Use the base level elevation in internal coordinates plus the
            # base offset, then the column length, for the vertical axis.
            level_parameter = _parameter(column, DB.BuiltInParameter.FAMILY_BASE_LEVEL_PARAM)
            level = document.GetElement(level_parameter.AsElementId()) if level_parameter else None
            if isinstance(level, DB.Level):
                offset = _double(_parameter(column, DB.BuiltInParameter.FAMILY_BASE_LEVEL_OFFSET_PARAM), 0.0)
                point = location.Point
                bottom = level.Elevation + offset
                segment = ((point.X, point.Y, bottom), (point.X, point.Y, bottom + length))
        if segment is None:
            unusable += 1
            continue
        column_id = _id_value(column.Id)
        records[column_id] = {'element': column, 'id': column_id, 'segment': segment,
                              'label': '{} {} [{}]'.format(family_name, type_name, column_id)}
    return records, unusable


def _support_index(beams, columns):
    index = SegmentIndex()
    for beam_id, record in beams.items():
        if 'support_segment' in record:
            index.add((SUPPORT_BEAM, beam_id), *record['support_segment'])
    for column_id, record in columns.items():
        index.add((SUPPORT_COLUMN, column_id), *record['segment'])
    return index


# View and tag collection
# ------------------------------------------------------------------
def _is_eligible_plan_view(view):
    if not isinstance(view, DB.ViewPlan) or view.IsTemplate:
        return False
    try:
        return bool(view.AreGraphicsOverridesAllowed())
    except Exception:
        return False


def _view_type_name(document, view):
    return _element_name(document.GetElement(view.GetTypeId()))


def _active_plan_view_ids(document):
    active = document.ActiveView
    if _is_eligible_plan_view(active):
        return set([_id_value(active.Id)])
    ids = set()
    if isinstance(active, DB.ViewSheet):
        for view_id in active.GetAllPlacedViews():
            view = document.GetElement(view_id)
            if _is_eligible_plan_view(view):
                ids.add(_id_value(view.Id))
    return ids


def _reaction_tag_families_loaded(document):
    names = set(family.Name for family in DB.FilteredElementCollector(document).OfClass(DB.Family))
    return [name for name in (START_TAG_FAMILY, END_TAG_FAMILY) if name in names]


def _reaction_tags(document, views):
    """Return reaction tags in the views, once each, with the views showing them."""
    type_cache = {}
    tags = {}
    for view in views:
        collector = DB.FilteredElementCollector(document, view.Id).OfCategory(
            DB.BuiltInCategory.OST_StructuralFramingTags).WhereElementIsNotElementType()
        for tag in collector:
            end = tag_end(_type_info(document, tag, type_cache)[0])
            if end is None:
                continue
            tag_id = _id_value(tag.Id)
            entry = tags.setdefault(tag_id, {'tag': tag, 'id': tag_id, 'end': end, 'views': []})
            entry['views'].append(view.Name)
    return [tags[key] for key in sorted(tags)]


def _tagged_element_ids(tag):
    try:
        return [_id_value(element_id) for element_id in tag.GetTaggedLocalElementIds()]
    except Exception:
        return []


# Dialog
# ------------------------------------------------------------------
def _load_search_icon(image_path):
    bitmap = BitmapImage()
    bitmap.BeginInit()
    bitmap.CacheOption = BitmapCacheOption.OnLoad
    bitmap.CreateOptions = BitmapCreateOptions.IgnoreImageCache
    bitmap.UriSource = Uri(image_path, UriKind.Absolute)
    bitmap.EndInit()
    bitmap.Freeze()
    return bitmap


class ViewListItem(object):
    def __init__(self, view, type_name, checked=False):
        self.view = view
        self.view_id = _id_value(view.Id)
        self.view_name = view.Name
        self.type_name = type_name
        self.Name = u'{}  ({})'.format(view.Name, type_name)
        self.IsChecked = checked


class BeamRxnDialog(my_WPF):
    """Collect views, design method, connection type and the action to run."""

    def __init__(self, items, type_names, type_filter, method, connection, active_ids):
        self.items = items
        self.active_ids = active_ids
        self.action = None
        self.add_wpf_resource()
        wpf.LoadComponent(self, os.path.join(os.path.dirname(__file__), 'BeamRxnDialog.xaml'))
        self.filter_icon.Source = _load_search_icon(
            os.path.join(EXTENSION_ROOT, 'lib', '_icons', 'search_16px_light.png'))
        self.button_active.IsEnabled = bool(active_ids)
        self._loading = True
        for name in [ALL_VIEW_TYPES] + type_names:
            self.combo_view_type.Items.Add(name)
        self.combo_view_type.SelectedItem = type_filter
        for name in CONNECTION_TYPES:
            self.combo_connection.Items.Add(name)
        self.combo_connection.SelectedItem = connection
        self.radio_asd.IsChecked = method == ASD
        self.radio_lrfd.IsChecked = method != ASD
        self._loading = False
        self._refresh()
        self.ShowDialog()

    @property
    def type_filter(self):
        return self.combo_view_type.SelectedItem or ALL_VIEW_TYPES

    @property
    def method(self):
        return ASD if self.radio_asd.IsChecked else LRFD

    @property
    def connection(self):
        return self.combo_connection.SelectedItem or SHEAR_TAB

    @property
    def checked_views(self):
        return [item.view for item in self.items if item.IsChecked]

    def _refresh(self):
        visible = List[object]()
        for item in self.items:
            if view_matches(item.view_name, item.type_name, self.type_filter, self.textbox_filter.Text):
                visible.Add(item)
        self.main_ListBox.ItemsSource = visible
        self._update_count()

    def _update_count(self):
        count = len([item for item in self.items if item.IsChecked])
        self.text_checked_count.Text = '{} view{} checked'.format(count, '' if count == 1 else 's')

    def view_type_changed(self, sender, e):
        if not self._loading:
            self._refresh()

    def text_filter_updated(self, sender, e):
        self._refresh()

    def item_check_changed(self, sender, e):
        item = sender.DataContext
        if item is not None:
            item.IsChecked = bool(sender.IsChecked)
        self._update_count()

    def _set_visible(self, checked):
        for item in self.main_ListBox.ItemsSource:
            item.IsChecked = checked
        self._refresh()

    def button_select_all(self, sender, e):
        self._set_visible(True)

    def button_select_none(self, sender, e):
        self._set_visible(False)

    def button_check_active(self, sender, e):
        for item in self.items:
            if item.view_id in self.active_ids:
                item.IsChecked = True
        self.textbox_filter.Text = ''
        self.combo_view_type.SelectedItem = ALL_VIEW_TYPES
        self._refresh()

    def _finish(self, action):
        if not self.checked_views:
            forms.alert('Check at least one plan view.', title=COMMAND_TITLE)
            return
        self.action = action
        self.Close()

    def button_run(self, sender, e):
        self._finish(ACTION_CHECK)

    def button_reset(self, sender, e):
        self._finish(ACTION_RESET)


def _show_dialog(document, config):
    views = [view for view in DB.FilteredElementCollector(document).OfClass(DB.ViewPlan)
             if _is_eligible_plan_view(view)]
    if not views:
        _stop('No non-template plan views that accept graphic overrides were found.')
    rows = sorted(((_view_type_name(document, view), view.Name, view) for view in views),
                  key=lambda row: (row[0].lower(), row[1].lower()))
    type_names = sorted(set(row[0] for row in rows), key=lambda name: name.lower())

    saved_type = config.get_option('view_type', '')
    type_filter = saved_type if saved_type in type_names else default_view_type(type_names)
    active_ids = _active_plan_view_ids(document)
    items = []
    for type_name, _name, view in rows:
        # Pre-check the chosen view family like the Revit 2025/2026 graphs,
        # or the active view when no family is selected.
        if type_filter != ALL_VIEW_TYPES:
            checked = type_name == type_filter
        else:
            checked = _id_value(view.Id) in active_ids
        items.append(ViewListItem(view, type_name, checked))

    method = config.get_option('method', LRFD)
    connection = config.get_option('connection', SHEAR_TAB)
    if connection not in CONNECTION_TYPES:
        connection = SHEAR_TAB
    dialog = BeamRxnDialog(items, type_names, type_filter, method, connection, active_ids)
    if dialog.action is None:
        return None
    config.view_type = dialog.type_filter if dialog.type_filter != ALL_VIEW_TYPES else ''
    config.method = dialog.method
    config.connection = dialog.connection
    script.save_config()
    return dialog.action, dialog.checked_views, dialog.method, dialog.connection


# Checking and writing
# ------------------------------------------------------------------
def _support_label(key, beams, columns):
    kind, member_id = key
    if kind == SUPPORT_COLUMN:
        return columns[member_id]['label']
    return '{} [{}]'.format(beams[member_id]['type_name'], member_id)


def _check_tags(document, tags, method, connection):
    """Classify each reaction tag; return result rows and model statistics."""
    beams = _beam_records(document)
    columns, unusable_columns = _column_records(document)
    index = _support_index(beams, columns)
    rows = []
    for entry in tags:
        row = {'tag_id': entry['id'], 'tag': entry['tag'], 'end': entry['end'],
               'view': ', '.join(entry['views']), 'beam': None, 'beam_type': '',
               'status': STATUS_NOT_CHECKED, 'reason': '', 'passing': []}
        rows.append(row)
        tagged = _tagged_element_ids(entry['tag'])
        if len(tagged) != 1:
            row['reason'] = 'Tag references {} local elements; expected one beam'.format(len(tagged))
            continue
        record = beams.get(tagged[0])
        if record is None:
            row['reason'] = 'Tagged element is not structural framing'
            continue
        row['beam'] = record['element']
        row['beam_type'] = record['type_name']
        if record['reason']:
            row['reason'] = 'Beam not checked: {}'.format(record['reason'])
            continue
        point = record['start'] if entry['end'] == START else record['end']
        keys = index.matches(point, exclude=(SUPPORT_BEAM, record['id']))
        supports = []
        for key in keys:
            support_size = beams[key[1]]['size_index'] if key[0] == SUPPORT_BEAM else None
            supports.append((key[0], support_size, _support_label(key, beams, columns)))
        reaction, missing_reason = _reaction_kips(
            document, record['element'], reaction_parameter_name(entry['end']))
        result = evaluate_end(entry['end'], record['size_index'], reaction, supports,
                              method, connection)
        if result['status'] == STATUS_NOT_CHECKED and missing_reason:
            result['reason'] = missing_reason
        row.update(result)
    stats = {'beams': len([r for r in beams.values() if not r['reason']]),
             'columns': len(columns), 'unusable_columns': unusable_columns}
    return rows, stats


def _color_override(rgb):
    settings = DB.OverrideGraphicSettings()
    settings.SetProjectionLineColor(DB.Color(rgb[0], rgb[1], rgb[2]))
    return settings


def _apply_overrides(document, items, transaction_name):
    """Apply (tag, OverrideGraphicSettings) pairs in one transaction.

    Overrides go to the tag's owner view, as in the Dynamo node, and replace
    any existing element override on that tag.

    Returns:
        (applied count, list of (tag id, failure reason)).
    """
    failures = []
    applied = 0
    transaction = DB.Transaction(document, transaction_name)
    transaction.Start()
    try:
        for tag, settings in items:
            try:
                owner = document.GetElement(tag.OwnerViewId)
                if owner is None:
                    failures.append((tag.Id, 'Owner view not found'))
                    continue
                owner.SetElementOverrides(tag.Id, settings)
                applied += 1
            except Exception as error:
                failures.append((tag.Id, str(error)))
        if transaction.Commit() != DB.TransactionStatus.Committed:
            raise Exception('Revit did not commit the transaction.')
    except Exception:
        if transaction.HasStarted() and not transaction.HasEnded():
            transaction.RollBack()
        raise
    return applied, failures


# Reporting
# ------------------------------------------------------------------
def _print_failures(output, failures):
    if not failures:
        return
    output.print_md('### Tags that could not be updated')
    output.print_table([[output.linkify(tag_id), reason]
                        for tag_id, reason in failures],
                       columns=['Tag', 'Reason'])


def _report_check(output, rows, stats, method, connection, views, applied, failures):
    counts = summarize(rows)
    output.print_md('# Beam Rxn Checker')
    output.print_md('**{} | {}** across {} view(s). Capacities are KL&A TYP schedule values in kips.'.format(
        method, connection, len(views)))
    output.print_md(' | '.join('{}: **{}**'.format(STATUS_LABELS[status], counts[status]) for status in
                               (STATUS_OK, STATUS_NO_SUPPORT, STATUS_CUSTOM, STATUS_NOT_CHECKED)))
    output.print_md('Tag colors updated: **{}**. Checked beams in model: {}; support columns: {}.'.format(
        applied, stats['beams'], stats['columns']))
    if stats['unusable_columns']:
        output.print_md('{} W/HSS column(s) had no readable base level or location and were not '
                        'used as supports.'.format(stats['unusable_columns']))
    attention = sorted([row for row in rows if row['status'] != STATUS_OK], key=report_sort_key)
    if attention:
        output.print_md('## Tags needing review')
        table = []
        for row in attention:
            table.append([
                output.linkify(row['tag'].Id),
                output.linkify(row['beam'].Id) if row['beam'] is not None else '-',
                row['beam_type'] or '-',
                row['end'],
                STATUS_LABELS[row['status']].split(' - ')[0],
                row['reason'],
                ', '.join(row['passing']) or '-',
                row['view'],
            ])
        output.print_table(table, columns=['Tag', 'Beam', 'Size', 'End', 'Result', 'Reason',
                                           'TYP types that pass', 'View(s)'])
    _print_failures(output, failures)


def _run_check(document, views, method, connection):
    tags = _reaction_tags(document, views)
    if not tags:
        _stop('The checked views contain no Start or End reaction tags.')
    rows, stats = _check_tags(document, tags, method, connection)
    items = [(row['tag'], _color_override(STATUS_COLORS[row['status']]))
             for row in rows if row['status'] in STATUS_COLORS]
    applied, failures = _apply_overrides(document, items, 'Beam Rxn Checker')
    _report_check(script.get_output(), rows, stats, method, connection, views, applied, failures)


def _run_reset(document, views):
    tags = _reaction_tags(document, views)
    if not tags:
        _stop('The checked views contain no Start or End reaction tags.')
    items = [(entry['tag'], DB.OverrideGraphicSettings()) for entry in tags]
    applied, failures = _apply_overrides(document, items, 'Beam Rxn Checker - Reset Colors')
    output = script.get_output()
    output.print_md('# Beam Rxn Checker - Reset Tag Colors')
    output.print_md('Cleared element overrides on **{}** of {} reaction tag(s) in {} view(s).'.format(
        applied, len(tags), len(views)))
    _print_failures(output, failures)


# ╔╦╗╔═╗╦╔╗╔
# ║║║╠═╣║║║║
# ╩ ╩╩ ╩╩╝╚╝
# ==================================================================
# Main
# ------------------------------------------------------------------
def main():
    document = revit.doc
    if document is None or document.IsFamilyDocument:
        _stop('Open a project model to check beam reactions.')
    if not _reaction_tag_families_loaded(document):
        _stop('Neither reaction tag family is loaded:\n{}\n{}'.format(START_TAG_FAMILY, END_TAG_FAMILY))
    choice = _show_dialog(document, script.get_config())
    if choice is None:
        return
    action, views, method, connection = choice
    if action == ACTION_RESET:
        _run_reset(document, views)
    else:
        _run_check(document, views, method, connection)


if __name__ == '__main__':
    try:
        main()
    except SystemExit:
        raise
    except Exception:
        forms.alert('Beam Rxn Checker stopped before finishing. No partial changes were kept.\n\n'
                    'See the output window for details.', title=COMMAND_TITLE, warn_icon=True)
        print(traceback.format_exc())
