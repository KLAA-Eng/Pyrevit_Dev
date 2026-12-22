# Review Toggle

## What it is

A `.smartbutton` example that initializes its icon when pyRevit builds the
ribbon and updates the icon on click.

## Revit behavior

Click Review Toggle to move the icon's knob right for on and left for off.
On the light ribbon, KLGreen marks on and KLOrange marks off. The dark ribbon
uses KLWhite for both glyphs. The state starts off in a new Revit session and
belongs to the button alone. The button can initialize and run without an open
project.

## Bundle structure

| File | Purpose |
| --- | --- |
| [script.py](script.py) | Initializes the icon and toggles a Boolean in pyRevit session memory. |
| [bundle.yaml](bundle.yaml) | Defines the ribbon label, tooltip, author, and availability. |
| [icon.png](icon.png) and [icon.dark.png](icon.dark.png) | Provide the starting artwork. |
| [on.png](on.png), [off.png](off.png), [on.dark.png](on.dark.png), [off.dark.png](off.dark.png) | Provide the on and off artwork in both themes. |
| [SPEC.md](SPEC.md) | Describes the startup and click contract. |
| [AGENTS.md](AGENTS.md) | Gives guidance for adapting the smartbutton. |

[Smartbutton starter](../../../../_Templates/Commands/template.smartbutton/README.md)
