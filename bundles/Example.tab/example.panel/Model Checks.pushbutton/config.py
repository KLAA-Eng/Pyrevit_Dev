# -*- coding: utf-8 -*-
# ╦╔╦╗╔═╗╔═╗╦═╗╔╦╗╔═╗
# ║║║║╠═╝║ ║╠╦╝ ║ ╚═╗
# ╩╩ ╩╩  ╚═╝╩╚═ ╩ ╚═╝
# ==================================================================
# Imports
# ------------------------------------------------------------------

from pyrevit import forms, script

from example_model_check_settings import (
    CHECK_NAMES,
    CHECKS_OPTION,
    CONFIG_SECTION,
    get_enabled_checks,
)


# ╔╦╗╔═╗╦╔╗╔
# ║║║╠═╣║║║║
# ╩ ╩╩ ╩╩╝╚╝
# ==================================================================
# Main
# ------------------------------------------------------------------

def main():
    """Save the report checks selected in the settings dialog."""
    config = script.get_config(CONFIG_SECTION)
    enabled = get_enabled_checks(config)
    options = [forms.TemplateListItem(name, checked=name in enabled)
               for name in CHECK_NAMES]
    result = forms.SelectFromList.show(
        options, title="Model Check Settings", multiselect=True,
        return_all=True, button_name="Save Checks")
    if result is None:
        return

    selected = [option.unwrap() for option in result if option.state]
    if not selected:
        forms.alert("Select at least one check. Your saved choices are still in use.",
                    title="Model Check Settings")
        return

    config.set_option(CHECKS_OPTION, selected)
    script.save_config()


if __name__ == "__main__":
    main()
