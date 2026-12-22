# Panel button starter guidance

- Follow the [repository instructions](../../../../AGENTS.md) and the
  [technical contract](SPEC.md).
- Keep the `.panelbutton` suffix, use a real stem, and place the copy under an
  eligible parent. Replace the SPEC identity and keep script and YAML
  metadata aligned.
- Preserve the runtime boundary. Only a Yes or No response writes `show_message` in the `BundleTraining.PanelButtonStarter` user config section and calls `script.save_config()`. Cancel returns before opening that section. The preference belongs to this lesson and other tools do not consume it.
- Verify a direct panel placement without a second launcher. Run under Yes, No, and Cancel inputs and verify writes and saves only for the two explicit choices.
  Record evidence with [Task 25](../../../../docs/plans/pyrevit-bundle-training-tasks.md#task-25).
