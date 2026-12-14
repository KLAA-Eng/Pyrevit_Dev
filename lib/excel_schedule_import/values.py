# -*- coding: utf-8 -*-
"""Convert Excel cell values into Revit parameter storage values.

Each conversion returns a :class:`CellResult` instead of raising, so the
command can report every bad cell before it changes the model. Unit-aware
parsing is injected as callables so this module never imports the Revit API.
"""
from __future__ import unicode_literals

import math

from .grid import excel_error_text, is_blank, is_string

KIND_TEXT = 'text'
KIND_INTEGER = 'integer'
KIND_NUMBER = 'number'
KIND_MEASURE = 'measure'
KIND_YESNO = 'yesno'
KIND_UNSUPPORTED = 'unsupported'

WRITABLE_KINDS = (KIND_TEXT, KIND_INTEGER, KIND_NUMBER, KIND_MEASURE, KIND_YESNO)

KIND_LABELS = {
    KIND_TEXT: 'Text',
    KIND_INTEGER: 'Integer',
    KIND_NUMBER: 'Number (unitless)',
    KIND_MEASURE: 'Number with units',
    KIND_YESNO: 'Yes/No',
    KIND_UNSUPPORTED: 'Unsupported',
}

STATUS_OK = 'ok'
STATUS_BLANK = 'blank'
STATUS_ERROR = 'error'

INT32_MIN = -2147483648
INT32_MAX = 2147483647

YES_WORDS = ('yes', 'y', 'true', 't', '1', 'x')
NO_WORDS = ('no', 'n', 'false', 'f', '0')


class CellResult(object):
    """Outcome of converting one cell.

    Attributes:
        status (str): ``STATUS_OK``, ``STATUS_BLANK`` or ``STATUS_ERROR``.
        value: Converted storage value when ``status`` is ``STATUS_OK``.
        message (str): Reason for a blank skip or an error.
    """

    def __init__(self, status, value=None, message=''):
        self.status = status
        self.value = value
        self.message = message

    def __repr__(self):
        return 'CellResult({!r}, {!r}, {!r})'.format(
            self.status, self.value, self.message)


def _ok(value):
    return CellResult(STATUS_OK, value)


def _error(message):
    return CellResult(STATUS_ERROR, None, message)


def format_number_text(number):
    """Format a numeric cell the way Excel shows a General-format value.

    Integral floats lose their trailing ``.0`` and other values keep at most
    15 significant digits, which avoids binary noise such as ``0.30000000004``.
    """
    if isinstance(number, bool):
        return 'Yes' if number else 'No'
    as_float = float(number)
    if as_float.is_integer() and abs(as_float) < 1e15:
        return '{:d}'.format(int(as_float))
    return '{:.15g}'.format(as_float)


def cell_text(value):
    """Return a cell's display text for keys, headers and text parameters.

    Args:
        value: Raw cell value (None, text, number or bool).

    Returns:
        str: Text form; an empty string for None.
    """
    if value is None:
        return ''
    if is_string(value):
        return value
    if isinstance(value, (bool, int, float)):
        return format_number_text(value)
    return '{}'.format(value)


def _parse_float(text):
    """Parse plain numeric text, else None.

    Commas are not stripped: ``1,5`` could be a European decimal, so any text
    with a comma is reported rather than guessed.
    """
    try:
        number = float(text.strip())
    except ValueError:
        return None
    # Reject inf/nan text so it is reported instead of written.
    if math.isinf(number) or math.isnan(number):
        return None
    return number


def _to_integer(value):
    if isinstance(value, bool):
        return _ok(1 if value else 0)
    number = value if isinstance(value, (int, float)) else _parse_float(value)
    if number is None:
        return _error('"{}" is not a whole number.'.format(value))
    if float(number) != int(number):
        return _error('{} is not a whole number.'.format(cell_text(value)))
    integer = int(number)
    if integer < INT32_MIN or integer > INT32_MAX:
        return _error('{} is outside the Revit integer range.'.format(integer))
    return _ok(integer)


def _to_number(value):
    if isinstance(value, bool):
        return _error('A Yes/No value cannot be written to a number field.')
    if isinstance(value, (int, float)):
        return _ok(float(value))
    number = _parse_float(value)
    if number is None:
        return _error('"{}" is not a number.'.format(value))
    return _ok(number)


def _to_measure(value, parse_measure, to_internal):
    if isinstance(value, bool):
        return _error('A Yes/No value cannot be written to a number field.')
    if isinstance(value, (int, float)):
        number = float(value)
    else:
        number = _parse_float(value)
    if number is not None:
        if to_internal is None:
            return _error('Unit conversion is unavailable.')
        return _ok(to_internal(number))
    if parse_measure is None:
        return _error('Unit conversion is unavailable.')
    parsed = parse_measure(value.strip())
    if parsed is None:
        return _error('"{}" is not a valid value in the project units.'.format(value))
    return _ok(parsed)


def _to_yesno(value):
    if isinstance(value, bool):
        return _ok(1 if value else 0)
    if isinstance(value, (int, float)):
        if value in (0, 1):
            return _ok(int(value))
        return _error('{} is not a Yes/No value (use Yes/No or 1/0).'.format(
            cell_text(value)))
    word = value.strip().lower()
    if word in YES_WORDS:
        return _ok(1)
    if word in NO_WORDS:
        return _ok(0)
    return _error('"{}" is not a Yes/No value (use Yes/No or 1/0).'.format(value))


def convert_cell(value, kind, parse_measure=None, to_internal=None):
    """Convert one raw Excel cell into a value for ``Parameter.Set``.

    Blank cells clear text parameters and are skipped (left unchanged) for
    other kinds, because the Revit API cannot store an empty number.

    Args:
        value: Raw cell value from ``Range.Value2``.
        kind (str): One of the ``KIND_*`` constants.
        parse_measure (callable): ``text -> float or None``; parses text with
            units (for example ``1'-6"``) into Revit internal units.
        to_internal (callable): ``float -> float``; converts a bare number in
            the project's display units into Revit internal units.

    Returns:
        CellResult: Converted value, a blank skip, or an error message.
    """
    error_text = excel_error_text(value)
    if error_text:
        return _error('Excel cell contains the error {}.'.format(error_text))
    if kind == KIND_TEXT:
        return _ok(cell_text(value))
    if kind not in WRITABLE_KINDS:
        return _error('This field type cannot be written.')
    if is_blank(value):
        return CellResult(STATUS_BLANK, None, 'Blank cell; value left unchanged.')
    if kind == KIND_INTEGER:
        return _to_integer(value)
    if kind == KIND_NUMBER:
        return _to_number(value)
    if kind == KIND_MEASURE:
        return _to_measure(value, parse_measure, to_internal)
    return _to_yesno(value)
