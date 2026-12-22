# Copy the invokebutton starter

Read the [bundle contract](SPEC.md) and [parent rules](../../README.md) before copying.
Set `assembly` to the output DLL name and use the fully qualified `IExternalCommand` class in `command_class`. Stage the built DLL under bundle-local `lib/`. Keep the `.invokebutton` suffix and omit a Python entry point. Use the suffixless folder stem in the parent layout.

Replace the placeholder identity and metadata. Check the resulting parent layout and assembly binding before recording static evidence. Record host execution only after running the copied bundle in a disposable host.
