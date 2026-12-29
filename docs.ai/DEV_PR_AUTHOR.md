# Authoring a development pull request

Use this runbook to prepare and open a topic PR into `master-dev`, then hand
it off to a [different authorized reviewer](DEV_PR_APPROVER.md#who-can-approve-and-merge).
For extension publication, use the [release workflow](RELEASING.md). For a
prototype moving to a regular ribbon panel, complete the
[promotion runbook](PROTOTYPE_PROMOTION.md) as part of the change.

## Start the topic branch

For new work, preserve unrelated local changes before switching branches.
Replace `TOPIC_BRANCH` with your branch name in the commands below.

```powershell
git fetch origin
git switch -c TOPIC_BRANCH origin/master-dev
```

Update the adjacent SPEC for each new or materially changed command. Review
changes to shared helpers for affected callers. Keep planned tool versions
and tooltip status aligned with the [tool-version rules](TOOL_VERSIONING.md).

## Run focused checks

From the repository root, run the checks that cover the files and workflows
you changed. Include affected callers when a shared helper changes.

| Change | Example check |
| --- | --- |
| Documentation | Run `git diff --check` and open any changed links from the edited page. |
| Visible command metadata | Run `python scripts/check_tool_metadata.py` for bundle titles, versions, tooltips, authors, and SPECs. |
| Find and Replace logic | Run `python -m unittest discover -s tests -p find_replace_workflow_test.py`. |
| Shared WPF resources, dialogs, or previews | Trace callers and choose checks in the [shared GUI change guide](../lib/GUI/CONTEXT.md). |
| UI Gallery launcher or window discovery | Run `python -m unittest discover -s tests -p ui_gallery_launchers_test.py`. |
| Revit command behavior or UI | Exercise the affected workflow in Revit and use the [acceptance evidence record](../docs/knowledge/revit-acceptance.md#evidence-record). |

Record commands, results, skips, and any outstanding host checks. Limit
compatibility claims to the environments covered by live evidence. See the
[contributor guide](../docs/CONTRIBUTING.md#revit-support-and-validation) for
host validation guidance.

## Commit and push

Run `git status --short --branch` and confirm you are on the topic branch.
Replace `PATH_TO_CHANGED_FILE` with the files intended for this commit. Review
everything staged, including anything staged earlier, before committing.

```powershell
git add -- "PATH_TO_CHANGED_FILE"
git diff --cached
git diff --cached --check
```

When the staged diff is ready, replace the example commit message and review
the full PR delta against the latest fetched `master-dev`.

```powershell
git commit -m "Describe the change"
git fetch origin
git diff --stat origin/master-dev...HEAD
git diff origin/master-dev...HEAD
git diff --check origin/master-dev...HEAD
```

Once the complete delta matches the intended scope and checks pass, push the
topic branch and get its head SHA for the PR.

```powershell
git push --set-upstream origin TOPIC_BRANCH
git rev-parse HEAD
```

## Open the PR

On GitHub, set the base to `master-dev` and the compare branch to your topic
branch. Request review from a different authorized reviewer. Copy the template
into the PR body and replace the placeholders.

```markdown
## Change and impact

- **Affected tools or shared callers** [list]
- **User-visible change and reason** [summary]
- **Related SPECs, plan, or prototype promotion evidence** [links]

## Validation

- **Topic head SHA** [SHA]
- **Focused checks and results** [commands, results, and skip reasons]
- **Live Revit evidence** [workflow, Revit and pyRevit versions, result, or reason pending]
- **Outstanding acceptance work** [what remains and who will follow up, or none]

## Recovery

- **If this regresses** [what to revert or fix in a follow-up PR and how to verify recovery]
```

Address findings on the topic branch. If the head changes, push the new revision,
update the SHA and affected validation evidence in the PR, and request another
review.

## Hand off to the approver

The PR targets `master-dev` and identifies the reviewable diff, its head commit,
the checks run, and any unresolved limits. The reviewer takes over from here
using the [approver runbook](DEV_PR_APPROVER.md).
