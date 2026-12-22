# -*- coding: utf-8 -*-
__title__ = "Model Checks"
__version__ = "v0.0"


# ╦╔╦╗╔═╗╔═╗╦═╗╔╦╗╔═╗
# ║║║║╠═╝║ ║╠╦╝ ║ ╚═╗
# ╩╩ ╩╩  ╚═╝╩╚═ ╩ ╚═╝
# ==================================================================
# Imports
# ------------------------------------------------------------------

from pyrevit import revit, script

from example_model_check_settings import CONFIG_SECTION, get_enabled_checks


# ╔╦╗╔═╗╦╔╗╔
# ║║║╠═╣║║║║
# ╩ ╩╩ ╩╩╝╚╝
# ==================================================================
# Main
# ------------------------------------------------------------------

def main():
    """Report the selected checks for the active project."""
    doc = revit.doc
    if doc is None or doc.IsFamilyDocument:
        print("Open a Revit project to run the model checks.")
        return

    enabled = get_enabled_checks(script.get_config(CONFIG_SECTION))
    if "Project Name" in enabled:
        print(u"Project name: {0}".format(doc.ProjectInformation.Name or "(not set)"))
    if "Project Number" in enabled:
        print(u"Project number: {0}".format(doc.ProjectInformation.Number or "(not set)"))
    if "Warnings" in enabled:
        print("Warnings: {0}".format(len(doc.GetWarnings())))


if __name__ == "__main__":
    main()
