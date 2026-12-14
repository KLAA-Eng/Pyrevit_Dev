# -*- coding: utf-8 -*-
from __future__ import print_function

__title__ = "Add Openings from Link"
__version__ = "v0.0"

# ╦╔╦╗╔═╗╔═╗╦═╗╔╦╗╔═╗
# ║║║║╠═╝║ ║╠╦╝ ║ ╚═╗
# ╩╩ ╩╩  ╚═╝╩╚═ ╩ ╚═╝
#==================================================
import traceback

from Autodesk.Revit.Exceptions import OperationCanceledException
from Autodesk.Revit.UI.Selection import ISelectionFilter, ObjectType
from pyrevit import DB, forms, revit, script
from rpw.ui.forms import Button, CheckBox, ComboBox, FlexForm, Label, Separator, TextBox

from GUI.SelectFromDict import select_from_dict
from linked_openings.planning import (
    DOOR,
    WINDOW,
    plan_openings,
    project_onto_wall,
    summarize_reasons,
    wall_band,
)
from linked_openings.settings import (
    DEFAULT_SETTINGS,
    SCOPE_ALL,
    SCOPES,
    SILL_PARAMETER,
    SOURCE_PARAMETERS,
    TARGET_PARAMETERS,
    format_feet,
    normalize_settings,
    settings_for_storage,
)


# ╦  ╦╔═╗╦═╗╦╔═╗╔╗ ╦  ╔═╗╔═╗
# ╚╗╔╝╠═╣╠╦╝║╠═╣╠╩╗║  ║╣ ╚═╗
#  ╚╝ ╩ ╩╩╚═╩╩ ╩╚═╝╩═╝╚═╝╚═╝
#==================================================
COMMAND_TITLE = 'Add Openings from Link'
NONE_LOADED = '<no types loaded>'
KIND_LABELS = {DOOR: 'Door', WINDOW: 'Window'}
KIND_CATEGORIES = {
    DOOR: DB.BuiltInCategory.OST_Doors,
    WINDOW: DB.BuiltInCategory.OST_Windows,
}
SOURCE_BUILTINS = {
    'width': ('DOOR_WIDTH', 'WINDOW_WIDTH', 'FAMILY_WIDTH_PARAM'),
    'height': ('DOOR_HEIGHT', 'WINDOW_HEIGHT', 'FAMILY_HEIGHT_PARAM'),
}
CATEGORY_CURTAIN = 'Curtain wall (unsupported)'
CATEGORY_UNREADABLE = 'Linked element data missing'
CATEGORY_NOT_WALL_HOSTED = 'Not hosted in a linked wall'
CATEGORY_NESTED = 'Nested component'


# ╦ ╦╔═╗╦  ╔═╗╔═╗╦═╗╔═╗
# ╠═╣║╣ ║  ╠═╝║╣ ╠╦╝╚═╗
# ╩ ╩╚═╝╩═╝╩  ╚═╝╩╚═╚═╝
#==================================================
def _stop(message):
    forms.alert(message, title=COMMAND_TITLE, warn_icon=True)
    script.exit()


def _id_value(element_id):
    """Return an ElementId integer across Revit 2024-2026+."""
    # COMPAT: ElementId.IntegerValue is removed in Revit 2026; Value exists from 2024.
    if element_id is None:
        return None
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
        return getattr(element, 'Name', '') or ''


def _symbol_label(symbol):
    return u'{}:{}'.format(symbol.FamilyName, _element_name(symbol))


def _level_elevation(level):
    """Return a level elevation measured from the internal origin."""
    # ProjectElevation ignores the Elevation Base setting, so link and host
    # elevations compare correctly even when project base points differ.
    try:
        return level.ProjectElevation
    except Exception:
        return level.Elevation


def _double_parameter(element, names, builtins=()):
    """Return the first positive double value among named/built-in parameters."""
    if element is None:
        return None
    parameters = []
    for name in names:
        parameters.append(element.LookupParameter(name))
    for builtin_name in builtins:
        builtin = getattr(DB.BuiltInParameter, builtin_name, None)
        if builtin is not None:
            parameters.append(element.get_Parameter(builtin))
    for parameter in parameters:
        if parameter is None or not parameter.HasValue:
            continue
        if parameter.StorageType != DB.StorageType.Double:
            continue
        return parameter.AsDouble()
    return None


def _instance_or_type_value(instance, names, builtins=()):
    """Read an instance parameter first, then its type (Rhythm parity)."""
    value = _double_parameter(instance, names)
    if value is None:
        value = _double_parameter(instance.Symbol, names)
    if value is None:
        value = _double_parameter(instance, (), builtins)
    if value is None:
        value = _double_parameter(instance.Symbol, (), builtins)
    if value is not None and value <= 0:
        return None
    return value


def _sill_height(instance):
    parameter = instance.get_Parameter(DB.BuiltInParameter.INSTANCE_SILL_HEIGHT_PARAM)
    if parameter is None or not parameter.HasValue:
        parameter = instance.LookupParameter(SILL_PARAMETER)
    if parameter is None or not parameter.HasValue:
        return None
    return parameter.AsDouble()


def _writable_double(instance, names, builtin=None):
    """Return the first writable double instance parameter by name or builtin."""
    candidates = []
    for name in names:
        candidates.append(instance.LookupParameter(name))
    if builtin is not None:
        candidates.append(instance.get_Parameter(builtin))
    for parameter in candidates:
        if parameter is not None and not parameter.IsReadOnly and \
                parameter.StorageType == DB.StorageType.Double:
            return parameter
    return None


def _is_curtain(wall):
    try:
        if wall.WallType.Kind == DB.WallKind.Curtain:
            return True
    except Exception:
        pass
    return getattr(wall, 'CurtainGrid', None) is not None


# ╔═╗╔═╗╔╦╗╦ ╦╔═╗
# ╚═╗║╣  ║ ║ ║╠═╝
# ╚═╝╚═╝ ╩ ╚═╝╩
#==================================================
def _select_link(document, config):
    links = []
    unloaded = 0
    for link in DB.FilteredElementCollector(document).OfClass(DB.RevitLinkInstance):
        if link.GetLinkDocument() is None:
            unloaded += 1
        else:
            links.append(link)
    if not links:
        _stop('No loaded Revit links were found ({} unloaded). Load the architectural '
              'link and run again.'.format(unloaded))
    if len(links) == 1:
        return links[0]

    options = {}
    for link in links:
        options[u'{} [Id {}]'.format(link.Name, _id_value(link.Id))] = link
    last = config.get_option('link_name', '')
    initial = []
    for label in options:
        if options[label].Name == last:
            initial.append(label)
    selected = select_from_dict(options, title=COMMAND_TITLE,
                                label='Select the architectural link:',
                                button_name='Use Link', version='DevSandbox Prototype',
                                SelectMultiple=False, initial_checked_names=initial)
    if not selected:
        script.exit()
    return selected[0]


def _opening_types(document, kind):
    types = {}
    collector = DB.FilteredElementCollector(document).OfCategory(
        KIND_CATEGORIES[kind]).OfClass(DB.FamilySymbol)
    for symbol in collector:
        types[_symbol_label(symbol)] = symbol
    return types


def _stored_settings(config):
    raw = {}
    for key in DEFAULT_SETTINGS:
        value = config.get_option(key, None)
        if value is not None:
            raw[key] = value
    settings, _ = normalize_settings(raw)
    return settings


def _ask_settings(settings, door_types, window_types):
    """Show the single settings dialog until values validate or it is closed."""
    while True:
        door_options = sorted(door_types) or [NONE_LOADED]
        window_options = sorted(window_types) or [NONE_LOADED]
        door_default = settings['door_type'] if settings['door_type'] in door_options else None
        window_default = settings['window_type'] if settings['window_type'] in window_options \
            else None
        components = [
            Label('Door opening type:'),
            ComboBox('door_type', door_options, default=door_default),
            CheckBox('place_doors', 'Place door openings', default=settings['place_doors']),
            Label('Window opening type:'),
            ComboBox('window_type', window_options, default=window_default),
            CheckBox('place_windows', 'Place window openings',
                     default=settings['place_windows']),
            Separator(),
            Label('Search tolerance from wall faces (ft):'),
            TextBox('tolerance', format_feet(settings['tolerance'])),
            Label('Door width increase (ft):'),
            TextBox('door_width_increase', format_feet(settings['door_width_increase'])),
            Label('Door height increase (ft):'),
            TextBox('door_height_increase', format_feet(settings['door_height_increase'])),
            Label('Window width increase (ft):'),
            TextBox('window_width_increase', format_feet(settings['window_width_increase'])),
            Label('Window height increase (ft):'),
            TextBox('window_height_increase', format_feet(settings['window_height_increase'])),
            Separator(),
            Label('Linked doors and windows to process:'),
            ComboBox('scope', list(SCOPES), default=settings['scope'], sort=False),
            Button('Preview'),
        ]
        form = FlexForm(COMMAND_TITLE, components)
        form.show()
        if not form.values:
            return None
        settings, errors = normalize_settings(form.values)
        if settings['place_doors'] and settings['door_type'] not in door_types:
            errors.append('Load a door opening family or clear "Place door openings".')
        if settings['place_windows'] and settings['window_type'] not in window_types:
            errors.append('Load a window opening family or clear "Place window openings".')
        if not errors:
            return settings
        forms.alert('\n'.join(errors), title=COMMAND_TITLE, warn_icon=True)


def _save_settings(config, settings, link):
    for key, value in settings_for_storage(settings).items():
        setattr(config, key, value)
    config.link_name = link.Name
    script.save_config()


class LinkedWallFilter(ISelectionFilter):
    """Allow only walls inside one chosen Revit link instance."""

    def __init__(self, link):
        self.link_id = _id_value(link.Id)
        self.link_document = link.GetLinkDocument()

    def AllowElement(self, element):
        return _id_value(element.Id) == self.link_id

    def AllowReference(self, reference, position):
        if _id_value(reference.ElementId) != self.link_id:
            return False
        linked = self.link_document.GetElement(reference.LinkedElementId)
        return isinstance(linked, DB.Wall)


def _pick_linked_walls(link):
    try:
        references = revit.uidoc.Selection.PickObjects(
            ObjectType.LinkedElement, LinkedWallFilter(link),
            'Select architectural walls in the link, then click Finish')
    except OperationCanceledException:
        script.exit()
    link_document = link.GetLinkDocument()
    walls = {}
    for reference in references:
        wall = link_document.GetElement(reference.LinkedElementId)
        if isinstance(wall, DB.Wall):
            walls[_id_value(wall.Id)] = wall
    if not walls:
        _stop('No linked walls were selected.')
    return walls


# ╔═╗╔═╗╦  ╦  ╔═╗╔═╗╔╦╗
# ║  ║ ║║  ║  ║╣ ║   ║
# ╚═╝╚═╝╩═╝╩═╝╚═╝╚═╝ ╩
#==================================================
def _linked_candidates(link, settings, picked_walls):
    """Convert linked doors/windows into host-coordinate candidate dicts."""
    link_document = link.GetLinkDocument()
    transform = link.GetTotalTransform()
    candidates = []
    for kind in (DOOR, WINDOW):
        if not settings['place_' + kind + 's']:
            continue
        collector = DB.FilteredElementCollector(link_document).OfCategory(
            KIND_CATEGORIES[kind]).WhereElementIsNotElementType()
        for instance in collector:
            if not isinstance(instance, DB.FamilyInstance):
                continue
            host = instance.Host
            host_id = _id_value(host.Id) if host is not None else None
            if picked_walls is not None and host_id not in picked_walls:
                continue
            candidates.append(_candidate(instance, kind, host, transform))
    return candidates


def _candidate(instance, kind, host, transform):
    candidate = {
        'key': _id_value(instance.Id),
        'label': u'{} {}'.format(KIND_LABELS[kind], _symbol_label(instance.Symbol)),
        'kind': kind, 'reason': None, 'category': None,
    }

    def skip(reason, category):
        candidate['reason'] = reason
        candidate['category'] = category
        return candidate

    if instance.SuperComponent is not None:
        return skip('Nested inside another family; not placed', CATEGORY_NESTED)
    if not isinstance(host, DB.Wall):
        return skip('Not hosted in a linked wall', CATEGORY_NOT_WALL_HOSTED)
    if _is_curtain(host):
        return skip('Hosted in curtain wall {}; curtain walls are not supported'.format(
            _id_value(host.Id)), CATEGORY_CURTAIN)
    location = getattr(instance, 'Location', None)
    if not isinstance(location, DB.LocationPoint):
        return skip('Linked element has no location point', CATEGORY_UNREADABLE)
    level = instance.Document.GetElement(instance.LevelId)
    if not isinstance(level, DB.Level):
        return skip('Linked element has no level', CATEGORY_UNREADABLE)
    width = _instance_or_type_value(instance, SOURCE_PARAMETERS['width'],
                                    SOURCE_BUILTINS['width'])
    height = _instance_or_type_value(instance, SOURCE_PARAMETERS['height'],
                                     SOURCE_BUILTINS['height'])
    if width is None or height is None:
        return skip('Linked element has no positive Width/Height parameter',
                    CATEGORY_UNREADABLE)
    sill = _sill_height(instance)
    if sill is None:
        sill = 0.0 if kind == DOOR else None
    if sill is None:
        return skip('Linked window has no Sill Height parameter', CATEGORY_UNREADABLE)

    point = location.Point
    level_z = _level_elevation(level)
    # The full link transform maps link internal coordinates to host internal
    # coordinates, so differing base points or internal origins cancel out.
    plan = transform.OfPoint(DB.XYZ(point.X, point.Y, level_z))
    sill_point = transform.OfPoint(DB.XYZ(point.X, point.Y, level_z + sill))
    candidate.update({
        'point': (plan.X, plan.Y), 'level_z': plan.Z, 'sill_z': sill_point.Z,
        'width': width, 'height': height,
    })
    return candidate


def _host_walls(document):
    walls = []
    elements = {}
    ignored_curved = 0
    for wall in DB.FilteredElementCollector(document).OfClass(DB.Wall):
        if _is_curtain(wall):
            continue
        try:
            if wall.WallType.Kind == DB.WallKind.Stacked:
                continue
        except Exception:
            continue
        location = getattr(wall, 'Location', None)
        curve = getattr(location, 'Curve', None)
        if not isinstance(curve, DB.Line):
            if curve is not None:
                ignored_curved += 1
            continue
        box = wall.get_BoundingBox(None)
        if box is None:
            continue
        key_ref = wall.get_Parameter(DB.BuiltInParameter.WALL_KEY_REF_PARAM)
        location_line = key_ref.AsInteger() if key_ref is not None else 0
        start, end = curve.GetEndPoint(0), curve.GetEndPoint(1)
        normal = wall.Orientation
        length = (normal.X ** 2 + normal.Y ** 2) ** 0.5 or 1.0
        wall_id = _id_value(wall.Id)
        walls.append({
            'id': wall_id, 'start': (start.X, start.Y), 'end': (end.X, end.Y),
            'normal': (normal.X / length, normal.Y / length),
            'band': wall_band(location_line, wall.Width),
            'z_min': box.Min.Z, 'z_max': box.Max.Z,
        })
        elements[wall_id] = wall
    return walls, elements, ignored_curved


def _host_levels(document):
    levels = []
    elements = {}
    for level in DB.FilteredElementCollector(document).OfClass(DB.Level):
        level_id = _id_value(level.Id)
        levels.append({'id': level_id, 'elevation': _level_elevation(level)})
        elements[level_id] = level
    return levels, elements


def _existing_openings(document, walls, chosen_symbols):
    """Describe doors/windows already hosted by candidate host walls."""
    by_id = {}
    for wall in walls:
        by_id[wall['id']] = wall
    chosen = {}
    for kind, symbol in chosen_symbols.items():
        if symbol is not None:
            chosen[_id_value(symbol.Id)] = kind
    existing = []
    for kind in (DOOR, WINDOW):
        collector = DB.FilteredElementCollector(document).OfCategory(
            KIND_CATEGORIES[kind]).WhereElementIsNotElementType()
        for instance in collector:
            if not isinstance(instance, DB.FamilyInstance) or instance.Host is None:
                continue
            wall = by_id.get(_id_value(instance.Host.Id))
            location = getattr(instance, 'Location', None)
            if wall is None or not isinstance(location, DB.LocationPoint):
                continue
            item = _existing_rect(instance, wall, location.Point, kind)
            if item is not None:
                item['kind'] = chosen.get(_id_value(instance.Symbol.Id))
                existing.append(item)
    return existing


def _existing_rect(instance, wall, point, kind):
    projected = project_onto_wall(wall, (point.X, point.Y))
    if projected is None:
        return None
    t = projected[0]
    names = TARGET_PARAMETERS[kind]
    width = _instance_or_type_value(instance, names['width'], SOURCE_BUILTINS['width'])
    height = _instance_or_type_value(instance, names['height'], SOURCE_BUILTINS['height'])
    level = instance.Document.GetElement(instance.LevelId)
    sill = _sill_height(instance)
    box = instance.get_BoundingBox(None)
    if isinstance(level, DB.Level) and sill is not None:
        z0 = _level_elevation(level) + sill
    elif box is not None:
        z0 = box.Min.Z
    else:
        return None
    if width is None or height is None:
        if box is None:
            return None
        # Fall back to the bounding box projected onto the wall line.
        offsets = []
        for x in (box.Min.X, box.Max.X):
            for y in (box.Min.Y, box.Max.Y):
                offsets.append(project_onto_wall(wall, (x, y))[0])
        return {'id': _id_value(instance.Id), 'wall_id': wall['id'],
                't0': min(offsets), 't1': max(offsets), 'z0': z0, 'z1': box.Max.Z}
    return {'id': _id_value(instance.Id), 'wall_id': wall['id'],
            't0': t - width / 2.0, 't1': t + width / 2.0, 'z0': z0, 'z1': z0 + height}


# ╔═╗╦  ╔═╗╔═╗╔═╗
# ╠═╝║  ╠═╣║  ║╣
# ╩  ╩═╝╩ ╩╚═╝╚═╝
#==================================================
def _place(document, planned, symbols, wall_elements, level_elements):
    """Place planned openings in one transaction; return (placed, failed)."""
    placed = []
    failed = []
    transaction = DB.Transaction(document, COMMAND_TITLE)
    transaction.Start()
    try:
        for symbol in symbols.values():
            if symbol is not None and not symbol.IsActive:
                symbol.Activate()
        document.Regenerate()
        for entry in planned:
            new_id, error = _place_one(document, entry, symbols[entry['kind']],
                                       wall_elements[entry['wall_id']],
                                       level_elements[entry['level_id']])
            if error:
                failed.append({'candidate': entry, 'reason': error})
            else:
                entry['new_id'] = new_id
                placed.append(entry)
        if not placed:
            transaction.RollBack()
            return placed, failed
        if transaction.Commit() != DB.TransactionStatus.Committed:
            raise Exception('Revit did not commit the transaction.')
    except Exception:
        if transaction.HasStarted() and not transaction.HasEnded():
            transaction.RollBack()
        raise
    return placed, failed


def _place_one(document, entry, symbol, wall, level):
    """Place one opening in a subtransaction; return ``(ElementId, error)``."""
    sub = DB.SubTransaction(document)
    sub.Start()
    try:
        x, y, z = entry['location']
        instance = document.Create.NewFamilyInstance(
            DB.XYZ(x, y, z), symbol, wall, level, DB.Structure.StructuralType.NonStructural)
        names = TARGET_PARAMETERS[entry['kind']]
        width = _writable_double(instance, names['width'])
        height = _writable_double(instance, names['height'])
        sill = _writable_double(instance, (SILL_PARAMETER,),
                                DB.BuiltInParameter.INSTANCE_SILL_HEIGHT_PARAM)
        missing = []
        for parameter_label, parameter in (('width', width), ('height', height),
                                           ('sill height', sill)):
            if parameter is None:
                missing.append(parameter_label)
        if missing:
            sub.RollBack()
            return None, 'Opening type has no writable instance {} parameter'.format(
                ', '.join(missing))
        width.Set(entry['width'])
        height.Set(entry['height'])
        sill.Set(entry['sill_height'])
        sub.Commit()
        return instance.Id, None
    except Exception as error:
        if sub.HasStarted() and not sub.HasEnded():
            sub.RollBack()
        return None, 'Revit could not place the opening: {}'.format(error)


# ╦═╗╔═╗╔═╗╔═╗╦═╗╔╦╗
# ╠╦╝║╣ ╠═╝║ ║╠╦╝ ║
# ╩╚═╚═╝╩  ╚═╝╩╚═ ╩
#==================================================
def _preview_message(planned, skipped, notes, settings):
    counts = {DOOR: 0, WINDOW: 0}
    for entry in planned:
        counts[entry['kind']] += 1
    if planned:
        lines = ['Ready to place {} opening(s): {} door, {} window.'.format(
            len(planned), counts[DOOR], counts[WINDOW])]
    else:
        lines = ['No openings can be placed; the model will not change.']
    if settings['place_doors']:
        lines.append(u'Door type: {}'.format(settings['door_type']))
    if settings['place_windows']:
        lines.append(u'Window type: {}'.format(settings['window_type']))
    if skipped:
        lines.append('')
        lines.append('{} linked element(s) will be skipped:'.format(len(skipped)))
        for category, count in summarize_reasons(skipped):
            lines.append(u'  {} x {}'.format(count, category))
    for note in notes:
        lines.append('')
        lines.append(note)
    return '\n'.join(lines)


def _report(link, settings, placed, skipped, failed, notes, wall_elements, level_elements,
            committed):
    output = script.get_output()
    output.set_title(COMMAND_TITLE)
    output.print_md(u'# {}'.format(COMMAND_TITLE))
    output.print_md(u'Link: **{}**. Search tolerance {} ft.'.format(
        link.Name, format_feet(settings['tolerance'])))
    if committed:
        output.print_md('Placed **{}**, skipped **{}**, failed **{}**.'.format(
            len(placed), len(skipped), len(failed)))
    else:
        output.print_md('No openings were placed; the model is unchanged.')
    for note in notes:
        output.print_md(u'- {}'.format(note))

    if placed:
        rows = []
        for entry in placed:
            level = level_elements.get(entry['level_id'])
            rows.append([output.linkify(entry['new_id']), KIND_LABELS[entry['kind']],
                         entry['key'], output.linkify(wall_elements[entry['wall_id']].Id),
                         _element_name(level) if level else '',
                         format_feet(entry['width']), format_feet(entry['height']),
                         format_feet(entry['sill_height'])])
        output.print_table(rows, title='Placed openings',
                           columns=['Opening', 'Kind', 'Link element Id', 'Host wall',
                                    'Level', 'Width (ft)', 'Height (ft)', 'Sill (ft)'])
    problems = []
    for item in failed:
        problems.append(['Failed', item['candidate']['key'], item['candidate']['label'],
                         item['reason']])
    for item in skipped:
        problems.append(['Skipped', item['candidate']['key'], item['candidate']['label'],
                         item['reason']])
    if problems:
        output.print_table(problems, title='Linked elements not placed',
                           columns=['Result', 'Link element Id', 'Element', 'Reason'])


# ╔╦╗╔═╗╦╔╗╔
# ║║║╠═╣║║║║
# ╩ ╩╩ ╩╩╝╚╝
#==================================================
def main():
    """Place structural openings for doors and windows in a linked model."""
    document = revit.doc
    if document.IsFamilyDocument:
        _stop('Open a project model; this command does not run in the Family Editor.')

    config = script.get_config()
    link = _select_link(document, config)
    door_types = _opening_types(document, DOOR)
    window_types = _opening_types(document, WINDOW)
    settings = _ask_settings(_stored_settings(config), door_types, window_types)
    if settings is None:
        return
    _save_settings(config, settings, link)

    notes = []
    picked = None
    if settings['scope'] != SCOPE_ALL:
        picked = _pick_linked_walls(link)
        for wall_id, wall in sorted(picked.items()):
            if _is_curtain(wall):
                notes.append('Linked wall {} is a curtain wall; curtain walls are not '
                             'supported.'.format(wall_id))

    candidates = _linked_candidates(link, settings, picked)
    if not candidates:
        _stop('\n\n'.join(['No linked doors or windows were found in the selected '
                            'scope.'] + notes))

    walls, wall_elements, ignored_curved = _host_walls(document)
    if ignored_curved:
        notes.append('{} curved host wall(s) were ignored; curved walls are not '
                     'supported.'.format(ignored_curved))
    levels, level_elements = _host_levels(document)
    symbols = {
        DOOR: door_types.get(settings['door_type']) if settings['place_doors'] else None,
        WINDOW: window_types.get(settings['window_type']) if settings['place_windows'] else None,
    }
    existing = _existing_openings(document, walls, symbols)
    planned, skipped = plan_openings(candidates, walls, levels, existing, settings)

    message = _preview_message(planned, skipped, notes, settings)
    if not planned:
        forms.alert(message, title=COMMAND_TITLE, warn_icon=True)
        _report(link, settings, [], skipped, [], notes, wall_elements, level_elements, False)
        return
    if not forms.alert(message + '\n\nPlace these openings now?', title=COMMAND_TITLE,
                       yes=True, no=True):
        return

    placed, failed = _place(document, planned, symbols, wall_elements, level_elements)
    _report(link, settings, placed, skipped, failed, notes, wall_elements, level_elements,
            bool(placed))


if __name__ == '__main__':
    try:
        main()
    except SystemExit:
        raise
    except Exception:
        script.get_output().print_md('```\n{}\n```'.format(traceback.format_exc()))
        forms.alert('The command stopped because of an unexpected error. No partial '
                    'changes were kept. See the output window for details.',
                    title=COMMAND_TITLE, warn_icon=True)
