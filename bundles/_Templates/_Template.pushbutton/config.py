# -*- coding: utf-8 -*-
from pyrevit import UI, script


def main():
    config = script.get_config()
    enabled = config.get_option("include_note", False)
    dialog = UI.TaskDialog("Pushbutton Settings")
    dialog.MainInstruction = "Enable the sample note preference?"
    dialog.MainContent = "Currently: {0}".format("enabled" if enabled else "disabled")
    buttons = UI.TaskDialogCommonButtons
    dialog.CommonButtons = buttons.Yes | buttons.No | buttons.Cancel
    result = UI.TaskDialogResult
    dialog.DefaultButton = result.Yes if enabled else result.No

    choice = dialog.Show()
    if choice not in (result.Yes, result.No):
        return

    config.set_option("include_note", choice == result.Yes)
    script.save_config()


main()
