# -*- coding: utf-8 -*-
"""Classify and summarize steel quantities for the drafting tables."""
from __future__ import unicode_literals

import math
import re
from decimal import Decimal, ROUND_HALF_UP


TABLE_GROUPS = ('Girders', 'Joists', 'Columns')
UNCLASSIFIED = 'Review - unclassified framing'
GROUPS = TABLE_GROUPS + (UNCLASSIFIED,)

_JOIST_GIRDER = re.compile(r'\bjoist[\s_-]+girder\b', re.I)
_JOIST_NAME = re.compile(r'\bjoist\b|^\s*\d+\s*(?:K|LH|DLH)\s*\d+[A-Z]?\s*$', re.I)
_GIRDER_NAME = re.compile(r'\bgirder\b', re.I)
_US_W_SHAPE = re.compile(r'^\s*W\s*([0-9]+)\s*[X×]\s*([0-9]+(?:\.[0-9]+)?)\s*$', re.I)


def member_group(is_column, usage, family, size):
    if is_column:
        return GROUPS[2]
    if usage not in ('Girder', 'Joist', 'Automatic', 'Undefined', 'Other'):
        return None
    label = '{} {}'.format(family, size)
    if usage == 'Girder' or _JOIST_GIRDER.search(label):
        return GROUPS[0]
    if usage == 'Joist' or _JOIST_NAME.search(label) or _JOIST_NAME.search(size):
        return GROUPS[1]
    if _GIRDER_NAME.search(label):
        return GROUPS[0]
    return UNCLASSIFIED


def positive_quantity(value):
    if value is not None and value > 0 and not (math.isnan(value) or math.isinf(value)):
        return value
    return None


def wide_flange_lb_per_foot(size):
    """Read the weight suffix of an unambiguous US customary W designation."""
    match = _US_W_SHAPE.match(size)
    if match and 4 <= int(match.group(1)) <= 60:
        return positive_quantity(float(match.group(2)))
    return None


def summarize_members(members):
    summaries = {}
    for group, size, length_ft, weight_per_ft in members:
        shape = _US_W_SHAPE.match(size)
        size_key = ('W', int(shape.group(1)), float(shape.group(2))) if shape else size.upper()
        key = (group, size_key)
        if key not in summaries:
            summaries[key] = {
                'group': group, 'size': size, 'count': 0, 'length': 0.0,
                'weight_lb': 0.0, 'missing_length': 0, 'missing_weight': 0,
            }
        row = summaries[key]
        row['count'] += 1
        if length_ft is None:
            row['missing_length'] += 1
        else:
            row['length'] += length_ft
        if group in ('Girders', 'Columns'):
            if length_ft is None or weight_per_ft is None:
                row['missing_weight'] += 1
            else:
                row['weight_lb'] += length_ft * weight_per_ft
    return sorted(summaries.values(), key=_size_sort_key)


def _size_sort_key(row):
    tokens = re.split(r'([0-9]+)', row['size'].upper())
    size_key = tuple(int(token) if index % 2 else token
                     for index, token in enumerate(tokens))
    return GROUPS.index(row['group']), size_key


def table_headers(group):
    headers = ('SIZE', 'COUNT', 'LENGTH (FT)')
    return headers if group == 'Joists' else headers + ('WEIGHT (TONS)',)


def _quantity_text(value, count, missing, places):
    if count and missing == count:
        return '-'
    unit = Decimal(1).scaleb(-places)
    rounded = Decimal(str(value)).quantize(unit, rounding=ROUND_HALF_UP)
    text = '{:,.0f}'.format(float(rounded)) if places == 0 else '{:,.1f}'.format(float(rounded))
    return text + '*' if missing else text


def _table_row(group, row):
    count = row['count']
    values = (
        row['size'], '{:,d}'.format(count),
        _quantity_text(row['length'], count, row['missing_length'], 0),
    )
    if group != 'Joists':
        weight = _quantity_text(row['weight_lb'] / 2000.0, count, row['missing_weight'], 1)
        values += (weight,)
    return values


def table_rows(group, summaries):
    """Return headings, formatted size rows, and totals rounded after summation."""
    rows = [row for row in summaries if row['group'] == group]
    total = {'size': 'TOTAL', 'count': sum(row['count'] for row in rows),
             'length': math.fsum(row['length'] for row in rows),
             'weight_lb': math.fsum(row['weight_lb'] for row in rows),
             'missing_length': sum(row['missing_length'] for row in rows),
             'missing_weight': sum(row['missing_weight'] for row in rows)}
    return [table_headers(group)] + [_table_row(group, row) for row in rows + [total]]
