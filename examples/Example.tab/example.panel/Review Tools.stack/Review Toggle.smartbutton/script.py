# -*- coding: utf-8 -*-
__title__ = "Review Toggle"
__version__ = "v0.0"

from pyrevit import script
from pyrevit.revit import ui


STATE_KEY = "EXAMPLE_TAB_REVIEW_TOGGLE"


def __selfinit__(script_cmp, ui_button_cmp, __rvt__):
    is_on = bool(script.get_envvar(STATE_KEY))
    icon_name = "on.png" if is_on else "off.png"
    ui_button_cmp.set_icon(ui.resolve_icon_file(script_cmp.directory, icon_name))
    return True


if __name__ == "__main__":
    is_on = not script.get_envvar(STATE_KEY)
    script.toggle_icon(is_on)
    script.set_envvar(STATE_KEY, is_on)
