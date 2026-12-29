# -*- coding: utf-8 -*-
__title__ = "Review Mode"
__version__ = "v0.0"


# ╔╦╗╔═╗╦╔╗╔
# ║║║╠═╣║║║║
# ╩ ╩╩ ╩╩╝╚╝
# ==================================================================
# Ribbon callbacks
# ------------------------------------------------------------------

def __cmb_on_change__(sender, args, ctx):
    """Remember the chosen review mode for this ribbon control."""
    current = sender.Current
    if current is not None:
        ctx.user_data["review_mode"] = current.Name
