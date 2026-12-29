# -*- coding: utf-8 -*-
__title__ = "Pushbutton with Config"
__version__ = "v0.0"


# ╦╔╦╗╔═╗╔═╗╦═╗╔╦╗╔═╗
# ║║║║╠═╝║ ║╠╦╝ ║ ╚═╗
# ╩╩ ╩╩  ╚═╝╩╚═ ╩ ╚═╝
# ==================================================================
# Imports
# ------------------------------------------------------------------

from pyrevit import revit, script

from model_check_settings import get_enabled_checks


# ╔╦╗╔═╗╦╔╗╔
# ║║║╠═╣║║║║
# ╩ ╩╩ ╩╩╝╚╝
# ==================================================================
# Main
# ------------------------------------------------------------------

def main():
    """Report the selected checks for the active project."""
    doc = revit.doc
    output = script.get_output()
    if doc is None or doc.IsFamilyDocument:
        output.print_md("Open a Revit project to run the model checks.")
        return

    enabled = get_enabled_checks(script.get_config())
    lines = []
    if "Project Name" in enabled:
        lines.append("Project name: {0}".format(doc.ProjectInformation.Name))
    if "Project Number" in enabled:
        lines.append("Project number: {0}".format(doc.ProjectInformation.Number))
    if "Warnings" in enabled:
        lines.append("Warnings: {0}".format(len(doc.GetWarnings())))

    output.close_others(True)
    output.center()
    output.set_title("Models Checker")
    output.print_md("\n\n".join(lines))


if __name__ == "__main__":
    main()
