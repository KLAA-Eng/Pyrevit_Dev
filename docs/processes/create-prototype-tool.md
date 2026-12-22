# Creating a DevSandbox prototype

Start here when adding an experimental command for evaluation in Revit.
Use the [development merge runbook](../../docs.ai/DEV_MERGE.md) to integrate the
prototype into `master-dev`.

## 1. Define the experiment

Write down the user workflow to evaluate, supported Revit context, expected
outcome, and what the command might change in the model or filesystem. Pick a
representative local test model or fixture. Capture the acceptance conditions
in the command's adjacent `SPEC.md`.

## 2. Create the bundle

1. Choose the matching [bundle template](../../examples/_Templates/README.md).
   For a standard Python command, use the
   [pushbutton starter](../../examples/_Templates/Commands/template.pushbutton/README.md).
2. Copy the required runtime and SPEC files to a named bundle under the
   [Prototype pulldown](../../KL%26A%20Tools_dev.tab/05%20DevSandbox.panel/Prototype.pulldown/).
   Retain the bundle type's suffix, such as `.pushbutton`. Add the exact
   folder stem to the [pulldown layout](../../KL%26A%20Tools_dev.tab/05%20DevSandbox.panel/Prototype.pulldown/bundle.yaml).
3. Replace the starter's sample labels, availability rules, author, icons,
   help, and command behavior where applicable. Replace the sample identity
   and history in `SPEC.md` with the prototype's stable Tool ID, paths,
   version inputs, and planned history row. If you reuse the template's
   help or documentation, adapt its workflow and links for the new location.
4. For a new KL&A prototype, use planned `v0.0` and `Status: Unreleased`.
   Synchronize the tooltip, SPEC, and script metadata where applicable.
   Follow the [tool-version rules](../../docs.ai/TOOL_VERSIONING.md).
   Keep reusable host-independent logic in `lib/` and follow the
   [Python and pyRevit guide](../knowledge/python-pyrevit.md).

## 3. Validate and hand off

1. From the repository root, run `python scripts/check_tool_metadata.py`,
   relevant focused checks, and `git diff --check`. Review the bundle files
   and layout entry together.
2. Reload pyRevit from the development checkout. Confirm the command
   appears under DevSandbox → Prototypes, launches in the intended context,
   and behaves as described in its SPEC. Exercise a representative success
   case and cancellation or invalid input as applicable. Verify model
   transactions and external outputs when the command uses them.
3. Record the exact Revit and pyRevit versions and the observed results.
   Record any unavailable host checks as pending. Open the development PR
   with the SPEC, intended limits, and validation evidence.

The handoff is a runnable DevSandbox bundle with a discoverable ribbon entry
and an explicit validation record. Use the [promotion runbook](promote-prototype-tool.md)
when the team is ready to review it for a regular ribbon panel.
