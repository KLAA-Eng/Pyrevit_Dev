# -*- coding: utf-8 -*-
"""Match spreadsheet rows to Revit beams and family types.

Beams are passed in as plain ``(beam_id, mark)`` tuples so the logic can be
tested without Revit.
"""
from __future__ import unicode_literals

from .rows import normalize_mark


def index_rows(rows):
    """Index rows by normalized mark, keeping the first occurrence.

    The graph used ``List.IndexOf``, so a duplicated mark always resolved to
    the first row; later duplicates are reported instead of silently ignored.

    Args:
        rows: Iterable of BeamRow objects.

    Returns:
        A tuple ``(by_mark, duplicates)`` where ``by_mark`` maps mark to its
        first BeamRow and ``duplicates`` lists the ignored later BeamRows.
    """
    by_mark = {}
    duplicates = []
    for row in rows:
        if row.mark in by_mark:
            duplicates.append(row)
        else:
            by_mark[row.mark] = row
    return by_mark, duplicates


class MatchResult(object):
    """Result of matching beams to rows.

    Attributes:
        matches: List of ``(beam_id, row)`` pairs in beam input order.
        unmatched_beams: List of ``(beam_id, mark, reason)`` tuples.
        unmatched_rows: List of ``(row, reason)`` tuples in sheet order.
        duplicate_rows: Rows ignored because an earlier row used the mark.
    """

    def __init__(self):
        self.matches = []
        self.unmatched_beams = []
        self.unmatched_rows = []
        self.duplicate_rows = []


def match_beams(beams, rows, other_beams=None):
    """Match candidate beams to spreadsheet rows by mark.

    Several beams with the same mark all receive that row's data, as in the
    graph. Unlike the graph, a beam with no matching row is left unchanged
    (Dynamo's ``GetItemAtIndex(-1)`` silently took the last row).

    Args:
        beams: Iterable of ``(beam_id, mark_text)`` for candidate beams.
        rows: Iterable of BeamRow objects in sheet order.
        other_beams: Optional iterable of ``(beam_id, mark_text)`` for framing
            outside the candidate family, used only to explain unmatched rows.

    Returns:
        A MatchResult.
    """
    result = MatchResult()
    by_mark, result.duplicate_rows = index_rows(rows)
    used_marks = set()
    for beam_id, mark_text in beams:
        mark = normalize_mark(mark_text)
        if not mark:
            result.unmatched_beams.append((beam_id, mark_text or '', 'Mark is blank'))
            continue
        row = by_mark.get(mark)
        if row is None:
            result.unmatched_beams.append(
                (beam_id, mark_text, 'Mark not found in spreadsheet'))
            continue
        used_marks.add(mark)
        result.matches.append((beam_id, row))

    other_marks = set(normalize_mark(mark) for _, mark in (other_beams or []))
    for row in rows:
        if row.mark in used_marks or by_mark.get(row.mark) is not row:
            continue
        if row.mark in other_marks:
            reason = 'Mark found only on framing of another family'
        else:
            reason = 'No beam with this mark'
        result.unmatched_rows.append((row, reason))
    return result


def resolve_type_names(rows, type_names):
    """Map each row shape to an available family type name.

    Matching is exact first, then case-insensitive, because the graph compared
    the shape text with the family type names exactly.

    Args:
        rows: Iterable of BeamRow objects.
        type_names: Iterable of type names in the framing family.

    Returns:
        A tuple ``(shape_to_type, missing_shapes)`` where ``shape_to_type``
        maps each found shape to the type name and ``missing_shapes`` is a
        sorted list of shapes with no type. Blank shapes are ignored.
    """
    names = list(type_names)
    lowered = {}
    for name in names:
        lowered.setdefault(name.lower(), name)
    shape_to_type = {}
    missing = set()
    for row in rows:
        shape = row.shape
        if not shape or shape in shape_to_type:
            continue
        if shape in names:
            shape_to_type[shape] = shape
        elif shape.lower() in lowered:
            shape_to_type[shape] = lowered[shape.lower()]
        else:
            missing.add(shape)
    return shape_to_type, sorted(missing)
