# -*- coding: utf-8 -*-
from __future__ import print_function

__title__ = "Import RISA Beam Data"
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

import clr
from pyrevit import DB, forms, revit, script
from System.Collections.Generic import List
from System.Windows.Media import Color as WpfColor, SolidColorBrush
import wpf


def _extension_root(path):
    """Return the enclosing ``.extension`` folder for a command file."""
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

from GUI.forms import my_WPF
from excel_com import (
    close_excel_application, collection_count, create_excel_application,
    get_item, get_property, open_workbook, worksheet_collection,
)
from risa_beam_import.highlight import (
    CATEGORY_NAMES, color_for, default_color_hex, hex_to_rgb, is_tool_region,
    rectangle_corners, region_comment, validate_settings,
)
from risa_beam_import.matching import match_beams, resolve_type_names
from risa_beam_import.rows import (
    FIELD_UNITS, PARAMETER_TARGETS, anchor_grid, header_warnings,
    parameter_values, parse_detail_rows,
)


# ╦  ╦╔═╗╦═╗╦╔═╗╔╗ ╦  ╔═╗╔═╗
# ╚╗╔╝╠═╣╠╦╝║╠═╣╠╩╗║  ║╣ ╚═╗
#  ╚╝ ╩ ╩╩╚═╩╩ ╩╚═╝╩═╝╚═╝╚═╝
# ==================================================================
# Constants and defaults
# ------------------------------------------------------------------
COMMAND_TITLE = __title__
XAML_PATH = os.path.join(os.path.dirname(__file__), 'RisaImportDialog.xaml')

# Defaults copied from the Dynamo graph inputs.
DEFAULT_SHEET = 'Detail Export'
DEFAULT_HEADER_ROWS = 2
DEFAULT_FRAMING_FAMILY = 'A-Shape_KLAA_22SE'
DEFAULT_TAG_FAMILY = 'Structural_Framing_KLAA_24Tag'
DEFAULT_REGION_TYPE = 'Solid Grey 168 (transparent)'
DEFAULT_VIEW_NAMES = ('LEVEL 6', 'LEVEL 7')

PLAN_VIEW_TYPES = (DB.ViewType.FloorPlan, DB.ViewType.CeilingPlan,
                   DB.ViewType.EngineeringPlan, DB.ViewType.AreaPlan)


# ╔═╗╦ ╦╔╗╔╔═╗╔╦╗╦╔═╗╔╗╔╔═╗
# ╠╣ ║ ║║║║║   ║ ║║ ║║║║╚═╗
# ╚  ╚═╝╝╚╝╚═╝ ╩ ╩╚═╝╝╚╝╚═╝
# ==================================================================
# Functions
# ------------------------------------------------------------------
def _id_value(element_id):
    """Return an ElementId integer on Revit 2024 through 2026+."""
    # COMPAT: ElementId.IntegerValue was removed in Revit 2026; Value exists
    # from Revit 2024.
    try:
        return int(element_id.Value)
    except AttributeError:
        return int(element_id.IntegerValue)


def _name(element):
    """Return an element name without relying on the Name property shape."""
    try:
        return DB.Element.Name.GetValue(element) or ''
    except Exception:
        return getattr(element, 'Name', '') or ''


def _unit_ids():
    """Map spreadsheet unit keys to Revit unit identifiers."""
    return {'inches': DB.UnitTypeId.Inches,
            'kips': DB.UnitTypeId.Kips,
            'kip_feet': DB.UnitTypeId.KipFeet}


# Model option collection
# ------------------------------------------------------------------
def _families_of_category(document, category):
    """Return ``{family name: Family}`` for loadable families of a category."""
    category_id = DB.ElementId(category)
    families = {}
    for family in DB.FilteredElementCollector(document).OfClass(DB.Family):
        family_category = family.FamilyCategory
        if family_category is not None and family_category.Id == category_id:
            families[family.Name] = family
    return families


def _region_types(document):
    """Return ``{name: FilledRegionType}``."""
    return dict((_name(region_type), region_type) for region_type in
                DB.FilteredElementCollector(document).OfClass(DB.FilledRegionType))


def _plan_views(document):
    """Return ``{label: ViewPlan}`` for non-template plan views."""
    views = {}
    for view in DB.FilteredElementCollector(document).OfClass(DB.ViewPlan):
        if view.IsTemplate or view.ViewType not in PLAN_VIEW_TYPES:
            continue
        label = '{} ({})'.format(view.Name, view.ViewType)
        if label in views:
            label = '{} [{}]'.format(label, _id_value(view.Id))
        views[label] = view
    return views


# Settings dialog
# ------------------------------------------------------------------
class ViewItem(object):
    """List entry bound by the dialog's view check boxes."""

    def __init__(self, name, view, checked):
        self.Name = name
        self.IsChecked = checked
        self.view = view


class ImportDialog(my_WPF):
    """Collect and validate all run settings in one window.

    The window closes only after validate_settings passes; ``settings`` stays
    ``None`` when the user cancels.
    """

    def __init__(self, options, defaults):
        self.options = options
        self.settings = None
        self.add_wpf_resource()
        wpf.LoadComponent(self, XAML_PATH)
        self.excel_path.Text = defaults['excel_path']
        self.sheet_name.Text = defaults['sheet_name']
        self.header_rows.Text = str(defaults['header_rows'])
        self.any_family.IsChecked = defaults['any_family']
        self._fill_combo(self.framing_family, sorted(options['framing']),
                         defaults['framing_family'])
        self._fill_combo(self.tag_family, sorted(options['tags']),
                         defaults['tag_family'])
        self._fill_combo(self.region_type, sorted(options['regions']),
                         defaults['region_type'])
        checked = set(defaults['view_ids'])
        self.items = [ViewItem(label, view, _id_value(view.Id) in checked)
                      for label, view in sorted(options['views'].items())]
        self.view_list.ItemsSource = List[object](self.items)
        self._set_colors(defaults['colors'])

    @staticmethod
    def _fill_combo(combo, names, preferred):
        for name in names:
            combo.Items.Add(name)
        if preferred in names:
            combo.SelectedItem = preferred
        elif len(names) == 1:
            combo.SelectedIndex = 0

    def _set_colors(self, colors):
        for name in CATEGORY_NAMES:
            getattr(self, 'color_' + name).Text = colors.get(name, '')

    def _refresh_swatch(self, name):
        rgb = hex_to_rgb(getattr(self, 'color_' + name).Text)
        swatch = getattr(self, 'swatch_' + name)
        if rgb is None:
            swatch.Background = None
        else:
            swatch.Background = SolidColorBrush(WpfColor.FromRgb(*rgb))

    # GUI events
    # ------------------------------------------------------------------
    def color_text_changed(self, sender, e):
        for name in CATEGORY_NAMES:
            if getattr(self, 'color_' + name, None) is sender:
                self._refresh_swatch(name)

    def button_pick_color(self, sender, e):
        clr.AddReference('System.Windows.Forms')
        clr.AddReference('System.Drawing')
        from System.Windows.Forms import ColorDialog, DialogResult
        from System.Drawing import Color as DrawingColor
        name = sender.Tag
        box = getattr(self, 'color_' + name)
        dialog = ColorDialog()
        dialog.FullOpen = True
        rgb = hex_to_rgb(box.Text)
        if rgb is not None:
            dialog.Color = DrawingColor.FromArgb(*rgb)
        if dialog.ShowDialog() == DialogResult.OK:
            box.Text = '#{:02X}{:02X}{:02X}'.format(
                dialog.Color.R, dialog.Color.G, dialog.Color.B)

    def button_reset_colors(self, sender, e):
        self._set_colors(default_color_hex())

    def button_browse(self, sender, e):
        current = self.excel_path.Text
        init_dir = os.path.dirname(current) if current else None
        picked = forms.pick_file(
            files_filter='Excel workbooks (*.xlsx;*.xlsm;*.xls)|*.xlsx;*.xlsm;*.xls',
            init_dir=init_dir if init_dir and os.path.isdir(init_dir) else None,
            title='Select the RISA beam export workbook')
        if picked:
            self.excel_path.Text = picked

    def text_filter_updated(self, sender, e):
        keyword = (self.textbox_filter.Text or '').lower()
        shown = [item for item in self.items if keyword in item.Name.lower()]
        self.view_list.ItemsSource = List[object](shown)

    def _check_shown(self, checked):
        for item in self.view_list.ItemsSource:
            item.IsChecked = checked
        self.view_list.ItemsSource = List[object](list(self.view_list.ItemsSource))

    def button_select_all(self, sender, e):
        self._check_shown(True)

    def button_select_none(self, sender, e):
        self._check_shown(False)

    def button_run(self, sender, e):
        settings = {
            'excel_path': (self.excel_path.Text or '').strip(),
            'sheet_name': (self.sheet_name.Text or '').strip(),
            'header_rows': self.header_rows.Text,
            'framing_family': self.framing_family.SelectedItem,
            'tag_family': self.tag_family.SelectedItem,
            'region_type': self.region_type.SelectedItem,
            'any_family': bool(self.any_family.IsChecked),
            'views': [item.view for item in self.items if item.IsChecked],
            'colors': dict((name, getattr(self, 'color_' + name).Text)
                           for name in CATEGORY_NAMES),
        }
        settings['view_ids'] = [_id_value(view.Id) for view in settings['views']]
        errors, header_rows, color_map = validate_settings(settings, os.path.isfile)
        if errors:
            self.error_text.Text = '\n'.join(errors)
            return
        settings['header_rows'] = header_rows
        settings['color_map'] = color_map
        self.settings = settings
        self.Close()


def _load_defaults(config, options):
    """Return dialog defaults from saved config, else the graph's inputs."""
    colors = default_color_hex()
    for name in CATEGORY_NAMES:
        saved = config.get_option('color_' + name, '')
        if hex_to_rgb(saved):
            colors[name] = saved
    saved_ids = config.get_option('view_ids', None)
    if saved_ids is None:
        saved_ids = [_id_value(view.Id) for view in options['views'].values()
                     if view.Name.upper() in DEFAULT_VIEW_NAMES]
    return {
        'excel_path': config.get_option('excel_path', ''),
        'sheet_name': config.get_option('sheet_name', DEFAULT_SHEET),
        'header_rows': config.get_option('header_rows', DEFAULT_HEADER_ROWS),
        'framing_family': config.get_option('framing_family', DEFAULT_FRAMING_FAMILY),
        'tag_family': config.get_option('tag_family', DEFAULT_TAG_FAMILY),
        'region_type': config.get_option('region_type', DEFAULT_REGION_TYPE),
        'any_family': config.get_option('any_family', False),
        'view_ids': [int(value) for value in saved_ids],
        'colors': colors,
    }


def _save_defaults(config, settings):
    """Remember the last-used dialog choices for this user."""
    for key in ('excel_path', 'sheet_name', 'header_rows', 'framing_family',
                'tag_family', 'region_type', 'any_family', 'view_ids'):
        config.set_option(key, settings[key] if settings[key] is not None else '')
    for name in CATEGORY_NAMES:
        config.set_option('color_' + name, settings['colors'][name])
    script.save_config()


# Excel reading
# ------------------------------------------------------------------
def _com_values_to_rows(values, row_count, column_count):
    """Copy an Excel ``Value2`` array into Python row lists."""
    if values is None:
        return []
    if row_count == 1 and column_count == 1:
        return [[values]]
    # COMPAT: Excel COM arrays can expose lower bounds other than 1.
    try:
        row_base = int(values.GetLowerBound(0))
        column_base = int(values.GetLowerBound(1))
    except Exception:
        row_base = column_base = 1
    rows = []
    for row_index in range(row_count):
        rows.append([values.GetValue(row_base + row_index, column_base + column)
                     for column in range(column_count)])
    return rows


def _read_worksheet(workbook_path, sheet_name):
    """Read a worksheet's used cells read-only through the Excel COM boundary.

    Excel is started hidden, the workbook is opened read-only without updating
    links, and both are closed in ``finally``.

    Args:
        workbook_path: Path to the RISA workbook.
        sheet_name: Worksheet name, matched case-insensitively.

    Returns:
        A list of row lists anchored at cell A1.

    Raises:
        ValueError: The worksheet does not exist.
    """
    excel = create_excel_application()
    workbook = None
    failed = False
    try:
        workbook = open_workbook(excel, workbook_path, update_links=0, read_only=True)
        worksheets = worksheet_collection(workbook)
        worksheet = None
        names = []
        for index in range(1, collection_count(worksheets) + 1):
            candidate = get_item(worksheets, index)
            names.append(get_property(candidate, 'Name'))
            if names[-1].strip().lower() == sheet_name.strip().lower():
                worksheet = candidate
        if worksheet is None:
            raise ValueError('Worksheet "{}" was not found. Available sheets: {}'.format(
                sheet_name, ', '.join(names)))
        used = get_property(worksheet, 'UsedRange')
        row_count = int(get_property(get_property(used, 'Rows'), 'Count'))
        column_count = int(get_property(get_property(used, 'Columns'), 'Count'))
        rows = _com_values_to_rows(get_property(used, 'Value2'), row_count, column_count)
        return anchor_grid(rows, get_property(used, 'Row'), get_property(used, 'Column'))
    except Exception:
        failed = True
        raise
    finally:
        close_excel_application(excel, workbook, suppress_errors=failed)


# Beam collection and validation
# ------------------------------------------------------------------
def _beam_mark(beam):
    parameter = beam.get_Parameter(DB.BuiltInParameter.ALL_MODEL_MARK)
    return (parameter.AsString() or '') if parameter else ''


def _framing_instances(document, family_name, any_family):
    """Split structural framing instances into candidates and others."""
    candidates = []
    others = []
    collector = (DB.FilteredElementCollector(document)
                 .OfCategory(DB.BuiltInCategory.OST_StructuralFraming)
                 .WhereElementIsNotElementType())
    for beam in collector:
        if not isinstance(beam, DB.FamilyInstance):
            continue
        if any_family or beam.Symbol.Family.Name == family_name:
            candidates.append(beam)
        else:
            others.append(beam)
    return candidates, others


def _parameter_problems(beams):
    """Return ``{parameter name: problem text}`` for the target parameters.

    Every matched beam must expose each target as a writable instance
    parameter; type parameters are refused because writing them would change
    every beam of that type.
    """
    problems = {}
    for _, parameter_name in PARAMETER_TARGETS:
        missing = read_only = 0
        for beam in beams:
            parameter = beam.LookupParameter(parameter_name)
            if parameter is None:
                missing += 1
            elif parameter.IsReadOnly:
                read_only += 1
        if missing or read_only:
            problems[parameter_name] = '{} beam(s) missing, {} read-only'.format(
                missing, read_only)
    return problems


# Model writes
# ------------------------------------------------------------------
def _internal_number(parameter, field, number, unit_ids):
    """Convert a spreadsheet number to the parameter's internal units.

    Returns:
        A tuple ``(value, warning)``.
    """
    spec = parameter.Definition.GetDataType()
    if not DB.UnitUtils.IsMeasurableSpec(spec):
        return number, ''
    for key in FIELD_UNITS.get(field, ()):
        unit = unit_ids[key]
        if DB.UnitUtils.IsValidUnit(spec, unit):
            return DB.UnitUtils.ConvertToInternalUnits(number, unit), ''
    unit = parameter.GetUnitTypeId()
    return (DB.UnitUtils.ConvertToInternalUnits(number, unit),
            'value interpreted in the project display unit')


def _write_parameter(parameter, item, unit_ids):
    """Write one planned value according to the parameter storage type.

    Returns:
        A tuple ``(status, note)`` where ``status`` is ``written``,
        ``unchanged`` or ``failed``.
    """
    storage = parameter.StorageType
    if storage == DB.StorageType.String:
        parameter.Set(item['text'] or '')
        return 'written', ''
    if item['number'] is None:
        return 'unchanged', 'blank value; numeric parameter left unchanged'
    if storage == DB.StorageType.Integer:
        parameter.Set(int(round(item['number'])))
        return 'written', ''
    if storage == DB.StorageType.Double:
        value, note = _internal_number(parameter, item['field'], item['number'], unit_ids)
        parameter.Set(value)
        return 'written', note
    return 'failed', 'unsupported parameter storage type {}'.format(storage)


def _update_beam(beam, row, type_id, unit_ids, report):
    """Change one beam's type and write its spreadsheet values."""
    beam_id = _id_value(beam.Id)
    if type_id is not None and beam.GetTypeId() != type_id:
        try:
            beam.ChangeTypeId(type_id)
            report['type_changes'].append(beam.Id)
        except Exception as error:
            report['failures'].append((beam_id, 'Type change to {}'.format(row.shape), str(error)))
    for item in parameter_values(row):
        if item['warning']:
            report['warnings'].append((beam_id, item['parameter'], item['warning']))
        parameter = beam.LookupParameter(item['parameter'])
        try:
            status, note = _write_parameter(parameter, item, unit_ids)
        except Exception as error:
            status, note = 'failed', str(error)
        if status == 'failed':
            report['failures'].append((beam_id, item['parameter'], note))
        elif note:
            report['warnings'].append((beam_id, item['parameter'], note))
    report['updated'].append(beam.Id)


def _solid_fill_id(document):
    for pattern in DB.FilteredElementCollector(document).OfClass(DB.FillPatternElement):
        if pattern.GetFillPattern().IsSolidFill:
            return pattern.Id
    return None


def _tagged_ids(tag):
    # COMPAT: GetTaggedLocalElementIds supports multi-reference tags (2022+).
    try:
        return list(tag.GetTaggedLocalElementIds())
    except AttributeError:
        return [tag.TaggedLocalElementId]


def _view_plane_z(view):
    """Return the elevation used for highlight curves in a plan view."""
    try:
        return view.Origin.Z
    except Exception:
        return 0.0


def _delete_tool_regions(document, view):
    """Delete filled regions previously created by this tool in a view."""
    stale = []
    for region in DB.FilteredElementCollector(document, view.Id).OfClass(DB.FilledRegion):
        parameter = region.get_Parameter(DB.BuiltInParameter.ALL_MODEL_INSTANCE_COMMENTS)
        if parameter is not None and is_tool_region(parameter.AsString()):
            stale.append(region.Id)
    if stale:
        document.Delete(List[DB.ElementId](stale))
    return len(stale)


def _highlight_view(document, view, settings, region_type_id, solid_id, report):
    """Replace this tool's D/C highlight regions behind matching tags in a view.

    Old tool regions in the view are deleted first so repeated runs never
    stack duplicates. A region is drawn for each tag of the chosen tag family
    whose tagged beam's Comments names a design category.
    """
    report['regions_removed'] += _delete_tool_regions(document, view)
    z = _view_plane_z(view)
    created = []
    tags = (DB.FilteredElementCollector(document, view.Id)
            .OfCategory(DB.BuiltInCategory.OST_StructuralFramingTags)
            .WhereElementIsNotElementType())
    for tag in tags:
        if not isinstance(tag, DB.IndependentTag):
            continue
        tag_type = document.GetElement(tag.GetTypeId())
        if tag_type is None or tag_type.FamilyName != settings['tag_family']:
            continue
        category = rgb = beam = None
        for tagged_id in _tagged_ids(tag):
            candidate = document.GetElement(tagged_id)
            if candidate is None:
                continue
            comments = candidate.get_Parameter(DB.BuiltInParameter.ALL_MODEL_INSTANCE_COMMENTS)
            category, rgb = color_for(comments.AsString() if comments else '',
                                      settings['color_map'])
            if category:
                beam = candidate
                break
        if category is None:
            continue
        tag_id = _id_value(tag.Id)
        if rgb is None:
            report['highlight_skips'].append((tag_id, view.Name, 'No color for {}'.format(category)))
            continue
        box = tag.get_BoundingBox(view)
        if box is None:
            report['highlight_skips'].append((tag_id, view.Name, 'Tag has no extents'))
            continue
        low = box.Transform.OfPoint(box.Min)
        high = box.Transform.OfPoint(box.Max)
        corners = rectangle_corners((low.X, low.Y), (high.X, high.Y))
        if corners is None:
            report['highlight_skips'].append((tag_id, view.Name, 'Tag extents are degenerate'))
            continue
        points = [DB.XYZ(x, y, z) for x, y in corners]
        loop = DB.CurveLoop()
        for index, point in enumerate(points):
            loop.Append(DB.Line.CreateBound(point, points[(index + 1) % len(points)]))
        try:
            region = DB.FilledRegion.Create(
                document, region_type_id, view.Id, List[DB.CurveLoop]([loop]))
            marker = region.get_Parameter(DB.BuiltInParameter.ALL_MODEL_INSTANCE_COMMENTS)
            if marker is None or marker.IsReadOnly:
                # INVARIANT: An unmarked region could not be replaced on the
                # next run, so never keep one.
                document.Delete(region.Id)
                report['highlight_skips'].append(
                    (tag_id, view.Name, 'Filled region Comments is not writable'))
                continue
            marker.Set(region_comment(category, _beam_mark(beam)))
            color = DB.Color(*[int(part) for part in rgb])
            overrides = DB.OverrideGraphicSettings()
            if solid_id is not None:
                overrides.SetSurfaceForegroundPatternId(solid_id)
            overrides.SetSurfaceForegroundPatternColor(color)
            overrides.SetProjectionLineColor(color)
            view.SetElementOverrides(region.Id, overrides)
            created.append(region.Id)
            report['regions'].append(region.Id)
        except Exception as error:
            report['highlight_skips'].append((tag_id, view.Name, str(error)))
    if created:
        # Keep highlights behind beam linework and other detail items.
        try:
            DB.DetailElementOrderUtils.SendToBack(document, view, List[DB.ElementId](created))
        except Exception as error:
            report['warnings'].append(('', view.Name, 'Send to back failed: {}'.format(error)))


def _apply_changes(document, plan, settings, report):
    """Run all model changes in one transaction; roll back on fatal errors."""
    unit_ids = _unit_ids()
    transaction = DB.Transaction(document, COMMAND_TITLE)
    transaction.Start()
    try:
        for symbol_id in set(plan['type_ids'].values()):
            symbol = document.GetElement(symbol_id)
            if not symbol.IsActive:
                symbol.Activate()
        for beam, row in plan['matches']:
            type_id = plan['type_ids'].get(row.shape)
            _update_beam(beam, row, type_id, unit_ids, report)
        if settings['views']:
            document.Regenerate()
            region_type_id = plan['region_type'].Id
            solid_id = _solid_fill_id(document)
            for view in settings['views']:
                _highlight_view(document, view, settings, region_type_id, solid_id, report)
        status = transaction.Commit()
        if status != DB.TransactionStatus.Committed:
            raise RuntimeError('Revit did not commit the transaction ({}).'.format(status))
    except Exception:
        if transaction.HasStarted() and not transaction.HasEnded():
            transaction.RollBack()
        raise


# Reporting
# ------------------------------------------------------------------
def _print_report(output, report, plan):
    output.print_md('# {}'.format(COMMAND_TITLE))
    output.print_md('**Workbook:** {}  \n**Rows read:** {}  \n**Beams updated:** {}  \n'
                    '**Type changes:** {}  \n**Highlight regions created:** {} '
                    '(replaced {} from earlier runs)'.format(
                        plan['excel_path'], len(plan['rows']), len(report['updated']),
                        len(report['type_changes']), len(report['regions']),
                        report['regions_removed']))
    if report['type_changes']:
        output.print_md('Changed types: {}'.format(output.linkify(report['type_changes'])))
    if report['regions']:
        output.print_md('Created regions: {}'.format(output.linkify(report['regions'])))
    sections = (
        ('Failed writes', report['failures'], ['Beam id', 'Item', 'Reason']),
        ('Warnings', report['warnings'], ['Beam id', 'Item', 'Note']),
        ('Highlight skips', report['highlight_skips'], ['Tag id', 'View', 'Reason']),
        ('Spreadsheet rows not applied', plan['unmatched_rows'], ['Row', 'Mark', 'Reason']),
        ('Beams without spreadsheet data (unchanged)', plan['unmatched_beams'],
         ['Beam id', 'Mark', 'Reason']),
        ('Data notes', plan['notes'], ['Row', 'Mark', 'Note']),
    )
    for title, rows, columns in sections:
        if rows:
            output.print_md('## {} ({})'.format(title, len(rows)))
            output.print_table([list(row) for row in rows], columns=columns)


# ╔╦╗╔═╗╦╔╗╔
# ║║║╠═╣║║║║
# ╩ ╩╩ ╩╩╝╚╝
# ==================================================================
# Main
# ------------------------------------------------------------------
def _build_plan(document, settings, options):
    """Read Excel, match beams and validate everything before any write.

    Returns:
        A plan dictionary, or ``None`` after alerting the user to a blocking
        problem.
    """
    try:
        grid = _read_worksheet(settings['excel_path'], settings['sheet_name'])
    except Exception as error:
        forms.alert('Could not read the workbook.\n\n{}'.format(error), title=COMMAND_TITLE,
                    warn_icon=True)
        return None
    rows, blank_rows = parse_detail_rows(grid, settings['header_rows'])
    notes = [('', '', warning) for warning in header_warnings(grid, settings['header_rows'])]
    notes.extend((number, '', 'Row has data but no mark; skipped.') for number in blank_rows)
    for row in rows:
        notes.extend((row.row_number, row.raw_mark, issue) for issue in row.issues)
    if not rows:
        forms.alert('No beam rows were found below header row {} on "{}".'.format(
            settings['header_rows'], settings['sheet_name']), title=COMMAND_TITLE, warn_icon=True)
        return None

    family = options['framing'][settings['framing_family']]
    candidates, others = _framing_instances(document, family.Name, settings['any_family'])
    beams_by_id = dict((_id_value(beam.Id), beam) for beam in candidates)
    result = match_beams([(_id_value(beam.Id), _beam_mark(beam)) for beam in candidates], rows,
                         [(_id_value(beam.Id), _beam_mark(beam)) for beam in others])
    notes.extend((row.row_number, row.raw_mark, 'Duplicate mark; first row used.')
                 for row in result.duplicate_rows)
    if not result.matches:
        forms.alert('No beams of "{}" have a Mark found in the spreadsheet. Nothing was '
                    'changed.'.format(family.Name), title=COMMAND_TITLE, warn_icon=True)
        return None

    symbols = [document.GetElement(symbol_id) for symbol_id in family.GetFamilySymbolIds()]
    symbols_by_name = dict((_name(symbol), symbol) for symbol in symbols)
    shape_to_type, missing_shapes = resolve_type_names(
        [row for _, row in result.matches], symbols_by_name.keys())
    type_ids = dict((shape, symbols_by_name[name].Id) for shape, name in shape_to_type.items())
    for shape in missing_shapes:
        notes.append(('', shape, 'Shape has no type in {}; beam type left unchanged.'.format(
            family.Name)))

    matches = [(beams_by_id[beam_id], row) for beam_id, row in result.matches]
    problems = _parameter_problems([beam for beam, _ in matches])
    if problems:
        forms.alert('Matched beams are missing writable instance parameters. Nothing was '
                    'changed.\n\n' + '\n'.join('{}: {}'.format(name, text) for name, text
                                                in sorted(problems.items())),
                    title=COMMAND_TITLE, warn_icon=True)
        return None

    return {
        'excel_path': settings['excel_path'],
        'rows': rows,
        'matches': matches,
        'type_ids': type_ids,
        'region_type': options['regions'].get(settings['region_type']),
        'unmatched_rows': [(row.row_number, row.raw_mark, reason)
                           for row, reason in result.unmatched_rows],
        'unmatched_beams': [(beam_id, mark, reason)
                            for beam_id, mark, reason in result.unmatched_beams],
        'notes': notes,
    }


def main():
    """Run the RISA beam import."""
    document = revit.doc
    if document is None or document.IsFamilyDocument:
        forms.alert('Open a Revit project before running this command.', title=COMMAND_TITLE)
        return
    options = {
        'framing': _families_of_category(document, DB.BuiltInCategory.OST_StructuralFraming),
        'tags': _families_of_category(document, DB.BuiltInCategory.OST_StructuralFramingTags),
        'regions': _region_types(document),
        'views': _plan_views(document),
    }
    if not options['framing']:
        forms.alert('No structural framing families are loaded.', title=COMMAND_TITLE)
        return

    config = script.get_config()
    dialog = ImportDialog(options, _load_defaults(config, options))
    dialog.ShowDialog()
    settings = dialog.settings
    if settings is None:
        return
    _save_defaults(config, settings)

    plan = _build_plan(document, settings, options)
    if plan is None:
        return
    view_text = ', '.join(view.Name for view in settings['views']) or 'none (parameters only)'
    message = ('Update {} beam(s) from {} spreadsheet row(s)?\n\n'
               '{} unmatched row(s) and {} unmatched beam(s) will be reported.\n'
               'Highlight views: {}\nEarlier highlights from this tool in those views are '
               'replaced.').format(len(plan['matches']), len(plan['rows']),
                                    len(plan['unmatched_rows']), len(plan['unmatched_beams']),
                                    view_text)
    if not forms.alert(message, title=COMMAND_TITLE, yes=True, no=True):
        return

    report = {'updated': [], 'type_changes': [], 'failures': [], 'warnings': [],
              'regions': [], 'regions_removed': 0, 'highlight_skips': []}
    output = script.get_output()
    try:
        _apply_changes(document, plan, settings, report)
    except Exception as error:
        output.print_md('# {}'.format(COMMAND_TITLE))
        output.print_md('**The import failed and was rolled back. No model changes were '
                        'kept.**')
        output.print_code(traceback.format_exc())
        forms.alert('The import failed and was rolled back.\n\n{}'.format(error),
                    title=COMMAND_TITLE, warn_icon=True)
        return
    _print_report(output, report, plan)


if __name__ == '__main__':
    main()
