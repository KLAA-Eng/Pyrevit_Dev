# Invoke button starter

## What it is

An `.invokebutton` runs a Revit external command from a compiled DLL. Use it
when you can supply a compatible assembly with the bundle.

## Revit behavior

A normal click invokes the selected class from the configured assembly.
Supply a DLL built for the target Revit API and runtime, then set its
filename and fully qualified class in `bundle.yaml`. The sample DLL and class
names show where to put these values.

## Bundle structure

| File | Purpose |
| --- | --- |
| [bundle.yaml](bundle.yaml) | Sets the ribbon metadata, assembly filename, and external command class. |
| `bin/` | Destination for the compatible DLL and needed dependencies when copying the starter. |
| [SPEC.md](SPEC.md) | Technical contract and verification. |
| [AGENTS.md](AGENTS.md) | Guidance for adapting and checking the bundle. |

## Ribbon icons

Add `icon.png` for the light ribbon and `icon.dark.png` for the dark ribbon.
`icon.png` serves both themes when the dark variant is absent.
[KLCode ribbon icon library](../../../../lib/_icons/ribbon/)

## Related templates

- [Link button](../template.linkbutton/README.md) uses a command from an add-in Revit already loaded.
