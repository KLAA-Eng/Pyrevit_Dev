# Active plans

Use `docs/plans/<topic>.md` for new plans and resumed efforts that need a
durable breakdown. Small, obvious changes do not require a plan document.
Follow the [documentation ownership table](../../docs.ai/README.md#documentation-ownership-and-routing).

Each effort names one task authority: its plan's task ledger or an explicitly
selected tracker. If a tracker owns tasks, link it from the plan and keep task
completion there.

A plan records its goal and scope, links to the owning command `SPEC.md` files,
and identifies dependencies, significant decisions, verification, and recovery
where relevant. Its task ledger uses stable task IDs and records delivered
behavior, related acceptance criteria, blockers, status, completion conditions,
and evidence links. Distinguish implementation complete, locally verified,
live Revit acceptance, and remote integration.

For resumed work, verify prior claims against current source, link earlier
plans or handoff packages, and mark their task/status sections as superseded
by the selected authority. Preserve prior evidence. Handoffs belong in
[knowledge](../knowledge/README.md) and link back to the active authority.

## Plan index

| Plan | Role |
| --- | --- |
| [Family Studio Python rebuild](family-studio-python-rebuild.md) | Task authority for rebuilding Family Studio as an IronPython pyRevit command and retiring the frozen C# V1. |
| [Custom window consolidation](custom-window-consolidation.md) | Shared design-system foundation, owner review of the main template, and later Python/compiled migration. |
| [UI Gallery standalone coverage](ui-gallery-coverage.md) | Approved Gallery implementation, local evidence, pending live acceptance, and deferred compiled previews. |
| [WPF Studio Gallery v1](klcode-wpf-gallery-v1.md) | Studio implementation and scope. The [Studio task ledger](klcode-wpf-gallery-v1-tasks.md#checkpoint-complete) records Studio acceptance and the Revit follow-up. |
| [ModernWPF component adoption](modernwpf-component-adoption.md) | Shared style pilot. The [adoption task ledger](modernwpf-component-adoption-tasks.md#task-7) tracks live Revit control checks. |
| [pyRevit bundle training](pyrevit-bundle-training.md) | Template and example coverage. The [training task ledger](pyrevit-bundle-training-tasks.md#checkpoint-training-acceptance) records completion and remaining host work. |
| [Compiled-tools acceptance](compiled-tools-acceptance.md) | Task authority for re-establishing current evidence and completing Startup Importer host acceptance; its Family Studio task (CTA-003) is superseded by the rebuild plan. |
| [Agent navigation cleanup](agent-navigation-cleanup.md) | Scope correction and task routing for command, WPF, and governance work. |
| [Historical plans](archive/README.md) | Prior V1 and green-window plans; retained for rationale and provenance, not independent completion tracking. |

## Proposed and deferred work

| Plan | Role |
| --- | --- |
| [Excel COM reliability](excel-com-reliability.md) | Proposed connection design and affected-host evidence checklist. |
| [KLCode WPF control adoption](klcode-wpf-control-adoption.md) | Draft control adoption sequence for future review. |
