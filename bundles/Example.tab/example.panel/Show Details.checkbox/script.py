# -*- coding: utf-8 -*-
__title__ = "Show Details"
__version__ = "v0.0"


# ╔╦╗╔═╗╦╔╗╔
# ║║║╠═╣║║║║
# ╩ ╩╩ ╩╩╝╚╝
# ==================================================================
# Checkbox callbacks
# ------------------------------------------------------------------

def __chk_init__(ctx):
    ctx.text = "Show Details (On)" if ctx.is_checked else "Show Details (Off)"


def __chk_on_change__(sender, args, ctx):
    ctx.text = "Show Details (On)" if ctx.is_checked else "Show Details (Off)"
