# Approving and merging a development pull request

Use this runbook to review a topic PR into `master-dev`, approve it, merge it,
and verify the result. Start with the PR and evidence from the
[author handoff](DEV_PR_AUTHOR.md#hand-off-to-the-approver). For a release PR
into `main`, use the [release workflow](RELEASING.md).

## Who can approve and merge

The approver and merger must be a different person from the PR author and must
be either the designated technical owner or the backup reviewer. If the
technical owner authors the PR, the backup reviewer handles approval and merge.
If the backup reviewer authors it, the technical owner handles both. Leave the
PR pending when a different authorized reviewer is unavailable.

## Review and merge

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
4. Merge through the PR using a repository-enabled merge method.

## Verify the merge

1. Confirm GitHub shows the PR as merged into `master-dev`. Copy the resulting
   commit SHA from the PR. Squash and rebase merges can produce a different SHA
   from the approved topic head.
2. Fetch `origin` and check that the resulting commit is in `origin/master-dev`.
   Replace `MERGED_COMMIT` with the SHA from step 1.

   ```powershell
   git fetch origin
   git merge-base --is-ancestor MERGED_COMMIT origin/master-dev
   $LASTEXITCODE
   ```

   An exit code of `0` confirms the commit is in the branch history, even if
   `master-dev` has advanced. Investigate any other result before closing out
   the PR.
3. Compare the landed diff with the approved scope. For a merge or squash
   commit, compare it with its first parent. For a rebase merge, compare the
   full landed range beginning at the parent of the first rebased commit.

   ```powershell
   # Merge or squash commit
   git diff "MERGED_COMMIT^1" MERGED_COMMIT
   # Rebase merge
   git diff "FIRST_REBASED_COMMIT^1" MERGED_COMMIT
   ```

   Check any CI result on `master-dev` that covers the landed change. Rerun the
   relevant focused checks on the merged code if integration could affect the
   reviewed result.
4. Record the merged SHA, verification results, and any agreed live follow-up
   in the PR. If the landed change differs from the approved scope, document the
   discrepancy and handle corrections through a follow-up PR.

## Completion and recovery

The PR records the independent approval, verified merge result, and any
remaining acceptance work. If the merge fails or its result is unclear, check
the PR state and target branch before retrying. If the merged change needs to
be corrected or reverted, use a follow-up PR into `master-dev`.
