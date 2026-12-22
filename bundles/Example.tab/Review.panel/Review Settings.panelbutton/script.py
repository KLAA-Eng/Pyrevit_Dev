# -*- coding: utf-8 -*-
__title__ = "Review Settings"
__version__ = "v0.0"

from pyrevit import UI, script


def main():
    config = script.get_config("DrawingReviewLab.ReviewSettings")
    enabled = config.get_option("show_hints", False)
    dialog = UI.TaskDialog("Review Settings")
    dialog.MainInstruction = "Enable the training hints preference?"
    dialog.MainContent = "Currently: {0}".format("enabled" if enabled else "disabled")
    buttons = UI.TaskDialogCommonButtons
    dialog.CommonButtons = buttons.Yes | buttons.No | buttons.Cancel
    result = UI.TaskDialogResult
    dialog.DefaultButton = result.Yes if enabled else result.No

    choice = dialog.Show()
    if choice not in (result.Yes, result.No):
        return

    config.set_option("show_hints", choice == result.Yes)
    script.save_config()


main()
