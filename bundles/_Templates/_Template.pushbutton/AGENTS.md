# Pushbutton starter guidance

- Follow the [repository instructions](../../../AGENTS.md) and the
  [technical contract](SPEC.md). Keep this canonical folder intact when
  creating a new command. Rename the copy to a real `.pushbutton` stem that
  starts with neither `.` nor `_`.
- Place the copy in a panel or an eligible stack or command group. Use the
  exact folder stem in its parent's `layout` when present.
- Keep `__title__` and the pure `__version__` as script metadata. Match the
  YAML title and tooltip version to the script, keep the bundle author and
  icons credited, and replace the SPEC identity, behavior, and evidence with
  the copied command's contract.
- Use only the prerequisites the action needs. Add a sibling `config.py`
  only for a defined Shift-click action. Document its scope, dependencies,
  and what cancellation preserves in the copied command's SPEC.
- Run the focused training and tool metadata checks from the [checklist](../../../docs/plans/pyrevit-bundle-training-tasks.md#task-4),
  parse the Python with the target IronPython engine, and record live Revit
  evidence separately.
