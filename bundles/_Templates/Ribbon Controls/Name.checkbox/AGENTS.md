# Checkbox starter guidance

- Follow the [repository instructions](../../../../AGENTS.md) and the
  [technical contract](SPEC.md).
- Keep the `.checkbox` suffix, use a real stem, and place the copy under an
  eligible parent. Replace the SPEC identity and keep script and YAML
  metadata aligned.
- Preserve the runtime boundary. The callbacks update only the checkbox label. They use neither model state nor persistent settings.
- In the 7.2.0+ static profile inspect the checked default, both handler signatures, and both label states. Leave the bundle out of a pyRevit 7.0 runnable set.
  Record evidence with [Task 38](../../../../docs/plans/pyrevit-bundle-training-tasks.md#task-38).
