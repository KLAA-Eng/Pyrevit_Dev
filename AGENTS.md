# KLCode.pyRevit agent guidance

## Project and documentation

This repository is a pyRevit extension. User-facing commands live under
`KL&A Tools_dev.tab/` during development and `KL&A Tools.tab/` in releases.
Use the [shared library guide](lib/CONTEXT.md) to find reusable Python helpers,
WPF resources, and focused checks. Scripts in `scripts/` generate build metadata.
The standard `pyRevitTools` extension provides model preflight checks.

Use [the agent documentation index](docs.ai/README.md) for documentation
ownership and release governance. Active plans belong in
[docs/plans/](docs/plans/README.md); durable knowledge, decisions, and new
handoffs belong in [docs/knowledge/](docs/knowledge/README.md), including the
coding guides and dated review evidence. Contributor guidance lives in
[CONTRIBUTING.md](docs/CONTRIBUTING.md), and the authoritative release
workflow lives in [RELEASING.md](docs.ai/RELEASING.md). Read the
relevant command's adjacent `SPEC.md` before changing its behavior.

## Working conventions

- Keep changes focused and preserve the existing pyRevit bundle layout and
  `bundle.yaml` metadata. Add commands through the established
  tab/panel/pulldown bundle hierarchy rather than inventing a parallel layout.
- Match the repository's existing Python style and maintain compatibility with
  the IronPython/pyRevit environment unless a change explicitly updates that
  target. Do not use CPython-only language features or dependencies in command
  paths.
- Keep pyRevit command scripts as thin adapters over Revit/pyRevit APIs; place
  deterministic, host-independent logic in `lib/` so it can be unit-tested
  outside Revit.
- Consult the installed pyRevit/Revit version and official API documentation
  before relying on version-specific pyRevit or Revit APIs.
- Treat the upstream pyRevit repository as a reference only. Do not copy its
  code, packages, or assets without reviewing applicable license and
  compatibility implications.
- Do not edit generated `lib/build_info.py` by hand; use the generator in
  `scripts/` when it needs to change.
- Treat Revit content files (such as `.rfa`) and binary assemblies as source
  assets: avoid replacing them unless the task explicitly requires it.
- Check `git diff` before handing off changes. Run the narrowest relevant
  validation for ordinary edits; releases run `scripts/release_check.py` as
  defined in [RELEASING.md](docs.ai/RELEASING.md).

## Contribution and release controls

- Ordinary contributions use a short-lived topic branch from `master-dev` and
  a PR into `master-dev`. The designated release owner may prepare releases
  and the next development cycle directly on `master-dev`. Never push directly
  to `main`.
- Only the designated technical owner or backup reviewer may merge pull
  requests, prepare a release, or create and push a release tag. The release
  owner personally merges the `master-dev` to `main` release PR.
- A `master-dev` to `main` PR is the only release path. It must include the
  approved version, generated build metadata, changelog entry, review record,
  and validation evidence required by the release workflow.
- An assistant may prepare the release PR and perform explicitly authorized
  tagging, publication, and post-release work. After the owner reports a merge,
  verify it before continuing already-authorized work. Carry approved version,
  channel, scope, and next development version across handoffs; stop for a new
  decision, failed prerequisite, or tool permission restriction.
- The extension version in `version.json` is the release authority. Tool
  versions are independent: use `vMAJOR.MINOR` for KL&A-maintained tools,
  `v0.x` in DevSandbox, and `vMAJOR.MINOR.Source` for unchanged imports. Tool
  versions advance once per meaningful mainline release delivery, not per
  development commit. Follow [TOOL_VERSIONING.md](docs.ai/TOOL_VERSIONING.md)
  and the [delivery ledger](docs.ai/releasing/tool-version-delivery-ledger.md).
- Every visible command, including DevSandbox, needs matching script/bundle
  titles, a versioned bundle tooltip, bundle author, and an adjacent `SPEC.md`
  with tool ID, path aliases, version inputs, status/origin, and a Git-backed
  main-delivery version history. Python command metadata contains only
  `__title__` and pure `__version__`; keep author and tooltip in `bundle.yaml`,
  without `__author__` or `__doc__` assignments.
- New or materially changed user-facing commands require an adjacent `SPEC.md`.
  Use the command template and [CONTRIBUTING.md](docs/CONTRIBUTING.md)
  before opening a PR.
