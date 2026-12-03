# duplicate_sheets

## Purpose

Documents the current command implementation and intended user-facing behavior.

## Behavior

This command is implemented by `script.py` in this pyRevit bundle. It runs in the Revit/pyRevit host and uses the active-document context required by its implementation. It must preserve unrelated model content and report unsupported or cancelled interactions without applying partial changes.

## Validation boundary

Validate this command against a representative Revit fixture, its empty or cancelled-input path, and its documented output or transaction effect before promotion beyond development use.

## Implementation inventory

- Entry point: `script.py`
- Direct imports: from Autodesk.Revit.DB import *;from Autodesk.Revit.UI.Selection import *;import pyrevit;from pyrevit import revit;from pyrevit import forms;from Snippets._selection import get_selected_sheets;import clr;from pyrevit.forms import WPFWindow;from System.Diagnostics.Process import Start;from System.Collections.Generic import List;from System.Windows.Window import DragMove;from System.Windows.Input import MouseButtonState;
- Local helper functions: __init__,remove_special_charachter,update_view_name,update_sheet_name,update_sheet_number,duplicate_schedules,duplicate_legends,duplicate_views,duplicate_elements,duplicate_lines,duplicate_clouds,duplicate_images,duplicate_text,duplicate_dimensons,duplicate_symbols,duplicate_dwgs,duplicate_selected_sheets,set_additional_revisions_on_sheet,get_sheet_title_block,get_selected_sheets,view_find,view_replace,view_prefix,view_suffix,sheet_number_find,sheet_number_replace,sheet_number_prefix,sheet_number_suffix,sheet_name_find,sheet_name_replace,sheet_name_prefix,sheet_name_suffix,checkbox_views,checkbox_legends,checkbox_schedules,checkbox_images,checkbox_lines,checkbox_text,checkbox_clouds,checkbox_dwgs,checkbox_symbols,checkbox_dimensions,checkbox_additional_revisions,use_existing_legends,use_existing_schedules,button_close,Hyperlink_RequestNavigate,header_drag,radiobutton_duplicate_option,button_run,
- Bundled external assets: None.

## GUI and interaction

Static UI/API references: WPFWindow,forms.WPFWindow,tool_dialogs.alert,

Use the command from its pyRevit button. Where it exposes a dialog or selection
workflow, make the required selection and review the result before confirming.

The shared `lib/GUI/DuplicateSheets.xaml` body loads through
`GUI.window_chrome.load_window`, using the common header/footer and the caller's
title and `__version__`. The three naming groups use Rename's 48-unit label
and 200-unit input columns, with the same borders and 8-unit gaps between groups.
The window opens 870 units wide and fits its height to the content. Its minimum
height is 480 units. The body scrolls while the centered Duplicate Selected
Sheets button remains visible. Enter inside a naming field leaves the form open.
Click the button or focus it and press Enter or Space to duplicate the sheets.
Include-element choices use four columns. The checkbox grid, reuse checkboxes,
and view duplication choices use the shared 8-unit gaps. The scroll viewport
clips its content above the fixed action row.
The adapter closes before invoking the existing duplicate callback; the caller
still owns modal display and all Revit operations. Isolated rendering does not
replace the live Revit validation described above.

## Current execution logic

pyRevit loads the bundle and executes its entry point. The implementation uses
the imports and helper functions listed above; inspect `script.py` for the exact
branching order and host API calls.

## Model and external effects

Detected mutation/external-effect patterns: No Revit transaction or direct mutation pattern detected.

## Current status

This is a command. The inventory above is statically derived
from the current bundle and must be confirmed inside the target Revit/pyRevit
environment before promotion or behavior changes.

## Tool versioning

| Field | Value |
| --- | --- |
| Tool ID | `core.duplicate-sheets` |
| Path aliases | `KL&A Tools.tab/03 Core Tools.panel/duplicate_sheets.pushbutton` (0.0.0.beta–0.0.9); current `KL&A Tools_dev.tab/03 Core Tools.panel/duplicate_sheets.pushbutton` |
| Version inputs | `bundle.yaml`; `script.py`; `lib/GUI/DuplicateSheets.py`; `lib/GUI/DuplicateSheets.xaml`; `lib/GUI/window_chrome.py`; `lib/GUI/window_metadata.py`; shared `lib/GUI/Resources/KLCodeComponents.xaml`, `KLCodeFoundation.xaml`, `KLCodeTokens.xaml`; `lib/Snippets/_selection.py` |
| Tool version | `v1.0` |
| Status/origin | Maintained — KL&A adaptation of EF Tools. |

## Tool version history

| Version | Main delivery | Date | Meaningful change | Git evidence |
| --- | --- | --- | --- | --- |
| `v1.0` | `0.0.6beta` | 09.15.2026 | KL&A adapted the duplicate-sheets UI base. | `300f8d4` |

## Standard-dialog adoption — development (2026-11-08)

OK notices use the shared Message dialog through `GUI.tool_dialogs.alert`. Existing message text, warning selection, acknowledgement, cancellation and early-stop behavior remain. Native file/folder pickers, progress, model operations and transaction boundaries are unchanged.

This presentation change belongs to the next planned tool-version delivery; current released version metadata is retained until delivery. Local adapter tests do not establish live Revit ownership, focus, DPI, or model-effect acceptance.
