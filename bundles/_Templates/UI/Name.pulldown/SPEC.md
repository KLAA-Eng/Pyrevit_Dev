# Pulldown starter contract

**Profile** · Installed pyRevit 7.0.0.26278 baseline.

| Field | Contract |
| --- | --- |
| Placement | A named `.pulldown` under a panel or a compatible stack. |
| Loader input | [bundle.yaml](bundle.yaml) supplies the title and the ordered `layout` sequence of child folder stems. |
| Documentation | [README.md](README.md) covers use and [AGENTS.md](AGENTS.md) covers copy guidance. |
| Source and assets | The group has no command script. Its children own their runtime files. An optional icon can identify the group. |

The 7.0 C# builder supports pushbuttons, smartbuttons, URL buttons, content buttons, invoke buttons, and link buttons as menu commands. It inserts a compatible separator between menu actions when requested.

Opening the control exposes its menu. Each selected child defines its own prerequisites and effects.

The starter includes placeholder layout values without bundled placeholder commands. Replace them with real eligible children before a ribbon trial. Verification here is static.
[7.0 C# pulldown builder](https://github.com/pyrevitlabs/pyRevit/blob/ccc49398b26fece01eb16ac3c773070c86d9becc/dev/pyRevitLoader/pyRevitAssemblyBuilder/UIManager/Buttons/PulldownButtonBuilder.cs#L229-L298) · [Task 10](../../../../docs/plans/pyrevit-bundle-training-tasks.md#task-10)
