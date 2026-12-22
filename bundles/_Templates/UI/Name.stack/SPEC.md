# Stack starter contract

**Profile** · Installed pyRevit 7.0.0.26278 baseline.

| Field | Contract |
| --- | --- |
| Placement | A named `.stack` under a panel. |
| Loader input | [bundle.yaml](bundle.yaml) supplies the title and the ordered `layout` sequence of child folder stems. |
| Documentation | [README.md](README.md) covers use and [AGENTS.md](AGENTS.md) covers copy guidance. |
| Source and assets | The stack has no script or icon. Its children supply their own runtime files. |

The 7.0 C# builder accepts visible pushbuttons, smartbuttons, URL buttons, content buttons, invoke buttons, link buttons, pulldowns, split buttons, and split-push buttons as stack members.

The stack groups visible controls and has no action or independent visible label. The 7.0 C# builder skips a stack with fewer than two emitted controls. Supply two or three controls so every listed control has a place.

The starter includes placeholder layout values without bundled placeholder commands. Replace them with real eligible children before a ribbon trial. Verification here is static.
[7.0 C# stack builder](https://github.com/pyrevitlabs/pyRevit/blob/ccc49398b26fece01eb16ac3c773070c86d9becc/dev/pyRevitLoader/pyRevitAssemblyBuilder/UIManager/Builders/StackBuilder.cs#L67-L169) · [Task 11](../../../../docs/plans/pyrevit-bundle-training-tasks.md#task-11)
