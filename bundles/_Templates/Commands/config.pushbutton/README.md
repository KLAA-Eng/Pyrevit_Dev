# Pushbutton with Config

Use this starter when Shift-click needs a separate action. The normal click
reports the project name, project number, and warning count. Shift-click opens
Model Check Settings so you can choose which fields appear in the report.

## Copy the starter

1. Copy `config.pushbutton` to a panel or compatible group in your extension.
   Rename the copy and use its exact folder stem in the parent's layout if
   the parent declares one.
2. Set the title and version in [script.py](script.py) and match them in
   [bundle.yaml](bundle.yaml). Adapt [config.py](config.py), the option names
   in [model_check_settings.py](lib/model_check_settings.py), and the
   instructions in [help.html](help.html) together.
3. Open a Revit project and run the button. Shift-click to change the checks,
   then run the button again to confirm the output uses your choices.

The first report includes all three checks. Canceling or attempting to save an
empty selection keeps the previous choices. See the [template contract](SPEC.md)
and the [default pushbutton format](../_Template.pushbutton/README.md).
