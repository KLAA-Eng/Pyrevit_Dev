# Shared GUI change guide

Use this guide to trace the callers and checks affected by a change to shared
WPF resources, window chrome, or dialog behavior.

## Inputs

- **Working** — Open the file you are changing and the affected caller's
  adjacent `SPEC.md`. Start with the matching row below to find consumers.
- **Reference** — Use `../../docs/DESIGNSYSTEM.md` for [resource and layout rules](../../docs/DESIGNSYSTEM.md#architecture-and-resource-ownership),
  `dialogs/SPEC.md` for the [shared dialog contract](dialogs/SPEC.md), and
  `dialogs/README.md` for [caller examples](dialogs/README.md).

## Trace the change

| If you change | Check these consumers | Focused checks |
| --- | --- | --- |
| [Tokens, Foundation, or Components](Resources/) | Check the affected Python windows that load shared resources through [window_chrome.py](window_chrome.py), the [Options and Review templates](_templates/README.md), and the [compiled WPF project](../../src/KLCode.Wpf/KLCode.Wpf.csproj), which includes the shared dictionaries directly. | [WPF resource contract tests](../../src/KLCode.Wpf/Tests/KLCode.Wpf.Source.Tests/DesignSystemResourceContractTests.cs) and the affected Studio or Gallery preview. |
| [Window chrome and ownership](window_chrome.py) | Follow callers of `load_window` and `revit_window_handle` to the affected tool bundles and previews. | [Window chrome tests](../../tests/gui_window_chrome_test.py) and the relevant owner or modal check. |
| [Dialog API, results, or XAML](dialogs/) | Trace direct imports of `GUI.dialogs` and the affected adapters: [legacy selection](selection_compat.py), [tool prompts and actions](tool_dialogs.py), or [tool selectors](tool_selectors.py). Check [Gallery launchers](../ui_gallery/dialogs.py) and [variant fixtures](../ui_gallery/dialog_data.py) when the change affects a preview. | [Shared dialog tests](../../tests/gui_dialogs_test.py) and the tests for the affected adapter: [legacy selection](../../tests/gui_selection_compat_test.py), [tool dialogs](../../tests/tool_dialogs_test.py), or [selectors](../../tests/gui_tool_selectors_test.py). |
| [Revit UI Gallery preview or fixture](../ui_gallery/) | Read the [Gallery SPEC](<../../KL&A Tools_dev.tab/05 DevSandbox.panel/Prototype.pulldown/UI Gallery.pushbutton/SPEC.md#compatibility-and-validation>). Trace the [registry](../ui_gallery/registry.py), [launchers](../ui_gallery/launchers.py), and the affected fictional data or XAML fixture. | Choose the matching [Gallery tests](../../tests/), such as the [launcher checks](../../tests/ui_gallery_launchers_test.py). Open the affected entry and state in Revit when the change depends on host behavior. |
| [Generated icon geometry](Resources/klIcons.xaml) | Start with [the artwork source and generator](../_icons/gui/README.md). Check Foundation and the compiled project's resource link. | Run the generator's `--check` and verify the affected icon in a consuming window. |

## Outputs

Update the owning source and any affected callers or fixtures. Put behavior
changes in the owning spec and usage changes in the API guide.

## Check

Use [design-system validation](../../docs/DESIGNSYSTEM.md#validation) to choose
the smallest check that exercises the changed path. Use [Studio](../../docs/DESIGNSYSTEM.md#wpf-studio-and-gallery)
for XAML, presentation, and interactions with sample data. Use Revit UI Gallery
to exercise its real loader and the affected preview in the host. For production
ownership, physical input, DPI, or model effects, run the affected command in
Revit and record [host acceptance](../../docs/knowledge/revit-acceptance.md).
