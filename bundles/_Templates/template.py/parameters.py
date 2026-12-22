# -*- coding: utf-8 -*-
__title__   = "Samples - Revit API Parameters"
__version__ = "v0.0"
__doc__     = """Version = 0.0
Date    = 12.21.2026
Status: Stable
_____________________________________________________________________
Description:
Examples for looking up, reading, writing, and enumerating element
parameters, including checking loaded parameter definitions.

_____________________________________________________________________
How-To:
1. Choose an example and supply the element and parameter it expects.
2. Use a disposable project to try the parameter-writing examples.

_____________________________________________________________________
Last Updates:
- [12.21.2026] v0.0 - Added the inline tooltip to the local snippet."""


# ╦╔╦╗╔═╗╔═╗╦═╗╔╦╗╔═╗
# ║║║║╠═╝║ ║╠╦╝ ║ ╚═╗
# ╩╩ ╩╩  ╚═╝╩╚═ ╩ ╚═╝
# ==================================================================
# Imports
# ------------------------------------------------------------------

from Autodesk.Revit.DB import *
from Autodesk.Revit.UI.Selection import ISelectionFilter, Selection, ObjectType


# ╦  ╦╔═╗╦═╗╦╔═╗╔╗ ╦  ╔═╗╔═╗
# ╚╗╔╝╠═╣╠╦╝║╠═╣╠╩╗║  ║╣ ╚═╗
#  ╚╝ ╩ ╩╩╚═╩╩ ╩╚═╝╩═╝╚═╝╚═╝
# ==================================================================
# Variables
# ------------------------------------------------------------------

doc       = __revit__.ActiveUIDocument.Document #type:Document
uidoc     = __revit__.ActiveUIDocument          

# Class for selection methods...
selection = uidoc.Selection                     #type: Selection


# ==================================================================
# GET PARAMETER
# ------------------------------------------------------------------

# Get Built-In Parameters
comments = picked_object.get_Parameter(BuiltInParameter.ALL_MODEL_INSTANCE_COMMENTS)
mark     = picked_object.get_Parameter(BuiltInParameter.ALL_MODEL_MARK)
el_type  = picked_object.get_Parameter(BuiltInParameter.ELEM_TYPE_PARAM)
#💡 You can check BuilltInParameter wit RevitLookup under Parameters -> Definition -> BuiltInParameter (p.Definition.BuiltInParameter)

# Get Shared/Project Parameters (by name)
custom_p1 = picked_object.LookupParameter("P_NAME_1")
custom_p2 = picked_object.LookupParameter("P_NAME_1") 

#Pro Tip: Ensure shared parameter exists...
if custom_p1:
    # Do Something...
    pass


# ==================================================================
# READ PARAMETER
# ------------------------------------------------------------------

# Read Parameter Value
param = ... #Get parameter
    
# Choose One depending on StorageType!
value = param.AsString()        # for StorageType.String
value = param.AsInteger()       # for StorageType.Integer
value = param.AsDouble()        # for StorageType.Double
value = param.AsElementId()     # for StorageType.ElementId
value = param.AsValueString()   # Useful for StorageType.ElementId as it will give you its name instead of id

# 🧠 In general it's very logical. 
# If you work with text paramtert -> AsString
# if it's Whole number or Yes/No -> AsInteger
# ...


# ==================================================================
# SET PARAMETER
# ------------------------------------------------------------------

#🟠 Set Parameter Values
# Parameter should not be IsReadOnly!
# Make sure you use Transaction to allow changes in the project
# Provide values in the correct StorageType. You can check p.StorageType Property. (String/Integer/Double/ElementId)

with Transaction(doc, __title__) as t:
    t.Start()

    comments.Set('EF-Comment')  #StorageType.String
    mark.Set('EF-Mark')         #StorageType.String
    custom_p1.Set(69)           #StorageType.Integer

    t.Commit()


# ==================================================================
# SCAN ALL ELEMENT PARAMETERS
# ------------------------------------------------------------------

#🟧 Pick Object to work with parameters
ref_picked_object = selection.PickObject(ObjectType.Element)
picked_object     = doc.GetElement(ref_picked_object)

#--------------------------------------------------
#🟠 Get All Instance/Type Parameters
# Keep in mind that you can't get Type parameters from an Instance.
#     You can get Instance Parameters from an Instance
# And You can get Type     Parameters from a  Type
# You can always get a type with .GetTypeId()

instance_params = picked_object.Parameters

# Get Type Parameters from Type!
picked_object_type = doc.GetElement(picked_object.GetTypeId())
type_params        = picked_object_type.Parameters

#--------------------------------------------------
#🟠 Read Parameter Properties
def get_param_value(param):
    """Get a value from a Parameter based on its StorageType."""
    value = None
    if param.StorageType == StorageType.Double:      value = param.AsDouble()
    elif param.StorageType == StorageType.ElementId: value = param.AsElementId()
    elif param.StorageType == StorageType.Integer:   value = param.AsInteger()
    elif param.StorageType == StorageType.String:    value = param.AsString()
    return value

# Read All Instance Parameters of an Element
for p in picked_object.Parameters:
    print("Name: {}".format(p.Definition.Name))
    print("ParameterGroup: {}".format(p.Definition.ParameterGroup))
    print("BuiltInParameter: {}".format(p.Definition.BuiltInParameter))
    print("IsReadOnly: {}".format(p.IsReadOnly))
    print("HasValue: {}".format(p.HasValue))
    print("IsShared: {}".format(p.IsShared))
    print("StorageType: {}".format(p.StorageType))
    print("Value: {}".format(get_param_value(p)))
    print("AsValueString(): {}".format(p.AsValueString()))
    print('-'*100)


# ==================================================================
# CHECK LOADED PARAMETERS
# ------------------------------------------------------------------

#🟠 Check Loaded Parameters / Ensure SharedParameter Loaded

def check_loaded_params(list_p_names):
    """Check if any parameters from provided list are missing in the project
    :param list_p_names: List of Parameter Names
    :return:             List of Missing Parameter Names"""
    # 📃 Get Parameter Bindings Map.
    bm = doc.ParameterBindings

    # 💡 Create a forward iterator
    itor = bm.ForwardIterator()
    itor.Reset()

    #ITerate over the map
    loaded_parameters = []
    while itor.MoveNext():
        try:
            d = itor.Key
            loaded_parameters.append(d.Name)
        except:
            pass

    # ✅ Check if Parameters are loaded:
    missing_params = [p_name for p_name in list_p_names if p_name not in loaded_parameters]

    # 👆 This is same as this 👇 just one-liner vs multi-line.

    # missing_params = []
    # for p_name in req_params:
    #     if p_name not in loaded_parameters:
    #         missing_params.append(p_name)

    return missing_params
