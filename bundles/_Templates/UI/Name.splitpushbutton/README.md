# Split-push button starter

A split-push button keeps a stable primary action beside a menu of alternatives. Copy this folder under a panel or a compatible stack,
keep the `.splitpushbutton` suffix, and replace the folder stem and display title.

Replace `First Action` and `Second Action` with the stems of complete child commands, such as `First Action.pushbutton` and `Second Action.pushbutton`. Keep the preferred primary command first.

The first available command starts as the primary action. In the 7.0 C# builder, choosing another command runs it and leaves the primary action in place.

See the [technical contract](SPEC.md) and [starter catalog](../../README.md).
