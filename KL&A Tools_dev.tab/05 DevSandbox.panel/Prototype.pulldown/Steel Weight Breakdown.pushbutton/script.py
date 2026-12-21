# -*- coding: utf-8 -*-

__title__ = 'Steel Weight Breakdown'
__version__ = 'v0.0'

import os
import tempfile

from System import Exception as DotNetException
from System.IO import File
from pyrevit import DB, forms, revit
from pyrevit.revit.db.query import get_name

from steel_weight.drafting import write_drafting_tables
from steel_weight.takeoff import (
    UNCLASSIFIED, WEIGHT_GROUPS, member_group, positive_quantity, summarize_members,
    wide_flange_lb_per_foot, write_breakdown_csv,
)


def _double(parameter):
    if parameter and parameter.HasValue and parameter.StorageType == DB.StorageType.Double:
        return parameter.AsDouble()
    return None


def _level_elevation(doc, element, level_parameter, offset_parameter):
    parameter = element.get_Parameter(level_parameter)
    level = doc.GetElement(parameter.AsElementId()) if parameter and parameter.HasValue else None
    if isinstance(level, DB.Level):
        offset = _double(element.get_Parameter(offset_parameter)) or 0.0
        return level.ProjectElevation + offset
    return None


def _length_ft(doc, element, is_column):
    parameters = DB.BuiltInParameter
    for parameter_id in (parameters.STRUCTURAL_FRAME_CUT_LENGTH, parameters.INSTANCE_LENGTH_PARAM):
        length = positive_quantity(_double(element.get_Parameter(parameter_id)))
        if length is not None:
            return length
    location = element.Location
    if isinstance(location, DB.LocationCurve):
        return positive_quantity(location.Curve.Length)
    if is_column and isinstance(location, DB.LocationPoint):
        base = _level_elevation(doc, element, parameters.FAMILY_BASE_LEVEL_PARAM,
                                parameters.FAMILY_BASE_LEVEL_OFFSET_PARAM)
        top = _level_elevation(doc, element, parameters.FAMILY_TOP_LEVEL_PARAM,
                               parameters.FAMILY_TOP_LEVEL_OFFSET_PARAM)
        if base is not None and top is not None:
            return positive_quantity(top - base)
    return None


def _linear_weight(parameter):
    value = positive_quantity(_double(parameter))
    if value is None:
        return None
    spec = parameter.Definition.GetDataType()
    units = DB.UnitTypeId
    if spec == DB.SpecTypeId.WeightPerUnitLength:
        return DB.UnitUtils.ConvertFromInternalUnits(value, units.PoundsForcePerFoot)
    if spec == DB.SpecTypeId.MassPerUnitLength:
        return DB.UnitUtils.ConvertFromInternalUnits(value, units.PoundsMassPerFoot)
    return None


def _weight_per_foot(element, symbol, size):
    nominal = DB.BuiltInParameter.STRUCTURAL_SECTION_COMMON_NOMINAL_WEIGHT
    for owner in (element, symbol):
        value = _linear_weight(owner.get_Parameter(nominal))
        if value is not None:
            return value
    for owner in (element, symbol):
        for name in ('Weight per Foot', 'Weight per Length', 'Weight per Unit Length',
                     'Nominal Weight', 'Linear Weight', 'Mass per Unit Length', 'Weight'):
            for parameter in owner.GetParameters(name):
                value = _linear_weight(parameter)
                if value is not None:
                    return value
    if size.upper() == '2L5X5X3/8':
        return 24.6  # Published nominal weight for two L5x5x3/8 angles.
    return wide_flange_lb_per_foot(size)


def _members(doc):
    categories = DB.BuiltInCategory
    for category in (categories.OST_StructuralFraming, categories.OST_StructuralColumns):
        is_column = category == categories.OST_StructuralColumns
        elements = DB.FilteredElementCollector(doc).OfCategory(category).WhereElementIsNotElementType()
        for element in elements:
            if not isinstance(element, DB.FamilyInstance):
                continue
            option = element.DesignOption
            if option is not None and not option.IsPrimary:
                continue
            if element.StructuralMaterialType != DB.Structure.StructuralMaterialType.Steel:
                continue
            symbol = element.Symbol
            size = get_name(symbol).strip() or 'Unspecified'
            usage = '' if is_column else element.StructuralUsage.ToString()
            group = member_group(is_column, usage, symbol.FamilyName, size)
            if group is not None:
                weight = _weight_per_foot(element, symbol, size) if group in WEIGHT_GROUPS else None
                yield group, size, _length_ft(doc, element, is_column), weight


def _save_csv(path, group, summaries, overwrite):
    # Publish a complete file so a write failure leaves any existing export intact.
    handle, temporary_path = tempfile.mkstemp(suffix='.tmp', dir=os.path.dirname(path))
    os.close(handle)
    try:
        write_breakdown_csv(temporary_path, group, summaries)
        if overwrite and File.Exists(path):
            File.Replace(temporary_path, path, None)
        else:
            File.Move(temporary_path, path)
    finally:
        if File.Exists(temporary_path):
            File.Delete(temporary_path)


def _export_csvs(summaries):
    folder = forms.pick_folder(title='Choose a folder for the Beams and Columns CSVs')
    if not folder:
        return []

    exports = (
        ('Girders', os.path.join(folder, 'Steel Weight Breakdown - Beams.csv')),
        ('Columns', os.path.join(folder, 'Steel Weight Breakdown - Columns.csv')),
    )
    existing = set(path for group, path in exports if File.Exists(path))
    if existing:
        names = '\n'.join(os.path.basename(path) for group, path in exports if path in existing)
        replace = forms.alert('Replace these CSV files?\n\n' + names, title=__title__,
                              ok=False, yes=True, no=True)
        if not replace:
            return []

    messages = []
    for group, path in exports:
        try:
            _save_csv(path, group, summaries, overwrite=path in existing)
            messages.append('Saved {}'.format(path))
        except (IOError, OSError, DotNetException) as error:
            messages.append('Could not save {}.\n{}'.format(path, error))
    return messages


def main():
    doc = revit.doc
    if doc is None or doc.IsFamilyDocument:
        forms.alert('Open a Revit project to create steel weight tables.', title=__title__)
        return
    summaries = summarize_members(_members(doc))
    try:
        views = write_drafting_tables(doc, summaries)
    except (ValueError, DotNetException) as error:
        forms.alert('The drafting tables could not be updated.\n\n{}'.format(error), title=__title__)
        return
    reported = [row for row in summaries if row['group'] != UNCLASSIFIED]
    unclassified = sum(row['count'] for row in summaries if row['group'] == UNCLASSIFIED)
    missing_length = sum(row['missing_length'] for row in reported)
    missing_weight = sum(row['missing_weight'] for row in reported)
    message = 'Updated these drafting views:\n' + '\n'.join(view.Name for view in views)
    if unclassified:
        message += '\n\nUnclassified framing outside the tables: {}'.format(unclassified)
    if missing_length or missing_weight:
        message += ('\n\nMembers without length: {}\nGirders or columns without weight: {}'
                    '\nAn asterisk marks a partial total. A dash marks an unavailable quantity.'
                    ).format(missing_length, missing_weight)
    forms.alert('\n\n'.join([message] + _export_csvs(summaries)), title=__title__)


if __name__ == '__main__':
    main()
