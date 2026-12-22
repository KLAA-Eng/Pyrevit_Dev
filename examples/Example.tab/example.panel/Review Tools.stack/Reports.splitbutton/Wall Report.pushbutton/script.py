# -*- coding: utf-8 -*-
__title__ = "Wall Report"
__version__ = "v0.0"


# ╦╔╦╗╔═╗╔═╗╦═╗╔╦╗╔═╗
# ║║║║╠═╝║ ║╠╦╝ ║ ╚═╗
# ╩╩ ╩╩  ╚═╝╩╚═ ╩ ╚═╝
# ==================================================================
# Imports
# ------------------------------------------------------------------

from pyrevit import DB, revit


# ╔╦╗╔═╗╦╔╗╔
# ║║║╠═╣║║║║
# ╩ ╩╩ ╩╩╝╚╝
# ==================================================================
# Main
# ------------------------------------------------------------------

def main():
    """Count wall instances by family and type in the active project."""
    doc = revit.doc
    if doc is None or doc.IsFamilyDocument:
        print("Open a Revit project to run the wall report.")
        return

    walls = DB.FilteredElementCollector(doc).OfClass(DB.Wall)
    counts = {}
    for wall in walls:
        wall_type = wall.WallType
        if wall_type is None:
            label = ("Unknown family", "Unknown type")
        else:
            label = (wall_type.FamilyName, revit.query.get_name(wall_type))
        counts[label] = counts.get(label, 0) + 1

    if not counts:
        print("The active project has no walls.")
        return

    for (family, type_name), count in sorted(counts.items()):
        print(u"{0} / {1}: {2}".format(family, type_name, count))


if __name__ == "__main__":
    main()
