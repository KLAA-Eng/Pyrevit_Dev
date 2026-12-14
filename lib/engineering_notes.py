# -*- coding: utf-8 -*-
"""Host-independent matching and reporting helpers for Hide Engineering Notes.

The command hides or unhides two kinds of KL&A engineering-note content:
text notes whose type name starts with the engineer's-note prefix, and
instances of the ``URL_KLAA_17GA`` generic annotation symbol. This module
owns the name rules and per-kind result counts so they can be tested without
Revit. It must stay compatible with IronPython 2.7 and CPython 3.
"""

NOTE_TYPE_PREFIX = u"KLAA - ENGINEER'S NOTE"
SYMBOL_NAME = u"URL_KLAA_17GA"

KIND_NOTE = "note"
KIND_SYMBOL = "symbol"
KINDS = (KIND_NOTE, KIND_SYMBOL)
KIND_LABELS = {
    KIND_NOTE: u"Engineer notes (text)",
    KIND_SYMBOL: u"Engineer symbols ({})".format(SYMBOL_NAME),
}

COUNT_KEYS = (
    "eligible",
    "view_changed",
    "dependent_changed",
    "sheet_changed",
    "already",
    "not_hideable",
    "failed",
)


def normalize_name(name):
    """Return a comparable Revit type or family name.

    Args:
        name: Name text, or ``None`` when the name cannot be read.

    Returns:
        A trimmed, uppercase unicode string with curly apostrophes and
        nonbreaking spaces replaced by their plain equivalents.
    """
    if name is None:
        return u""
    name = name.replace(u"’", u"'").replace(u"‘", u"'")
    name = name.replace(u" ", u" ")
    return name.strip().upper()


NORMALIZED_NOTE_PREFIX = normalize_name(NOTE_TYPE_PREFIX)
NORMALIZED_SYMBOL_NAME = normalize_name(SYMBOL_NAME)


def is_engineer_note_type(type_name):
    """Return whether a text note type name is an engineer's-note type.

    Args:
        type_name: Text note type name, or ``None``.

    Returns:
        ``True`` when the normalized name starts with the normalized prefix.
    """
    if not type_name:
        return False
    return normalize_name(type_name).startswith(NORMALIZED_NOTE_PREFIX)


def is_engineer_symbol(type_name, family_name):
    """Return whether a generic annotation is the engineer-note symbol.

    The Dynamo source selected ``URL_KLAA_17GA`` by name without saying
    whether that was the family or the type, so either one may match.

    Args:
        type_name: Family type (symbol) name, or ``None``.
        family_name: Family name, or ``None``.

    Returns:
        ``True`` when either normalized name equals ``URL_KLAA_17GA``.
    """
    return (normalize_name(type_name) == NORMALIZED_SYMBOL_NAME or
            normalize_name(family_name) == NORMALIZED_SYMBOL_NAME)


def new_kind_counts():
    """Return zeroed result counts for every target kind.

    Returns:
        ``{kind: {count_key: 0}}`` for each kind in ``KINDS``.
    """
    result = {}
    for kind in KINDS:
        result[kind] = dict((key, 0) for key in COUNT_KEYS)
    return result


def total_count(kind_counts, key):
    """Return one count summed across all target kinds.

    Args:
        kind_counts: Mapping produced by ``new_kind_counts``.
        key: One of ``COUNT_KEYS``.

    Returns:
        The integer total.
    """
    return sum(kind_counts[kind][key] for kind in KINDS)


def total_changed(kind_counts):
    """Return the number of view and sheet visibility changes for all kinds."""
    return (total_count(kind_counts, "view_changed") +
            total_count(kind_counts, "sheet_changed"))


def count_lines(counts, action_word):
    """Return Markdown result lines for one kind's counts.

    Args:
        counts: One kind's mapping from ``new_kind_counts``.
        action_word: Past-tense action, such as ``"hidden"``.

    Returns:
        A list of Markdown strings in the established report order.
    """
    return [
        u"**Changed in views:** {}".format(counts["view_changed"]),
        u"**Changed on sheets:** {}".format(counts["sheet_changed"]),
        u"**Already {}:** {}".format(action_word, counts["already"]),
        u"**Skipped (not hideable):** {}".format(counts["not_hideable"]),
        u"**Failed (state/write error):** {}".format(counts["failed"]),
    ]


def report_lines(kind_counts, action_word, symbols_found):
    """Return the per-kind Markdown result section of the completion report.

    Args:
        kind_counts: Mapping produced by ``new_kind_counts``.
        action_word: Past-tense action, such as ``"hidden"``.
        symbols_found: Whether any matching symbol instance exists. When no
            symbol is found, the established notes-only report is returned
            unchanged so models without the symbol family see no difference.

    Returns:
        A list of Markdown strings.
    """
    if not symbols_found:
        return count_lines(kind_counts[KIND_NOTE], action_word)
    lines = []
    for kind in KINDS:
        lines.append(u"## {}".format(KIND_LABELS[kind]))
        lines.extend(count_lines(kind_counts[kind], action_word))
    return lines
