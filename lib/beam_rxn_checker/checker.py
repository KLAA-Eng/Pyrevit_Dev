# -*- coding: utf-8 -*-
"""Host-independent rules for Beam Rxn Checker.

The pyRevit command reads Revit elements into plain values and asks these
functions which members qualify, which cope applies, whether the reaction is
within the typical schedule, and what to report.
"""
import re

from beam_rxn_checker.capacity import (
    CONNECTION_TYPES,
    COPE_LABELS,
    DOUBLE_COPE,
    NO_COPE,
    SINGLE_COPE,
    SMALLER_GIRDER,
    W_SIZES,
    capacity_kips,
    passes,
    size_index,
)

# Model conventions the Dynamo graph relies on.
START_TAG_FAMILY = 'Structural_Framing_Tag_Start_Reactions_KLAA14Tag'
END_TAG_FAMILY = 'Structural_Framing_Tag_End_Reactions_KLAA14Tag'
START_REACTION_PARAMETER = 'Start Reaction - Total'
END_REACTION_PARAMETER = 'End Reaction - Total'
BEAM_FAMILY_NAME = 'W Shapes'
COLUMN_FAMILY_NAMES = ('W Shapes-Column', 'HSS Rectangular-Column', 'HSS Square-Column')
# Revit StructuralInstanceUsage.Girder. The graph checks, and accepts as
# supports, only framing whose Structural Usage parameter equals 3.
CHECKED_STRUCTURAL_USAGE = 3
MIN_MEMBER_LENGTH_FT = 1.0
DEFAULT_VIEW_TYPE = '_Dynamo'
ALL_VIEW_TYPES = '(All plan view types)'

START = 'start'
END = 'end'

STATUS_OK = 'ok'
STATUS_NO_SUPPORT = 'no_support'
STATUS_CUSTOM = 'custom'
STATUS_NOT_CHECKED = 'not_checked'

# RGB projection-line colors from the Dynamo color palette nodes.
STATUS_COLORS = {
    STATUS_OK: (0, 128, 254),
    STATUS_NO_SUPPORT: (255, 127, 1),
    STATUS_CUSTOM: (206, 1, 1),
}
STATUS_LABELS = {
    STATUS_OK: 'Blue - within TYP schedule',
    STATUS_NO_SUPPORT: 'Orange - no single supporting member',
    STATUS_CUSTOM: 'Red - custom connection',
    STATUS_NOT_CHECKED: 'Not checked (left unchanged)',
}

SUPPORT_BEAM = 'beam'
SUPPORT_COLUMN = 'column'


def tag_end(family_name):
    """Return START or END for a reaction tag family name, else None."""
    if family_name == START_TAG_FAMILY:
        return START
    if family_name == END_TAG_FAMILY:
        return END
    return None


def reaction_parameter_name(end):
    """Return the beam parameter holding the reaction at one end."""
    return START_REACTION_PARAMETER if end == START else END_REACTION_PARAMETER


def beam_rejection_reason(family_name, type_name, structural_usage, length_ft):
    """Return why framing is outside the check, or None when it qualifies.

    Mirrors the Dynamo beam filter: Structural Usage Girder, family
    ``W Shapes``, a W8-W44 type name and a length above one foot.
    """
    if structural_usage != CHECKED_STRUCTURAL_USAGE:
        return 'Structural Usage is not Girder'
    if family_name != BEAM_FAMILY_NAME:
        return 'Family is not "{}"'.format(BEAM_FAMILY_NAME)
    if size_index(type_name) is None:
        return 'Type "{}" is not a W8-W44 shape'.format(type_name or '')
    if length_ft is None or not length_ft > MIN_MEMBER_LENGTH_FT:
        return 'Length is not over {:g} ft'.format(MIN_MEMBER_LENGTH_FT)
    return None


def is_support_column(family_name, length_ft):
    """Return True for a W or HSS column family longer than one foot."""
    return (family_name in COLUMN_FAMILY_NAMES and length_ft is not None and
            length_ft > MIN_MEMBER_LENGTH_FT)


def cope_for_support(beam_size_index, support_kind, support_size_index):
    """Return the Dynamo cope code for a single supporting member.

    A column means no cope. For a girder, a deeper girder gives a single
    cope, an equal depth a double cope and a shallower girder is flagged.
    """
    if support_kind == SUPPORT_COLUMN:
        return NO_COPE
    if support_size_index is None:
        return SMALLER_GIRDER
    if support_size_index > beam_size_index:
        return SINGLE_COPE
    if support_size_index == beam_size_index:
        return DOUBLE_COPE
    return SMALLER_GIRDER


def passing_connection_types(method, cope, beam_size_index, reaction_kips):
    """Return the connection types whose capacity exceeds the reaction."""
    return [connection for connection in CONNECTION_TYPES
            if passes(capacity_kips(method, connection, cope, beam_size_index),
                      reaction_kips)]


def _kips(value):
    return '{:g} k'.format(round(value, 2))


def evaluate_end(end, beam_size_index, reaction_kips, supports, method, connection):
    """Classify one tagged beam end.

    Args:
        end: START or END, used in the report text.
        beam_size_index: Index of the checked beam in ``W_SIZES``.
        reaction_kips: End reaction in kips, or None when unavailable.
        supports: List of ``(kind, size_index, label)`` for every member whose
            location line contains the beam end.
        method: LRFD or ASD.
        connection: Selected connection type.

    Returns:
        A dict with ``status``, ``reason``, ``cope``, ``capacity`` and
        ``passing`` (connection types that would pass).
    """
    result = {'status': None, 'reason': '', 'cope': None, 'capacity': None,
              'passing': [], 'support': None}
    if len(supports) != 1:
        result['status'] = STATUS_NO_SUPPORT
        if not supports:
            result['reason'] = 'No supporting girder or column found at the {} end'.format(end)
        else:
            result['reason'] = '{} possible supports at the {} end ({}); expected exactly one'.format(
                len(supports), end, ', '.join(support[2] for support in supports))
        return result

    kind, support_size, label = supports[0]
    result['support'] = label
    if reaction_kips is None:
        result['status'] = STATUS_NOT_CHECKED
        result['reason'] = 'The {} reaction parameter has no value'.format(end)
        return result

    cope = cope_for_support(beam_size_index, kind, support_size)
    capacity = capacity_kips(method, connection, cope, beam_size_index)
    result['cope'] = cope
    result['capacity'] = capacity
    result['passing'] = passing_connection_types(method, cope, beam_size_index, reaction_kips)
    beam_label = W_SIZES[beam_size_index]

    if cope == SMALLER_GIRDER:
        result['status'] = STATUS_CUSTOM
        result['reason'] = 'Supporting girder {} is smaller than the {} beam'.format(label, beam_label)
    elif passes(capacity, reaction_kips):
        result['status'] = STATUS_OK
        result['reason'] = '{} < {} capacity {} ({}, {})'.format(
            _kips(reaction_kips), connection, _kips(capacity), beam_label, COPE_LABELS[cope])
    elif capacity == 0:
        result['status'] = STATUS_CUSTOM
        result['reason'] = 'No {} capacity is scheduled for {} beams'.format(connection, beam_label)
    else:
        result['status'] = STATUS_CUSTOM
        result['reason'] = 'Reaction {} is not below {} capacity {} ({}, {})'.format(
            _kips(reaction_kips), connection, _kips(capacity), beam_label, COPE_LABELS[cope])
    return result


_NUMBER = re.compile(r'[-+]?\d*\.?\d+(?:[eE][-+]?\d+)?')


def parse_reaction_text(text):
    """Return the first number in a text reaction such as ``"12.5 k"``."""
    if text is None:
        return None
    match = _NUMBER.search(text.replace(',', ''))
    if not match:
        return None
    try:
        return float(match.group(0))
    except ValueError:
        return None


def default_view_type(type_names, preferred=DEFAULT_VIEW_TYPE):
    """Return the view-type filter to show first.

    Uses the Dynamo default ``_Dynamo`` when it exists, otherwise all types.
    """
    if preferred in type_names:
        return preferred
    return ALL_VIEW_TYPES


def view_matches(view_name, view_type_name, type_filter, text_filter):
    """Return True when a view row should be visible in the picker."""
    if type_filter and type_filter != ALL_VIEW_TYPES and view_type_name != type_filter:
        return False
    if text_filter:
        needle = text_filter.lower()
        haystack = u'{} {}'.format(view_name or '', view_type_name or '').lower()
        return needle in haystack
    return True


def summarize(results):
    """Count results by status in a stable dict."""
    counts = dict((status, 0) for status in
                  (STATUS_OK, STATUS_NO_SUPPORT, STATUS_CUSTOM, STATUS_NOT_CHECKED))
    for result in results:
        counts[result['status']] = counts.get(result['status'], 0) + 1
    return counts


def report_sort_key(row):
    """Sort report rows by status severity, view, then tag id."""
    order = {STATUS_CUSTOM: 0, STATUS_NO_SUPPORT: 1, STATUS_NOT_CHECKED: 2, STATUS_OK: 3}
    return (order.get(row['status'], 9), row.get('view') or '', row.get('tag_id') or 0)
