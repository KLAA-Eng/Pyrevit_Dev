# Creating a DevSandbox prototype

This is the development workflow for adding an experimental command for
evaluation in Revit. Follow the [development merge workflow](DEV_MERGE.md)
to integrate the prototype into `master-dev`.

## Responsibility and authorization

The PR author creates the bundle, documents its operating limits, and records
validation evidence. A different authorized reviewer approves and merges the
PR as defined in the [development merge workflow](DEV_MERGE.md).

## Identities and evidence

- The adjacent `SPEC.md` records the stable Tool ID, path aliases, version
  inputs, planned history, and acceptance conditions.
- A new KL&A prototype starts at planned `v0.0` with `Status: Unreleased`.
  Synchronize the tooltip, SPEC, and script metadata where applicable.
  [Tool-version rules](TOOL_VERSIONING.md)
- Record the exact Revit and pyRevit versions tested, observed results, and
  any pending host checks.

## Ribbon layout

Create the bundle under
`KL&A Tools_dev.tab/05 DevSandbox.panel/Prototype.pulldown/`.
Add the exact folder stem to `layout` in that pulldown's `bundle.yaml`.
Record the applicable development and release tab paths in the SPEC.

## 1. Define the experiment

1. Define the user workflow, supported Revit context, expected outcome, and
   effects on the model or filesystem.
2. Choose a representative local test model or fixture. Capture the acceptance
   conditions in the command's adjacent `SPEC.md`.

## 2. Create the bundle

1. Choose the matching [bundle template](../examples/_Templates/README.md).
   For a standard Python command, use the
   [pushbutton starter](../examples/_Templates/Commands/template.pushbutton/README.md).
2. Copy the required runtime and SPEC files to a named bundle and update its
   parent layout. Retain the bundle type's suffix, such as `.pushbutton`.
3. Replace the starter's sample labels, availability rules, author, icons,
   help, and command behavior where applicable. Replace the sample identity
   and history in `SPEC.md` with the prototype's stable Tool ID, paths,
   version inputs, and planned history row. If you reuse the template's
   help or documentation, adapt its workflow and links for the new location.
4. Apply the prototype's planned version and status. Keep reusable
   host-independent logic in `lib/` and follow the
   [Python and pyRevit guide](../docs/knowledge/python-pyrevit.md).

## 3. Validate and hand off the development PR

1. Run the relevant focused checks and the following commands from the
   repository root. Review the bundle files and layout entry together.

   ```powershell
   python scripts/check_tool_metadata.py
   git diff --check
   ```
2. Reload pyRevit from the development checkout. Confirm the command
   appears under DevSandbox → Prototypes, launches in the intended context,
   and behaves as described in its SPEC. Exercise a representative success
   case and cancellation or invalid input as applicable. Verify model
   transactions and external outputs when the command uses them.
3. Open the development PR with the SPEC, operating limits, validation
   results, and any pending host checks. Hand it to the authorized reviewer.

## Completion and recovery

Creation is integrated when the PR is verified on `master-dev`. Its bundle,
ribbon entry, and validation record provide the baseline for evaluation.
If the command fails to appear or launch, verify the loaded checkout, parent
layout, bundle availability, and required runtime files. Fix the cause on
the topic branch and repeat the affected checks before handing it back.
For an evaluated candidate, follow the [promotion workflow](PROTOTYPE_PROMOTION.md).
