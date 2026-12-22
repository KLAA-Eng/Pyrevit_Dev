# -*- coding: utf-8 -*-
__title__ = "Name"
__version__ = "v0.0"

def __cmb_on_change__(sender, args, ctx):
    if sender.Current is not None:
        ctx.user_data["selected_id"] = sender.Current.Name
