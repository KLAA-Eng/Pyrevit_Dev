# -*- coding: utf-8 -*-
"""Match linked doors and windows to host walls and plan opening placements.

The pyRevit command converts Revit elements into plain dictionaries in the
host model's internal coordinates (decimal feet) and passes them here. Nothing
in this module imports Revit, so every rule is unit-tested outside Revit.

Data contracts
--------------
candidate (one linked door or window)::

    {'key': 123, 'label': 'Door 123', 'kind': 'door' | 'window',
     'point': (x, y),          # plan location in host coordinates
     'sill_z': 10.0,           # absolute sill elevation in host coordinates
     'level_z': 10.0,          # absolute elevation of its linked level
     'width': 3.0, 'height': 7.0,
     'reason': None,           # pre-check skip reason from the adapter
     'category': None}         # short grouping label for that reason

wall (one candidate host wall in the active model)::

    {'id': 55, 'start': (x, y), 'end': (x, y),
     'normal': (nx, ny),       # unit plan normal; wall.Orientation in Revit
     'band': (lo, hi),         # wall body offsets from the location line
     'z_min': 0.0, 'z_max': 12.0}

level::

    {'id': 7, 'elevation': 10.0}

existing (an opening already hosted by a candidate wall)::

    {'id': 99, 'wall_id': 55, 'kind': 'door' | 'window' | None,
     't0': 1.0, 't1': 4.0, 'z0': 10.0, 'z1': 17.0}

``kind`` on an existing opening is set only when it is an instance of the
opening type chosen for that kind; it drives duplicate detection.
"""

import math


EPSILON = 0.01
DUPLICATE_TOLERANCE = 0.1
DOOR = 'door'
WINDOW = 'window'

REASON_NO_WALL = 'No host wall within the search tolerance'
REASON_PAST_END = 'Opening extends past the end of host wall {wall} (may span several walls)'
REASON_VERTICAL = 'Opening extends above or below host wall {wall} (may span several walls)'
REASON_NO_LEVEL = 'No levels in the active model'
REASON_BAD_SIZE = 'Width or height is not positive after the increase'
REASON_DUPLICATE = 'Opening of the chosen type already exists here (Id {other})'
REASON_OVERLAP_EXISTING = 'Overlaps existing opening Id {other} in host wall {wall}'
REASON_OVERLAP_PLANNED = 'Overlaps the opening planned for linked element {other}'

CATEGORY_NO_WALL = 'No host wall found'
CATEGORY_PAST_END = 'Extends past a wall end (spans walls)'
CATEGORY_VERTICAL = 'Extends above or below the wall (spans walls)'
CATEGORY_NO_LEVEL = 'No level'
CATEGORY_BAD_SIZE = 'Invalid size'
CATEGORY_DUPLICATE = 'Already exists'
CATEGORY_OVERLAP = 'Overlaps another opening'


def _skip(candidate, reason, category):
    return {'candidate': candidate, 'reason': reason, 'category': category}


def _sub(a, b):
    return (a[0] - b[0], a[1] - b[1])


def _dot(a, b):
    return a[0] * b[0] + a[1] * b[1]


def wall_length(wall):
    """Return the plan length of a wall's location line."""
    dx, dy = _sub(wall['end'], wall['start'])
    return math.sqrt(dx * dx + dy * dy)


def project_onto_wall(wall, point):
    """Return ``(t, s)`` for a plan point relative to a wall location line.

    Args:
        wall: Wall dictionary (see module docstring).
        point: ``(x, y)`` plan point in the same coordinates.

    Returns:
        ``t`` is the distance along the line from ``start`` and ``s`` the
        signed offset along the wall normal. Returns None for a zero-length
        wall.
    """
    length = wall_length(wall)
    if length < 1e-9:
        return None
    direction = _sub(wall['end'], wall['start'])
    direction = (direction[0] / length, direction[1] / length)
    relative = _sub(point, wall['start'])
    return _dot(relative, direction), _dot(relative, wall['normal'])


def wall_band(location_line, thickness):
    """Return the wall body offsets ``(lo, hi)`` from its location line.

    Offsets are measured along the wall normal, which points to the
    exterior. Core-based location lines would need the compound structure;
    they use a conservative full-thickness band on each side instead.

    Args:
        location_line: Revit ``WALL_KEY_REF_PARAM`` value (0 wall centerline,
            1 core centerline, 2 finish face exterior, 3 finish face interior,
            4 core face exterior, 5 core face interior).
        thickness: Wall thickness in feet.

    Returns:
        A ``(lo, hi)`` tuple with ``lo <= hi``.
    """
    half = thickness / 2.0
    if location_line == 0:
        return (-half, half)
    if location_line == 2:
        return (-thickness, 0.0)
    if location_line == 3:
        return (0.0, thickness)
    return (-thickness, thickness)


def _band_distance(offset, band):
    """Return 0 inside the wall body, otherwise the distance to its face."""
    lo, hi = band
    if offset < lo:
        return lo - offset
    if offset > hi:
        return offset - hi
    return 0.0


def find_host_wall(walls, point, sill_z, width, height, tolerance):
    """Choose the nearest host wall for an opening and check that it fits.

    A wall qualifies when the opening centre lies along its location line,
    within its body band widened by ``tolerance``, and the opening mid-height
    lies within its vertical extent. The nearest qualifying wall wins; ties
    resolve to the lowest id so reruns are deterministic.

    Args:
        walls: Iterable of wall dictionaries.
        point: ``(x, y)`` plan centre of the opening.
        sill_z: Absolute sill elevation.
        width: Opening width along the wall.
        height: Opening height.
        tolerance: Search net added to each side of the wall body.

    Returns:
        A dict with ``status`` ``'ok'`` and ``wall_id``/``t``, or ``status``
        ``'skip'`` with ``reason`` and ``category``.
    """
    mid_z = sill_z + height / 2.0
    best = None
    for wall in walls:
        projected = project_onto_wall(wall, point)
        if projected is None:
            continue
        t, offset = projected
        length = wall_length(wall)
        if t < -EPSILON or t > length + EPSILON:
            continue
        if mid_z < wall['z_min'] - EPSILON or mid_z > wall['z_max'] + EPSILON:
            continue
        distance = _band_distance(offset, wall['band'])
        if distance > tolerance + EPSILON:
            continue
        centre = (wall['band'][0] + wall['band'][1]) / 2.0
        rank = (distance, abs(offset - centre), wall['id'])
        if best is None or rank < best[0]:
            best = (rank, wall, t)

    if best is None:
        return {'status': 'skip', 'reason': REASON_NO_WALL, 'category': CATEGORY_NO_WALL}

    wall, t = best[1], best[2]
    half = width / 2.0
    if t - half < -EPSILON or t + half > wall_length(wall) + EPSILON:
        return {'status': 'skip', 'reason': REASON_PAST_END.format(wall=wall['id']),
                'category': CATEGORY_PAST_END, 'wall_id': wall['id']}
    if sill_z < wall['z_min'] - EPSILON or sill_z + height > wall['z_max'] + EPSILON:
        return {'status': 'skip', 'reason': REASON_VERTICAL.format(wall=wall['id']),
                'category': CATEGORY_VERTICAL, 'wall_id': wall['id']}
    return {'status': 'ok', 'wall_id': wall['id'], 't': t}


def nearest_level(levels, elevation):
    """Return the level nearest ``elevation``; ties choose the lower level.

    Args:
        levels: Iterable of ``{'id', 'elevation'}`` dictionaries.
        elevation: Absolute elevation to match.

    Returns:
        The nearest level dictionary, or None when there are no levels.
    """
    best = None
    for level in levels:
        rank = (abs(level['elevation'] - elevation), level['elevation'], level['id'])
        if best is None or rank < best[0]:
            best = (rank, level)
    return best[1] if best else None


def increased_size(kind, width, height, settings):
    """Return the opening ``(width, height)`` after the configured increases.

    Width grows about the centre; height grows upward from the sill, as in
    the Dynamo graph. Returns None when either result is not positive.
    """
    if width is None or height is None:
        return None
    prefix = 'door' if kind == DOOR else 'window'
    new_width = width + settings.get(prefix + '_width_increase', 0.0)
    new_height = height + settings.get(prefix + '_height_increase', 0.0)
    if new_width <= EPSILON or new_height <= EPSILON:
        return None
    return new_width, new_height


def rectangles_overlap(first, second, epsilon=EPSILON):
    """Return True when two ``(t0, t1, z0, z1)`` wall-face rectangles overlap.

    Rectangles that only touch along an edge do not overlap.
    """
    return (first[0] < second[1] - epsilon and second[0] < first[1] - epsilon and
            first[2] < second[3] - epsilon and second[2] < first[3] - epsilon)


def is_duplicate(kind, wall_id, t, sill_z, existing, tolerance=DUPLICATE_TOLERANCE):
    """Return the existing opening that duplicates a planned one, if any.

    A duplicate is an instance of the chosen type for ``kind`` in the same
    host wall whose centre and sill are within ``tolerance``.
    """
    for item in existing:
        if item['wall_id'] != wall_id or item.get('kind') != kind:
            continue
        centre = (item['t0'] + item['t1']) / 2.0
        if abs(centre - t) <= tolerance and abs(item['z0'] - sill_z) <= tolerance:
            return item
    return None


def plan_openings(candidates, walls, levels, existing, settings):
    """Plan host-model openings for linked doors and windows.

    Located candidates are processed in a stable order (host wall, position
    along it, sill) so that when two increased openings overlap, the first is
    kept and the later one is reported, rather than the whole run failing.

    Args:
        candidates: Candidate dictionaries (see module docstring).
        walls: Host wall dictionaries.
        levels: Host level dictionaries.
        existing: Existing opening dictionaries in candidate host walls.
        settings: Normalized settings (tolerance and increases).

    Returns:
        A ``(planned, skipped)`` tuple. Each planned entry copies the
        candidate and adds ``wall_id``, ``t``, ``level_id``, ``sill_height``
        (relative to that level), ``width``, ``height``, ``rect`` and
        ``location`` ``(x, y, sill_z)``. Each skipped entry is
        ``{'candidate', 'reason', 'category'}``.
    """
    levels = list(levels)
    walls = list(walls)
    existing = list(existing)
    tolerance = settings.get('tolerance', 1.0)
    skipped = []
    located = []

    for candidate in candidates:
        if candidate.get('reason'):
            skipped.append(_skip(candidate, candidate['reason'],
                                 candidate.get('category') or candidate['reason']))
            continue
        size = increased_size(candidate['kind'], candidate.get('width'),
                              candidate.get('height'), settings)
        if size is None:
            skipped.append(_skip(candidate, REASON_BAD_SIZE, CATEGORY_BAD_SIZE))
            continue
        width, height = size
        host = find_host_wall(walls, candidate['point'], candidate['sill_z'],
                              width, height, tolerance)
        if host['status'] != 'ok':
            skipped.append(_skip(candidate, host['reason'], host['category']))
            continue
        level = nearest_level(levels, candidate['level_z'])
        if level is None:
            skipped.append(_skip(candidate, REASON_NO_LEVEL, CATEGORY_NO_LEVEL))
            continue
        entry = dict(candidate)
        entry.update({
            'wall_id': host['wall_id'],
            't': host['t'],
            'level_id': level['id'],
            'sill_height': candidate['sill_z'] - level['elevation'],
            'width': width,
            'height': height,
            'location': (candidate['point'][0], candidate['point'][1], candidate['sill_z']),
        })
        located.append(entry)

    located.sort(key=lambda item: (item['wall_id'], item['t'], item['sill_z'],
                                   str(item.get('key'))))

    planned = []
    for entry in located:
        duplicate = is_duplicate(entry['kind'], entry['wall_id'], entry['t'],
                                 entry['sill_z'], existing)
        if duplicate is not None:
            skipped.append(_skip(entry, REASON_DUPLICATE.format(other=duplicate['id']),
                                 CATEGORY_DUPLICATE))
            continue
        rect = (entry['t'] - entry['width'] / 2.0, entry['t'] + entry['width'] / 2.0,
                entry['sill_z'], entry['sill_z'] + entry['height'])
        conflict = None
        for item in existing:
            if item['wall_id'] == entry['wall_id'] and rectangles_overlap(
                    rect, (item['t0'], item['t1'], item['z0'], item['z1'])):
                conflict = REASON_OVERLAP_EXISTING.format(other=item['id'],
                                                         wall=entry['wall_id'])
                break
        if conflict is None:
            for other in planned:
                if other['wall_id'] == entry['wall_id'] and rectangles_overlap(
                        rect, other['rect']):
                    conflict = REASON_OVERLAP_PLANNED.format(other=other.get('key'))
                    break
        if conflict is not None:
            skipped.append(_skip(entry, conflict, CATEGORY_OVERLAP))
            continue
        entry['rect'] = rect
        planned.append(entry)

    return planned, skipped


def summarize_reasons(skipped):
    """Return ``[(category, count)]`` sorted by count, then category text.

    Each skipped entry is counted under its short ``category`` so the
    preview stays brief; the full reasons appear in the detailed report.
    """
    counts = {}
    for item in skipped:
        category = item.get('category') or item['reason']
        counts[category] = counts.get(category, 0) + 1
    return sorted(counts.items(), key=lambda pair: (-pair[1], pair[0]))
