# Integrations

Open Drawing Review Lab → **Integrations** to explore four bundle types with
different payloads and prerequisites.

| Example | What it does | Prerequisite |
| --- | --- | --- |
| [Place Training Marker](Place%20Training%20Marker.content/README.md) | Loads and places an original family in a disposable project. | Author the family in Revit 2026.5 using the documented recipe. |
| [Invoke Training Report](Invoke%20Training%20Report.invokebutton/README.md) | Runs a read-only report from a bundle-provided assembly. | Build and stage the companion DLL for Revit 2026.5 and .NET 10. |
| [Link Training Report](Link%20Training%20Report.linkbutton/README.md) | Runs the report through another add-in. | Load the companion DLL before the link control is built in the disposable host. |
| [Show Training Details](Show%20Training%20Details.checkbox/README.md) | Persists a local training preference. | pyRevit 7.2.0 or later. |

See the [panel contract](SPEC.md) for version and verification details.
