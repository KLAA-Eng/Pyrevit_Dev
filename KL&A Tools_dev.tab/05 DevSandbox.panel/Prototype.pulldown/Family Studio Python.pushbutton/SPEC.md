# Family Studio (Python) contract

## Identity

| Field | Value |
| --- | --- |
| Bundle path | `KL&A Tools_dev.tab/05 DevSandbox.panel/Prototype.pulldown/Family Studio Python.pushbutton` |
| Tool ID | `devsandbox.family-studio` |
| Path aliases | `KL&A Tools_dev.tab/05 DevSandbox.panel/Prototype.pulldown/Family Studio Python.pushbutton`; planned `KL&A Tools_dev.tab/05 DevSandbox.panel/Prototype.pulldown/Family Studio.pushbutton` after V1 retires; V1 `KL&A Tools_dev.tab/05 DevSandbox.panel/Prototype.pulldown/Family Studio.invokebutton`, `KL&A Tools.tab/05 DevSandbox.panel/Prototype.pulldown/Family Studio.invokebutton`, `KL&A Tools_dev.tab/05 DevSandbox.panel/Family Studio.invokebutton` |
| Version inputs | `bundle.yaml`; `script.py`; `lib/family_studio/` (window, window model, work queue, refresh, scanner, search, previews, loading, copying, and their Revit hosts) |
| Maturity | DevSandbox prototype |
| Tool version | `v0.1` |
| Status/origin | Unreleased KL&A rebuild of the V1 compiled Family Studio in IronPython, per the [rebuild decision](../../../../docs/knowledge/family-studio-python-rebuild-decision.md) and [plan](../../../../docs/plans/family-studio-python-rebuild.md). It sits beside the V1 invokebutton during parity and shares its tool ID; the V1 history row moves here when V1 retires (FSP-011). |
| Maintainer | KL&A |
| Revit versions live-tested | Window: 2026.5.1 (checkpoint 1). Library, preview, load, and insert services: 2024.3.6 and 2026.5.1. Acceptance in 2024–2027 pending (FSP-010). |

## Behavior and scope

- **Availability** — `context: doc-project`; Revit 2024 through 2027. The
  engine is persistent so the modeless window and its `ExternalEvent`
  outlive the script.
- **Opening** — Opens the modeless window. If the last library folder still
  exists it is read at once; otherwise the user is asked for a folder.
- **Reading a library** — Lists `.rfa` families and the drafting views,
  legends, schedules, sheets, and families inside library `.rvt` files.
  The status line names each file as it is read. Older libraries open
  only after the user agrees (Cancel is the default) and are upgraded to a
  local copy; the library file is never changed. Newer libraries are
  skipped with a message. Family details come from a per-user cache when
  the file is unchanged. Stop ends a refresh after the current file.
- **Search and filters** — Families or Views mode; every typed word must
  match. Category, file, version, favorites, and duplicates filters. Checks
  survive filtering; Check All affects shown rows only.
- **Selection and preview** — Selecting or double-clicking an item only
  previews it (owner rule 2026-12-24): images for views, sheets, and
  families; schedules as tables. Double-click never loads, inserts, or
  opens anything.
- **Load** — Loads checked families, or the selected family. Catalog
  types already in the project are shown but cannot be picked. Revit's
  Family Already Exists choices are asked once (Cancel default; Cancel
  loads nothing). A picked type found in another family of the category
  offers Use existing, Load anyway, or Cancel.
- **Load and Place** — Loads the highlighted family, then places the type
  chosen in the detail pane. If the active view cannot host the family the
  window explains why instead of starting placement.
- **Insert** — Copies checked (or selected) views, legends, schedules, and
  sheets into the project as one undo entry. Name clashes get " copy1",
  " copy2". A view shown on a picked sheet is copied once. Tabs Revit
  opens for new views are closed afterwards.
- **Types** — Duplicate and Rename change a type of a family already in
  the project, with name checks.
- **Model changes** — Only Load, Load and Place, Insert, Duplicate, and
  Rename change the model, each as one named "Family Studio: ..."
  transaction. Revit warnings are logged without a dialog.
- **Files written** — Per-user settings and favorites under `%APPDATA%`;
  the family details cache and upgraded library copies under
  `%LOCALAPPDATA%\KLCode\FamilyStudio`; preview images in a session temp
  folder removed on close; an activity log and error log in Revit's temp
  folder.
- **Close** — Closes open libraries and removes preview images.

## Bundle contract

| Component | Contract |
| --- | --- |
| [script.py](script.py) and [bundle.yaml](bundle.yaml) | The script title matches the YAML title; the script version matches the tooltip and tool version above. The script only opens `family_studio.revit_window.FamilyStudioWindow`. |
| Window | `lib/family_studio/FamilyStudioWindow.xaml` uses the shared `klcWindow` shell and `klc` components through `GUI.window_chrome.load_window`; prompts use `GUI.dialogs`. |
| Revit work | Every API call runs through `family_studio.dispatch.WorkQueue` and one `ExternalEvent`. |
| `icon.png` | Same artwork as the V1 invokebutton during parity. |

## Validation

### Automated checks

- `python -m unittest discover -s tests -p "family_studio_*_test.py"` covers
  the scanner, search, refresh, previews, loading, copying, window model,
  and work queue with fake hosts.
- `python scripts/check_tool_metadata.py` verifies the metadata, tooltip,
  and this SPEC.
- Compile `script.py` and `lib/family_studio/*.py` with the IronPython
  engine (done in Revit through the checkpoints).

### Live Revit checks

| Scenario | Expected result |
| --- | --- |
| Open with no remembered folder | The folder picker appears; after a choice the status line names each file as it is read. |
| Older library | Cancel is the default; agreeing opens an upgraded local copy. |
| Search, filters, modes, checks | Results update; checks survive filtering. |
| Click and double-click | Only previews; nothing is loaded or inserted. |
| Load a catalog family twice | Types already loaded cannot be picked the second time. |
| Load and Place from a drafting view (model family) | The window explains the view cannot host it. |
| Insert a sheet and one of its views | One undo entry; the view is copied once; new tabs close. |
| Close | Libraries close; no preview folder remains. |

Full acceptance is recorded under FSP-010 for Revit 2024, 2025, 2026, and
2027.

## Tool version history

| Version | Main delivery | Date | Meaningful change | Git evidence |
| --- | --- | --- | --- | --- |
| `v0.1` | Unreleased | 12.30.2026 | Rebuilt Family Studio in Python: `.rvt` library views, sheets, schedules, and families; previews; Load, Load and Place, and Insert from a modeless window. | `0433b51`, `e145fbd`; pending next main delivery. |

V1 (`v0.0`, main delivery `0.0.7`, 09.28.2026, `2c4a3b2`) remains recorded
in the [V1 SPEC](../Family%20Studio.invokebutton/SPEC.md) until it retires.
