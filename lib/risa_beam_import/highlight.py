# -*- coding: utf-8 -*-
"""Design-category colors, highlight markers and run-settings validation."""
from __future__ import unicode_literals

import re


# Design-category colors
# ------------------------------------------------------------------
# Defaults are the six DC color inputs of the Dynamo graph as (R, G, B).
DEFAULT_CATEGORY_COLORS = (
    ('DC1', (255, 150, 250)),
    ('DC2', (246, 155, 59)),
    ('DC3', (244, 246, 32)),
    ('DC4', (172, 253, 172)),
    ('DC5', (0, 255, 255)),
    ('DC6', (0, 154, 204)),
)
CATEGORY_NAMES = tuple(name for name, _ in DEFAULT_CATEGORY_COLORS)

_CATEGORY_PATTERN = re.compile(r'DC\s*-?\s*(\d+)', re.IGNORECASE)
_HEX_PATTERN = re.compile(r'^#?([0-9A-Fa-f]{6})$')


def parse_category(text):
    """Return the design category named in a Comments value.

    The graph selected beams whose Comments contained ``DC`` and used the
    number after it as a one-based color index.

    Args:
        text: Comments text, possibly ``None``.

    Returns:
        A category key such as ``DC3``, or ``None`` when no ``DC<n>`` appears.
    """
    match = _CATEGORY_PATTERN.search(text or '')
    if not match:
        return None
    return 'DC{}'.format(int(match.group(1)))


def rgb_to_hex(rgb):
    """Return ``#RRGGBB`` text for an ``(r, g, b)`` tuple."""
    return '#{:02X}{:02X}{:02X}'.format(*[int(part) for part in rgb])


def hex_to_rgb(text):
    """Parse ``#RRGGBB`` or ``RRGGBB`` text.

    Returns:
        An ``(r, g, b)`` tuple, or ``None`` when the text is not a color.
    """
    match = _HEX_PATTERN.match((text or '').strip())
    if not match:
        return None
    value = match.group(1)
    return tuple(int(value[index:index + 2], 16) for index in (0, 2, 4))


def default_color_hex():
    """Return the default category colors as a ``{category: '#RRGGBB'}`` map."""
    return dict((name, rgb_to_hex(rgb)) for name, rgb in DEFAULT_CATEGORY_COLORS)


def color_for(comments, color_map):
    """Resolve the highlight color for a beam's Comments value.

    Args:
        comments: Beam Comments text.
        color_map: Mapping of category key to ``(r, g, b)``.

    Returns:
        A tuple ``(category, rgb)``. ``category`` is ``None`` when Comments has
        no ``DC<n>``; ``rgb`` is ``None`` when the category has no color.
    """
    category = parse_category(comments)
    if category is None:
        return None, None
    return category, color_map.get(category)


# Highlight markers
# ------------------------------------------------------------------
# Filled regions created by this tool carry this Comments prefix so a re-run
# can find and replace them instead of stacking duplicates.
REGION_MARKER = 'KLA-RISA-DC'


def region_comment(category, beam_mark):
    """Return the Comments value written on a created filled region."""
    return '{} {} {}'.format(REGION_MARKER, category, beam_mark or '').strip()


def is_tool_region(comments):
    """Return whether a filled region's Comments marks it as tool-created."""
    return (comments or '').strip().startswith(REGION_MARKER)


def rectangle_corners(min_xy, max_xy, padding=0.0, min_size=1e-3):
    """Return the four corners of an axis-aligned highlight rectangle.

    Args:
        min_xy: ``(x, y)`` minimum corner in feet.
        max_xy: ``(x, y)`` maximum corner in feet.
        padding: Distance added on every side, in feet.
        min_size: Smallest accepted width and height after padding.

    Returns:
        Four ``(x, y)`` tuples counter-clockwise from the minimum corner, or
        ``None`` when the rectangle would be degenerate.
    """
    x0 = min(min_xy[0], max_xy[0]) - padding
    y0 = min(min_xy[1], max_xy[1]) - padding
    x1 = max(min_xy[0], max_xy[0]) + padding
    y1 = max(min_xy[1], max_xy[1]) + padding
    if x1 - x0 < min_size or y1 - y0 < min_size:
        return None
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


# Run-settings validation
# ------------------------------------------------------------------
EXCEL_EXTENSIONS = ('.xlsx', '.xlsm', '.xls')


def validate_settings(settings, file_exists):
    """Validate dialog settings before any Excel or model work.

    Args:
        settings: Mapping with ``excel_path``, ``sheet_name``,
            ``header_rows`` (text or int), ``framing_family``,
            ``tag_family``, ``region_type``, ``view_ids`` and ``colors``
            (``{category: hex text}``).
        file_exists: Callable that returns whether a path is an existing file.

    Returns:
        A tuple ``(errors, header_rows, color_map)``. ``errors`` lists blocking
        problems; ``header_rows`` is the parsed integer or ``None``;
        ``color_map`` maps category to ``(r, g, b)`` for valid colors.
    """
    errors = []
    path = (settings.get('excel_path') or '').strip()
    if not path:
        errors.append('Choose a RISA Excel workbook.')
    elif not path.lower().endswith(EXCEL_EXTENSIONS):
        errors.append('The workbook must be an .xlsx, .xlsm or .xls file.')
    elif not file_exists(path):
        errors.append('The workbook was not found: {}'.format(path))

    if not (settings.get('sheet_name') or '').strip():
        errors.append('Enter the worksheet name.')

    header_rows = None
    try:
        header_rows = int(str(settings.get('header_rows', '')).strip())
        if header_rows < 0 or header_rows > 100:
            raise ValueError
    except ValueError:
        header_rows = None
        errors.append('Header rows to skip must be a whole number from 0 to 100.')

    if not settings.get('framing_family'):
        errors.append('Choose the structural framing family.')

    color_map = {}
    if settings.get('view_ids'):
        if not settings.get('tag_family'):
            errors.append('Choose the beam tag family used to find highlights.')
        if not settings.get('region_type'):
            errors.append('Choose the filled region type.')
    colors = settings.get('colors') or {}
    for name in CATEGORY_NAMES:
        rgb = hex_to_rgb(colors.get(name))
        if rgb is None:
            errors.append('{} color must be #RRGGBB.'.format(name))
        else:
            color_map[name] = rgb
    return errors, header_rows, color_map
