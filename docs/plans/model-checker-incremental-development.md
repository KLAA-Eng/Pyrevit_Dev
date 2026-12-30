# Model Checker incremental development

Status is superseded by the user's fresh-extension direction on 2026-12-30.
The user authorized setup of an independent tool in the sibling test extension
and will run the live Revit tests. The new extension's
[DEVELOPMENT.md](../../../.test.Model-Checker.extension/DEVELOPMENT.md) owns
current task status, operation contracts, and verification evidence.

Current authority is
`C:/Users/ai_lmadden/Dev/pyRevit/.test.Model-Checker.extension/DEVELOPMENT.md`.
The fresh extension owns its executable source and resources. The earlier
prototype supplies reference material. The plan below preserves the earlier
proposal and its reviewed baseline for historical context.

## Goal and sources

Develop and verify Model Checker operation by operation using the workflow in
`C:/Users/ai_lmadden/Desktop/KLCode-Incremental-Tool-Development.md` and the
test extension at `C:/Users/ai_lmadden/Dev/pyRevit/.test.Model-Checker.extension`.

The [adjacent command SPEC](<../../KL&A Tools_dev.tab/05 DevSandbox.panel/Model Review.pulldown/Model Checker.pushbutton/SPEC.md>)
owns behavior and acceptance criteria. Its companion
[script outline](<../../KL&A Tools_dev.tab/05 DevSandbox.panel/Model Review.pulldown/Model Checker.pushbutton/script.md>)
describes operations and needs reconciliation with current executable behavior.
Implementation lives in that command and `lib/steel_model_review/`.

## Reviewed baseline

- Branch is `dev.model-checker`. The working tree was clean at review.
- The latest message's `Dev/pyRevit.test.Model-Checker.extension` path does
  not exist. The earlier `Dev/pyRevit/.test.Model-Checker.extension` exists
  and contains zero files. Use the existing directory as the proposed target.
- The connected host reports Revit 2025 build 25.5.0.57, pyRevit
  7.0.0.26278+2233, and IronPython 2.7.12 as its default engine.
- `TEST MODEL_Quick_R25` is active, workshared, writable, and unmodified.
  These observations establish available context. Scenario coverage still
  requires inspection after approval.
- Six checks, normalized records, relationship evidence, session handling,
  a modeless browser, and review-view helpers already exist.
- Current grid evaluation measures radial intersection distance and permits
  explicit pair assignments. The SPEC requires automatic closest pairs,
  independent perpendicular offset components, bulk allowances, and storage.
- Current duplicates depend on reference endpoints, sampled vertices, and type
  identity. The agreed original-geometry identity requirements remain pending.
- Parts of the companion outline describe earlier beam candidate behavior.
- This review read files and queried host context. It executed no checker tests.

## Development approach

Use a small test ribbon with independently runnable diagnostic operations and
an integrated launch. Each operation reports its inputs, raw evidence, normalized
outputs, expected result, actual result, and unresolved limitations. Resolve
shared imports explicitly and show the loaded source paths and revision so the
test extension exercises the intended implementation. Reuse the existing helpers.
Verify reload and persistent-session behavior when source changes.

Keep a compact operation contract and evidence table in the existing companion
outline. Record actual element IDs, settings, host versions, and observations
for representative cases. Keep verbose diagnostics configurable.

Process each behavior through extraction, rule evaluation, and visible findings
before advancing. Verify unsupported or incomplete data produces an explicit
coverage outcome. Maintain the established inch-based severity boundary.

## Task ledger

| ID | Delivered behavior and scope | Blockers | Verification and completion | Status |
| --- | --- | --- | --- | --- |
| MC-01 | Establish repeatable diagnostics in the empty test extension, source identity, operation contracts, and a fresh baseline. | User review | Confirm ribbon loads, imports resolve to intended sources, focused existing tests run, and available model scenarios are inventoried. | Proposed |
| MC-02 | Verify whole-model collection, scope, classification, IDs, coordinate transforms, units, reference curves, original geometry, and extraction coverage. | MC-01 | Inspect representative beam, column, wall, and grid API values against normalized records. Record expected and actual outputs, exclusions, and failures. | Proposed |
| MC-03 | Verify and correct beam endpoint and vertical checks through the diagnostic runner and findings browser. | MC-02 | Exercise finite targets, joins, girder/splice/corner roles, column axis/face evidence, shaft containment, bearing, and severity boundaries against relevant SPEC scenarios. | Proposed |
| MC-04 | Implement agreed automatic closest-grid behavior and permitted offsets through rule evaluation and UI. | MC-02 | Verify tied/coincident intersections, independent components, nearest permitted values, Critical precedence, and selected/filtered/whole-model assignment semantics. Complete focused rule and live cases. | Proposed |
| MC-05 | Persist grid allowances in project DataStorage with versioned configuration. | MC-04 | Check transactions, reload, stale column references, inherited versus specific lists, and recoverable failures. Verify save/reopen and worksharing behavior where the test environment supports it. | Proposed |
| MC-06 | Strengthen duplicate identity using original placed geometry and verify reviewed cases across type IDs, justification, orientation, and reversed endpoints. | MC-02 and remaining SMR-04 policy decisions | Establish sufficient geometry evidence before claiming exact duplication. Verify adjacent members, unresolved shapes, cuts, near duplicates, and partial overlaps under reviewed rules. | Proposed |
| MC-07 | Verify work-plane associations and crossings, then the full six-check workflow and live review browser. | MC-03 through MC-06 | Test filters, selection, zoom, exceptions, rerun, cancellation, cache invalidation, review-view graphics, and coverage. Update SPEC, outline, metadata as required, and recorded evidence. | Proposed |

MC-04 and MC-06 depend on extraction evidence. Their numbering proposes a
delivery order. These dependencies do not require concurrent development.
Each completed task should produce a focused verified milestone.

## Policy and environment dependencies

SMR-04 leaves differing sections, unresolved equivalence, partial-overlap
safeguards, and near-duplicate boundaries for further user review. Splice and
corner vertical expectations and some crossing/work-plane severity policies
also remain open. Record the observed cases and obtain the required behavior
decision before changing those rules.

Confirm installed-version API signatures and official Autodesk documentation
when selecting APIs. Live acceptance initially applies to the connected Revit
2025 environment. Other advertised versions require their own evidence.

Fixture creation, review-view changes, and allowance persistence need explicit
transaction boundaries in the designated test model. Saving, reopening, and
worksharing verification require a supported test-file workflow.

The sibling test extension is outside the current writable workspace. Request
the execution environment's required filesystem approval when its setup begins.
Record any actual approval rejection and complete independent repository work.

Apply the supplied incremental workflow to this effort. Reusable skill
installation and repository-wide agent guidance are separate scope decisions.

## Evidence and completion

At every milestone, run the focused affected checks and inspect the diff.
Retain raw and intermediate host observations for the cases used to establish
correctness. Advance record/ruleset fingerprints when changed contracts require
cache invalidation. Follow repository metadata and release-check instructions
when preparing the integrated change.

Completion requires the agreed behavior to run from the test ribbon and the
normal command, with corresponding SPEC acceptance evidence and explicit
remaining host or policy limitations.
