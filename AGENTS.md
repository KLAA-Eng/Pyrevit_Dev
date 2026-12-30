# KLCode.pyRevit agent guidance

This repository is a pyRevit extension. User-facing commands live under
`KL&A Tools_dev.tab/` during development and `KL&A Tools.tab/` in releases.

| Task | Start here |
| --- | --- |
| Find a guide or decide where to file documentation | [Team documentation](docs/README.md) · [Documentation ownership](docs.ai/README.md#documentation-ownership-and-routing) |
| Resume work or record a handoff | [Plans and task ledgers](docs/plans/README.md) · [Durable knowledge and evidence](docs/knowledge/README.md) |
| Add or change a command | [Command development](docs/CONTRIBUTING.md#change-a-command) · the command's adjacent `SPEC.md` |
| Change an example or bundle starter | [Scoped examples guidance](examples/AGENTS.md) |
| Change a shared helper, WPF component, or Gallery preview | [Shared library guide](lib/CONTEXT.md) · [Shared GUI change guide](lib/GUI/CONTEXT.md) |
| Author or review a PR, promote a prototype, or release | [Workflow map](docs.ai/README.md#governance-runbooks-and-references) |

## Working conventions

- Keep changes focused and preserve the established tab, panel, and pulldown
  hierarchy and `bundle.yaml` metadata. Read the adjacent `SPEC.md` before
  changing command behavior. Every new or materially changed user-facing
  command requires an adjacent `SPEC.md`.
- Keep command scripts compatible with the repository's IronPython/pyRevit
  target. Use thin host adapters and place deterministic logic in `lib/`.
- Consult the installed pyRevit/Revit version and official API documentation
  before using version-specific APIs. Review licensing and compatibility before
  reusing upstream pyRevit material. Treat `.rfa` files and assemblies as source
  assets and replace them only when the task requires it.
- Run focused checks and inspect `git diff` before handoff. The standard
  `pyRevitTools` extension provides model preflight checks. Generate
  `lib/build_info.py` and run `scripts/release_check.py` according to the
  [release runbook](docs.ai/RELEASING.md).

## Contribution and release controls

- Use a short-lived topic branch from `master-dev` and a PR into `master-dev`.
  The release owner may prepare releases and the next development cycle directly
  on `master-dev`. Never push directly to `main`.
- Only the technical owner or designated backup reviewer may merge PRs, prepare
  releases, or create and push release tags. The release owner personally merges
  the `master-dev` to `main` release PR with the required version and evidence.
- An assistant may prepare the release PR and perform explicitly authorized
  tagging, publication, and follow-up. Verify the owner's merge before continuing.
  Carry approved version, channel, scope, and next development version through
  handoffs. Stop for a new decision, failed prerequisite, or tool restriction.
- Use `version.json` for extension identity and [tool versioning](docs.ai/TOOL_VERSIONING.md)
  for bundle and script metadata, adjacent SPECs, and Git-backed delivery history.
  Use the [delivery ledger](docs.ai/releasing/tool-version-delivery-ledger.md) for
  main release evidence.
