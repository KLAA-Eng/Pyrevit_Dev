"""Prepare managed DevSandbox dependencies for pyRevit Invoke Buttons."""
from __future__ import print_function

import os

from pyrevit import HOST_APP
from System.IO import File
from System.Reflection import Assembly


_TAB_FOLDER_NAMES = ("KL&A Tools_dev.tab", "KL&A Tools.tab")


def _devsandbox_root():
    """Return this extension's DevSandbox bundle, in dev or release layout."""
    extension_root = os.path.dirname(__file__)
    for tab_folder_name in _TAB_FOLDER_NAMES:
        candidate = os.path.join(
            extension_root, tab_folder_name, "05 DevSandbox.panel",
            "Prototype.pulldown")
        if os.path.isdir(candidate):
            return candidate
    return None


def _load_dependency(assembly_path):
    """Load one managed assembly without locking its package file."""
    if not File.Exists(assembly_path):
        print("DevSandbox dependency is missing: {}".format(assembly_path))
        return

    try:
        Assembly.Load(File.ReadAllBytes(assembly_path))
    except Exception as error:
        print("Could not preload {}: {}".format(assembly_path, error))


if HOST_APP.version in ("2024", "2025", "2026"):
    # Invoke Button loads the command assembly from bytes. Revit provides its
    # own API assemblies, but managed companions in each package must be loaded
    # into the AppDomain before the command resolves them.
    # The 2024 host uses .NET Framework assemblies with a `_2024` identity;
    # newer hosts use the .NET 8 assemblies without that suffix.
    _compiled_wpf_assembly = "KLCode.Wpf_2024.dll"
    _startup_importer_ui_assembly = "KLA.ModelStartupImporter.UI_2024.dll"
    if HOST_APP.version != "2024":
        _compiled_wpf_assembly = "KLCode.Wpf.dll"
        _startup_importer_ui_assembly = "KLA.ModelStartupImporter.UI.dll"

    _devsandbox_bundle_root = _devsandbox_root()
    if not _devsandbox_bundle_root:
        print("DevSandbox bundle is missing from: {}".format(
            os.path.dirname(__file__)))
    else:
        _startup_importer_bin = os.path.join(
            _devsandbox_bundle_root, "Startup Importer.invokebutton", "bin")
        for _dependency in (
                os.path.join(_startup_importer_bin, _compiled_wpf_assembly),
                os.path.join(_startup_importer_bin, _startup_importer_ui_assembly),
                os.path.join(_startup_importer_bin, "KLA.ModelStartupImporter.Core.dll"),
                os.path.join(_startup_importer_bin, "DocumentFormat.OpenXml.Framework.dll"),
                os.path.join(_startup_importer_bin, "DocumentFormat.OpenXml.dll"),
        ):
            _load_dependency(_dependency)
