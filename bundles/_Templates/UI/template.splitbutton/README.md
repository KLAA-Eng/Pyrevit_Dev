# Split button starter

A split button pairs a primary action with a menu of alternatives. Copy this folder under a panel or a compatible stack,
keep the `.splitbutton` suffix, and replace the folder stem and display title.

Replace `First Action` and `Second Action` with the stems of complete child commands, such as `First Action.pushbutton` and `Second Action.pushbutton`. Put the initial primary command first.

The first available command starts as the primary action. In the 7.0 C# builder, choosing a different command from the menu makes that command primary for the next click.

See the [technical contract](SPEC.md) and [starter catalog](../../README.md).
