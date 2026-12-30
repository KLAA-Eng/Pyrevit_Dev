# KLCode reference templates

Open UI Gallery and search `Template -` to review these two reference windows.
They use the shared shell and component resources with fictional controllers.

| Reference | Source | Purpose |
| --- | --- | --- |
| Template - Options | [KLC-OptionsTemp.xaml](KLC-OptionsTemp.xaml) | Category, scope, Include Existing, offset and read-only path/Browse fields |
| Template - Review | [KLC-ReviewTemp.xaml](KLC-ReviewTemp.xaml) | Filtered checked table, status chips, selected detail and action group |

Form was removed at the owner's request. Naming rules now have the actual shared
[KLC-Rename dialog](../dialogs/RenameDialog.xaml). Earlier Selection and Message
templates were also removed; use the shared [Selection](../dialogs/SelectionDialog.xaml)
and [Message](../dialogs/MessageDialog.xaml) implementations. The
[shared dialog API guide](../dialogs/README.md) owns those public interfaces.

## Shared components and ownership

[KLCodeComponents.xaml](../Resources/KLCodeComponents.xaml) owns field groups,
dropdowns, options, results, status chips, tables and splitters. Foundation owns
the shell, basic controls and tokens. [window_chrome.py](../window_chrome.py)
loads these resources before the body and wires common chrome.
[window_metadata.py](../window_metadata.py) supplies caller title/version values.
The body owns layout and declared events; the controller owns data and actions.
Approved icons and attribution live in the [GUI icon catalog](../../_icons/gui/README.md).

`KlaFieldRows` is the four-row naming composition KLC-Rename and the Find/Replace tools share.
`klcFilteredCheckList` provides filter, prompt, expanding list and action rows.
Both accept direct named items with `Grid.Row`/`Grid.Column` assignments.

[template_data.py](../../ui_gallery/template_data.py) owns the two explicit source
identities and fictional fixtures; [templates.py](../../ui_gallery/templates.py)
implements safe example interactions. Browse assigns a fictional path. No
reference action opens external links, modifies a model or accesses sample files.

## States and interactions

Both templates offer Normal, Empty, Error, Disabled and Long content. Close stays
available when the body is disabled. Options validates category and finite offset;
its 24-high category/offset/path fields use the compact component roles. Its
section heading is `klaPromptText`; Output Location is a `klcLabelSectionHeading` Label
because it names the path field; Scope is plain text because it heads two radio
buttons. The offset unit remains beside its input. Include Existing uses the
standard self-labelled checkbox. Both templates separate fixed parts with token
spacer rows and stack the secondary action above the main one, as the dialogs do.

Review keeps selected detail separate from checked rows. Checks survive filtering;
Check All affects visible eligible rows only. Apply Checked uses the complete
checked collection, including hidden checks. Blocked samples cannot be checked.
The Error fixture starts with an invalid blocked check to exercise recovery;
clear the filter and use Check All to recover. Ready/Warning/Blocked chips center
within `KlaDataGridStatusCell` cells. The table supports horizontal overflow and
the detail divider can resize.

## Validation

Use [WPF Studio and Gallery](../../../docs/DESIGNSYSTEM.md#wpf-studio-and-gallery)
to verify template fixtures. The [validation guide](../../../docs/DESIGNSYSTEM.md#validation)
describes which checks cover layout, interactions, and live Revit behavior.

To save offscreen WPF renders of the ten template states and minimum-size
specimens, run [validate_ui_gallery_wpf.ps1](../../../scripts/validate_ui_gallery_wpf.ps1)
from the repository root with `-OutputDirectory`.
The [consolidation plan](../../../docs/plans/custom-window-consolidation.md)
tracks acceptance, and the [earlier template evidence](../../../docs/knowledge/reviews/design-system/2026-10-28-template-family.md)
records the historical baseline.
