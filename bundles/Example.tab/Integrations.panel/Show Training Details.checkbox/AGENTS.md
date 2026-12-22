# Maintain Show Training Details

Read the [bundle contract](SPEC.md) before changing the command. Keep the checkbox as a direct panel child. Use `checked` for its first-load default and the documented init and change callbacks for state restoration and persistence. Keep both callbacks free of Revit document and transaction calls.

Use the exact suffixless folder stem in the [panel layout](../bundle.yaml). Recheck its metadata, payload, and documented host prerequisites after editing.
