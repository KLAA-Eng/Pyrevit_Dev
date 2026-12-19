# -*- coding: utf-8 -*-
"""Create and refresh the native Revit tables for Steel Weight Breakdown."""
from __future__ import unicode_literals

from collections import defaultdict

from System import Guid, String
from pyrevit import DB
from pyrevit.revit.db.query import get_name

from steel_weight.takeoff import TABLE_GROUPS, table_headers, table_rows


REFERENCE_VIEW = '051200-TD16-TYP HSS COL SPLICE'
VIEW_PREFIX = 'Steel Weight Breakdown - '
_SCHEMA_GUID = Guid('9B4A60A5-8A7B-4A27-8CC1-4DB7CA2FFE17')
_MARKER = 'member_group'
_REFERENCE_SCALE = 16
_REFERENCE_EDGES = (0.0, 1.76, 2.75, 4.15, 6.18)
_ROW_HEIGHT = 1.0 / 3
_TEXT_INSET = 0.073
_TITLE_TYPE = 'KLAA - 1/8"'
_CELL_TYPE = 'KLAA - 3/32" TYPICAL'
_LINE_STYLES = ('S-OBJ0', 'S-OBJ1', 'S-OBJ2', 'S-OBJ4')


def _table_schema():
    storage = DB.ExtensibleStorage
    schema = storage.Schema.Lookup(_SCHEMA_GUID)
    if schema is None:
        builder = storage.SchemaBuilder(_SCHEMA_GUID)
        builder.SetSchemaName('KLAASteelWeightTable')
        builder.SetReadAccessLevel(storage.AccessLevel.Public)
        builder.SetWriteAccessLevel(storage.AccessLevel.Public)
        builder.AddSimpleField(_MARKER, String)
        schema = builder.Finish()
    return schema


def _managed_by(element, schema, group):
    entity = element.GetEntity(schema)
    return entity.IsValid() and entity.Get[String](_MARKER) == group


def _marker(schema, group):
    entity = DB.ExtensibleStorage.Entity(schema)
    entity.Set[String](_MARKER, group)
    return entity


def _styles(doc):
    text_types = dict((get_name(t), t.Id)
                      for t in DB.FilteredElementCollector(doc).OfClass(DB.TextNoteType))
    default_text = doc.GetDefaultElementTypeId(DB.ElementTypeGroup.TextNoteType)
    lines = doc.Settings.Categories.get_Item(DB.BuiltInCategory.OST_Lines)
    line_styles = dict((sub.Name, sub.GetGraphicsStyle(DB.GraphicsStyleType.Projection))
                       for sub in lines.SubCategories)
    return (
        text_types.get(_TITLE_TYPE, default_text),
        text_types.get(_CELL_TYPE, default_text),
        [line_styles.get(name) for name in _LINE_STYLES],
    )


def _point_key(x, y):
    return round(x, 6), round(y, 6)


def _line_key(x1, y1, x2, y2):
    return tuple(sorted((_point_key(x1, y1), _point_key(x2, y2))))


def _legacy_table(view, group, owned):
    """Recognize the original Omaha tables before they have ownership markers."""
    if view.Scale != _REFERENCE_SCALE:
        return None
    edges = _REFERENCE_EDGES[:len(table_headers(group)) + 1]
    notes = defaultdict(list)
    lines = defaultdict(list)
    for element in owned:
        if isinstance(element, DB.TextNote):
            notes[_point_key(element.Coord.X, element.Coord.Y)].append(element)
        elif isinstance(element, DB.DetailLine):
            start = element.GeometryCurve.GetEndPoint(0)
            end = element.GeometryCurve.GetEndPoint(1)
            lines[_line_key(start.X, start.Y, end.X, end.Y)].append(element)

    bottom_edges = [key[0][1] for key in lines
                    if key[0][0] == key[1][0] == 0 and key[1][1] == 0 and key[0][1] < 0]
    if len(bottom_edges) != 1:
        return None
    row_count = int(round(-bottom_edges[0] / _ROW_HEIGHT))
    if row_count < 3 or 1 + (row_count - 1) * (len(edges) - 1) > len(notes):
        return None
    expected_lines = [_line_key(0, -i * _ROW_HEIGHT, edges[-1], -i * _ROW_HEIGHT)
                      for i in range(row_count + 1)]
    for i, x in enumerate(edges):
        top = 0 if i in (0, len(edges) - 1) else -_ROW_HEIGHT
        expected_lines.append(_line_key(x, top, x, -row_count * _ROW_HEIGHT))
    text_rows = [[_point_key(edges[-1] / 2, -_TEXT_INSET)]]
    for row in range(1, row_count):
        y = -row * _ROW_HEIGHT - _TEXT_INSET
        text_rows.append([_point_key((left + right) / 2, y)
                          for left, right in zip(edges, edges[1:])])
    expected_notes = [key for row in text_rows for key in row]
    if any(len(lines[key]) != 1 for key in expected_lines):
        return None
    if any(len(notes[key]) != 1 for key in expected_notes):
        return None
    title = notes[text_rows[0][0]][0].Text.strip()
    headers = tuple(notes[key][0].Text.strip() for key in text_rows[1])
    total_label = notes[text_rows[-1][0]][0].Text.strip()
    if title != (VIEW_PREFIX + group).upper() or headers != table_headers(group) or total_label != 'TOTAL':
        return None
    return [notes[key][0] for key in expected_notes] + [lines[key][0] for key in expected_lines]


def _existing_annotations(doc, view, schema, group):
    owned = list(DB.FilteredElementCollector(doc).OwnedByView(view.Id).WhereElementIsNotElementType())
    if _managed_by(view, schema, group):
        return [element for element in owned if _managed_by(element, schema, group)]
    legacy = _legacy_table(view, group, owned)
    if legacy is None:
        raise ValueError('The view "{}" contains an unrecognized table. Rename that view '
                         'before running Steel Weight Breakdown again.'.format(view.Name))
    return legacy


def _add_line(doc, view, x1, y1, x2, y2, style, marker):
    curve = DB.Line.CreateBound(DB.XYZ(x1, y1, 0), DB.XYZ(x2, y2, 0))
    line = doc.Create.NewDetailCurve(view, curve)
    if style is not None:
        line.LineStyle = style
    line.SetEntity(marker)


def _add_table(doc, view, rows, styles, marker):
    title_type, cell_type, line_styles = styles
    title_options = DB.TextNoteOptions(title_type)
    cell_options = DB.TextNoteOptions(cell_type)
    title_options.HorizontalAlignment = DB.HorizontalTextAlignment.Center
    cell_options.HorizontalAlignment = DB.HorizontalTextAlignment.Center
    title = DB.TextNote.Create(doc, view.Id, DB.XYZ.Zero, view.Name.upper(), title_options)
    cells = [[DB.TextNote.Create(doc, view.Id, DB.XYZ.Zero, text, cell_options) for text in row]
             for row in rows]
    doc.Regenerate()

    scale = view.Scale
    factor = scale / float(_REFERENCE_SCALE)
    inset = _TEXT_INSET * factor
    notes = [title] + [note for row in cells for note in row]
    height = max(_ROW_HEIGHT * factor, max(note.Height for note in notes) * scale + inset)
    reference_widths = [right - left for left, right in zip(_REFERENCE_EDGES, _REFERENCE_EDGES[1:])]
    widths = [max(width * factor, max(note.Width for note in column) * scale + 0.06 * factor)
              for width, column in zip(reference_widths, zip(*cells))]
    widths[-1] += max(0.0, title.Width * scale + 0.12 * factor - sum(widths))
    edges = [0.0]
    for width in widths:
        edges.append(edges[-1] + width)

    title.Coord = DB.XYZ(edges[-1] / 2, -inset, 0)
    title.SetEntity(marker)
    for i, row in enumerate(cells, 1):
        for j, note in enumerate(row):
            note.Coord = DB.XYZ((edges[j] + edges[j + 1]) / 2, -i * height - inset, 0)
            note.SetEntity(marker)

    last = len(cells) + 1
    outer, title_rule, heading_rule, grid = line_styles
    rules = {0: outer, 1: title_rule, 2: heading_rule, last - 1: heading_rule, last: outer}
    for i in range(last + 1):
        y = -i * height
        _add_line(doc, view, 0, y, edges[-1], y, rules.get(i, grid), marker)
    for i, x in enumerate(edges):
        outside = i in (0, len(edges) - 1)
        _add_line(doc, view, x, 0 if outside else -height, x, -last * height,
                  outer if outside else grid, marker)


def write_drafting_tables(doc, summaries):
    """Create the three views, or refresh their tables in one transaction."""
    views = dict((view.Name.lower(), view) for view in DB.FilteredElementCollector(doc).OfClass(DB.View))
    reference = views.get(REFERENCE_VIEW.lower())
    if not isinstance(reference, DB.ViewDrafting) or reference.IsTemplate:
        reference = None
    if reference is None:
        view_type_id = next((t.Id for t in DB.FilteredElementCollector(doc).OfClass(DB.ViewFamilyType)
                             if t.ViewFamily == DB.ViewFamily.Drafting), None)
        if view_type_id is None:
            raise ValueError('The project has no drafting view type.')
    else:
        view_type_id = reference.GetTypeId()

    styles = _styles(doc)
    schema = _table_schema()
    updated = []
    transaction = DB.Transaction(doc, 'Create or refresh steel weight drafting tables')
    transaction.Start()
    try:
        for group in TABLE_GROUPS:
            name = VIEW_PREFIX + group
            view = views.get(name.lower())
            marker = _marker(schema, group)
            if view is None:
                view = DB.ViewDrafting.Create(doc, view_type_id)
                view.Name = name
                if reference is not None:
                    view.Scale = reference.Scale
            else:
                if not isinstance(view, DB.ViewDrafting) or view.IsTemplate:
                    raise ValueError('The existing view "{}" is not a drafting view.'.format(name))
                for element in _existing_annotations(doc, view, schema, group):
                    if len(list(doc.Delete(element.Id))) != 1:
                        raise ValueError('Refreshing "{}" would remove a dependent element.'.format(name))
            _add_table(doc, view, table_rows(group, summaries), styles, marker)
            view.SetEntity(marker)
            updated.append(view)
        if transaction.Commit() != DB.TransactionStatus.Committed:
            raise ValueError('Revit did not commit the steel weight drafting tables.')
    except Exception:
        if transaction.HasStarted():
            transaction.RollBack()
        raise
    return updated
