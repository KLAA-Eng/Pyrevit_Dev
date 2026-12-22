# Promoting a prototype to a production ribbon panel

Use this runbook to move an evaluated DevSandbox prototype into a regular
panel in the development ribbon. The resulting topic PR targets
`master-dev`. The [release workflow](../../docs.ai/RELEASING.md) governs
delivery from there to `main`.

## 1. Review the candidate

1. Read the prototype SPEC, bundle metadata, version history, and evidence.
   Confirm the user workflow, supported context, inputs, outputs, failure
   handling, and model or file changes. Identify shared-helper callers,
   deployment requirements, and any payloads the destination will need.
2. Agree on the destination panel and whether the change adds a new
   production command or updates an existing one. Record the review decision,
   intended placement, and any outstanding live checks in the PR or a linked
   [promotion review](../knowledge/reviews/releases/README.md).
3. Run relevant focused checks and review representative Revit evidence for
   normal use, cancellation or invalid input, and affected transactions,
   dialogs, and external outputs. Use the SPEC acceptance conditions and
   state precisely which checks still need a host.

## 2. Move the bundle or integrate the implementation

| Destination | Identity and history |
| --- | --- |
| New production command | Move the bundle with its runtime assets and SPEC. Retain its Tool ID, prototype history, and path aliases. Record the current production paths and planned `v1.0`. |
| Existing production command | Integrate the accepted implementation into the destination bundle. Retain the destination Tool ID and production history. Choose its next planned version using the tool-version rules. Record the prototype provenance and retirement in the SPEC or linked promotion review. |

1. Add the destination bundle stem to its parent's `layout` where applicable.
   Remove the old prototype layout entry and retire the prototype bundle when
   the replacement is ready. Check both parents' final ribbon order.
2. Update path aliases for the development and release tab names where
   applicable. Update the active version inputs and search for the old bundle
   path in current tests, startup wiring, GUI registrations, helpers,
   packaging, and documentation. Preserve dated records as evidence of
   their original checkout.
3. Update status, titles, tooltip, and the SPEC's planned delivery row
   together. Follow the [tool-version rules](../../docs.ai/TOOL_VERSIONING.md)
   for meaningful changes and `Status: Unreleased`. The release runbook
   owns conversion to a main-delivery row.

The [Find and Replace review](../knowledge/reviews/releases/2026-10-08/find-replace-promotion.md)
shows an implementation moving into existing Core Tools buttons. The
[Beam Reaction Declutter review](../knowledge/reviews/releases/2026-10-08/beam-reaction-declutter-promotion.md)
shows a pre-move checklist with outstanding acceptance recorded.

## 3. Verify the destination and merge

1. Run `python scripts/check_tool_metadata.py`, focused command and
   integration checks, and `git diff --check`. Review the complete diff for
   omitted payloads, duplicate entries, and stale references.
2. Reload pyRevit and confirm that the command appears once under the
   intended panel, that launch resolves its dependencies, and that the
   applicable SPEC scenarios still work from the new location. Record the
   host versions, results, and any pending live acceptance.
3. In the development PR, link the decision and evidence, identify the
   old and new locations, and describe how to restore the previous bundle
   and layout if needed. Use the [development merge runbook](../../docs.ai/DEV_MERGE.md)
   for independent approval, merge, and verification.

Promotion is integrated once the approved PR is verified on `master-dev`.
Record any remaining live acceptance with its owner and follow-up. Read the
[release runbook](../../docs.ai/RELEASING.md) before claiming delivery to users.
