# Contributing to KL&A Tools

This guide explains how every team member contributes safely to the pyRevit
extension. It is written for contributors who may not write code as well as
technical maintainers.

## Roles and access

Everyone may access the GitHub repository, create a topic branch, open a pull
request, review documentation, report an issue, and provide validation
evidence. The technical owner and backup reviewer alone may merge pull
requests, prepare releases, and create or push release tags.

Ordinary contributors use PRs into `master-dev`. The release owner may prepare
releases and the next development cycle directly on `master-dev`. Releases reach
`main` only through a `master-dev` to `main` PR personally merged by the release
owner; never push directly to `main`. See the
[release workflow](../docs.ai/RELEASING.md).

## Day-to-day change flow

Follow the [author runbook](../docs.ai/DEV_PR_AUTHOR.md) to prepare a topic
branch, submit evidence, and hand off the PR. A different authorized reviewer
follows the [approver runbook](../docs.ai/DEV_PR_APPROVER.md) to review, approve,
merge, and verify the change.

## Change a command

1. For an existing command, use the [command catalog](../README.md#command-catalog)
   to identify its panel and locate the bundle. Read its adjacent `SPEC.md`
   and `bundle.yaml`, then follow the entry point's imports to any affected
   [shared helpers](../lib/CONTEXT.md).
2. For a new command, choose the matching [bundle starter](../examples/_Templates/README.md).
   Use the linked fictional example to understand layout and required files.
   Follow [prototype creation](../docs.ai/PROTOTYPE_CREATION.md) for a DevSandbox
   experiment or [prototype promotion](../docs.ai/PROTOTYPE_PROMOTION.md) for an
   evaluated prototype moving into a production panel. Use the [examples guidance](../examples/AGENTS.md)
   when changing a training example or starter.
3. Update the [command specification](#command-specifications) and metadata as
   applicable. Run the [focused checks](../docs.ai/DEV_PR_AUTHOR.md#run-focused-checks)
   for the changed command and callers. Use [live Revit acceptance](knowledge/revit-acceptance.md)
   for affected host workflows.
4. Hand off the SPEC, results, and any pending host checks in the
   [development PR](../docs.ai/DEV_PR_AUTHOR.md#hand-off-to-the-approver).

## Revit support and validation

The extension targets Revit 2024 and later. A release may claim support only
for exact Revit versions where the changed behavior has live evidence. A beta may
proceed with documented testing limits and passing release checks. Prior
evidence can carry forward only when the relevant command did not change.

Automated tests and static checks are valuable but do not prove host behavior.
Live validation must cover the relevant model transaction, native dialog,
external application, file output, and user workflow boundary. Independent
non-developer feedback is encouraged but is not a mandatory release gate.
Use the [acceptance guide](knowledge/revit-acceptance.md) to record what ran
on each host and link the evidence from the PR or owning task.

## Command specifications

Use the adjacent `SPEC.md` as the team-facing command contract. It explains
the workflow, inputs, effects, limitations, requirements, compatibility,
validation evidence, release history, and backlog. Use the
[pushbutton template](../examples/_Templates/Commands/template.pushbutton/README.md)
when adding a pushbutton. All visible commands, including DevSandbox, must
record Tool ID, Path aliases, Version inputs, Tool version, Status/origin, and
a history with Version, Main delivery, Date, Meaningful change, and Git
evidence. Follow
[Tool version rules](../docs.ai/TOOL_VERSIONING.md) for the exact metadata and version rules.

Run `python scripts/check_tool_metadata.py` to check visible command metadata.
Its host-independent tests run with
`python -m unittest discover -s tests -p tool_metadata_test.py`.

## Release flow

Follow the authoritative [release workflow](../docs.ai/RELEASING.md) for
preparation, checks, the owner's merge, tagging, GitHub publication, live
verification, and the next development cycle. It defines roles, beta/stable gates,
and extension identity; this guide does not maintain a second release checklist.

## Where to find help

- Team policy and plain-language navigation: the KLCode Standards Notion page.
- Command behavior and validation: the adjacent `SPEC.md`.
- Python and pyRevit code shape: [Python guide](knowledge/python-pyrevit.md) and
  [comment guide](knowledge/python-comments.md).
- Published release record: [CHANGELOG.md](../CHANGELOG.md).
