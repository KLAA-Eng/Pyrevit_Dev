# -*- coding: utf-8 -*-
__title__ = "Name"
__version__ = "v0.0"


# ╔╦╗╔═╗╦╔╗╔
# ║║║╠═╣║║║║
# ╩ ╩╩ ╩╩╝╚╝
# ==================================================================
# Startup and click
# ------------------------------------------------------------------

def __selfinit__(script_cmp, ui_button_cmp, __rvt__):
    ui_button_cmp.set_title(__title__)
    return True


if __name__ == "__main__":
    print("{0} smartbutton ran.".format(__title__))
