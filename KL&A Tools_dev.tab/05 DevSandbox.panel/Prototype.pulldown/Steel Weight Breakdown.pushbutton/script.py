# -*- coding: utf-8 -*-

__title__ = 'Steel Weight Breakdown'
__version__ = 'v0.0'

import os
import tempfile

from System import Exception as DotNetException
from System.IO import File
from pyrevit import DB, forms, revit

from steel_weight.takeoff import (
    GROUPS, member_group, positive_quantity, summarize_members,
    wide_flange_lb_per_foot, write_breakdown,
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
            return value, 'Revit nominal weight'
    for owner in (element, symbol):
        for name in ('Weight per Foot', 'Weight per Length', 'Weight per Unit Length',
                     'Nominal Weight', 'Linear Weight', 'Mass per Unit Length', 'Weight'):
            for parameter in owner.GetParameters(name):
                value = _linear_weight(parameter)
                if value is not None:
                    return value, 'Revit linear weight'
    value = wide_flange_lb_per_foot(size)
    if value is not None:
        return value, 'AISC W designation'
    return None, None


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
            size = DB.Element.Name.GetValue(symbol).strip() or 'Unspecified'
            usage = '' if is_column else element.StructuralUsage.ToString()
            group = member_group(is_column, usage, symbol.FamilyName, size)
            if group is not None:
                weight, basis = _weight_per_foot(element, symbol, size)
                yield group, size, _length_ft(doc, element, is_column), weight, basis


def _save_csv(path, summaries):
    handle, temporary_path = tempfile.mkstemp(suffix='.tmp', dir=os.path.dirname(path))
    os.close(handle)
    try:
        write_breakdown(temporary_path, summaries)
        if File.Exists(path):
            File.Replace(temporary_path, path, None)
        else:
            File.Move(temporary_path, path)
    finally:
        if File.Exists(temporary_path):
            File.Delete(temporary_path)


def main():
    doc = revit.doc
    if doc is None or doc.IsFamilyDocument:
        forms.alert('Open a Revit project to export its steel members.', title=__title__)
        return
    summaries = summarize_members(_members(doc))
    if not summaries:
        forms.alert('No eligible steel framing or columns were found in the host model.', title=__title__)
        return
    path = forms.save_file(files_filter='CSV files (*.csv)|*.csv',
                           default_name='Steel Weight Breakdown.csv', title=__title__)
    if not path:
        return
    try:
        _save_csv(path, summaries)
    except (IOError, OSError, DotNetException) as error:
        forms.alert('The CSV could not be saved.\n\n{}'.format(error), title=__title__)
        return
    review = sum(row['count'] for row in summaries if row['group'] == GROUPS[3])
    missing_weight = sum(row['missing_weight'] for row in summaries)
    message = ('Saved the steel weight breakdown to:\n{}\n\n'
               'Unclassified framing: {}\nMembers without computed weight: {}')
    forms.alert(message.format(path, review, missing_weight), title=__title__)


if __name__ == '__main__':
    main()
