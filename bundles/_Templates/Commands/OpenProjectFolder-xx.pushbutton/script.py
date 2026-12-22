# -*- coding: utf-8 -*-
__title__ = "Link Project Folder"
__version__ = "v0.0"


# ╦╔╦╗╔═╗╔═╗╦═╗╔╦╗╔═╗
# ║║║║╠═╝║ ║╠╦╝ ║ ╚═╗
# ╩╩ ╩╩  ╚═╝╩╚═ ╩ ╚═╝
# ==================================================================
# Imports
# ------------------------------------------------------------------

import os

from pyrevit import DB, forms, revit

# ╦  ╦╔═╗╦═╗╦╔═╗╔╗ ╦  ╔═╗╔═╗
# ╚╗╔╝╠═╣╠╦╝║╠═╣╠╩╗║  ║╣ ╚═╗
#  ╚╝ ╩ ╩╩╚═╩╩ ╩╚═╝╩═╝╚═╝╚═╝
# ==================================================================
# Command setup
# ------------------------------------------------------------------

PARAM_NAME = "Project_Folder_Path"


def get_project_info_param(doc, param_name):
    """Find the text parameter used to store the project path."""
    proj_info = doc.ProjectInformation
    if not proj_info:
        return None, "Project Information element not found."

    param = proj_info.LookupParameter(param_name)
    if not param:
        return None, "Parameter '{}' was not found on Project Information.".format(param_name)

    if param.StorageType != DB.StorageType.String:
        return None, "Parameter '{}' is not a Text parameter.".format(param_name)

    return param, None


def prompt_for_path(default=None):
    """Ask for a folder path or URL."""
    return forms.ask_for_string(
        default=default or "",
        prompt="Paste the project folder path or URL.",
        title="Set Project Folder"
    )


# ╔╦╗╔═╗╦╔╗╔
# ║║║╠═╣║║║║
# ╩ ╩╩ ╩╩╝╚╝
# ==================================================================
# Main
# ------------------------------------------------------------------

def main():
    """Open or update the current project’s saved folder link."""
    doc = revit.doc
    if doc is None or doc.IsFamilyDocument:
        forms.alert("Open a Revit project first.", title=__title__)
        return

    param, error = get_project_info_param(doc, PARAM_NAME)

    if error:
        forms.alert(
            error + "\n\nCreate/bind a shared Text parameter on Project Information first.",
            title="Project Folder Parameter Missing",
            warn_icon=True
        )
        return

    saved_path = param.AsString() or ""

    if not saved_path:
        user_input = prompt_for_path()
        if not user_input:
            return

        with revit.Transaction("Set Project Folder Path"):
            param.Set(user_input)

        forms.alert(
            "Project folder path saved to Project Information.",
            title="Path Saved"
        )
        return

    try:
        os.startfile(saved_path)
    except Exception:
        forms.alert(
            "Could not open the saved path:\n{}\n\nChoose Reset to update it or Clear to remove it.".format(saved_path),
            title="Open Failed",
            warn_icon=True
        )

        choice = forms.CommandSwitchWindow.show(
            ["Reset Link", "Clear Link", "Cancel"],
            message="Saved project folder path could not be opened."
        )

        if choice == "Reset Link":
            new_input = prompt_for_path(default=saved_path)
            if new_input:
                with revit.Transaction("Update Project Folder Path"):
                    param.Set(new_input)
                forms.alert("Project folder path updated.", title="Updated")
        elif choice == "Clear Link":
            with revit.Transaction("Clear Project Folder Path"):
                param.Set("")
            forms.alert("Project folder path cleared.", title="Cleared")

        return

    choice = forms.CommandSwitchWindow.show(
        ["Close", "Reset Link", "Clear Link"],
        message="Folder launched."
    )

    if choice == "Reset Link":
        new_input = prompt_for_path(default=saved_path)
        if new_input:
            with revit.Transaction("Update Project Folder Path"):
                param.Set(new_input)
            forms.alert("Project folder path updated.", title="Updated")

    elif choice == "Clear Link":
        with revit.Transaction("Clear Project Folder Path"):
            param.Set("")
        forms.alert("Project folder path cleared.", title="Cleared")


if __name__ == "__main__":
    main()
