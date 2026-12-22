# Review Toggle

## What it is

A `.smartbutton` example that initializes its icon when pyRevit builds the
ribbon and updates the icon on click.

## Revit behavior

Click Review Toggle to switch between green for on and orange for off. The
state starts off in a new Revit session and belongs to the button alone. The
button can initialize and run without an open project.

## Bundle structure

| File | Purpose |
| --- | --- |
| [script.py](script.py) | Initializes the icon and toggles a Boolean in pyRevit session memory. |
| [bundle.yaml](bundle.yaml) | Defines the ribbon label, tooltip, author, and availability. |
| [on.png](on.png) and [off.png](off.png) | Supply the two ribbon icons. |
| [SPEC.md](SPEC.md) | Describes the startup and click contract. |
| [AGENTS.md](AGENTS.md) | Gives guidance for adapting the smartbutton. |

[Smartbutton starter](../../../../_Templates/Commands/template.smartbutton/README.md)
