# Copy the linkbutton starter

Read the [bundle contract](SPEC.md) and [parent rules](../../README.md) before copying.
Set `assembly` and `command_class` to match the loaded add-in. Use `availability_class` only if that assembly implements the corresponding Revit availability class. Preserve `.linkbutton`, omit a local script, and use the suffixless folder stem in the parent layout.

Replace the placeholder identity and metadata. Check the resulting parent layout and assembly binding before recording static evidence. Record host execution only after running the copied bundle in a disposable host.
