# -*- coding: utf-8 -*-
"""Number drilled piers by plan location and pair them with worksheet rows.

This reproduces the Dynamo graph's location rule. Pier insertion points are
quantized to a tolerance (the graph rounded Revit X and Y to three decimal
places of a foot), sorted by X, grouped into columns of equal X, and - for
RAM - sorted by Y within each column. The resulting order is the analysis map
number: 1, 2, 3 and so on. Worksheet row N then belongs to analysis map N.

The worksheet holds no coordinates, so "matching by location" means matching
the analysis program's bottom-left, up-then-over numbering. All coordinates
here are Revit internal feet (project internal origin, not shared
coordinates); callers pass plain floats so the rules stay host-independent.
"""
import math
from collections import namedtuple


SOURCE_RAM = 'RAM'
SOURCE_ETABS = 'ETABS'
SOURCES = (SOURCE_RAM, SOURCE_ETABS)

# Math.Round(value, 3) on Revit feet in the graph: 0.001 ft (about 1/83 in).
DEFAULT_TOLERANCE_FT = 0.001
MAX_TOLERANCE_FT = 1.0
# Distinct pier columns closer than this are probably meant to align.
NEAR_COLUMN_WARNING_FT = 0.5

Pier = namedtuple('Pier', 'element_id x y')
OrderedPier = namedtuple('OrderedPier', 'number element_id x y column')
Ambiguity = namedtuple('Ambiguity', 'kind element_ids message')
MatchResult = namedtuple(
    'MatchResult', 'matches unmatched_rows zero_rows_beyond unmatched_piers')


def quantize(value, tolerance=DEFAULT_TOLERANCE_FT):
    """Return the integer tolerance bucket for a coordinate in feet.

    Rounds half up so IronPython 2 and CPython 3 agree (their ``round``
    functions differ at exact halves).
    """
    return int(math.floor(float(value) / tolerance + 0.5))


def parse_tolerance(text):
    """Validate a user-entered tolerance in feet.

    Returns:
        ``(tolerance, problem)``; tolerance is None when the text is invalid.
    """
    try:
        value = float('{}'.format(text).strip())
    except (TypeError, ValueError):
        return None, 'Enter a number of feet, for example 0.001.'
    if not (value > 0.0) or value > MAX_TOLERANCE_FT:
        return None, 'Tolerance must be greater than 0 and at most {} ft.'.format(
            MAX_TOLERANCE_FT)
    return value, None


def format_feet(value):
    """Return a compact feet label used in reports, e.g. ``12.345 ft``."""
    return '{:.3f} ft'.format(float(value))


def _sort_key(pier, source, tolerance):
    column = quantize(pier.x, tolerance)
    if source == SOURCE_RAM:
        return (column, quantize(pier.y, tolerance), pier.element_id)
    # ETABS: the graph applied its within-column Y sort at list level 1,
    # which leaves each column in Revit collection (ElementId) order.
    return (column, pier.element_id)


def order_piers(piers, source=SOURCE_RAM, tolerance=DEFAULT_TOLERANCE_FT):
    """Return piers numbered in analysis-program order.

    Args:
        piers: Iterable of ``Pier`` (element_id int, x and y in feet).
        source: ``SOURCE_RAM`` (X then Y) or ``SOURCE_ETABS`` (X only).
        tolerance: Coordinate quantization in feet.

    Returns:
        A list of ``OrderedPier`` with 1-based ``number`` and 0-based
        ``column`` index.

    Raises:
        ValueError: For an unknown source or a non-positive tolerance.
    """
    if source not in SOURCES:
        raise ValueError('Unknown analysis source: {}'.format(source))
    if not tolerance > 0:
        raise ValueError('Tolerance must be positive.')
    ordered = sorted(piers, key=lambda pier: _sort_key(pier, source, tolerance))
    result = []
    column_index = -1
    previous_column = None
    for number, pier in enumerate(ordered, 1):
        bucket = quantize(pier.x, tolerance)
        if bucket != previous_column:
            column_index += 1
            previous_column = bucket
        result.append(OrderedPier(number, pier.element_id, pier.x, pier.y, column_index))
    return result


def find_ambiguities(ordered, source=SOURCE_RAM, tolerance=DEFAULT_TOLERANCE_FT,
                     near_column_ft=NEAR_COLUMN_WARNING_FT):
    """Return locations where the numbering may not match the analysis model.

    Kinds:
        ``coincident``: two or more piers share one X/Y tolerance cell; their
            relative numbers fall back to ElementId order.
        ``near_column``: adjacent columns differ in X by less than
            ``near_column_ft``; a pier slightly off grid starts its own column
            and shifts the numbering after it.
        ``etabs_column``: ETABS mode and a column holds several piers; those
            are numbered in Revit creation order, not by Y.

    Args:
        ordered: Output of ``order_piers``.
        source: Analysis source used for the ordering.
        tolerance: Quantization tolerance in feet.
        near_column_ft: Column-gap warning distance in feet.

    Returns:
        A list of ``Ambiguity`` records.
    """
    findings = []
    cells = {}
    columns = {}
    for pier in ordered:
        cell = (quantize(pier.x, tolerance), quantize(pier.y, tolerance))
        cells.setdefault(cell, []).append(pier)
        columns.setdefault(pier.column, []).append(pier)

    for cell in sorted(cells):
        group = cells[cell]
        if len(group) > 1:
            findings.append(Ambiguity(
                'coincident', tuple(pier.element_id for pier in group),
                'Piers {} share location ({}, {}); numbered by ElementId.'.format(
                    ', '.join(str(pier.number) for pier in group),
                    format_feet(group[0].x), format_feet(group[0].y))))

    column_ids = sorted(columns)
    for left, right in zip(column_ids, column_ids[1:]):
        left_x = columns[left][0].x
        right_x = columns[right][0].x
        gap = abs(right_x - left_x)
        if gap < near_column_ft:
            pair = columns[left] + columns[right]
            findings.append(Ambiguity(
                'near_column', tuple(pier.element_id for pier in pair),
                'Columns at X = {} and X = {} are only {:.3f} in apart; check '
                'that they are not meant to align (piers {}).'.format(
                    format_feet(left_x), format_feet(right_x), gap * 12.0,
                    ', '.join(str(pier.number) for pier in pair))))

    if source == SOURCE_ETABS:
        for column in column_ids:
            group = columns[column]
            if len(group) > 1:
                findings.append(Ambiguity(
                    'etabs_column', tuple(pier.element_id for pier in group),
                    'ETABS order: piers {} at X = {} are numbered in Revit '
                    'creation order, not by Y.'.format(
                        ', '.join(str(pier.number) for pier in group),
                        format_feet(group[0].x))))
    return findings


def _is_zero_row(row):
    for field in ('compression', 'tension', 'shear'):
        value = getattr(row, field)
        if value is not None and value != 0:
            return False
    return True


def match_rows(ordered, rows):
    """Pair analysis map numbers with worksheet ``LoadRow`` keys.

    Args:
        ordered: Output of ``order_piers``.
        rows: ``LoadRow`` records with unique keys.

    Returns:
        A ``MatchResult``: ``matches`` is a list of ``(OrderedPier, LoadRow)``
        in pier order; ``unmatched_rows`` lists rows with real loads and no
        pier; ``zero_rows_beyond`` counts all-zero rows with no pier (typical
        spreadsheet padding); ``unmatched_piers`` lists piers with no row.
    """
    rows_by_key = {}
    for row in rows:
        rows_by_key[row.key] = row
    matches = []
    unmatched_piers = []
    used = set()
    for pier in ordered:
        row = rows_by_key.get(pier.number)
        if row is None:
            unmatched_piers.append(pier)
        else:
            matches.append((pier, row))
            used.add(row.key)
    unmatched_rows = []
    zero_rows = 0
    for row in sorted(rows, key=lambda item: item.sheet_row):
        if row.key in used:
            continue
        if _is_zero_row(row):
            zero_rows += 1
        else:
            unmatched_rows.append(row)
    return MatchResult(matches, unmatched_rows, zero_rows, unmatched_piers)
