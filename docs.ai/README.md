# Agent reference documentation

The repository's only agent instruction file is [root AGENTS.md](../AGENTS.md).
Use this index for documentation ownership and release governance.
[docs/README.md](../docs/README.md) maps contributor guides, active plans, and
durable knowledge. Coding guides, reviews, and handoffs are filed under
`docs/knowledge/`; prior plans are filed under `docs/plans/archive/`.

## Documentation ownership and routing

Each fact has one authoritative owner. Update that owner when behavior or work
changes, and link to it from other documents. KLCode workflows use these project
locations rather than creating a parallel documentation structure.

| Role | Authoritative owner and location |
| --- | --- |
| Command behavior | The command's adjacent `SPEC.md` owns its behavior contract, limits, and acceptance criteria. Keep specifications beside their bundles. |
| Tasks and completion | One named plan in [docs/plans/](../docs/plans/README.md), or an explicitly selected tracker, owns each effort's tasks, blockers, completion status, and acceptance decisions. If a tracker owns tasks, the plan links to it. |
| Durable knowledge | [docs/knowledge/](../docs/knowledge/README.md) holds reusable research, domain vocabulary, coding guides, onboarding, and verification references. Contributor and design-system guides remain in `docs/`. |
| Handoffs | New `docs/knowledge/<topic>-handoff.md` documents summarize verified progress and link to the owning SPEC, plan or tracker, decisions, and evidence. They are dated snapshots, not a second task ledger. |
| Historical evidence | Dated records under [docs/knowledge/reviews/](../docs/knowledge/reviews/README.md) own the checks, findings, and review outcomes for their recorded baseline. Current plans link to that evidence when applicable. |
| Significant decisions | A named `docs/knowledge/<topic>-decision.md` record owns consequential design rationale, with an owner, date, status, alternatives, and consequences. Plans and handoffs link to it; successor records preserve and supersede earlier decisions. |
| Development workflow | [DEV_PR_AUTHOR.md](DEV_PR_AUTHOR.md) owns PR preparation and handoff. [DEV_PR_APPROVER.md](DEV_PR_APPROVER.md) owns review, merge, and verification on `master-dev`. [PROTOTYPE_CREATION.md](PROTOTYPE_CREATION.md) and [PROTOTYPE_PROMOTION.md](PROTOTYPE_PROMOTION.md) own the prototype workflows. |
| Release governance | [RELEASING.md](RELEASING.md) owns release procedure. [TOOL_VERSIONING.md](TOOL_VERSIONING.md) owns tool-version policy. The [delivery ledger](releasing/tool-version-delivery-ledger.md) owns main-delivery evidence. |

When resuming an effort, verify prior claims against current source and
select one active plan or tracker. Preserve old evidence and explicitly link
superseded task/status sections to that authority.

## Governance runbooks and references

| Location | What to use it for |
| --- | --- |
| [DEV_PR_AUTHOR.md](DEV_PR_AUTHOR.md) | Prepare, validate, and hand off a development PR. |
| [DEV_PR_APPROVER.md](DEV_PR_APPROVER.md) | Independently review, approve, merge, and verify a development PR. |
| [PROTOTYPE_CREATION.md](PROTOTYPE_CREATION.md) | Create, validate, and submit a DevSandbox command. |
| [PROTOTYPE_PROMOTION.md](PROTOTYPE_PROMOTION.md) | Move an evaluated prototype into a production ribbon panel. |
| [RELEASING.md](RELEASING.md) | Authoritative extension release workflow. |
| [TOOL_VERSIONING.md](TOOL_VERSIONING.md) | Independent command versions and metadata rules. |
| [releasing/tool-version-delivery-ledger.md](releasing/tool-version-delivery-ledger.md) | Mainline delivery evidence used by command version histories. |

Read the relevant command's adjacent `SPEC.md` and current source before using
a dated review or handoff as implementation guidance. Historical branch names,
paths, and baselines describe the repository at the time of review; findings
and plans are evidence, not automatic authorization to change code.
