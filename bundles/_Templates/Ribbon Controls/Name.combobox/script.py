# -*- coding: utf-8 -*-
__title__ = "Name"
__version__ = "v0.0"


# ╔╦╗╔═╗╦╔╗╔
# ║║║╠═╣║║║║
# ╩ ╩╩ ╩╩╝╚╝
# ==================================================================
# Ribbon callbacks
# ------------------------------------------------------------------

def __cmb_on_change__(sender, args, ctx):
    """Record the selected member ID in this callback context."""
    if sender.Current is not None:
        ctx.user_data["selected_id"] = sender.Current.Name
