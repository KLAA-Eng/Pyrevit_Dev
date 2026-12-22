# Merging a development pull request

Use this runbook to merge a topic branch into `master-dev`. For extension
publication, use the [release workflow](RELEASING.md). For a prototype moving
to a regular ribbon panel, complete the [promotion runbook](../docs/processes/promote-prototype-tool.md)
as part of the change.

## Roles

| Role | Responsibility |
| --- | --- |
| PR author | Creates the topic branch and PR, supplies evidence, addresses review findings, and hands off the current head commit. |
| Approver and merger | A different person, either the designated technical owner or backup reviewer. Reviews the exact PR head, approves it, merges it, and verifies the result. |

If the technical owner authors the PR, hand it to the backup reviewer. If the
backup reviewer authors it, hand it to the technical owner. Leave the PR
pending when a different authorized reviewer is unavailable.

## 1. PR author prepares and opens the PR

Start from current `origin/master-dev`. For new work, fetch and create a topic
branch from that ref. Preserve any unrelated local changes before switching
branches. Check the complete PR diff against the target branch.

```powershell
git fetch origin
git switch -c TOPIC_BRANCH origin/master-dev
# After committing the proposed change, review the PR delta.
git diff --stat origin/master-dev...HEAD
git diff --check origin/master-dev...HEAD
```

1. Update the adjacent SPEC for each new or materially changed command. Review
   changes to shared helpers for affected callers. Keep planned tool versions
   and tooltip status aligned with the [tool-version rules](TOOL_VERSIONING.md).
2. Run focused checks for the changed areas. For visible command metadata, run
   `python scripts/check_tool_metadata.py`. Record relevant live Revit results
   or outstanding host checks, with exact environments for any compatibility
   claim.
3. Open a PR from the topic branch into `master-dev`. Request review from a
   different authorized reviewer. Include the affected tools and user impact,
   commands and results, live evidence or gaps, and how to recover if the
   change causes a regression. Link the relevant SPEC, plan, or review record.
4. Address review findings on the topic branch. If the head changes, update the
   evidence affected by the change and return the new revision to the reviewer.

### Author handoff

The PR targets `master-dev` and identifies the reviewable diff, its head commit,
the checks run, and any unresolved limits. The author hands merge control to
the reviewer.

## 2. Approver reviews and merges

1. Confirm the topic branch, `master-dev` base, and exact head under review.
   Read the diff and the linked evidence. Verify the change fits the PR scope
   and the affected SPECs.
2. Review the check results, test gaps, and applicable promotion evidence.
   Ask the author to resolve conflicts, failed checks, and findings that block
   approval. Identify any live follow-up that can remain open and record the
   acceptance decision in the PR.
3. Approve the reviewed revision. Before merging, confirm the current head
   still matches the approved head and the PR is mergeable under repository
   protections. If the head changes or base updates affect the reviewed
   outcome, recheck the affected delta and evidence before merging.
4. Merge through the PR using a repository-enabled merge method. Confirm the
   PR reports a merge into `master-dev` and record the resulting commit.
   Fetch the target branch and confirm that commit is present in its history.
   Use the PR's resulting commit for this check, since a squash merge creates
   a different commit from the topic head.

```powershell
git fetch origin
git merge-base --is-ancestor MERGED_COMMIT origin/master-dev
```

An exit code of `0` confirms ancestry. Review the resulting change against
the approved scope if the merge result is unexpected.

## Completion and recovery

The PR records the independent approval, verified merge result, and any
remaining acceptance work. If the merge fails or its result is unclear, check
the PR state and target branch before retrying. If the merged change needs to
be corrected or reverted, use a follow-up PR into `master-dev`.
