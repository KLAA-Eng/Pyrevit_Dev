# Place Training Marker

From Drawing Review Lab, open **Integrations** and choose **Place Training Marker**. In a disposable project, use a floor plan that can host a level-based Generic Model. Click to place the marker and press Escape to finish. Placement can load a family and add instances to the project.

The bundle requires the original `Training Marker.rfa` created in Revit 2026.5. The family has yet to be authored. The command's placement status is pending.

## Author the family

1. In Revit 2026.5, choose **File → New → Family**. Open the local
   `Metric Generic Model.rft` under
   `C:\ProgramData\Autodesk\RVT 2026\Family Templates\English\`.
2. In the Family Editor, open **Ref. Level** and create one solid extrusion.
   Draw a closed 100 × 100 mm rectangle centered on the two origin reference
   planes. Set the extrusion start to 0 mm and the end to 25 mm. Finish the
   sketch and confirm the solid in the 3D view.
3. Use a single family type named **Training Marker**. Save as
   `Training Marker.rfa` in this bundle folder. Keep the file as a
   non-hosted Generic Model and use no nested family, image, or other asset.
4. Record the actual author, Revit build, source template, and created file
   before marking the fixture available. Leave production and historical
   families untouched. Verify placement later in a disposable project.

[Create a family from a template](https://help.autodesk.com/cloudhelp/2026/ENU/Revit-Customize/files/GUID-228D213B-9497-48A6-AAE1-4E54F7834931.htm) · [Create an extrusion](https://help.autodesk.com/cloudhelp/2026/ENU/Revit-Customize/files/GUID-3643FF3B-5196-4F91-821F-A2D12999B2EF.htm)

See the [bundle contract](SPEC.md) and [agent guidance](AGENTS.md).
