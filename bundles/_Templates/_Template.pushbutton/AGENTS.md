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
- Use only the prerequisites the action needs. Keep, adapt, or remove the
  optional [config.py](config.py) in the copy. Keep preference access scoped
  to that command and save only after an explicit choice. Update the tooltip
  and copied SPEC to match its Shift-click behavior.
- Run the focused training and tool metadata checks from the [checklist](../../../docs/plans/pyrevit-bundle-training-tasks.md#task-4),
  parse the Python with the target IronPython engine, and record live Revit
  evidence separately.
