# Live Revit acceptance

Use this guide when a change needs evidence from a running Revit host. The
[contributor guide](../CONTRIBUTING.md#revit-support-and-validation) defines
support claims. The [release runbook](../../docs.ai/RELEASING.md#2-validate-and-hand-off-the-release-pr)
defines beta and stable acceptance requirements.

## Inputs

- Working: the affected command's adjacent `SPEC.md`, the revision under test,
  and a representative test model or input for the affected workflow.
- Reference: [focused checks](../../docs.ai/DEV_PR_AUTHOR.md#run-focused-checks)
  and, for WPF, the [design-system validation guide](../DESIGNSYSTEM.md#validation).

## Run the check

1. Identify the SPEC scenarios affected by the change. Use a test model or
   approved fixture appropriate to any model changes or file writes. Record
   the relevant model and input state.
2. Confirm the actual Revit build, pyRevit version, and loaded extension path
   and revision. If the workflow depends on a compiled payload or an external
   application, identify the version used.
3. Use WPF Studio for presentation and interactions with sample data. For a
   Revit Gallery change, open the affected preview and state using its
   [command specification](<../../KL&A Tools_dev.tab/05 DevSandbox.panel/Prototype.pulldown/UI Gallery.pushbutton/SPEC.md#compatibility-and-validation>).
   For production behavior, launch the affected command from its ribbon entry
   and exercise the applicable success, cancellation, and failure scenarios.
   Observe model changes, rollback, external outputs, and UI interaction where
   the SPEC calls for them.
4. Record the expected and observed behavior and evidence for each scenario.
   List pending scenarios or hosts with a reason and follow-up owner.

## Evidence record

Copy this into the PR validation section or the linked evidence record. Keep
task status in the owning plan or tracker when one exists.

```markdown
### Live Revit acceptance

- **Date and tester** [date and name]
- **Command SPEC and revision** [link and commit]
- **Loaded extension path, Revit build, and pyRevit version** [details]
- **Model or fixture and input state** [details]
- **Other runtime or application versions** [if applicable]

| Scenario | Expected | Observed | Result | Evidence |
| --- | --- | --- | --- | --- |
| | | | Pass / Fail / Pending | |

- **Pending hosts or scenarios** [reason and follow-up owner]
```
