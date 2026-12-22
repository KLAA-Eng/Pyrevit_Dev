# Config-enabled pushbutton guidance

- Follow the [repository instructions](../../../../AGENTS.md), the
  [default pushbutton format](../_Template.pushbutton/README.md), and the
  [bundle contract](SPEC.md).
- Keep the copied title and version in `script.py` and match them in
  `bundle.yaml`. Describe both normal click and Shift-click in the tooltip.
  Replace the copy's bundle identity and version evidence in `SPEC.md`.
- Keep the setting key and supported options shared between `script.py`
  and `config.py`. Store choices in the command's pyRevit settings section.
  Retain saved choices when the dialog closes without a valid selection.
- Keep the help page and docs aligned with the settings flow. Compile both
  entry points under the target IronPython engine and test a normal click,
  a saved subset, a canceled dialog, and a project with zero warnings.
