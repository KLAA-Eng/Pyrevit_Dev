# Smartbutton starter guidance

- Follow the [repository instructions](../../../../AGENTS.md) and the
  [technical contract](SPEC.md).
- Keep the `.smartbutton` suffix, use a real stem, and place the copy under an
  eligible parent. Replace the SPEC identity and keep script and YAML
  metadata aligned.
- Preserve the runtime boundary. Startup changes the ribbon label only. The click action emits one line without reading a model or writing a preference.
- Import under a module name without an active document, call `__selfinit__`, then execute as `__main__` to check the click path.
  Record evidence with [Task 23](../../../../docs/plans/pyrevit-bundle-training-tasks.md#task-23).
