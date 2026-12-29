# Shared GUI change guide

Use this guide to trace the callers and checks affected by a change to shared
WPF resources, window chrome, or dialog behavior.

## Inputs

- **Working** — Open the file you are changing and the affected caller's
  adjacent `SPEC.md`. Start with the matching row below to find consumers.
- **Reference** — The [design system](../../docs/DESIGNSYSTEM.md#architecture-and-resource-ownership)
  owns resource and layout rules. The [dialog spec](dialogs/SPEC.md) owns shared
  dialog behavior, and the [API guide](dialogs/README.md) owns caller examples.

## Trace the change

| If you change | Check these consumers | Focused checks |
| --- | --- | --- |
| [Tokens, Foundation, or Components](Resources/) | Check the affected Python windows that load shared resources through [window_chrome.py](window_chrome.py), the [Options and Review templates](_templates/README.md), and the [compiled WPF project](../../src/KLCode.Wpf/KLCode.Wpf.csproj), which includes the shared dictionaries directly. | [WPF resource contract tests](../../src/KLCode.Wpf/Tests/KLCode.Wpf.Source.Tests/DesignSystemResourceContractTests.cs) and the affected Studio or Gallery preview. |
| [Window chrome and ownership](window_chrome.py) | Follow callers of `load_window` and `revit_window_handle` to the affected tool bundles and previews. | [Window chrome tests](../../tests/gui_window_chrome_test.py) and the relevant owner or modal check. |
| [Dialog API, results, or XAML](dialogs/) | Trace direct imports of `GUI.dialogs` and the affected adapters: [legacy selection](selection_compat.py), [tool prompts and actions](tool_dialogs.py), or [tool selectors](tool_selectors.py). Check [Gallery launchers](../ui_gallery/dialogs.py) and [variant fixtures](../ui_gallery/dialog_data.py) when the change affects a preview. | [Shared dialog tests](../../tests/gui_dialogs_test.py) and the tests for the affected adapter: [legacy selection](../../tests/gui_selection_compat_test.py), [tool dialogs](../../tests/tool_dialogs_test.py), or [selectors](../../tests/gui_tool_selectors_test.py). |
| [Generated icon geometry](Resources/klIcons.xaml) | Start with [the artwork source and generator](../_icons/gui/README.md). Check Foundation and the compiled project's resource link. | Run the generator's `--check` and verify the affected icon in a consuming window. |

## Outputs

Update the owning source and any affected callers or fixtures. Put behavior
changes in the owning spec and usage changes in the API guide.

## Check

Use [design-system validation](../../docs/DESIGNSYSTEM.md#validation) to choose
the smallest check that exercises the changed path. For ownership, physical
input, DPI, or model effects, verify the affected path in the target Revit host.
