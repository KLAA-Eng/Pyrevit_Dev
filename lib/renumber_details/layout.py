# -*- coding: utf-8 -*-
"""Order detail viewports on a sheet per the KL&A graphics standard.

The KL&A reading order starts at the lower-right detail and reads up each
column, moving right to left across the sheet. When a wide detail spans more
than one column, those columns form one *band* and the band is read row by
row from the bottom, right to left within each row. A single column is the
one-column case of the same rule. This reproduces the Dynamo graph's results
for standard sheets, including a double-wide detail in the bottom row, and
also orders the double-wide-above-double-column arrangement that the Dynamo
whitepaper lists as a known failure.

All coordinates are sheet coordinates in feet (Revit internal units), with Y
increasing upward. The module has no Revit dependency.
"""

INCH = 1.0 / 12.0

# Viewport outlines that overlap by more than this in both axes cannot both be
# true detail cells; one outline is oversized (whitepaper failure 2).
OUTLINE_OVERLAP_TOLERANCE = INCH / 4.0

# Bottom edges within this distance are always one row. The Dynamo graph used
# the same one-inch allowance to collect its bottom row.
ROW_ABSOLUTE_TOLERANCE = INCH

# Bottom offsets up to this fraction of the shorter detail height are the
# same row; offsets inside the warning window are reported as ambiguous.
ROW_SAME_RATIO = 0.5
ROW_WARN_LOW_RATIO = 0.25
ROW_WARN_HIGH_RATIO = 0.75

# X overlap, as a fraction of the narrower detail, that links two details into
# one band (a wide detail spanning a column). Overlaps above the warning ratio
# but below the link ratio are reported as ambiguous column alignment.
BAND_LINK_RATIO = 0.25
BAND_WARN_RATIO = 0.05

# A band this many columns wide is unusual enough to ask the user to review it.
WIDE_BAND_COLUMNS = 3

# Two outline areas within this ratio are treated as equally suspect.
SIMILAR_AREA_RATIO = 1.1


class ViewportBox(object):
    """One placed viewport reduced to plain sheet rectangles.

    Args:
        key: Hashable identifier returned in the ordered result.
        box: Viewport outline `(min_x, min_y, max_x, max_y)` on the sheet.
        label: Optional title outline `(min_x, min_y, max_x, max_y)`.
        name: Optional display text used in warnings.
    """

    def __init__(self, key, box, label=None, name=None):
        self.key = key
        self.box = _normalize(box)
        self.label = _normalize(label) if label is not None else None
        self.name = name if name else u'{}'.format(key)


class LayoutResult(object):
    """Result of ordering one sheet.

    Attributes:
        order: Keys in final detail-number order.
        warnings: Human-readable ambiguity messages; empty when clean.
        bands: Nested lists `bands[band][row] -> [keys]` in reading order.
    """

    def __init__(self, order, warnings, bands):
        self.order = order
        self.warnings = warnings
        self.bands = bands

    @property
    def is_ambiguous(self):
        """Return True when the user should review the proposed order."""
        return bool(self.warnings)


class _Cell(object):
    """Working values derived from one ViewportBox."""

    def __init__(self, item):
        self.item = item
        self.key = item.key
        self.name = item.name
        self.oversized = False
        self.x_min = item.box[0]
        self.x_max = item.box[2]
        self.row_y = item.box[1]
        self.ref_height = item.box[3] - item.box[1]

    @property
    def center_x(self):
        return (self.x_min + self.x_max) / 2.0

    @property
    def width(self):
        return self.x_max - self.x_min


def _normalize(rect):
    """Return `rect` with min and max coordinates in the documented order."""
    x1, y1, x2, y2 = [float(value) for value in rect]
    return (min(x1, x2), min(y1, y2), max(x1, x2), max(y1, y2))


def _overlap(a_min, a_max, b_min, b_max):
    """Return the length shared by two 1D intervals, or 0 when disjoint."""
    return max(0.0, min(a_max, b_max) - max(a_min, b_min))


def _area(rect):
    return (rect[2] - rect[0]) * (rect[3] - rect[1])


def _median(values):
    ordered = sorted(values)
    if not ordered:
        return 0.0
    middle = len(ordered) // 2
    if len(ordered) % 2:
        return ordered[middle]
    return (ordered[middle - 1] + ordered[middle]) / 2.0


def _flag_oversized(cells, warnings):
    """Mark cells whose outlines overlap a neighbor and record a warning.

    The larger outline of an overlapping pair is the likely oversized one; a
    pair of near-equal areas marks both, because neither can be trusted.
    """
    for index, first in enumerate(cells):
        for second in cells[index + 1:]:
            a_box = first.item.box
            b_box = second.item.box
            shared_x = _overlap(a_box[0], a_box[2], b_box[0], b_box[2])
            shared_y = _overlap(a_box[1], a_box[3], b_box[1], b_box[3])
            if (shared_x <= OUTLINE_OVERLAP_TOLERANCE
                    or shared_y <= OUTLINE_OVERLAP_TOLERANCE):
                continue
            a_area = _area(a_box)
            b_area = _area(b_box)
            small = max(min(a_area, b_area), 1e-12)
            if max(a_area, b_area) / small < SIMILAR_AREA_RATIO:
                first.oversized = True
                second.oversized = True
            elif a_area > b_area:
                first.oversized = True
            else:
                second.oversized = True
            warnings.append(
                u'Viewport outlines of "{}" and "{}" overlap; an outline is '
                u'larger than its detail (crop or stray elements).'.format(
                    first.name, second.name))


def _prepare_cells(items, warnings):
    """Build working cells, choosing robust row keys and column extents.

    Title outlines are preferred for row keys because KL&A titles align along
    each row even when detail outlines differ in height. An oversized outline
    falls back to its title's X extent so it stays in its own column.
    """
    cells = [_Cell(item) for item in items]
    _flag_oversized(cells, warnings)

    use_labels = all(item.label is not None for item in items)
    if not use_labels and any(item.label is not None for item in items):
        warnings.append(
            u'Some viewport titles could not be measured; rows were matched '
            u'by viewport outline bottoms instead of title lines.')

    normal_heights = [cell.ref_height for cell in cells if not cell.oversized]
    typical_height = _median(normal_heights)

    for cell in cells:
        label = cell.item.label
        if use_labels:
            cell.row_y = label[1]
        if cell.oversized:
            if typical_height > 0:
                cell.ref_height = typical_height
            if label is not None:
                cell.x_min = label[0]
                cell.x_max = label[2]
            else:
                warnings.append(
                    u'"{}" has an oversized outline and no title to locate '
                    u'it; its position may be wrong.'.format(cell.name))
    return cells


class _UnionFind(object):
    def __init__(self, size):
        self.parent = list(range(size))

    def find(self, index):
        while self.parent[index] != index:
            self.parent[index] = self.parent[self.parent[index]]
            index = self.parent[index]
        return index

    def union(self, first, second):
        root_a = self.find(first)
        root_b = self.find(second)
        if root_a != root_b:
            self.parent[root_b] = root_a


def _group_bands(cells, warnings):
    """Group cells into column bands linked by shared X extent.

    Returns:
        A list of bands, each a list of cells, ordered right to left.
    """
    links = _UnionFind(len(cells))
    for index, first in enumerate(cells):
        for other_index in range(index + 1, len(cells)):
            second = cells[other_index]
            shared = _overlap(first.x_min, first.x_max,
                              second.x_min, second.x_max)
            narrower = max(min(first.width, second.width), 1e-9)
            ratio = shared / narrower
            if ratio > BAND_LINK_RATIO:
                links.union(index, other_index)
            elif (ratio > BAND_WARN_RATIO
                  and shared > OUTLINE_OVERLAP_TOLERANCE):
                warnings.append(
                    u'"{}" and "{}" partly share a column ({:.0%} overlap); '
                    u'they were treated as separate columns.'.format(
                        first.name, second.name, ratio))

    grouped = {}
    for index, cell in enumerate(cells):
        grouped.setdefault(links.find(index), []).append(cell)
    bands = list(grouped.values())
    # INVARIANT: Bands read right to left. The left edge breaks ties so the
    # result never depends on dictionary ordering.
    bands.sort(key=lambda band: (-max(c.x_max for c in band),
                                 -min(c.x_min for c in band)))
    return bands


def _group_rows(band, warnings):
    """Split one band into rows, ordered bottom to top, right to left."""
    ordered = sorted(band, key=lambda cell: (cell.row_y, -cell.center_x))
    rows = []
    current = None
    base_y = 0.0
    row_height = 0.0
    for cell in ordered:
        if current is None:
            current = [cell]
            base_y = cell.row_y
            row_height = cell.ref_height
            continue
        offset = cell.row_y - base_y
        shorter = min(row_height, cell.ref_height)
        same_tolerance = max(ROW_ABSOLUTE_TOLERANCE, ROW_SAME_RATIO * shorter)
        if shorter > 0 and offset > ROW_ABSOLUTE_TOLERANCE:
            ratio = offset / shorter
            if ROW_WARN_LOW_RATIO < ratio < ROW_WARN_HIGH_RATIO:
                warnings.append(
                    u'"{}" is not clearly in the same row as "{}" or the next '
                    u'row up; check its position.'.format(
                        cell.name, current[0].name))
        if offset <= same_tolerance:
            current.append(cell)
            row_height = min(row_height, cell.ref_height)
        else:
            rows.append(current)
            current = [cell]
            base_y = cell.row_y
            row_height = cell.ref_height
    if current:
        rows.append(current)

    for row in rows:
        row.sort(key=lambda cell: (-cell.center_x, -cell.x_max))
        for index in range(len(row) - 1):
            right = row[index]
            left = row[index + 1]
            shared = _overlap(right.x_min, right.x_max, left.x_min, left.x_max)
            narrower = max(min(right.width, left.width), 1e-9)
            if shared / narrower > BAND_LINK_RATIO:
                warnings.append(
                    u'"{}" and "{}" are stacked in one row; their order is '
                    u'uncertain.'.format(right.name, left.name))
    return rows


def order_viewports(items):
    """Return the KL&A detail-number order for viewports on one sheet.

    Args:
        items: Iterable of ViewportBox values with unique keys.

    Returns:
        A LayoutResult with ordered keys, ambiguity warnings, and the band and
        row grouping used to reach the order.

    Raises:
        ValueError: Two items share the same key.
    """
    items = list(items)
    keys = [item.key for item in items]
    if len(set(keys)) != len(keys):
        raise ValueError('Viewport keys must be unique.')
    if not items:
        return LayoutResult([], [], [])

    warnings = []
    cells = _prepare_cells(items, warnings)
    bands = _group_bands(cells, warnings)

    order = []
    grouped_keys = []
    for band in bands:
        rows = _group_rows(band, warnings)
        columns = max(len(row) for row in rows)
        if columns >= WIDE_BAND_COLUMNS:
            warnings.append(
                u'{} columns are linked by a wide detail and were read row by '
                u'row; confirm this matches the intended order.'.format(
                    columns))
        band_keys = []
        for row in rows:
            row_keys = [cell.key for cell in row]
            band_keys.append(row_keys)
            order.extend(row_keys)
        grouped_keys.append(band_keys)

    return LayoutResult(order, _unique(warnings), grouped_keys)


def _unique(messages):
    """Return messages without duplicates, preserving first occurrence."""
    seen = set()
    result = []
    for message in messages:
        if message not in seen:
            seen.add(message)
            result.append(message)
    return result
