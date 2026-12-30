# pyRevit bundle training task checklist

Revision 1 · Approved · `dev.GUI-Clean`

This record describes the Drawing Review Lab at commit 1f9b6bd. The
current [example tab](../../examples/Example.tab/README.md) is a reference
layout with one panel.

The [approved plan](pyrevit-bundle-training.md) owns scope and design. This checklist owns task and checkpoint status. The owner approved both documents at Revision 1 in chat and authorized completion through Task 47. Verify each milestone, record its evidence, and commit the verified changes locally before continuing.

## Working agreements

- A bundle's **document trio** is `README.md` for human use, `AGENTS.md` for local agent guidance, and `SPEC.md` for the coding contract. A task that authors a bundle supplies the trio and its applicable YAML, entry points, and assets.
- Review generic starters before using them in fictional examples. The generic trees can describe copy-time placeholders. In the fictional tab, register usable children in parent layouts as they become complete.
- Use the installed pyRevit 7.0 profile as the baseline. Record newer bundle types and dependencies separately. Prepare static and build evidence now. Creating, installing, or loading a disposable `.extension` remains future work.
- Keep the production ribbon, `bundles/_archive/`, KLCodeWPF, existing project guides, Notion, and Obsidian outside implementation changes. Use original, attributed snippets and fixture assets. Work only in the training tree and its focused checks unless an approved task states a different path.

## Verification commands

Use the repository's configured Python. The training test is introduced in Task 1. Use the check on the catalog entries delivered so far, then enforce complete coverage at Task 46.

```powershell
python -m unittest discover -s tests -p bundle_training_test.py
python -m unittest discover -s tests -p tool_metadata_test.py
python -m unittest discover -s tests -p ui_gallery_callers_test.py
python scripts/check_tool_metadata.py
git diff --check
```

Use an available IronPython-compatible syntax check for entry points. A CPython parse is useful static evidence and does not verify the IronPython or Revit host.

## Stage 1 — Contract and first complete slice

<a id="task-1"></a>

### Task 1 — Establish the bundle coverage matrix

**Dependencies** · None

**Likely files** · `bundles/_Templates/README.md`, `tests/bundle_training_test.py`

**Estimated scope** · Small

- [x] **Acceptance** · List all 16 agreed types, their parent rules, minimum version where applicable, expected payload, and generic and fictional locations. Seed a static check for the approved catalog and register completed pairs as each is delivered.
- [x] **Verification** · Run the training check. Compare the matrix with installed pyRevit 7.0 and official documentation for newer types. Check that current production discovery still covers only its existing tabs.

<a id="task-2"></a>

### Task 2 — Author the generic tab starter

**Dependencies** · [Task 1](#task-1)

**Likely files** · `bundles/_Templates/Name.tab/`

**Estimated scope** · Medium

- [x] **Acceptance** · Supply its document trio and bundle.yaml. Explain panel-only children, layout order, and how to choose a real tab name when copying.
- [x] **Verification** · Run the training check and verify the suggested YAML parses.

<a id="task-3"></a>

### Task 3 — Author the generic panel starter

**Dependencies** · [Task 1](#task-1), [Task 2](#task-2)

**Likely files** · `bundles/_Templates/Name.panel/`

**Estimated scope** · Medium

- [x] **Acceptance** · Supply its document trio and bundle.yaml. Describe eligible command and group children, the panel layout, and the panel configuration button.
- [x] **Verification** · Run the training check and compare containment with the 7.0 loader.

<a id="checkpoint-coverage-contract"></a>

### Checkpoint — Tasks 1–3

- [x] Review the versioned type matrix, the document roles, and the named tab/panel starter contracts against the installed loader.
- [x] Record focused check results and any pending prerequisites. Obtain owner review before starting the next group.

The owner approved Tasks 1–3 in chat. The [catalog](../../examples/_Templates/README.md)
links to both starters. Source inspection matched 15 suffixes and tab/panel
containment to installed pyRevit `7.0.0.26278`. The checkbox row uses the
documented 7.2.0+ profile. The catalog and later split-push lessons reflect the
7.0 loader's fixed primary action.

The training tests (2), tool metadata tests (15), and Gallery caller tests (12)
passed. The production scanner checked 32 visible commands with zero errors.
`git diff --check`, local links, both starter YAML files, and both documented
layout examples passed static checks. Live ribbon verification awaits a future
disposable host, and checkbox execution awaits a compatible pyRevit host.

<a id="task-4"></a>

### Task 4 — Repair the canonical pushbutton starter

**Dependencies** · [Task 1](#task-1)

**Likely files** · `bundles/_Templates/_Template.pushbutton/`

**Estimated scope** · Medium

- [x] **Acceptance** · Supply the document trio and a minimal script with no missing custom print helper. Keep the starter test resolving the chosen path and describe how to add optional config.py.
- [x] **Verification** · Run the training check and existing tool metadata tests. Parse the script with the supported IronPython syntax check.

<a id="task-5"></a>

### Task 5 — Name and document the fictional tab

**Dependencies** · [Task 2](#task-2), [Task 3](#task-3)

**Likely files** · `bundles/Example.tab/README.md`, `bundles/Example.tab/AGENTS.md`, `bundles/Example.tab/SPEC.md`, `bundles/Example.tab/bundle.yaml`

**Estimated scope** · Medium

- [x] **Acceptance** · Give Drawing Review Lab its human, agent, and coding index. Name the planned Review panel in the documents and register it in YAML when the panel exists.
- [x] **Verification** · Verify the tab metadata and the empty layout at this checkpoint. Task 6 verifies the first registered panel entry.

<a id="checkpoint-starter-review"></a>

### Checkpoint — Tasks 4–5

- [x] Review the canonical starter and the fictional tab before adding the first runnable command. Agree on the approach for original family and C# assets.
- [x] Record focused check results and the pending host prerequisites.

Review the [canonical pushbutton starter](../../examples/_Templates/Commands/template.pushbutton/README.md)
and the Drawing Review Lab tab at commit 1f9b6bd. The
training, tool metadata, and Gallery caller tests passed. The starter compiled
and printed the expected message in standalone IronPython 2.7.12 and 3.4.2.
Both YAML files and the local documentation links passed static checks. The
tab keeps `layout: []` until Task 6 adds `Review.panel`. Ribbon verification
awaits a future disposable host.

Fixture approach approved by the owner in chat

- Author one original, non-hosted `Training Marker.rfa` from Revit 2026.5's
  Metric Generic Model template. Use a single 100 × 100 × 25 mm extrusion and
  reference the file explicitly in the content bundle. Record template and
  version provenance. [Autodesk family template guide](https://help.autodesk.com/cloudhelp/2026/ENU/Revit-Customize/files/GUID-228D213B-9497-48A6-AAE1-4E54F7834931.htm)
- Build one `TrainingCommands.dll` from a `net10.0-windows` project against the
  installed Revit 2026.5 API. Share one read-only command between invoke and
  link. Invoke reads the DLL from the bundle's `lib/`. Link needs the same
  assembly already loaded before ribbon creation in a future disposable host.
  [Autodesk 2026.5 runtime guidance](https://www.autodesk.com/support/technical/article/caas/sfdcarticles/sfdcarticles/Compatibility-and-performance-considerations-when-running-different-versions-of-Revit-together.html) ·
  [pyRevit advanced bundles](https://docs.pyrevitlabs.io/latest/build-extensions/bundles/advanced-bundles/)

<a id="task-6"></a>

### Task 6 — Create the fictional Review panel

**Dependencies** · [Task 3](#task-3), [Task 5](#task-5)

**Likely files** · `bundles/Example.tab/Review.panel/`, `bundles/Example.tab/bundle.yaml`

**Estimated scope** · Medium

- [x] **Acceptance** · Provide the panel document trio and bundle.yaml. Register the Review panel in the tab layout and add the first tool entry when its bundle is complete.
- [x] **Verification** · Verify the first panel resolves from Example.tab. Run the training check on parent and child names.

<a id="task-7"></a>

### Task 7 — Create the read-only Sheet Summary example

**Dependencies** · [Task 4](#task-4), [Task 6](#task-6)

**Likely files** · `bundles/Example.tab/Review.panel/Sheet Summary.pushbutton/`, `bundles/Example.tab/Review.panel/bundle.yaml`

**Estimated scope** · Medium

- [x] **Acceptance** · Complete the document trio, metadata, and script. Report sheet information and handle a missing document without a transaction or KL&A production helpers. Register the finished command in the panel layout.
- [x] **Verification** · Parse the script with the supported IronPython syntax check. Validate metadata and resolve its tab and panel entries.

<a id="checkpoint-first-slice"></a>

### Checkpoint — Tasks 6–7

- [x] Verify the first complete generic-to-fictional pair, tab discoverability, and zero-write workflow.
- [x] Record focused check results and the pending host prerequisites.

The tab and panel layouts resolve `Review` and `Sheet Summary` to their direct
children. The sheet command compiled under installed IronPython 2.7.12.
Simulated invocations passed without a document, with a family, with an empty
project, with placeholders only, and with a mixed sheet list. The metadata check
passed for the command. Live ribbon and Revit model evidence remain pending.

## Stage 2 — Core placement and groups

<a id="task-8"></a>

### Task 8 — Create the first original snippets

**Dependencies** · [Task 1](#task-1), [Task 7](#task-7)

**Likely files** · `bundles/_Templates/_Snippets/README.md`, `bundles/_Templates/_Snippets/`

**Estimated scope** · Medium

- [x] **Acceptance** · Index the script starter, filtered collection, selection, and views and sheets topics. Give each a source link, host context, and effect notes. Keep each sample original and small.
- [x] **Verification** · Check four topic entries, source links, syntax, and read-only or cancellation behavior. Treat actual Revit execution as pending.

<a id="task-9"></a>

### Task 9 — Author the generic URL button

**Dependencies** · [Task 1](#task-1)

**Likely files** · `bundles/_Templates/Name.urlbutton/`

**Estimated scope** · Medium

- [x] **Acceptance** · Include its document trio and YAML with the correct URL metadata and a benign illustrative destination. Explain the browser effect and the absence of a script entry point.
- [x] **Verification** · Check the YAML against the loader contract. Confirm the starter passes static payload checks.

<a id="task-10"></a>

### Task 10 — Author the generic pulldown

**Dependencies** · [Task 1](#task-1), [Task 3](#task-3)

**Likely files** · `bundles/_Templates/Name.pulldown/`

**Estimated scope** · Medium

- [x] **Acceptance** · Include its document trio and YAML. Show ordering of command children, using documented placeholder names for copy-time values.
- [x] **Verification** · Validate metadata and the documented child types.

<a id="checkpoint-reference-starters"></a>

### Checkpoint — Tasks 8–10

- [x] Review the first original snippets and the generic URL and pulldown starters. Verify source credits before the fictional examples use these patterns.
- [x] Record focused check results and any pending prerequisites.

Verified original snippet sources and the generic URL and pulldown contracts. The URL uses only `hyperlink` YAML for its action.

<a id="task-11"></a>

### Task 11 — Author the generic stack

**Dependencies** · [Task 1](#task-1), [Task 3](#task-3), [Task 10](#task-10)

**Likely files** · `bundles/_Templates/Name.stack/`

**Estimated scope** · Medium

- [x] **Acceptance** · Include its document trio and YAML. Teach the supported child kinds and two-to-three child rule.
- [x] **Verification** · Validate its 7.0 containment and child-count guidance.

<a id="task-12"></a>

### Task 12 — Author the generic split button

**Dependencies** · [Task 1](#task-1), [Task 3](#task-3)

**Likely files** · `bundles/_Templates/Name.splitbutton/`

**Estimated scope** · Medium

- [x] **Acceptance** · Include its document trio and YAML. Explain primary action behavior and the expected child command entries.
- [x] **Verification** · Check loader metadata and documented child types.

<a id="task-13"></a>

### Task 13 — Author the generic split-push button

**Dependencies** · [Task 1](#task-1), [Task 3](#task-3), [Task 12](#task-12)

**Likely files** · `bundles/_Templates/Name.splitpushbutton/`

**Estimated scope** · Medium

- [x] **Acceptance** · Include its document trio and YAML. Explain how the layout orders commands and keeps the first command as the primary action.
- [x] **Verification** · Check metadata and distinguish its runtime role from the split button.

<a id="checkpoint-group-starters"></a>

### Checkpoint — Tasks 11–13

- [x] Review the three generic group starter contracts against their documented loader behavior.
- [x] Record focused check results and any pending prerequisites.

Checked the three generic layouts against the 7.0 builder. The split button follows the last-used child, while split-push keeps its first child primary.

<a id="task-14"></a>

### Task 14 — Create the Bundle Guide URL example

**Dependencies** · [Task 8](#task-8), [Task 9](#task-9), [Task 10](#task-10)

**Likely files** · `bundles/Example.tab/Review.panel/Review Tools.stack/Reference.pulldown/Bundle Guide.urlbutton/`

**Estimated scope** · Medium

- [x] **Acceptance** · Provide the document trio and YAML linking to a public pyRevit reference. Keep the bundle free of a dummy script and describe what opens when clicked.
- [x] **Verification** · Check URL metadata and relative links. Check the final parent layout once registered.

<a id="task-15"></a>

### Task 15 — Wire the Reference pulldown

**Dependencies** · [Task 10](#task-10), [Task 14](#task-14)

**Likely files** · `bundles/Example.tab/Review.panel/Review Tools.stack/Reference.pulldown/`

**Estimated scope** · Medium

- [x] **Acceptance** · Provide the document trio and group YAML. Name Bundle Guide in the layout and explain the menu action.
- [x] **Verification** · Verify the registered child is the URL bundle and that YAML requires no command script.

<a id="task-16"></a>

### Task 16 — Create the Count Sheets split action

**Dependencies** · [Task 8](#task-8), [Task 12](#task-12)

**Likely files** · `bundles/Example.tab/Review.panel/Review Tools.stack/Counts.splitbutton/Count Sheets.pushbutton/`

**Estimated scope** · Medium

- [x] **Acceptance** · Provide a full pushbutton example that reports the number of sheets and handles missing document context.
- [x] **Verification** · Check Python syntax and metadata. Confirm its SPEC states read-only behavior.

<a id="checkpoint-reference-pulldown"></a>

### Checkpoint — Tasks 14–16

- [x] Review the URL-to-pulldown slice and the first split action. The URL must remain a direct metadata example.
- [x] Record focused check results and any pending prerequisites.

The Reference pulldown resolves Bundle Guide. Count Sheets passed static metadata and simulated report checks.

<a id="task-17"></a>

### Task 17 — Create the Count Views split action

**Dependencies** · [Task 8](#task-8), [Task 12](#task-12)

**Likely files** · `bundles/Example.tab/Review.panel/Review Tools.stack/Counts.splitbutton/Count Views.pushbutton/`

**Estimated scope** · Medium

- [x] **Acceptance** · Provide a second complete read-only command using the same reporting contract and a distinct view count.
- [x] **Verification** · Check metadata and syntax and confirm the two action names resolve independently.

<a id="task-18"></a>

### Task 18 — Wire the Counts split button

**Dependencies** · [Task 12](#task-12), [Task 16](#task-16), [Task 17](#task-17)

**Likely files** · `bundles/Example.tab/Review.panel/Review Tools.stack/Counts.splitbutton/`

**Estimated scope** · Medium

- [x] **Acceptance** · Include the document trio and metadata that orders the two count actions. Describe the primary action and menu alternatives.
- [x] **Verification** · Validate both child references and confirm the group has the correct suffix and placement.

<a id="task-19"></a>

### Task 19 — Wire the Review Tools stack

**Dependencies** · [Task 11](#task-11), [Task 15](#task-15), [Task 18](#task-18), [Task 6](#task-6)

**Likely files** · `bundles/Example.tab/Review.panel/Review Tools.stack/`, `bundles/Example.tab/Review.panel/bundle.yaml`

**Estimated scope** · Medium

- [x] **Acceptance** · Register the pulldown and split button as two stack children. Add the document trio and expose the completed stack in the parent layout.
- [x] **Verification** · Run the training check over the full panel tree. Confirm the stack has two valid child groups.

<a id="checkpoint-split-and-stack"></a>

### Checkpoint — Tasks 17–19

- [x] Review both Counts actions, the split container, and the completed two-child stack registration.
- [x] Record focused check results and any pending prerequisites.

The two-item Review Tools stack resolves Reference and Counts. Counts registers the distinct sheet and view report actions.

<a id="task-20"></a>

### Task 20 — Create the active-view report action

**Dependencies** · [Task 8](#task-8), [Task 13](#task-13)

**Likely files** · `bundles/Example.tab/Review.panel/View Reports.splitpushbutton/Report Active View.pushbutton/`

**Estimated scope** · Medium

- [x] **Acceptance** · Provide a complete read-only action that reports the active view and handles a missing or unsupported context.
- [x] **Verification** · Check syntax, metadata and documented invocation.

<a id="task-21"></a>

### Task 21 — Create the selection report action

**Dependencies** · [Task 8](#task-8), [Task 13](#task-13)

**Likely files** · `bundles/Example.tab/Review.panel/View Reports.splitpushbutton/Report Selection.pushbutton/`

**Estimated scope** · Medium

- [x] **Acceptance** · Provide a complete read-only action that reports selected element count and handles an empty selection.
- [x] **Verification** · Check syntax and metadata. Confirm it has a distinct report and action identity.

<a id="task-22"></a>

### Task 22 — Wire the View Reports split-push button

**Dependencies** · [Task 13](#task-13), [Task 19](#task-19), [Task 20](#task-20), [Task 21](#task-21)

**Likely files** · `bundles/Example.tab/Review.panel/View Reports.splitpushbutton/`, `bundles/Example.tab/Review.panel/bundle.yaml`

**Estimated scope** · Medium

- [x] **Acceptance** · Add the document trio and YAML for the two actions, register the group, and explain why the first command stays the primary action after selecting the other command.
- [x] **Verification** · Validate layout references, group type, and the full training panel tree.

<a id="checkpoint-sticky-actions"></a>

### Checkpoint — Tasks 20–22

- [x] Review the two pushbutton commands and their split-push group. Confirm the full core ribbon inventory resolves.
- [x] Record focused check results and any pending prerequisites.

## Stage 3 — Stateful commands and snippets

The Review panel registers View Reports and its two actions. All core report scripts compiled under IronPython 2.7.12. Their simulated checks passed 18 scenarios.

<a id="task-23"></a>

### Task 23 — Author the generic smartbutton

**Dependencies** · [Task 1](#task-1), [Task 4](#task-4)

**Likely files** · `bundles/_Templates/Name.smartbutton/`

**Estimated scope** · Medium

- [x] **Acceptance** · Provide documents, YAML and a small script with the documented initialization and run entry points. Keep initialization independent of an active project.
- [x] **Verification** · Parse the script and compare its initialization signature with the installed loader.

<a id="task-24"></a>

### Task 24 — Author the generic combobox

**Dependencies** · [Task 1](#task-1), [Task 3](#task-3)

**Likely files** · `bundles/_Templates/Name.combobox/`

**Estimated scope** · Medium

- [x] **Acceptance** · Document member metadata and the actual handler contract. Include only the applicable optional script and choose a simple default member.
- [x] **Verification** · Check YAML member names and handler signatures against the installed loader.

<a id="task-25"></a>

### Task 25 — Author the generic panelbutton

**Dependencies** · [Task 1](#task-1), [Task 3](#task-3), [Task 4](#task-4)

**Likely files** · `bundles/_Templates/Name.panelbutton/`

**Estimated scope** · Medium

- [x] **Acceptance** · Provide the document trio, YAML and a minimal configuration entry point. Explain placement in the panel and the loader's icon/context behavior.
- [x] **Verification** · Check script syntax and verify the type is documented as panel configuration.

<a id="checkpoint-stateful-starters"></a>

### Checkpoint — Tasks 23–25

- [x] Review initialization and handler contracts for the smartbutton, combobox and panelbutton standards.
- [x] Record focused check results and any pending prerequisites.

Checked the 7.0 smartbutton initializer, combobox event and ordered members, and the direct panel configuration launcher.

<a id="task-26"></a>

### Task 26 — Author the generic no-button command

**Dependencies** · [Task 1](#task-1), [Task 4](#task-4)

**Likely files** · `bundles/_Templates/Name.nobutton/`

**Estimated scope** · Medium

- [x] **Acceptance** · Provide the document trio, metadata and a small command. Document the supported invocation or discovery route and the lack of a ribbon control.
- [x] **Verification** · Validate the payload, suffix and invocation description against loader evidence.

<a id="task-27"></a>

### Task 27 — Add a generic Shift-click configuration example

**Dependencies** · [Task 4](#task-4)

**Likely files** · `bundles/_Templates/_Template.pushbutton/config.py`, `bundles/_Templates/_Template.pushbutton/README.md`, `bundles/_Templates/_Template.pushbutton/AGENTS.md`, `bundles/_Templates/_Template.pushbutton/SPEC.md`

**Estimated scope** · Medium

- [x] **Acceptance** · Add optional config.py with a small local preference and cancellation that preserves the previous value. Explain ordinary versus Shift-click entry points.
- [x] **Verification** · Parse both scripts and confirm cancellation avoids saving preferences.

<a id="task-28"></a>

### Task 28 — Write original parameter, transaction and creation snippets

**Dependencies** · [Task 8](#task-8)

**Likely files** · `bundles/_Templates/_Snippets/`

**Estimated scope** · Medium

- [x] **Acceptance** · Add three source-linked samples. Separate read-only parameter access from the write examples. Explain commit, rollback, and the disposable-model expectations for creation.
- [x] **Verification** · Check syntax, source links and transaction boundaries. Keep model-writing examples outside the registered ribbon actions.

<a id="checkpoint-config-and-model-snippets"></a>

### Checkpoint — Tasks 26–28

- [x] Review hidden command discovery, Shift-click configuration, and the boundaries around model-writing snippets.
- [x] Record focused check results and any pending prerequisites.

Verified the pyRevit Search path for the no-button, the generic Shift-click settings, and the read-only and model-writing snippet boundaries. Configuration stubs passed for both saving and cancellation.

<a id="task-29"></a>

### Task 29 — Complete the translation and WPF snippets

**Dependencies** · [Task 8](#task-8), [Task 28](#task-28)

**Likely files** · `bundles/_Templates/_Snippets/`

**Estimated scope** · Medium

- [x] **Acceptance** · Write original C# to Python and minimal WPF form examples, document the required runtime and dependencies, and finish the nine-topic snippet index.
- [x] **Verification** · Check the snippet index, Python and XAML structure, and the source URLs. Confirm the training XAML remains inside this repository.

<a id="task-30"></a>

### Task 30 — Create the fictional smartbutton

**Dependencies** · [Task 23](#task-23), [Task 22](#task-22)

**Likely files** · `bundles/Example.tab/Review.panel/Review Flag.smartbutton/`, `bundles/Example.tab/Review.panel/bundle.yaml`

**Estimated scope** · Medium

- [x] **Acceptance** · Show a text or icon state backed by a training preference. Keep initialization safe without an active document and add the document trio and parent entry.
- [x] **Verification** · Check the handler shape and metadata, verify both state paths by inspection, and run the training check.

<a id="task-31"></a>

### Task 31 — Create the fictional combobox

**Dependencies** · [Task 24](#task-24), [Task 22](#task-22)

**Likely files** · `bundles/Example.tab/Review.panel/Report Mode.combobox/`, `bundles/Example.tab/Review.panel/bundle.yaml`

**Estimated scope** · Medium

- [x] **Acceptance** · Add fictional members with a default and a small documented selection handler. Keep the selection local to the example.
- [x] **Verification** · Validate member names and handler signatures and check the panel layout.

<a id="checkpoint-preferences-examples"></a>

### Checkpoint — Tasks 29–31

- [x] Review all nine topic entries so far and the fictional smartbutton and combobox. Confirm state stays local and the examples have no model writes.
- [x] Record focused check results and any pending prerequisites.

All nine original topics are indexed. Simulated smartbutton and combobox events verified local preference and event state with no model transaction.

<a id="task-32"></a>

### Task 32 — Create the fictional panelbutton

**Dependencies** · [Task 25](#task-25), [Task 6](#task-6)

**Likely files** · `bundles/Example.tab/Review.panel/Review Settings.panelbutton/`, `bundles/Example.tab/Review.panel/bundle.yaml`

**Estimated scope** · Medium

- [x] **Acceptance** · Add a panel configuration action with the document trio and metadata. Keep settings local and describe what cancellation preserves.
- [x] **Verification** · Verify the single panel configuration placement and check source syntax.

<a id="task-33"></a>

### Task 33 — Create the fictional no-button command

**Dependencies** · [Task 26](#task-26), [Task 32](#task-32)

**Likely files** · `bundles/Example.tab/Review.panel/Show Training Context.nobutton/`

**Estimated scope** · Medium

- [x] **Acceptance** · Use a small read-only report and a documented supported invocation path. Do not declare a visible ribbon placement for this command.
- [x] **Verification** · Confirm discovery and visibility expectations match the installed loader. Check its files and metadata.

<a id="task-34"></a>

### Task 34 — Add fictional Shift-click settings

**Dependencies** · [Task 7](#task-7), [Task 27](#task-27)

**Likely files** · `bundles/Example.tab/Review.panel/Sheet Summary.pushbutton/`

**Estimated scope** · Medium

- [x] **Acceptance** · Provide a separate config.py for the Sheet Summary preference. Document normal and Shift-click flows and leave the prior setting intact on Cancel.
- [x] **Verification** · Validate both entry points and rerun metadata and training checks. Keep live UI execution pending.

<a id="checkpoint-command-variants"></a>

### Checkpoint — Tasks 32–34

- [x] Review the panelbutton, no-button and Shift-click examples together. Verify that only the intended examples add controls to the ribbon.
- [x] Record focused check results and any pending prerequisites.

## Stage 4 — Assets, assemblies, and version-specific bundles

Verified the panel launcher, hidden Search command, and Sheet Summary Shift-click settings. Cancel preserves the saved value and counts-only mode leaves both totals visible.

<a id="task-35"></a>

### Task 35 — Author the generic content button

**Dependencies** · [Task 1](#task-1), [Task 3](#task-3)

**Likely files** · `bundles/_Templates/Name.content/`

**Estimated scope** · Medium

- [x] **Acceptance** · Document the loader filename and bundle metadata for original content. Supply the document trio and explain the missing-fixture condition without a fake RFA or script.
- [x] **Verification** · Check the expected file naming rules and verify the prerequisite is explicit.

<a id="task-36"></a>

### Task 36 — Author the generic invoke button

**Dependencies** · [Task 1](#task-1), [Task 3](#task-3)

**Likely files** · `bundles/_Templates/Name.invokebutton/`

**Estimated scope** · Medium

- [x] **Acceptance** · Provide the document trio and valid, substitutable assembly and command-class metadata. Explain bundle-local assembly lookup.
- [x] **Verification** · Verify the invocation metadata and requirements against the installed loader.

<a id="task-37"></a>

### Task 37 — Author the generic link button

**Dependencies** · [Task 1](#task-1), [Task 3](#task-3), [Task 36](#task-36)

**Likely files** · `bundles/_Templates/Name.linkbutton/`

**Estimated scope** · Medium

- [x] **Acceptance** · Provide the document trio and substitutable assembly/class metadata. Explain the prerequisite that the referenced add-in assembly is already loaded.
- [x] **Verification** · Verify the YAML and distinguish link prerequisites from invoke packaging.

<a id="checkpoint-asset-starters"></a>

### Checkpoint — Tasks 35–37

- [x] Review generic content, invoke and link contracts. Confirm the original fixture and companion build strategy before using these examples.
- [x] Record focused check results and any pending prerequisites.

Verified content, invoke, and link metadata without placeholder scripts. The approved original asset and companion source strategy is recorded at the starter checkpoint.

<a id="task-38"></a>

### Task 38 — Author the pyRevit 7.2 checkbox starter

**Dependencies** · [Task 1](#task-1), [Task 23](#task-23)

**Likely files** · `bundles/_Templates/Name.checkbox/`

**Estimated scope** · Medium

- [x] **Acceptance** · Mark pyRevit 7.2+ in the documents. Provide the correct checkbox callbacks and keep them free of Revit transactions.
- [x] **Verification** · Validate syntax and callbacks against the official 7.2+ contract and omit it from the 7.0 runnable set.

<a id="task-39"></a>

### Task 39 — Create the Integrations panel

**Dependencies** · [Task 3](#task-3), [Task 5](#task-5), [Task 35](#task-35), [Task 36](#task-36), [Task 37](#task-37), [Task 38](#task-38)

**Likely files** · `bundles/Example.tab/Integrations.panel/`, `bundles/Example.tab/bundle.yaml`

**Estimated scope** · Medium

- [x] **Acceptance** · Add the panel's document trio and YAML for asset-backed examples. Update the tab layout with the panel name as its examples land.
- [x] **Verification** · Check tab and panel names and validate the resulting layout when populated.

<a id="task-40"></a>

### Task 40 — Prepare the original family fixture

**Dependencies** · [Task 35](#task-35), [Task 39](#task-39)

**Likely files** · `bundles/Example.tab/Integrations.panel/Place Training Marker.content/`

**Estimated scope** · Medium

- [x] **Acceptance** · Provide an original minimal training family in the expected loader format, or an explicit reproducible authoring prerequisite if the host is unavailable. Keep historical family binaries untouched.
- [x] **Verification** · Check the original fixture file name, provenance and target host compatibility evidence. Record whether the asset is available.

<a id="checkpoint-integration-prerequisites"></a>

### Checkpoint — Tasks 38–40

- [x] Review the version-specific starter, Integration panel, and original content fixture evidence. A missing asset stays recorded as pending execution.
- [x] Record focused check results and any pending prerequisites.

The Integrations panel and checkbox starter have static contracts. The original family recipe specifies the template, dimensions, version, and output name. The RFA is pending authoring in a future Revit session.

<a id="task-41"></a>

### Task 41 — Complete the content example

**Dependencies** · [Task 35](#task-35), [Task 40](#task-40)

**Likely files** · `bundles/Example.tab/Integrations.panel/Place Training Marker.content/`, `bundles/Example.tab/Integrations.panel/bundle.yaml`

**Estimated scope** · Medium

- [x] **Acceptance** · Supply the bundle document trio and YAML, explain that placement requires the training family, and record the execution status alongside the parent registration.
- [x] **Verification** · Validate the content name and metadata. If the fixture is missing, preserve its execution-pending status in the catalog.

<a id="task-42"></a>

### Task 42 — Prepare the companion C# command

**Dependencies** · [Task 36](#task-36), [Task 37](#task-37), [Task 39](#task-39)

**Likely files** · `bundles/Example.tab/Integrations.panel/_Fixtures/TrainingCommands/`

**Estimated scope** · Medium

- [x] **Acceptance** · Write source and a build definition for a minimal read-only external command shared by invoke and link examples. Record SDK and Revit API references and build output placement without installing an add-in.
- [x] **Verification** · Build against the identified SDK if already available. Otherwise check project wiring and record the missing reference or SDK.

<a id="task-43"></a>

### Task 43 — Complete the invoke example

**Dependencies** · [Task 36](#task-36), [Task 42](#task-42)

**Likely files** · `bundles/Example.tab/Integrations.panel/Invoke Training Report.invokebutton/`, `bundles/Example.tab/Integrations.panel/bundle.yaml`

**Estimated scope** · Medium

- [x] **Acceptance** · Provide the document trio and YAML binding to the companion assembly and class. Document the build-to-bundle step and register the example.
- [x] **Verification** · Cross-check the YAML assembly and class against the companion source and the documented output path.

<a id="checkpoint-asset-backed-examples"></a>

### Checkpoint — Tasks 41–43

- [x] Review the content payload and both assembly-based bundle contracts. Separate build evidence from future load or placement checks.
- [x] Record focused check results and any pending prerequisites.

Verified the content filename and invoke target. The read-only companion built with .NET SDK 10.0.404 against the installed Revit 2026.5 API with zero warnings and zero errors. Bundle staging and placement were not part of the build check.

<a id="task-44"></a>

### Task 44 — Complete the link example

**Dependencies** · [Task 37](#task-37), [Task 42](#task-42), [Task 43](#task-43)

**Likely files** · `bundles/Example.tab/Integrations.panel/Link Training Report.linkbutton/`, `bundles/Example.tab/Integrations.panel/bundle.yaml`

**Estimated scope** · Medium

- [x] **Acceptance** · Provide the document trio and YAML targeting the already-loaded companion command. Document the later host prerequisite and keep startup or add-in registration outside this work.
- [x] **Verification** · Validate assembly and class names and confirm that the example does not try to load the add-in itself.

<a id="task-45"></a>

### Task 45 — Complete the version-specific checkbox example

**Dependencies** · [Task 38](#task-38), [Task 39](#task-39), [Task 44](#task-44)

**Likely files** · `bundles/Example.tab/Integrations.panel/Show Training Details.checkbox/`, `bundles/Example.tab/Integrations.panel/bundle.yaml`

**Estimated scope** · Medium

- [x] **Acceptance** · Provide the docs and valid handler code for a local preference. Record pyRevit 7.2+ in the catalog and example, and make the parent checks version-aware.
- [x] **Verification** · Run the 7.0 and 7.2+ static profiles. Confirm the handler avoids transactions and the 7.0 profile has no active checkbox claim.

<a id="checkpoint-version-and-link-review"></a>

### Checkpoint — Tasks 44–45

- [x] Review the final integration and version-specific examples. Confirm link has a loaded-assembly prerequisite and the checkbox makes no pyRevit 7.0 support claim.
- [x] Record focused check results and any pending prerequisites.

## Stage 5 — Training review

Both static profiles passed. The 7.0 profile excludes checkbox execution, and the 7.2+ profile includes the documented checkbox callbacks. Invoke and link reference the same class. Link runtime verification requires the companion assembly to be loaded before the ribbon control is built.

<a id="task-46"></a>

### Task 46 — Reconcile the catalog and legacy material

**Dependencies** · [Task 22](#task-22), [Task 29](#task-29), [Task 30](#task-30), [Task 31](#task-31), [Task 33](#task-33), [Task 34](#task-34), [Task 41](#task-41), [Task 43](#task-43), [Task 44](#task-44), [Task 45](#task-45)

**Likely files** · `bundles/_Templates/README.md`, `bundles/Example.tab/README.md`, `tests/bundle_training_test.py`

**Estimated scope** · Small

- [x] **Acceptance** · Confirm each of the 16 types has a generic and fictional entry, and all nine topics are indexed. Identify remaining legacy placeholders and record their disposition without deleting historical binaries or touching the archive.
- [x] **Verification** · Run the full training coverage check, verify local links, and compare static coverage against both version profiles.

<a id="task-47"></a>

### Task 47 — Walk the human and agent paths

**Dependencies** · [Task 46](#task-46)

**Likely files** · `bundles/Example.tab/README.md`, `bundles/Example.tab/AGENTS.md`, `bundles/Example.tab/SPEC.md`

**Estimated scope** · Small

- [x] **Acceptance** · Walk from the tab index to a command as a human and from a bundle AGENTS.md to its SPEC and implementation as an agent. Record which examples are statically verified, prerequisite-dependent, or awaiting live tests.
- [x] **Verification** · Run training validation, production metadata and Gallery caller checks, and git diff --check. Review the diff for the training-only boundary.

<a id="checkpoint-training-acceptance"></a>

### Checkpoint — Tasks 46–47

- [x] Verify the complete teaching tree, both walkthroughs, and the documented host prerequisites.
- [x] Record focused check results and the pending host work.

All 47 tasks are complete. The [catalog](../../examples/_Templates/README.md)
links 16 generic starters and 16 matching fictional examples. The tab contains
21 fictional bundles in total and the reference library indexes nine original
snippets. Legacy placeholders and binaries are documented and retained.

- Both 7.0 and 7.2+ static profiles resolved their declared layouts. The
  structural check validated 24 command metadata contracts and 368 local
  documentation links, including the human path to Sheet Summary and the
  agent path from guidance to its SPEC and script.
- Installed IronPython 2.7.12 compiled all 27 training Python files. The C#
  companion built against Revit 2026.5 with zero warnings and zero errors.
- The six training, 15 tool metadata, and 12 Gallery caller tests passed.
  The production metadata scan reported zero errors across 32 commands, and
  the training-only diff passed `git diff --check`.

The content example includes an original family authoring recipe. Authoring
the RFA, staging or preloading the companion assembly, and exercising the
ribbon and checkbox in a disposable Revit host remain future work.

## Approval record

- Plan Revision 1 approved by the owner in chat.
- Task checklist Revision 1 approved by the owner in chat. The owner authorized Tasks 1–3 for the first checkpoint.
- The owner approved the coverage contract, the starter and tab, and both fixture proposals in chat. The owner later authorized completion through Task 47 with verified local commits and no further review gates.
