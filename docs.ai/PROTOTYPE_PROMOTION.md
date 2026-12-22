# Promoting a prototype to a production ribbon panel

This is the development workflow for moving an evaluated DevSandbox
prototype into a regular ribbon panel. The
[release workflow](RELEASING.md) governs delivery from `master-dev` to `main`.

## Responsibility and authorization

The PR author proposes the placement, updates the affected bundles, and
records the promotion evidence. A different authorized reviewer confirms
the decision and verifies the merge through the
[development merge workflow](DEV_MERGE.md).

## Identities and evidence

| Destination | Identity and history |
| --- | --- |
| New production command | Move the bundle with its runtime assets and SPEC. Retain its Tool ID, prototype history, and path aliases. Record the current production paths and planned `v1.0`. |
| Existing production command | Integrate the accepted implementation into the destination bundle. Retain the destination Tool ID and production history. Use the next planned production version for a meaningful change. Record the prototype provenance and retirement in the SPEC or linked review. |

Follow the [tool-version rules](TOOL_VERSIONING.md) for planned versions,
tooltip status, and Git-backed history. Record the disposition of live
acceptance in the PR or a linked
[promotion review](../docs/knowledge/reviews/releases/README.md).

## Ribbon layouts

Use the existing panel and command hierarchy under `KL&A Tools_dev.tab`.
Check the source and destination parent layouts and account for the
`KL&A Tools.tab` path when recording aliases. The
[release workflow](RELEASING.md#ribbon-layouts) owns the tab rename.

## 1. Review the candidate

1. Read the prototype SPEC, bundle metadata, version history, and evidence.
   Confirm the user workflow, supported context, inputs, outputs, failure
   handling, and model or file changes. Identify shared-helper callers,
   deployment requirements, and any payloads the destination will need.
2. Agree on the destination panel and whether the change adds a new
   production command or updates an existing one. Record the review decision,
   intended placement, and any outstanding live checks in the PR or a linked
   promotion review.
3. Run relevant focused checks and review representative Revit evidence for
   normal use, cancellation or invalid input, and affected transactions,
   dialogs, and external outputs. Use the SPEC acceptance conditions and
   state precisely which checks still need a host.

## 2. Move the bundle or integrate the implementation

1. Add the destination bundle stem to its parent's `layout` where applicable.
   Remove the old prototype layout entry and retire the prototype bundle when
   the replacement is ready. Check both parents' final ribbon order.
2. Update path aliases for the development and release tab names where
   applicable. Update the active version inputs and search for the old bundle
   path in current tests, startup wiring, GUI registrations, helpers,
   packaging, and documentation. Preserve dated records as evidence of
   their original checkout.
3. Update status, titles, tooltip, and the SPEC's planned delivery row
   together. The release workflow owns conversion to a main-delivery row.

The [Find and Replace review](../docs/knowledge/reviews/releases/2026-10-08/find-replace-promotion.md)
shows an implementation moving into existing Core Tools buttons. The
[Beam Reaction Declutter review](../docs/knowledge/reviews/releases/2026-10-08/beam-reaction-declutter-promotion.md)
shows a pre-move checklist with outstanding acceptance recorded.

## 3. Validate the destination and hand off the development PR

1. Run focused command and integration checks and the following commands from
   the repository root. Review the complete diff for omitted payloads,
   duplicate entries, and stale references.

   ```powershell
   python scripts/check_tool_metadata.py
   git diff --check
   ```
2. Reload pyRevit and confirm that the command appears once under the
   intended panel, that launch resolves its dependencies, and that the
   applicable SPEC scenarios still work from the new location. Record the
   host versions, results, and any pending live acceptance.
3. In the development PR, link the decision and evidence, identify the
   old and new locations, and describe how to restore the previous bundle
   and layout if needed. Use the [development merge workflow](DEV_MERGE.md)
   for independent approval, merge, and verification.

## Completion and recovery

Promotion is integrated once the approved PR is verified on `master-dev`.
Record any remaining live acceptance with its owner and follow-up. If a check
fails before merge, correct the bundle or layout on the topic branch and
repeat the affected checks. For a regression after merge, use a follow-up
development PR to fix it or restore the prior bundle and layout.
