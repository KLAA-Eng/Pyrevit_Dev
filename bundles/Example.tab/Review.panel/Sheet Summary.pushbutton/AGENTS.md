# Sheet Summary guidance

- Follow the [Review panel guidance](../AGENTS.md) and the [technical contract](SPEC.md).
  Keep the folder stem `Sheet Summary` aligned with the panel layout.
- Keep `context: zero-doc` so the missing-document path can run. Read the
  active document once. Return before creating a collector in a family or
  without a document.
- Keep the collection read-only and independent of KL&A helpers. Report model
  sheets in text order and count placeholders separately. Preserve the empty
  model sheet behavior.
- Keep [bundle metadata](bundle.yaml) and [script metadata](script.py) aligned.
  Verify the output for a mixed project, an empty project, a family, and no
  document. Record host verification separately from syntax and stub checks.
- Keep the Shift-click preference in this command's own configuration section.
  Save only on an explicit Yes or No and verify Cancel preserves the prior value.
