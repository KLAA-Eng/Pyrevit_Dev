# -*- coding: utf-8 -*-
__title__ = "Report Mode"
__version__ = "v0.0"

def __cmb_on_change__(sender, args, ctx):
    if sender.Current is not None:
        ctx.user_data["report_mode"] = sender.Current.Name
