# -*- coding: utf-8 -*-
__title__ = "Name"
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
    buttons = UI.TaskDialogCommonButtons
    response = UI.TaskDialog.Show(
        "Panel Settings", "Enable the sample message preference?",
        buttons.Yes | buttons.No | buttons.Cancel,
        UI.TaskDialogResult.No,
    )
    if response not in (UI.TaskDialogResult.Yes, UI.TaskDialogResult.No):
        return

    config = script.get_config("BundleTraining.PanelButtonStarter")
    config.set_option("show_message", response == UI.TaskDialogResult.Yes)
    script.save_config()


main()
