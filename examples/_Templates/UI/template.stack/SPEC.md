# Stack Template contract

## Identity

| Field | Value |
| --- | --- |
| Bundle path | `examples/_Templates/UI/template.stack` |
| Bundle type | `.stack` |
| Placement | Directly under a `.panel`. |
| Eligible children | Two or three supported visible commands or command groups. |
| pyRevit profile | Installed pyRevit 7.0.0.26278 baseline. |
| Live Revit verification | Pending |

## Behavior and scope

The controls appear in the order in `layout`. Each visible pushbutton or
command group occupies one spot. A stack has no separate clickable action or
visible group caption.

## Bundle contract

- The installed 7.0 builder supports pushbuttons, smartbuttons, URL buttons,
  content buttons, invoke buttons, link buttons, pulldowns, split buttons, and
  split-push buttons in a stack.
- The builder skips a stack that emits fewer than two controls. Choose at most
  three. Hidden commands and groups with no visible actions do not occupy a
  slot.
- `title` is a metadata example. The children supply the displayed labels,
  icons, and command behavior.

The layout names are examples. Match them to eligible children for a
live trial. See the [README](README.md) for the bundle overview and
[AGENTS.md](AGENTS.md) for adaptation instructions.

[7.0 C# stack builder](https://github.com/pyrevitlabs/pyRevit/blob/ccc49398b26fece01eb16ac3c773070c86d9becc/dev/pyRevitLoader/pyRevitAssemblyBuilder/UIManager/Builders/StackBuilder.cs#L67-L169) · [pyRevit UI bundle documentation](https://docs.pyrevitlabs.io/latest/build-extensions/bundles/ui-bundles/#stack-ui-bundle)

## Validation

### Automated checks

- Parse `bundle.yaml` and check that each child entry resolves to an eligible
  immediate bundle in the intended order after adapting the starter.
- Run `python -m unittest discover -s tests -p bundle_training_test.py`
  from the repository root.

### Live Revit checks

| Scenario | Expected result |
| --- | --- |
| Load a stack containing two supported children. | Both controls appear together in layout order. |
| Add a third supported child. | All three render as compact controls and each can be used. |
| Leave a single supported child. | The 7.0 builder skips the stack. |

Record the Revit and pyRevit versions with live results.
[Training checklist](../../../../docs/plans/pyrevit-bundle-training-tasks.md#task-11)
