# pyRevit bundle training plan

Revision 1 · Approved · `dev.GUI-Clean`

This record describes the Drawing Review Lab at commit 1f9b6bd. The
current [example tab](../../examples/Example.tab/README.md) is a reference
layout with one panel.

## Outcome

Build a reference library that an agent can use to choose a pyRevit bundle, copy an accurate generic starter, and compare it with a small command in a fictional Drawing Review Lab ribbon. A human should be able to see what each example does and what it needs before running it.

The owner confirmed complete UI and command bundle coverage, version labels for newer types, three documents per example in both trees, and an original snippet collection based on the sourced topics. Prepare `Example.tab` for later use in a disposable host. Creating, registering, packaging, or loading an `.extension` is outside this plan. Extension-level `.lib` and `.run` packaging, startup scripts, hooks, and checks belong to a later effort. Bundle-local `lib/` and `bin/` are in scope.

## Baseline and boundaries

- The rearranged baseline is `20cf3e6` on `dev.GUI-Clean`. [`bundles/_Templates/`](../../examples/_Templates/) contains the canonical starter and several older examples. [`bundles/Example.tab/`](../../examples/Example.tab/) contains placeholder directories and partial examples. The installed Python parser skips dot-prefixed and underscore-prefixed names. Replace teaching placeholders with named bundles and real parent-child placements.
- The working baseline is the installed pyRevit 7.0 build. Use its parser and the matching documentation to establish the baseline. Put the minimum pyRevit version for newer examples in the catalog and bundle documents. Keep version-dependent execution status separate from structural completeness. [pyRevit 7.0 extension reference](https://docs.pyrevitlabs.io/7.0/extensions/) · [Current version-specific bundle documentation](https://docs.pyrevitlabs.io/latest/extensions/)
- Keep the production ribbon, the retired bundles in `bundles/_archive/`, KLCodeWPF, existing project guides, and the Obsidian and Notion sources outside the implementation diff. The existing production metadata scan stays restricted to the development and release tabs. A targeted test may change where it locates or validates the canonical starter. [Command metadata scanner](../../scripts/check_tool_metadata.py) · [Canonical template test](../../tests/tool_metadata_test.py)
- Preserve the current example assets until migration or retirement has a documented disposition. The legacy `.rfa` files and sample DLL have no verified reuse grant for this training set. Use original assets or reproducible source for the new examples.

## Two teaching trees

| Location | Role |
| --- | --- |
| `bundles/_Templates/` | One neutral, copyable starter per covered bundle type. Preserve `_Template.pushbutton` as the canonical pushbutton or update its test if it moves. Explain the placeholder names and which files must be supplied. Keep generic code independent of lab-specific types and state. |
| `bundles/_Templates/_Snippets/` | Original, small samples organized by API topic, with source links, execution context, dependencies, and a statement of whether the sample reads or writes data. Treat this as reference material. Where a fictional bundle needs a helper at runtime, give it a valid local import path inside the example tree. |
| `bundles/Example.tab/` | One coherent fictional tab with named panels and commands in valid locations. Use fictional data, safe defaults, and simple examples that can run in the intended host once their stated prerequisites and the future disposable wrapper are in place. The tab root has an index pairing generic starters with fictional examples. |

### Bundle file contract

Each command and UI container in both teaching trees has the three documents and the applicable files below. Use concise local guidance in nested `AGENTS.md` files and keep it consistent with the repository's parent instructions.

| File | Owns |
| --- | --- |
| `README.md` | Human purpose, ribbon location or invocation path, expected result, and prerequisites or version requirements. |
| `AGENTS.md` | Agent guidance on what to change when copying the bundle, naming and containment rules, host and side-effect constraints, and the checks to repeat. Link to the technical contract. |
| `SPEC.md` | Coding contract, loader entry points and metadata keys, file inventory, runtime and dependency boundaries, model effects, cancellation or failure behavior where applicable, and verification status. Use the repository's current metadata format for command builds. |
| `bundle.yaml` and applicable assets | YAML follows the bundle's loader contract. Supply a script, configuration entry point, icon, content asset, or compiled target only where the type and example use it. A URL bundle can teach its YAML destination without a script. A UI container teaches layout and containment through its metadata and children. |

## Coverage

Confirm the list against the installed parser and current official documentation before freezing the catalog. Script engines and file extensions are variants of a command, so show the different entry points within the command guidance and expand only where there is a distinct runnable lesson. [UI bundles](https://docs.pyrevitlabs.io/latest/build-extensions/bundles/ui-bundles/) · [Command bundles](https://docs.pyrevitlabs.io/latest/build-extensions/bundles/command-bundles/) · [Advanced bundles](https://docs.pyrevitlabs.io/latest/build-extensions/bundles/advanced-bundles/)

| Family | Bundle types | Fictional teaching example |
| --- | --- | --- |
| Basic placement | `.tab`, `.panel`, `.pushbutton`, `.urlbutton` | Drawing Review Lab contains a named panel with a read-only sheet summary and a reference link. Show the metadata and the layout order. |
| Groups | `.pulldown`, `.stack`, `.splitbutton`, `.splitpushbutton` | Group small drawing-review actions so agents can compare menu selection, default action, sticky selection, and valid stack composition in place. |
| Command and state variants | `.smartbutton`, `.combobox`, `.panelbutton`, `.nobutton` | Demonstrate initialization, safe per-tool preferences, panel configuration, and the supported invocation path for a command without a ribbon button. Include a Shift-click configuration example for a pushbutton. |
| Assets and assemblies | `.content`, `.invokebutton`, `.linkbutton` | Use a small original training family and a buildable demonstration command. Teach bundle-provided invoke assemblies and link targets that depend on an already-loaded add-in. Supply a reproducible build or asset prerequisite and record any missing host evidence. |
| Version-specific types | `.checkbox` (pyRevit 7.2+) and any additional types verified during inventory | Toggle a training preference with no model transaction. Mark the minimum version in the catalog and the example. Validate using the appropriate loader profile. Keep it outside the 7.0 runnable claim. |

Use `bundle.yaml` and the index to explain layout, metadata, context, and script or configuration resolution where the behavior is used. Avoid building a separate production-style command for every API operation.

## Snippet sources and reuse

Use the Obsidian vault `wiki.Code-Snippets / pyRevit Bundles` and the Notion Bundle Field Guide for the topic map and source discovery. Use the installed loader and official versioned documentation to resolve disagreements. [Notion Bundle Field Guide](https://app.notion.com/p/40d5b7f93e0c81cd87ebd4078e305d2c) · [Notion Snippets database](https://app.notion.com/p/a065b7f93e0c839abc3581bb79ea0349?v=1ba5b7f93e0c82cdad2a08faa9dbb0c8)

The nine LearnRevitAPI topics are the script starter, filtered collection, parameters, selection, transactions, element creation, views and sheets, C# to Python, and a WPF form. Write original samples for those concepts and credit the source page and Notion record. The LearnRevitAPI terms allow code adaptation in projects and restrict republishing the examples as teaching material. Keep any future reuse grant separate from the source catalog. WPF here means a training sample in this repository. [LearnRevitAPI sample catalog](https://learnrevitapi.com/resources/code-samples/) · [LearnRevitAPI reuse terms](https://learnrevitapi.com/terms/)

## Proposed delivery stages

| Stage | Depends on | Reviewable result |
| --- | --- | --- |
| 1. Catalog and first complete slice | Agreed coverage and source boundaries | A versioned coverage matrix and a valid tab/panel containing one read-only fictional pushbutton. Refine the generic pushbutton first, including its missing-helper dependency, then pair it with the fictional bundle and validate the three-document contract. Resolve the content and assembly fixture strategy at this checkpoint. |
| 2. Core placement and groups | Stage 1 file and containment contract | Refine the generic URL and UI grouping starters, then add their named fictional examples. Exercise real layout references, stack child counts, split behavior, and file requirements. Include the script starter and read-only collection, selection, and views/sheets snippet topics that support the examples. |
| 3. Stateful commands and snippet completion | Stage 2 core registry and metadata conventions | Pair the smartbutton, combobox, panelbutton, no-button, and configuration variants with small examples. Complete the remaining original snippet topics. Show transaction and element-creation patterns as explicit training samples and keep normal ribbon actions read-only or local to training preferences. |
| 4. Assets, assemblies, and version-specific examples | Stage 1 fixture strategy and Stage 3 handler conventions | Complete content, invoke, link, and newer bundle examples with truthful prerequisites and a reproducible asset or build path. Add marker and validation coverage for newer types. Any missing required fixture is recorded as pending for execution. |
| 5. Training review | Stages 1–4 | Walk the tab index as a human and as an agent starting at an example folder. Verify complete coverage, valid links, and usable copy instructions. Record static, fixture/build, and live verification status separately. Leave disposable extension setup and host acceptance for future work. |

Within each family, review the generic starter before using it in the fictional tab. The index follows the dependency order.

### Task and checkpoint index

The [task checklist](pyrevit-bundle-training-tasks.md) is the single status ledger.

| Stage | Tasks | Review checkpoint |
| --- | --- | --- |
| 1 — Contract and first complete slice | [1](pyrevit-bundle-training-tasks.md#task-1), [2](pyrevit-bundle-training-tasks.md#task-2), [3](pyrevit-bundle-training-tasks.md#task-3) | [coverage contract](pyrevit-bundle-training-tasks.md#checkpoint-coverage-contract) |
| 1 — Contract and first complete slice | [4](pyrevit-bundle-training-tasks.md#task-4), [5](pyrevit-bundle-training-tasks.md#task-5) | [starter review](pyrevit-bundle-training-tasks.md#checkpoint-starter-review) |
| 1 — Contract and first complete slice | [6](pyrevit-bundle-training-tasks.md#task-6), [7](pyrevit-bundle-training-tasks.md#task-7) | [first slice](pyrevit-bundle-training-tasks.md#checkpoint-first-slice) |
| 2 — Core placement and groups | [8](pyrevit-bundle-training-tasks.md#task-8), [9](pyrevit-bundle-training-tasks.md#task-9), [10](pyrevit-bundle-training-tasks.md#task-10) | [reference starters](pyrevit-bundle-training-tasks.md#checkpoint-reference-starters) |
| 2 — Core placement and groups | [11](pyrevit-bundle-training-tasks.md#task-11), [12](pyrevit-bundle-training-tasks.md#task-12), [13](pyrevit-bundle-training-tasks.md#task-13) | [group starters](pyrevit-bundle-training-tasks.md#checkpoint-group-starters) |
| 2 — Core placement and groups | [14](pyrevit-bundle-training-tasks.md#task-14), [15](pyrevit-bundle-training-tasks.md#task-15), [16](pyrevit-bundle-training-tasks.md#task-16) | [reference pulldown](pyrevit-bundle-training-tasks.md#checkpoint-reference-pulldown) |
| 2 — Core placement and groups | [17](pyrevit-bundle-training-tasks.md#task-17), [18](pyrevit-bundle-training-tasks.md#task-18), [19](pyrevit-bundle-training-tasks.md#task-19) | [split and stack](pyrevit-bundle-training-tasks.md#checkpoint-split-and-stack) |
| 2 — Core placement and groups | [20](pyrevit-bundle-training-tasks.md#task-20), [21](pyrevit-bundle-training-tasks.md#task-21), [22](pyrevit-bundle-training-tasks.md#task-22) | [sticky actions](pyrevit-bundle-training-tasks.md#checkpoint-sticky-actions) |
| 3 — Stateful commands and snippets | [23](pyrevit-bundle-training-tasks.md#task-23), [24](pyrevit-bundle-training-tasks.md#task-24), [25](pyrevit-bundle-training-tasks.md#task-25) | [stateful starters](pyrevit-bundle-training-tasks.md#checkpoint-stateful-starters) |
| 3 — Stateful commands and snippets | [26](pyrevit-bundle-training-tasks.md#task-26), [27](pyrevit-bundle-training-tasks.md#task-27), [28](pyrevit-bundle-training-tasks.md#task-28) | [config and model snippets](pyrevit-bundle-training-tasks.md#checkpoint-config-and-model-snippets) |
| 3 — Stateful commands and snippets | [29](pyrevit-bundle-training-tasks.md#task-29), [30](pyrevit-bundle-training-tasks.md#task-30), [31](pyrevit-bundle-training-tasks.md#task-31) | [preferences examples](pyrevit-bundle-training-tasks.md#checkpoint-preferences-examples) |
| 3 — Stateful commands and snippets | [32](pyrevit-bundle-training-tasks.md#task-32), [33](pyrevit-bundle-training-tasks.md#task-33), [34](pyrevit-bundle-training-tasks.md#task-34) | [command variants](pyrevit-bundle-training-tasks.md#checkpoint-command-variants) |
| 4 — Assets, assemblies, and version-specific bundles | [35](pyrevit-bundle-training-tasks.md#task-35), [36](pyrevit-bundle-training-tasks.md#task-36), [37](pyrevit-bundle-training-tasks.md#task-37) | [asset starters](pyrevit-bundle-training-tasks.md#checkpoint-asset-starters) |
| 4 — Assets, assemblies, and version-specific bundles | [38](pyrevit-bundle-training-tasks.md#task-38), [39](pyrevit-bundle-training-tasks.md#task-39), [40](pyrevit-bundle-training-tasks.md#task-40) | [integration prerequisites](pyrevit-bundle-training-tasks.md#checkpoint-integration-prerequisites) |
| 4 — Assets, assemblies, and version-specific bundles | [41](pyrevit-bundle-training-tasks.md#task-41), [42](pyrevit-bundle-training-tasks.md#task-42), [43](pyrevit-bundle-training-tasks.md#task-43) | [asset backed examples](pyrevit-bundle-training-tasks.md#checkpoint-asset-backed-examples) |
| 4 — Assets, assemblies, and version-specific bundles | [44](pyrevit-bundle-training-tasks.md#task-44), [45](pyrevit-bundle-training-tasks.md#task-45) | [version and link review](pyrevit-bundle-training-tasks.md#checkpoint-version-and-link-review) |
| 5 — Training review | [46](pyrevit-bundle-training-tasks.md#task-46), [47](pyrevit-bundle-training-tasks.md#task-47) | [training acceptance](pyrevit-bundle-training-tasks.md#checkpoint-training-acceptance) |

## Verification and recovery

- Compare every documented type to the installed parser and its declared version profile. Check that real bundle directory names resolve, layout entries point to actual children, containers accept their child types, and stack groups have the documented child count.
- Validate the three-document contract, local links, allowed payload files, and the correct launch mechanism for each type. Parse YAML and source without calling Revit or importing example modules that assume a host. Check compatible Python syntax, referenced local helpers, and original asset or assembly prerequisite paths.
- Run the focused tool metadata tests and confirm that the production ribbon scan still excludes the training tree. Add dedicated catalog checks where the existing command checker cannot validate UI containers, version-gated items, or the template/example pairing.
- Record whether each example is structurally verified, buildable with prerequisites, or live-verified. Retain a small ready-to-test handoff for a later disposable host. This plan provides no live Revit acceptance.
- Land family slices separately so changes to a teaching family can be reverted without touching the active ribbon. Preserve archived or legacy references when they are still needed for provenance.

## Approval and task authority

- Design decisions confirmed by the owner in the interview.
- Plan Revision 1 approved by the owner in chat before task breakdown.
- [Task checklist](pyrevit-bundle-training-tasks.md) Revision 1 was approved by the owner in chat. It owns task and checkpoint status.
