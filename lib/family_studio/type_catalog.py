# -*- coding: utf-8 -*-
"""Read Revit type catalogs (the .txt that sits beside a family .rfa).

A type catalog lets a family offer many types without storing them all in
the .rfa. Revit only uses it when it has the family's base name and sits in
the same folder, so Family Studio looks for it the same way: next to the
.rfa the user picked, wherever that folder is (local, mapped drive or UNC).

Format (Autodesk): the first line is a header whose first cell is empty and
whose other cells are ``Name##TYPE##UNITS``; each following line is
``TypeName,value,value,...``. Cells may be double-quoted. Files are often
UTF-16 ("Unicode" in Notepad) but can be UTF-8 or ANSI.

Host-independent: no Revit API, IronPython 2.7 and CPython 3 compatible.
"""
from __future__ import unicode_literals

import io
import os

CATALOG_EXTENSION = '.txt'

# Readable unit labels for common catalog unit tokens; anything else is
# shown lowercased with spaces, so unknown units still display sensibly.
_UNIT_LABELS = {
    'INCHES': 'in',
    'FEET': 'ft',
    'MILLIMETERS': 'mm',
    'CENTIMETERS': 'cm',
    'METERS': 'm',
    'SQUARE_INCHES': 'in²',
    'SQUARE_FEET': 'ft²',
    'SQUARE_MILLIMETERS': 'mm²',
    'SQUARE_CENTIMETERS': 'cm²',
    'SQUARE_METERS': 'm²',
    'CUBIC_INCHES': 'in³',
    'CUBIC_FEET': 'ft³',
    'CUBIC_MILLIMETERS': 'mm³',
    'CUBIC_CENTIMETERS': 'cm³',
    'CUBIC_METERS': 'm³',
    'SQUARE_FEET_PER_FOOT': 'ft²/ft',
    'SQUARE_METERS_PER_METER': 'm²/m',
    'INCHES_TO_THE_FOURTH_POWER': 'in⁴',
    'INCHES_TO_THE_SIXTH_POWER': 'in⁶',
    'MILLIMETERS_TO_THE_SIXTH_POWER': 'mm⁶',
    'MILLIMETERS_TO_THE_FOURTH_POWER': 'mm⁴',
    'CENTIMETERS_TO_THE_FOURTH_POWER': 'cm⁴',
    'POUNDS_MASS_PER_FOOT': 'lb/ft',
    'POUNDS_FORCE_PER_FOOT': 'plf',
    'KILOGRAMS_MASS_PER_METER': 'kg/m',
    'DEGREES': '°',
}


def catalog_path_for(family_path, listdir=os.listdir, exists=os.path.exists):
    """Return the type catalog beside ``family_path``, or None.

    The catalog must share the family's base name. A case-insensitive
    match is accepted so the lookup also works where the file system is
    case-sensitive.
    """
    folder, file_name = os.path.split(family_path)
    base = os.path.splitext(file_name)[0]
    candidate = os.path.join(folder, base + CATALOG_EXTENSION)
    if exists(candidate):
        return candidate
    wanted = (base + CATALOG_EXTENSION).lower()
    try:
        names = listdir(folder or '.')
    except (OSError, IOError):
        return None
    for name in names:
        if name.lower() == wanted:
            return os.path.join(folder, name)
    return None


def decode_catalog_bytes(data):
    """Decode catalog bytes, detecting UTF-16/UTF-8 BOMs and BOM-less UTF-16."""
    if data[:2] in (b'\xff\xfe', b'\xfe\xff'):
        return data.decode('utf-16')
    if data[:3] == b'\xef\xbb\xbf':
        return data[3:].decode('utf-8')
    sample = data[:400]
    if sample and sample.count(b'\x00') * 4 >= len(sample):
        # BOM-less UTF-16: ASCII text has every other byte zero.
        odd_zeros = sample[1::2].count(b'\x00')
        even_zeros = sample[0::2].count(b'\x00')
        return data.decode('utf-16-le' if odd_zeros >= even_zeros else 'utf-16-be')
    try:
        return data.decode('utf-8')
    except UnicodeDecodeError:
        return data.decode('cp1252')


def split_csv_line(line):
    """Split one catalog line on commas, honouring double quotes."""
    cells = []
    current = []
    in_quotes = False
    index = 0
    while index < len(line):
        char = line[index]
        if in_quotes:
            if char == '"':
                if index + 1 < len(line) and line[index + 1] == '"':
                    current.append('"')
                    index += 1
                else:
                    in_quotes = False
            else:
                current.append(char)
        elif char == '"':
            in_quotes = True
        elif char == ',':
            cells.append(''.join(current).strip())
            current = []
        else:
            current.append(char)
        index += 1
    cells.append(''.join(current).strip())
    return cells


class CatalogColumn(object):
    """One catalog parameter column: ``Name##TYPE##UNITS``."""

    def __init__(self, raw):
        parts = raw.split('##')
        self.raw = raw
        self.name = parts[0].strip()
        self.kind = parts[1].strip().upper() if len(parts) > 1 else 'OTHER'
        self.units = parts[2].strip().upper() if len(parts) > 2 else ''

    @property
    def unit_label(self):
        if not self.units or self.units == 'GENERAL':
            return ''
        return _UNIT_LABELS.get(self.units, self.units.lower().replace('_', ' '))

    @property
    def label(self):
        unit = self.unit_label
        return '{} ({})'.format(self.name, unit) if unit else self.name


class CatalogType(object):
    """One catalog row: a type name and its values in column order."""

    def __init__(self, name, values):
        self.name = name
        self.values = values

    def properties(self, columns):
        """Return ``[(column, value)]`` pairs, skipping columns with no value."""
        return [(column, value) for column, value in zip(columns, self.values)
                if value != '']


class TypeCatalog(object):
    """Parsed type catalog: ordered columns and types."""

    def __init__(self, columns, types, path=None, skipped_lines=None):
        self.columns = columns
        self.types = types
        self.path = path
        self.skipped_lines = skipped_lines or []

    @property
    def type_names(self):
        return [item.name for item in self.types]


def parse_catalog(text, path=None):
    """Parse catalog text into a TypeCatalog.

    Blank lines are ignored. Rows with no type name are recorded in
    ``skipped_lines`` (1-based) rather than raising, so one bad line never
    hides the rest of the catalog. Short rows are padded; extra cells are
    kept off the column list.
    """
    lines = text.splitlines()
    header_index = None
    for index, line in enumerate(lines):
        if line.strip():
            header_index = index
            break
    if header_index is None:
        raise ValueError('Type catalog is empty.')
    header = split_csv_line(lines[header_index])
    columns = [CatalogColumn(cell) for cell in header[1:]]
    types = []
    skipped = []
    for index in range(header_index + 1, len(lines)):
        line = lines[index]
        if not line.strip():
            continue
        cells = split_csv_line(line)
        name = cells[0]
        if not name:
            skipped.append(index + 1)
            continue
        values = cells[1:len(columns) + 1]
        values.extend([''] * (len(columns) - len(values)))
        types.append(CatalogType(name, values))
    return TypeCatalog(columns, types, path=path, skipped_lines=skipped)


def partition_new_types(picked_names, existing_names):
    """Split picked catalog types into ones to load and ones already present.

    Revit type names are case-insensitive within a family (picking
    ``W12x26`` matches an existing ``W12X26``), so matching ignores case and
    surrounding spaces. Loading an existing type again would overwrite it,
    so callers load only ``to_load`` and reuse the types in ``already``.

    Returns ``(to_load, already)`` where ``to_load`` keeps pick order with
    repeats removed, and ``already`` maps each picked name to the existing
    project name it matched.
    """
    existing = {}
    for name in existing_names:
        existing.setdefault(name.strip().lower(), name)
    to_load = []
    already = {}
    seen = set()
    for name in picked_names:
        key = name.strip().lower()
        if key in seen:
            continue
        seen.add(key)
        if key in existing:
            already[name] = existing[key]
        else:
            to_load.append(name)
    return to_load, already


def family_name_for_file(family_path):
    """Return the family name Revit gives a loaded .rfa: its file base name."""
    return os.path.splitext(os.path.basename(family_path))[0]


def find_loaded_family(family_path, category_key, project_families):
    """Return the id of the project family a .rfa would reload, or None.

    Revit treats a family as already loaded when a project family in the
    same category has the same name (case-insensitive) as the file. This
    mirrors that rule, so it never selects a family from another category.
    FSP-002 found that the load-then-roll-back alternative returns a
    temporary replacement element in Revit 2026, so it cannot identify the
    existing family.

    ``project_families`` is an iterable of ``(family_id, name, category_key)``.
    Returns None when nothing matches or the match is ambiguous.
    """
    wanted = family_name_for_file(family_path).strip().lower()
    matches = [family_id for family_id, name, category in project_families
               if category == category_key and name.strip().lower() == wanted]
    return matches[0] if len(matches) == 1 else None


def find_types_in_other_families(type_names, category_key, project_types,
                                 own_family_id=None):
    """Find picked type names that already exist in OTHER families.

    Catches duplicate content that Revit itself allows, such as ``W6x16``
    in both ``W Shapes`` and ``W Shapes - Copy`` (a copied file is a
    different family to Revit). Matching is case-insensitive and limited to
    the same category; types of ``own_family_id`` are ignored because those
    are handled by ``partition_new_types``.

    ``project_types`` is an iterable of
    ``(type_id, type_name, family_id, family_name, category_key)``.
    Returns ``{picked_name: [(type_id, family_name), ...]}`` for names with
    at least one match, each list sorted by family name.
    """
    wanted = {}
    for name in type_names:
        wanted.setdefault(name.strip().lower(), name)
    found = {}
    for type_id, type_name, family_id, family_name, category in project_types:
        if category != category_key or family_id == own_family_id:
            continue
        picked = wanted.get(type_name.strip().lower())
        if picked is not None:
            found.setdefault(picked, []).append((type_id, family_name))
    for matches in found.values():
        matches.sort(key=lambda match: match[1].lower())
    return found


def read_catalog(path):
    """Read and parse the catalog file at ``path``."""
    with io.open(path, 'rb') as handle:
        data = handle.read()
    return parse_catalog(decode_catalog_bytes(data), path=path)
