from pyrevit import script


__title__ = "Show Training Details"
__version__ = "v0.0"


def __chk_init__(ctx):
    config = script.get_config()
    saved = config.get_option("show_details", ctx.is_checked)
    if isinstance(saved, bool):
        ctx.is_checked = saved


def __chk_on_change__(sender, args, ctx):
    config = script.get_config()
    config.show_details = bool(ctx.is_checked)
    script.save_config()
