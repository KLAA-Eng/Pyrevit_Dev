# -*- coding: utf-8 -*-
__title__ = "About\nKL&A Tools"
__version__ = "v1.1"

from GUI import tool_dialogs
import os
import sys

from pyrevit import forms

def find_extension_root(path):
    current = os.path.abspath(path)
    while current and not current.lower().endswith(".extension"):
        parent = os.path.dirname(current)
        if parent == current:
            return os.path.abspath(path)
        current = parent
    return current


EXTENSION_ROOT = find_extension_root(__file__)
LIB_DIR = os.path.join(EXTENSION_ROOT, "lib")

if LIB_DIR not in sys.path:
    sys.path.insert(0, LIB_DIR)

try:
    import pyrevit
except Exception:
    pyrevit = None

import build_info


def get_pyrevit_version():
    if pyrevit is None:
        return "unknown"

    for attr_name in ("VERSION_STRING", "__version__"):
        value = getattr(pyrevit, attr_name, None)
        if value:
            return str(value)

    version_mgr = getattr(pyrevit, "versionmgr", None)
    if version_mgr:
        try:
            return str(version_mgr.get_pyrevit_version())
        except Exception:
            pass

    return "unknown"


def get_revit_build():
    app = __revit__.Application
    version_number = getattr(app, "VersionNumber", "") or ""
    sub_version = getattr(app, "SubVersionNumber", "") or ""
    build_parts = [part for part in (version_number, sub_version) if part]
    return " | ".join(build_parts) or "unknown"


def main():
    app = __revit__.Application

    lines = [
        "Extension: KL&A Tools",
        "Version identity: {0}".format(build_info.VERSION_LABEL),
        "Channel: {0}".format(getattr(build_info, "CHANNEL", "unknown") or "unknown"),
        "Identity Date: {0}".format(getattr(build_info, "RELEASE_DATE", "unknown") or "unknown"),
        "Metadata source commit: {0}".format(build_info.METADATA_SOURCE_SHA),
        "Build Date: {0}".format(getattr(build_info, "BUILD_DATE", "unknown") or "unknown"),
        "Loaded Extension Path: {0}".format(EXTENSION_ROOT),
        "pyRevit Version: {0}".format(get_pyrevit_version()),
        "Revit Version: {0}".format(getattr(app, "VersionName", "unknown") or "unknown"),
        "Revit Build: {0}".format(get_revit_build()),
    ]

    tool_dialogs.alert("\n".join(lines), title="About KL&A Tools", warn_icon=False)


if __name__ == "__main__":
    main()
