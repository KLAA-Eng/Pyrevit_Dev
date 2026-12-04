# 0.0.14 beta release review

- Review date: 2026-12-04.
- Approved release identity: `0.0.14-beta`.
- Approved next development identity: `0.0.15-dev`.
- Release owner: MadKLAA personally reviews and merges the release PR.
- Baseline: `main` at `9fa18cd6378f816776929156e4865b7d7af82e6a`; Manage Keynotes
  merged into `master-dev` as `795650029e2fe3c6eb606bf239c6a98da674303b`.
- Rollback: published [`v0.0.13-beta`](https://github.com/KLAA-Eng/Pyrevit_Dev/releases/tag/v0.0.13-beta),
  verified as an annotated remote tag peeling to the baseline main commit.

## Reviewed delivery

Manage Keynotes v1.0 ships in Core Tools with English dictionaries and fallback
WPF styling for the pyRevit 6.5.3.26176 deployment baseline.
UI Gallery v0.5 lists the three keynote windows as host-dependent entries with
launching disabled. The release includes the revised README and design-system
review. Release preparation restores the production ribbon layout.

## Validation and limits

The consolidated release check on a clean copy of the production-layout
candidate reported 260 tests run, one skip, 35 visible bundles, zero metadata
errors, and zero failed gates. The skipped XAML catalog test requires permission
to create a Windows symlink. The full release delta passed the whitespace check.

Manage Keynotes has recorded IronPython compilation, standalone WPF loading,
and a local DeffrelDB smoke test with Revit APIs stubbed. The owner reported
a passing test without recording the host and scenarios. Exact-version live
acceptance for local and shared network keynote files remains pending.
Autodesk Construction Cloud is outside first-release acceptance. Converting
two files with the same basename can replace the earlier conversion backup.

## Publication and synchronization

The owner squash-merged [PR #28](https://github.com/KLAA-Eng/Pyrevit_Dev/pull/28)
as `7e79b235b19fe5593ce17f4b2cf5e6d347d84c11`. The merged tree
`a8cbc9a41db178afde24d467b275f4dd896a7db5` exactly matched the validated
preparation at `05f58e7`.

The remote annotated tag `v0.0.14-beta` (tag object
`e75a1d276ad739b80ddbf30469869a3e5ed56e82`) peeled to that main commit.
The [GitHub prerelease](https://github.com/KLAA-Eng/Pyrevit_Dev/releases/tag/v0.0.14-beta)
was verified on 2026-12-04 with the agreed title, tag, prerelease label, and
changelog notes.

The verified release commit was merged back into `master-dev`. Development
resumes on the `KL&A Tools_dev` ribbon with the `0.0.15-dev` identity. The
[delivery ledger](../../../../../docs.ai/releasing/tool-version-delivery-ledger.md)
records the resolved publication evidence.

## Production About verification

On 2026-12-04, the release owner confirmed in Revit that About KL&A Tools
reported `0.0.14-beta`, the production extension path, a release date of
December 4, 2026, and metadata source commit `bf678dd`. The displayed commit
matches the prefix of `bf678dd3e517e0550a25a7cb1562747fc3b6d78e` in the
tagged build metadata.

The beta release closed on 2026-12-04. Representative live acceptance for
local and shared network keynote files remains a beta follow-up.
