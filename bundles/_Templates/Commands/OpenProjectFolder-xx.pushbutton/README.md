# Link Project Folder

## What it is

This pushbutton stores a project folder path or URL on Revit’s Project
Information element and opens that saved location. It is a legacy example of a
command with model-stored settings.

## Revit behavior

Open a Revit project with the `Project_Folder_Path` text parameter bound to
Project Information. The first click prompts for a path and saves it. Later
clicks open the saved location and offer to reset or clear it. Canceling the
path prompt preserves the current value.

## Bundle structure

| File | Purpose |
| --- | --- |
| [script.py](script.py) | Reads and updates the path parameter and opens the saved location. |
| [bundle.yaml](bundle.yaml) | Ribbon metadata and project-only availability. |
| `icon.png` | Ribbon artwork. |
| [SPEC.md](SPEC.md) | Technical contract and verification scenarios. |
| [AGENTS.md](AGENTS.md) | Instructions for adapting the example. |

## Related templates

- [Default pushbutton template](../_Template.pushbutton/README.md) shows the shared bundle format.
- [Pushbutton with config.py](../config.pushbutton/README.md) demonstrates a separate settings action.
