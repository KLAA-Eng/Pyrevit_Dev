# -*- coding: utf-8 -*-
"""KL&A typical beam-connection capacity schedules used by Beam Rxn Checker.

The values below are transcribed from the code blocks of the Dynamo graphs
``Beam Rxn Checker_Revit 24/25/26_v1.02.0.dyn``. All three graphs carry the
same numbers; ``tests/beam_rxn_checker_capacity_test.py`` pins them and can
re-extract them from a source graph to prove the transcription.

Capacities are in kips and indexed by design method, connection type, cope
condition and beam depth (``W_SIZES``). A beam passes when its capacity is
strictly greater than its end reaction, matching the Dynamo ``>`` test.
"""

# Beam depth series in schedule order. A member's size index is the first
# entry its type name starts with (case-insensitive), as in the Dynamo graph.
W_SIZES = ('W8', 'W10', 'W12', 'W14', 'W16', 'W18', 'W21', 'W24', 'W27',
           'W30', 'W33', 'W36', 'W40', 'W44')

LRFD = 'LRFD'
ASD = 'ASD'
METHODS = (LRFD, ASD)

SHEAR_TAB = 'TYP Shear Tab'
SINGLE_ANGLE = 'Single Angle'
DOUBLE_ANGLE = 'Double Angle'
CONNECTION_TYPES = (SHEAR_TAB, SINGLE_ANGLE, DOUBLE_ANGLE)

# Cope codes keep the Dynamo index values so the schedule rows line up with
# the source graph. DOUBLE_COPE is the shear-tab "Double Cope - Short" row.
# DOUBLE_COPE_LONG is present in every graph but no Dynamo path selects it;
# it is kept only so the transcription stays complete and reviewable.
NO_COPE = 0
SINGLE_COPE = 1
DOUBLE_COPE = 2
DOUBLE_COPE_LONG = 3
SMALLER_GIRDER = 4

COPE_LABELS = {
    NO_COPE: 'no cope (column support)',
    SINGLE_COPE: 'single cope',
    DOUBLE_COPE: 'double cope',
    DOUBLE_COPE_LONG: 'double cope (long)',
    SMALLER_GIRDER: 'girder smaller than beam',
}

#                       W8   W10  W12  W14  W16  W18  W21  W24  W27  W30  W33  W36  W40  W44
CAPACITY_KIPS = {
    LRFD: {
        SHEAR_TAB: {
            NO_COPE:          (20,  23,  43,  44,  63,  82,  89,  89, 108, 127, 142, 157,   0,   0),
            SINGLE_COPE:      (18,  21,  40,  42,  61,  80,  84,  84, 104, 123, 142, 157,   0,   0),
            DOUBLE_COPE:      (8,   13,  23,  39,  50,  80,  84,  84, 104, 123, 142, 157,   0,   0),
            DOUBLE_COPE_LONG: (8,    9,  20,  20,  35,  52,  71,  71,  90, 109, 129, 148,   0,   0),
        },
        SINGLE_ANGLE: {
            NO_COPE:          (15,  16,  32,  32,  51,  70,  89,  89, 108, 127, 145, 164,   0,   0),
            SINGLE_COPE:      (15,  16,  32,  32,  51,  70,  89,  89, 108, 127, 145, 164,   0,   0),
            DOUBLE_COPE:      (9,   13,  23,  32,  50,  70,  89,  89, 108, 127, 145, 164,   0,   0),
            DOUBLE_COPE_LONG: (9,   13,  23,  32,  50,  70,  89,  89, 108, 127, 145, 164,   0,   0),
        },
        DOUBLE_ANGLE: {
            NO_COPE:          (29,  33,  52,  60,  87, 116, 158, 207, 250, 286, 322, 357,   0,   0),
            SINGLE_COPE:      (18,  21,  35,  40,  59,  90, 126, 142, 195, 228, 301, 357,   0,   0),
            DOUBLE_COPE:      (8,   13,  23,  39,  50,  81, 126, 142, 195, 228, 301, 357,   0,   0),
            DOUBLE_COPE_LONG: (8,   13,  23,  39,  50,  81, 126, 142, 195, 228, 301, 357,   0,   0),
        },
    },
    ASD: {
        SHEAR_TAB: {
            NO_COPE:          (13,  15,  29,  29,  42,  54,  59,  59,  72,  84,  97, 109,   0,   0),
            SINGLE_COPE:      (12,  14,  26,  28,  41,  53,  56,  56,  69,  82,  94, 105,   0,   0),
            DOUBLE_COPE:      (5,    8,  15,  26,  33,  53,  56,  56,  69,  82,  94, 105,   0,   0),
            DOUBLE_COPE_LONG: (5,    6,  13,  13,  23,  35,  47,  47,  60,  73,  86,  99,   0,   0),
        },
        SINGLE_ANGLE: {
            NO_COPE:          (10,  10,  21,  21,  34,  47,  59,  59,  72,  84,  97, 109,   0,   0),
            SINGLE_COPE:      (10,  10,  21,  21,  34,  47,  59,  59,  72,  84,  97, 109,   0,   0),
            DOUBLE_COPE:      (5,    8,  15,  21,  33,  47,  59,  59,  72,  84,  97, 109,   0,   0),
            DOUBLE_COPE_LONG: (5,    8,  15,  21,  33,  47,  59,  59,  72,  84,  97, 109,   0,   0),
        },
        DOUBLE_ANGLE: {
            NO_COPE:          (19,  22,  35,  40,  58,  77, 105, 138, 166, 190, 214, 238,   0,   0),
            SINGLE_COPE:      (12,  14,  23,  26,  39,  59,  84,  95, 130, 152, 201, 238,   0,   0),
            DOUBLE_COPE:      (5,    8,  15,  26,  33,  53,  84,  95, 130, 152, 201, 238,   0,   0),
            DOUBLE_COPE_LONG: (5,    8,  15,  26,  33,  53,  84,  95, 130, 152, 201, 238,   0,   0),
        },
    },
}


def size_index(type_name):
    """Return the schedule index of a W-shape type name, or None.

    Args:
        type_name: Revit family type name such as ``W16X26``.

    Returns:
        The index into ``W_SIZES`` of the first prefix the name starts with,
        compared case-insensitively, or None when no prefix matches.
    """
    if not type_name:
        return None
    try:
        upper = type_name.upper()
    except Exception:
        return None
    for index, prefix in enumerate(W_SIZES):
        if upper.startswith(prefix):
            return index
    return None


def capacity_kips(method, connection, cope, beam_size_index):
    """Return the schedule capacity in kips for one connection case.

    A ``SMALLER_GIRDER`` cope has no typical connection, so its capacity is
    zero and every reaction becomes a custom connection, as in Dynamo.

    Raises:
        KeyError: The method, connection type or cope code is unknown.
        IndexError: The beam size index is outside ``W_SIZES``.
    """
    rows = CAPACITY_KIPS[method][connection]
    if beam_size_index is None or beam_size_index < 0:
        raise IndexError('Beam size index must be 0..{}'.format(len(W_SIZES) - 1))
    if cope == SMALLER_GIRDER:
        if beam_size_index >= len(W_SIZES):
            raise IndexError('Beam size index must be 0..{}'.format(len(W_SIZES) - 1))
        return 0
    return rows[cope][beam_size_index]


def passes(capacity, reaction_kips):
    """Return True when a capacity is strictly greater than the reaction."""
    return capacity > reaction_kips
