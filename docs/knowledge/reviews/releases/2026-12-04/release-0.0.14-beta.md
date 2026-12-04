# 0.0.14 beta release review

- Review date: 2026-12-04.
- Approved release identity: `0.0.14-beta`.
- Proposed next development identity: `0.0.15-dev`.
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
No additional live Revit or Excel claims are made. About/loaded-path
verification is pending.

## Owner handoff

Verify the approved tree on `main` after the owner merges. The
[delivery ledger](../../../../../docs.ai/releasing/tool-version-delivery-ledger.md)
will record the verified commit, annotated tag, and publication during
`master-dev` synchronization.
