# -*- coding: utf-8 -*-
__title__ = "Name"
__version__ = "v0.0"


# ╔╦╗╔═╗╦╔╗╔
# ║║║╠═╣║║║║
# ╩ ╩╩ ╩╩╝╚╝
# ==================================================================
# Checkbox callbacks
# ------------------------------------------------------------------

def __chk_init__(ctx):
    ctx.text = "Enabled" if ctx.is_checked else "Disabled"


def __chk_on_change__(sender, args, ctx):
    ctx.text = "Enabled" if ctx.is_checked else "Disabled"
