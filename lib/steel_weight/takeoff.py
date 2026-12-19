# -*- coding: utf-8 -*-
"""Roll up modeled steel quantities for the size breakdown CSV."""
from __future__ import unicode_literals

import codecs
import csv
import math
import re
import sys


GROUPS = ('Girders', 'Joists', 'Columns', 'Review - unclassified framing')
CSV_HEADER = (
    'Group', 'Size', 'Element Count', 'Known Length (ft)',
    'Known Weight (US short tons)', 'Members Missing Length',
    'Members Missing Weight', 'Weight Basis',
)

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
    return GROUPS[3]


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
    for group, size, length_ft, weight_per_ft, weight_basis in members:
        shape = _US_W_SHAPE.match(size)
        size_key = ('W', int(shape.group(1)), float(shape.group(2))) if shape else size.upper()
        key = (group, size_key)
        if key not in summaries:
            summaries[key] = {
                'group': group, 'size': size, 'count': 0, 'length': 0.0,
                'weight_lb': 0.0, 'missing_length': 0, 'missing_weight': 0,
                'weight_bases': set(),
            }
        row = summaries[key]
        row['count'] += 1
        if length_ft is None:
            row['missing_length'] += 1
        else:
            row['length'] += length_ft
        if length_ft is None or weight_per_ft is None:
            row['missing_weight'] += 1
        else:
            row['weight_lb'] += length_ft * weight_per_ft
            row['weight_bases'].add(weight_basis)
    return sorted(summaries.values(), key=lambda row: (GROUPS.index(row['group']), row['size'].upper()))


def _csv_row(row):
    length_ft = row['length']
    weight_tons = row['weight_lb'] / 2000.0
    size = row['size']
    if size.lstrip().startswith(('=', '+', '-', '@')) or size.startswith(('\t', '\r', '\n')):
        size = "'" + size
    return (
        row['group'], size, str(row['count']),
        '{:.3f}'.format(length_ft) if row['missing_length'] < row['count'] else '',
        '{:.4f}'.format(weight_tons) if row['missing_weight'] < row['count'] else '',
        str(row['missing_length']), str(row['missing_weight']),
        ', '.join(sorted(row['weight_bases'])),
    )


def write_breakdown(path, summaries):
    rows = [CSV_HEADER] + [_csv_row(summary) for summary in summaries]
    if sys.version_info[0] < 3:
        with open(path, 'wb') as stream:
            stream.write(codecs.BOM_UTF8)
            csv.writer(stream).writerows([value.encode('utf-8') for value in row] for row in rows)
    else:
        with open(path, 'w', encoding='utf-8-sig', newline='') as stream:
            csv.writer(stream).writerows(rows)
