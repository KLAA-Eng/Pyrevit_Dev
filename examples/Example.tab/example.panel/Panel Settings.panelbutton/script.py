# -*- coding: utf-8 -*-
__title__ = "Panel Settings"
__version__ = "v0.0"


# ╦╔╦╗╔═╗╔═╗╦═╗╔╦╗╔═╗
# ║║║║╠═╝║ ║╠╦╝ ║ ╚═╗
# ╩╩ ╩╩  ╚═╝╩╚═ ╩ ╚═╝
# ==================================================================
# Imports
# ------------------------------------------------------------------

from pyrevit import UI, script


# ╔╦╗╔═╗╦╔╗╔
# ║║║╠═╣║║║║
# ╩ ╩╩ ╩╩╝╚╝
# ==================================================================
# Main
# ------------------------------------------------------------------

def main():
    """Save the active-view display preference for Model Summary."""
    buttons = UI.TaskDialogCommonButtons
    response = UI.TaskDialog.Show(
        __title__, "Include the active view in Model Summary?",
        buttons.Yes | buttons.No | buttons.Cancel,
        UI.TaskDialogResult.Cancel,
    )
    if response not in (UI.TaskDialogResult.Yes, UI.TaskDialogResult.No):
        return

    settings = script.get_config("BundleTraining.Example.PanelSettings")
    settings.set_option("show_active_view", response == UI.TaskDialogResult.Yes)
    script.save_config()


if __name__ == "__main__":
    main()
