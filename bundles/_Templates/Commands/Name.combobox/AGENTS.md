# Combo box starter guidance

- Follow the [repository instructions](../../../../AGENTS.md) and the
  [technical contract](SPEC.md).
- Keep the `.combobox` suffix, use a real stem, and place the copy under an
  eligible parent. Replace the SPEC identity and keep script and YAML
  metadata aligned.
- Preserve the runtime boundary. The sample changes only the control's session data. It does not persist selections or use a model.
- Verify unique IDs, the intended first member, and the handler's three-argument signature. Exercise a change and an event with no current item.
  Record evidence with [Task 24](../../../../docs/plans/pyrevit-bundle-training-tasks.md#task-24).
