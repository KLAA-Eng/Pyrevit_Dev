# -*- coding: utf-8 -*-
"""Plain-tuple geometry for finding the member that supports a beam end.

Points are ``(x, y, z)`` tuples in Revit internal feet. The tests mirror the
Dynamo Python node: a beam end is supported by a member when the end point
lies on that member's location segment within ``DYNAMO_TOLERANCE``.
"""
import math

# The Dynamo node compares an unnormalized cross product and dot product with
# this tolerance, so coincidence must be essentially exact. Keep the formula
# and the value so results match the source graph.
DYNAMO_TOLERANCE = 1e-6

# Candidate beam segments are trimmed to 0.1 % .. 99.9 % of their length so a
# beam that only meets another beam's end (a collinear splice) is not treated
# as framing into it.
TRIM_START = 0.001
TRIM_END = 0.999

DEFAULT_CELL_SIZE_FT = 20.0


def _sub(a, b):
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def _dot(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def _cross(a, b):
    return (a[1] * b[2] - a[2] * b[1],
            a[2] * b[0] - a[0] * b[2],
            a[0] * b[1] - a[1] * b[0])


def _length(a):
    return math.sqrt(_dot(a, a))


def point_on_segment(point, start, end, tolerance=DYNAMO_TOLERANCE):
    """Return True when a point lies on a segment, using the Dynamo test.

    The test rejects a degenerate segment, then requires the cross product of
    the segment and start-to-point vectors to be within tolerance and the
    projection to fall between the segment ends (both unnormalized).
    """
    ab = _sub(end, start)
    ab_len_sq = _dot(ab, ab)
    if ab_len_sq < tolerance:
        return False
    if (point[0] < min(start[0], end[0]) - tolerance or
            point[0] > max(start[0], end[0]) + tolerance or
            point[1] < min(start[1], end[1]) - tolerance or
            point[1] > max(start[1], end[1]) + tolerance):
        return False
    ap = _sub(point, start)
    if _length(_cross(ab, ap)) > tolerance:
        return False
    projection = _dot(ap, ab)
    return -tolerance <= projection <= ab_len_sq + tolerance


def trim_segment(start, end, start_fraction=TRIM_START, end_fraction=TRIM_END):
    """Return the part of a segment between two length fractions."""
    ab = _sub(end, start)
    return (
        (start[0] + ab[0] * start_fraction,
         start[1] + ab[1] * start_fraction,
         start[2] + ab[2] * start_fraction),
        (start[0] + ab[0] * end_fraction,
         start[1] + ab[1] * end_fraction,
         start[2] + ab[2] * end_fraction),
    )


def z_offset_shift(start, end, z_offset):
    """Return the vertical shift Dynamo applies for a framing z offset.

    The graph moves the location line up by ``z_offset`` times the Z
    component of the plane normal through the line and its horizontal
    perpendicular, which equals the cosine of the member slope.

    Returns:
        The shift in feet, or None for a vertical member, where Dynamo cannot
        build that plane.
    """
    if not z_offset:
        return 0.0
    dx = end[0] - start[0]
    dy = end[1] - start[1]
    dz = end[2] - start[2]
    horizontal = math.sqrt(dx * dx + dy * dy)
    total = math.sqrt(dx * dx + dy * dy + dz * dz)
    if horizontal < 1e-9 or total < 1e-9:
        return None
    return z_offset * horizontal / total


def shift_z(point, shift):
    """Return a point moved vertically by ``shift`` feet."""
    return (point[0], point[1], point[2] + shift)


class SegmentIndex(object):
    """Uniform plan grid that narrows the segments a point can lie on.

    The Dynamo node compares every beam end with every candidate. Indexing by
    plan cell gives the same matches while keeping larger models responsive.
    """

    def __init__(self, cell_size=DEFAULT_CELL_SIZE_FT, tolerance=DYNAMO_TOLERANCE):
        self.cell_size = float(cell_size)
        self.tolerance = tolerance
        self._cells = {}
        self._segments = {}

    def _cell(self, value):
        return int(math.floor(value / self.cell_size))

    def add(self, key, start, end):
        """Register a candidate segment under a caller-chosen key."""
        self._segments[key] = (start, end)
        tol = self.tolerance
        x0 = self._cell(min(start[0], end[0]) - tol)
        x1 = self._cell(max(start[0], end[0]) + tol)
        y0 = self._cell(min(start[1], end[1]) - tol)
        y1 = self._cell(max(start[1], end[1]) + tol)
        for cx in range(x0, x1 + 1):
            for cy in range(y0, y1 + 1):
                self._cells.setdefault((cx, cy), []).append(key)

    def __len__(self):
        return len(self._segments)

    def segment(self, key):
        return self._segments[key]

    def matches(self, point, exclude=None):
        """Return sorted keys of segments that contain the point.

        Args:
            point: ``(x, y, z)`` beam end point.
            exclude: Optional key to ignore, normally the beam itself.
        """
        found = []
        for key in self._cells.get((self._cell(point[0]), self._cell(point[1])), ()):
            if key == exclude or key in found:
                continue
            start, end = self._segments[key]
            if point_on_segment(point, start, end, self.tolerance):
                found.append(key)
        return sorted(found)
