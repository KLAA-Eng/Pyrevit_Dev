# Tab starter guidance

- Follow the [repository instructions](../../../../AGENTS.md) and use the
  [technical contract](SPEC.md) when adapting this starter.
- Keep the `.tab` suffix and replace the `template` stem with a meaningful, discoverable
  stem that begins with neither `.` nor `_`. Put the copied tab directly under
  the UI extension root and update `title` in [bundle.yaml](bundle.yaml).
- Add named `.panel` children and use their exact stems in `layout`. List all
  intended panels explicitly in ribbon order. Keep `layout: []` while the tab
  is empty.
- Keep runtime logic, dependencies, and model effects at the command level.
- Parse the YAML, confirm each layout entry resolves to an immediate `.panel`
  child, and run the focused training check in the [checklist](../../../../docs/plans/pyrevit-bundle-training-tasks.md#task-2).
