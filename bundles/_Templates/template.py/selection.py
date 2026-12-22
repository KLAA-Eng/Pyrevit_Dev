# -*- coding: utf-8 -*-
__title__   = "Samples - Revit API Selection"
__version__ = "v0.0"
__doc__     = """Version = 0.0
Date    = 12.21.2026
Status: Stable
_____________________________________________________________________
Description:
Examples for reading the current selection, picking objects or points,
using selection filters, and setting the Revit UI selection.

_____________________________________________________________________
How-To:
1. Choose the selection example that fits the command.
2. Try it in an interactive Revit session with a document open.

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
# GET SELECTED ELEMENTS
# ------------------------------------------------------------------

#1️⃣ Get Selected Elements
sel_elem_ids = uidoc.Selection.GetElementIds()
sel_elems    = [doc.GetElement(e_id) for e_id in sel_elem_ids]

# Quick and Simple Filter (Optionally)
filtered_elements = [el for el in sel_elems if type(el) == Wall]


# ==================================================================
# PICK ELEMENTS BY RECTANGLE
# ------------------------------------------------------------------

#2️⃣ Pick Elements by Rectangle
selected_elements = uidoc.Selection.PickElementsByRectangle('Select some Elements.')
print(selected_elements)


# ==================================================================
# PICK OBJECT
# ------------------------------------------------------------------

from Autodesk.Revit.UI.Selection import ObjectType

#3️⃣ Pick Object
ref           = uidoc.Selection.PickObject(ObjectType.Element) #type: Reference
picked_object = doc.GetElement(ref)
print(picked_object)


# ==================================================================
# PICK OBJECTS (MULTIPLE)
# ------------------------------------------------------------------

from Autodesk.Revit.UI.Selection import ObjectType

#4️⃣ Pick Objects (Multiple)
refs           = uidoc.Selection.PickObjects(ObjectType.Element)
picked_objects = [doc.GetElement(ref) for ref in refs]

for el in picked_objects:
    print(el)


# ==================================================================
# PICK POINT
# ------------------------------------------------------------------

#5️⃣ Pick Point
selected_pt = uidoc.Selection.PickPoint()
print(selected_pt, type(selected_pt))


# ==================================================================
# PICK BOX
# ------------------------------------------------------------------

from Autodesk.Revit.UI.Selection import PickBoxStyle

#6️⃣ PickBox
picked_box = uidoc.Selection.PickBox(PickBoxStyle.Directional)
print(picked_box)
print(picked_box.Min)
print(picked_box.Max)


# ==================================================================
# PICK SET SELECTION IN REVIT UI
# ------------------------------------------------------------------

#.NET Imports
import clr
clr.AddReference('System')
from System.Collections.Generic import List

#7️⃣ Set Selection in Revit UI
wall_ids      = FilteredElementCollector(doc).OfClass(Wall).ToElementIds()
List_wall_ids = List[ElementId](wall_ids)

uidoc.Selection.SetElementIds(List_wall_ids) 
#⚠️ Ensure to input List[ElementId] not regular python list!


# ==================================================================
# ADVANCED SELECTION FILTERING
# ------------------------------------------------------------------

#💪 Advanced Selection Filtering with ISelectionFilter

# Create Custom Filter Rules
from Autodesk.Revit.UI.Selection import ISelectionFilter, ObjectType
class custom_filter(ISelectionFilter):
    def AllowElement(self, element):
        # 👇 Provide Filtering Logic Here...
        if type(element) == Wall:
            return True
        
# Prompt Selection
el_ids    = uidoc.Selection.PickObjects(ObjectType.Element, custom_filter())
sel_elems = [doc.GetElement(el_id) for el_id in el_ids]
print(sel_elems)
