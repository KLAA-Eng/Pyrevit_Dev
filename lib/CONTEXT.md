# Shared library guide

`lib/` contains reusable Python helpers, shared WPF windows and resources,
and the assets they use. Open the source and checks for the task at hand.

| Task | Start here |
| --- | --- |
| Use a shared dialog or migrate a legacy caller | [Dialog API and examples](GUI/dialogs/README.md), [shared behavior contract](GUI/dialogs/SPEC.md) |
| Change shared WPF resources, chrome, or dialog behavior | [Shared GUI change guide](GUI/CONTEXT.md) |
| Change a Gallery preview or fixture | [UI Gallery command spec](<../KL&A Tools_dev.tab/05 DevSandbox.panel/Prototype.pulldown/UI Gallery.pushbutton/SPEC.md>), [Gallery source](ui_gallery/) |
| Update GUI icons or generated logo geometry | [GUI artwork and regeneration](_icons/gui/README.md) |
| Update extension build metadata | [Release procedure](../docs.ai/RELEASING.md#1-prepare-on-master-dev), [build metadata generator](../scripts/generate_build_info.py) |

## Command helpers

Start with the command's adjacent `SPEC.md`. Follow its `script.py` imports to
the helper, then select the focused check in [tests](../tests/). The
[Python script guide](../docs/knowledge/python-pyrevit.md#file-roles) describes
what belongs in each file.

| Example | Command contract | Helper and focused check |
| --- | --- | --- |
| Find/Replace view or sheet names | [Views spec](<../KL&A Tools_dev.tab/03 Core Tools.panel/Rename.pulldown/FindReplace - Views.pushbutton/SPEC.md>), [Sheets spec](<../KL&A Tools_dev.tab/03 Core Tools.panel/Rename.pulldown/FindReplace_Sheets.pushbutton/SPEC.md>) | [Rename planning](find_replace/planning.py), [planning tests](../tests/find_replace_planning_test.py) |
| Carbon GWP schedule export | [Carbon GWP Pull spec](<../KL&A Tools_dev.tab/02 KL&A Tools.panel/Carbon GWP Pull.pushbutton/SPEC.md>) | [Export helpers](carbon_gwp/workflow.py), [workflow tests](../tests/carbon_gwp_workflow_test.py) |

## Check the change

For a helper change, run the focused tests and check the caller named in the
command spec. For a GUI change, choose the relevant checks in the
[design-system validation guide](../docs/DESIGNSYSTEM.md#validation). For a
documentation change, follow the edited links and verify names and examples
against source before reviewing the diff.
