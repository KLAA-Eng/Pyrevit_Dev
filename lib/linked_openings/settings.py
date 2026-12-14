# -*- coding: utf-8 -*-
"""Settings defaults, validation and parameter-name rules for linked openings.

The values mirror the inputs of the Dynamo graph
``Add Openings from Linked Model_v1.01.0.dyn``. Every length is in decimal
feet, which is also Revit's internal length unit, so no display-unit
conversion is involved.
"""

DEFAULT_DOOR_TYPE = 'Door-Opening Adjustable KLAA 17SE:Adjustable'
DEFAULT_WINDOW_TYPE = 'Window-Opening Adjustable KLAA 17SE:Adjustable'

SCOPE_PICK = 'Pick walls in the link'
SCOPE_ALL = 'All doors and windows in the link'
SCOPES = (SCOPE_PICK, SCOPE_ALL)

DEFAULT_SETTINGS = {
    'door_type': DEFAULT_DOOR_TYPE,
    'window_type': DEFAULT_WINDOW_TYPE,
    'tolerance': 1.0,
    'window_width_increase': 0.0,
    'window_height_increase': 0.0,
    'door_width_increase': 0.0,
    'door_height_increase': 0.0,
    'place_doors': True,
    'place_windows': True,
    'scope': SCOPE_PICK,
}

NUMBER_FIELDS = (
    ('tolerance', 'Search tolerance'),
    ('window_width_increase', 'Window width increase'),
    ('window_height_increase', 'Window height increase'),
    ('door_width_increase', 'Door width increase'),
    ('door_height_increase', 'Door height increase'),
)

# A larger search net than this would let an opening jump to walls several
# feet away; the Dynamo whitepaper only expects double-wall offsets.
MAX_TOLERANCE = 10.0
MAX_INCREASE = 20.0

# Instance parameters written on the placed opening, in lookup order. The
# Dynamo graph wrote Width/Height on windows and Door Width/Door Height on
# doors; the alternates let a compatible custom family work as well.
TARGET_PARAMETERS = {
    'door': {
        'width': ('Door Width', 'Width'),
        'height': ('Door Height', 'Height'),
    },
    'window': {
        'width': ('Width', 'Window Width'),
        'height': ('Height', 'Window Height'),
    },
}
SILL_PARAMETER = 'Sill Height'

# Parameters read from the linked architectural door or window. The instance
# is checked before its type, matching Rhythm's "type or instance" lookup.
SOURCE_PARAMETERS = {
    'width': ('Width', 'Rough Width'),
    'height': ('Height', 'Rough Height'),
}


def parse_number(text):
    """Return ``text`` as a float, or None when it is not a finite number.

    Args:
        text: User-entered text, a number, or None.

    Returns:
        The float value, or None for blank, non-numeric, NaN or infinite input.
    """
    if text is None:
        return None
    if isinstance(text, bool):
        return None
    try:
        value = float(str(text).strip().replace(',', ''))
    except (TypeError, ValueError):
        return None
    if value != value or value in (float('inf'), float('-inf')):
        return None
    return value


def _as_bool(value, default):
    if value is None:
        return default
    if isinstance(value, bool):
        return value
    text = str(value).strip().lower()
    if text in ('true', '1', 'yes'):
        return True
    if text in ('false', '0', 'no'):
        return False
    return default


def normalize_settings(raw):
    """Validate raw dialog or stored values and fill gaps with defaults.

    Args:
        raw: Mapping of setting names to strings, numbers or booleans. Missing
            keys use ``DEFAULT_SETTINGS``.

    Returns:
        A ``(settings, errors)`` tuple. ``settings`` always contains every key
        of ``DEFAULT_SETTINGS``; ``errors`` lists human-readable problems and
        is empty when the values are usable.
    """
    raw = raw or {}
    settings = dict(DEFAULT_SETTINGS)
    errors = []

    for key in ('door_type', 'window_type'):
        value = raw.get(key)
        if value:
            settings[key] = value

    for key, label in NUMBER_FIELDS:
        if key not in raw or raw.get(key) in (None, ''):
            continue
        value = parse_number(raw.get(key))
        if value is None:
            errors.append('{} must be a number of feet.'.format(label))
            continue
        settings[key] = value

    if settings['tolerance'] <= 0 or settings['tolerance'] > MAX_TOLERANCE:
        errors.append('Search tolerance must be greater than 0 and at most {} ft.'.format(
            MAX_TOLERANCE))
    for key, label in NUMBER_FIELDS[1:]:
        if abs(settings[key]) > MAX_INCREASE:
            errors.append('{} must be between -{} and {} ft.'.format(
                label, MAX_INCREASE, MAX_INCREASE))

    settings['place_doors'] = _as_bool(raw.get('place_doors'), True)
    settings['place_windows'] = _as_bool(raw.get('place_windows'), True)
    if not settings['place_doors'] and not settings['place_windows']:
        errors.append('Select doors, windows, or both.')

    scope = raw.get('scope')
    if scope in SCOPES:
        settings['scope'] = scope

    return settings, errors


def settings_for_storage(settings):
    """Return the settings as plain strings for pyRevit's script config.

    Args:
        settings: Normalized settings from ``normalize_settings``.

    Returns:
        A dict of string values that ``normalize_settings`` accepts back.
    """
    stored = {}
    for key in DEFAULT_SETTINGS:
        value = settings.get(key, DEFAULT_SETTINGS[key])
        if isinstance(value, bool):
            stored[key] = 'true' if value else 'false'
        elif isinstance(value, float):
            stored[key] = repr(value)
        else:
            stored[key] = value
    return stored


def format_feet(value):
    """Format a decimal-feet value compactly for a text box."""
    text = '{:.4f}'.format(float(value)).rstrip('0').rstrip('.')
    if text in ('-0', ''):
        return '0'
    return text


def first_available(names, candidates):
    """Return the first candidate name present in ``names``.

    Args:
        names: Iterable of available parameter names.
        candidates: Ordered candidate names.

    Returns:
        The first matching candidate, or None.
    """
    available = set(names or ())
    for candidate in candidates:
        if candidate in available:
            return candidate
    return None
