# -*- coding: utf-8 -*-
"""Share report choices between the normal click and Shift-click entry points."""

CONFIG_SECTION = "BundleTraining.Example.ModelChecks"
CHECK_NAMES = ("Project Name", "Project Number", "Warnings")
CHECKS_OPTION = "enabled_checks"


def get_enabled_checks(config):
    """Return the saved checks in report order, or the defaults."""
    saved = config.get_option(CHECKS_OPTION)
    if isinstance(saved, (list, tuple)):
        enabled = [name for name in CHECK_NAMES if name in saved]
        if enabled:
            return enabled
    return list(CHECK_NAMES)
