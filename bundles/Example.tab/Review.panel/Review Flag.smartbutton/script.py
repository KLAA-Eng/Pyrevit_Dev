# -*- coding: utf-8 -*-
__title__ = "Review Flag"
__version__ = "v0.0"

from pyrevit import script


def flag_title(enabled):
    return "Review Flag On" if enabled else "Review Flag Off"


def __selfinit__(script_cmp, ui_button_cmp, __rvt__):
    config = script.get_config("DrawingReviewLab.ReviewFlag")
    ui_button_cmp.set_title(flag_title(config.get_option("enabled", False)))
    return True


def main():
    config = script.get_config("DrawingReviewLab.ReviewFlag")
    enabled = not config.get_option("enabled", False)
    config.set_option("enabled", enabled)
    script.save_config()
    button = script.get_button()
    if button is not None:
        button.set_title(flag_title(enabled))


if __name__ == "__main__":
    main()
