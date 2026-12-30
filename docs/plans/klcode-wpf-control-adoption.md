# KLCode WPF control adoption plan

Revision 1 · 2026-12-10 · Draft for future reference

## Outcome and scope

Extend the KLCode WPF design system so future pyRevit tools can reuse native
controls with the same styling and interaction conventions as the existing
dialogs. Cover the five style gaps from the control audit and use the existing
styles where the audit identified a concrete workflow improvement. First callers
below are proposals. This document records design and sequencing for future
review.

The missing style families are ListView and its GridView parts, TabControl and
TabItem, GroupBox, ToolTip, and ContextMenu and MenuItem. The current Components
dictionary already covers the window shell, text, inputs, choices, checklists,
review tables, details disclosure, range controls, and icon presenters.
Foundation applies the ScrollBar style implicitly. Its consumer scope makes
scrolling a higher-risk change than adding an opt-in style.

The earlier [ModernWPF adoption plan](modernwpf-component-adoption.md) records
the comparison that led to `klcSlider` and `klcProgressBar`. Their shared style
contracts and pending live Revit smoke checks are tracked in the
[existing adoption ledger](modernwpf-component-adoption-tasks.md#task-7).
This plan picks up from those contracts for new Slider behavior and ProgressBar
adoption in a tool. Current Family Studio and Startup Importer acceptance stays
with the [compiled-tools follow-up](compiled-tools-acceptance.md).

## Architecture decisions proposed for review

- Keep the extension's [Tokens](../../lib/GUI/Resources/KLCodeTokens.xaml),
  [Foundation](../../lib/GUI/Resources/KLCodeFoundation.xaml), and
  [Components](../../lib/GUI/Resources/KLCodeComponents.xaml) as the source of
  truth. Use Tokens for shared values, Foundation for common templates and
  part styles, and Components for documented caller-facing roles. Use opt-in
  styles for new behaviors. Preserve existing resource keys, implicit defaults,
  and dialog return values when a caller has no explicit scope change.
- Use native WPF controls with KLCode tokens. Keep shared XAML loadable through
  the IronPython resource loader and the compiled adapter's linked dictionaries.
  Consult the local ModernWpf reference for template parts and states. Record
  the source revision and applicable notices if a future slice borrows markup.
- Each slice starts with one representative interaction and fictional data in
  Studio. Promote the reviewed style into the canonical dictionaries and adopt
  it in the named first caller after confirming the behavior fits that
  caller's specification. Use the existing Studio sync and Gallery workflows.
- Keep existing command actions and Revit transaction boundaries with their
  callers. UI commands can share execution and enabled-state logic within a
  tool. The shared style layer has no Revit API or command-dispatch dependency.
- Use ListView with GridView for read-only details lists that benefit from
  column alignment and resizing. Keep the shared DataGrid review contract for
  workflows that need table selection, sorting, and clipboard behavior.
  Require a separate design decision for inline model edits and multi-row
  mutation.

## Proposed delivery sequence

Start by recording the current Gallery and caller baseline for the slice at
hand, including known focus and host-acceptance exceptions. The dependencies
below describe technical order. Each review considers the preceding group
before work proceeds. The slice IDs are stable planning references.

### 1. Help, grouping, and scrolling

| Slice | First useful outcome | Depends on |
| --- | --- | --- |
| WPF-01 · ToolTip | Add an opt-in wrapping tip with KLCode colors and placement defaults. Try it on Family Studio's disabled actions using `ToolTipService.ShowOnDisabled`. Check pointer and keyboard access, and keep essential explanations available through labeled status or help text. | Current Family Studio help and focus baseline |
| WPF-02 · GroupBox | Style a native named group and replace one Startup Importer source-picker border and caption pair. Verify that the caption names the group in UI Automation and that Tab order, long localized headers, and the compact layout hold up. | Current source-picker layout |
| WPF-03 · ScrollBar paging | Prove horizontal and vertical track clicks in a scoped Gallery sample before touching the implicit scrollbar. If approved for shared use, preserve drag, wheel, and keyboard scrolling and verify page clicks in ListBox, readouts, and DataGrid. | Existing ScrollBar and ScrollViewer baseline |

**Review** · Approve the tooltip and group treatments. Decide whether track
paging should stay opt-in or become part of the implicit scrollbar.

### 2. Commands and visual states

| Slice | First useful outcome | Depends on |
| --- | --- | --- |
| WPF-04 · Button commands | Bind Family Studio's **Copy Path** action through a command whose execution and enabled state depend on the selected item. Keep its current behavior and verify the existing default and cancel semantics. Review an opt-in visible focus treatment with the owner before changing established button styles. | Current Family Studio action and keyboard behavior |
| WPF-05 · ContextMenu and MenuItem | Add a styled Family Studio result-row menu using the same **Copy Path** command as the visible button. Verify that the command acts on the row that opened the menu, including keyboard invocation, and that Escape restores focus. Cover disabled items and preserve the text box's native editing menu. | WPF-01, WPF-04 |
| WPF-06 · Path icon states | Use the existing geometry presenter in one icon action with an accessible name and consistent normal, unavailable, and focused states. Check small sizes and high DPI. Adopt dormant filter, regex, or clear-search geometry only where its corresponding action exists. | WPF-01, WPF-04 |

**Review** · Confirm that command enablement, selection targeting, focus, and
dismissal agree across buttons and menus.

### 3. Content and navigation

| Slice | First useful outcome | Depends on |
| --- | --- | --- |
| WPF-07 · ContentControl states | In one results surface, select content templates for empty, loading, and populated states. Preserve selection and focus where the workflow expects them to survive. Keep state data in the caller and reuse the existing shell. | One caller with a defined loading and empty state |
| WPF-08 · Expander sections | Add a general opt-in disclosure with an accessible name derived from its header and support for rich header content such as a count or status. Prove the header and content relationship in Studio and retain the existing Details variant for Message and Action Choice. | Existing disclosure keyboard baseline |
| WPF-09 · TabControl and TabItem | Prototype actual pages such as Parameters and Preview using fictional Family Studio data. Check arrow-key navigation, tab-to-content focus, selected and disabled states, and view state across tab changes. Choose a live caller only if it has distinct page content. | WPF-07 for shared page-state examples |

**Review** · Select the first use of reusable content and disclosure. Confirm
that tabs solve a page-navigation need before publishing their style keys.

### 4. Text entry and choices

| Slice | First useful outcome | Depends on |
| --- | --- | --- |
| WPF-10 · TextBlock, Label, and Hyperlink | Show a full-value affordance for one truncated result field and try one inline help action in a message. Preserve `Label.Target` access keys, localization, wrapping, and the existing navigation path for links. | WPF-01 for the shared tooltip treatment |
| WPF-11 · CheckBox, RadioButton, and ToggleButton | Pilot a Selection group checkbox that reports none, some, or all eligible rows checked. Use the existing indeterminate visual, preserve unavailable rows and selection results, and verify behavior under filtering. Keep radios for exclusive choices and use the switch style when a caller exposes a persistent on/off setting. | [Shared dialog spec](../../lib/GUI/dialogs/SPEC.md) and existing toggle state contracts |
| WPF-12 · TextBox validation | Prove a shared bound-field error treatment in one Text Entry or Rename sample. Ensure correction clears the error, the message is announced once, and the current dialog response and Enter/Escape behavior still apply. | WPF-10 text and label behavior |

**Review** · Confirm mixed-state action scope and the accessible validation
behavior. Keep adoption scoped to callers whose data and binding contracts fit.

### 5. Pickers and collections

| Slice | First useful outcome | Depends on |
| --- | --- | --- |
| WPF-13 · Editable ComboBox | Compare a long-list picker using an editable template with `PART_EditableTextBox`, text matching, and explicit selection/commit behavior. Verify typed input, arrow navigation, no match, and Escape. Keep the existing selection-only style for filters with a fixed set of options. | WPF-12 if the picker validates typed input |
| WPF-14 · ListBox and ItemsControl scale | Exercise in-list grouping and container recycling with realistic fictional data. Use Family Studio's regular tile `WrapPanel` as a measurement case and choose a panel or ListBox variant only after measuring layout time and realized containers. Verify that recycling preserves state on item data. | WPF-03 scrolling decision |
| WPF-15 · ListView details | Prototype a read-only Family Studio Details view with styled items and GridView headers. Check column alignment, resizing, header sorting, selection, and scrolling against the existing list mode. Keep this as the first candidate for publishing the ListView contract. | WPF-03, WPF-14 baseline measurements |

**Review** · Compare picker interaction, collection measurements, and Details
view readability. Decide whether a distinct ListView mode earns its place.

### 6. Review tables and range controls

| Slice | First useful outcome | Depends on |
| --- | --- | --- |
| WPF-16 · DataGrid review | Exercise copy with headers and a frozen identifier column in the existing review template. Treat row details as an alternative where a row needs short supporting data, and keep the review grid's read-only and selection contracts. | WPF-03, existing review template |
| WPF-17 · Slider feedback | Extend the existing fictional range fixture with visible ticks where they convey meaningful steps and a drag value tooltip. Check both ends of the range, snapping, keyboard increments, focus, and the inline numeric readout. Consider vertical layout when a caller has a demonstrated need. | [Existing range-control host evidence](modernwpf-component-adoption-tasks.md#task-7), WPF-01 if sharing tooltip styling |
| WPF-18 · ProgressBar in a tool | Compare KLCode's determinate progress and status text with the current cancellable **Copy Legends** progress flow. Adopt the shared UI only if it can preserve responsive updates, cancellation timing, cleanup, and the tool's documented model effects. | [Existing range-control host evidence](modernwpf-component-adoption-tasks.md#task-7), [Copy Legends spec](<../../KL&A Tools_dev.tab/03 Core Tools.panel/Copy Legends to Other Documents.pushbutton/SPEC.md>) |

**Review** · Review both WPF modes of ProgressBar and the proposed tool's
cancellation evidence. Record Studio, compiled, and actual Revit results
independently of release or promotion.

## Verification and recovery

| Check | Evidence to capture |
| --- | --- |
| Shared resource contract | Run the focused `DesignSystemResourceContractTests`. Resolve each public key and required template part in the normal resource chain. Check related implicit styles and default controls for regressions. Build the WPF adapter for `net48` and `net8.0-windows`. |
| Studio | Use the documented Debug/x64 build and F5 Gallery workflow. Exercise normal, focused, disabled, empty, and overflow states that apply to the slice. Check keyboard and pointer behavior, narrow windows, DPI, and readable content with fictional data. |
| Caller contracts | Use the owning SPEC and targeted tests. Check modal return values, shortcuts, popup dismissal, row/checked-item targeting, and cancellation when the slice touches them. Measure large-list behavior before and after a panel change. |
| Live Revit | Use the reviewed DevSandbox Gallery and its ordinary loader for shared-style checks. Record the actual Revit and pyRevit versions and tested states. Use a disposable project for a tool flow with model effects and record that evidence under the owning SPEC or acceptance ledger. |
| Recovery | New public styles use opt-in keys. A caller can revert to its prior explicit style or control. Keep any approved change to the implicit ScrollBar isolated so it can be reverted independently if a downstream consumer regresses. |

Use the [design-system validation guide](../DESIGNSYSTEM.md#validation),
[range-adoption verification commands](modernwpf-component-adoption-tasks.md#verification-commands),
and [Studio build and Gallery guide](https://github.com/MadKLAA/KLCodeWPF/blob/main/README.md#gallery-f5-walkthrough)
as entry points. Verify caller scope against the
[UI Gallery](<../../KL&A Tools_dev.tab/05 DevSandbox.panel/Prototype.pulldown/UI Gallery.pushbutton/SPEC.md>),
[Family Studio](<../../KL&A Tools_dev.tab/05 DevSandbox.panel/Prototype.pulldown/Family Studio.invokebutton/SPEC.md>),
and [Startup Importer](<../../KL&A Tools_dev.tab/05 DevSandbox.panel/Prototype.pulldown/Startup Importer.invokebutton/SPEC.md>)
specifications. Record local builds, isolated WPF results, live host acceptance,
and release status as separate evidence.

## Risks and decisions to revisit

| Risk or decision | Response |
| --- | --- |
| Popups can target the wrong row or interfere with window dismissal. | Use the menu placement target for row commands and verify pointer invocation, keyboard invocation, and focus return in both a normal window and the Command Switch popup. |
| Template changes can discard WPF parts and states. | Exercise editable ComboBox, grouped scrolling, range input, and visual focus with the actual templates before updating callers. Keep the existing documented accessibility decisions visible during review. |
| Details mode and an extra tab may complicate an existing screen. | Compare each with its current view and promote it only when it makes a real action easier. Pick one initial caller per new control. |
| UI progress can affect cancellation and Revit model work. | Preserve the current transaction and cancellation boundaries and compare success, cancellation, and failure in a disposable model before migrating a real tool. |

## Approval record and task authority

- Revision 1 is saved as a proposal for future reference. Owner approval of
  scope, order, and first callers is pending.
- After approval, the detailed task breakdown belongs in
  `docs/plans/klcode-wpf-control-adoption-tasks.md`. Use the slice IDs above
  to link back to the plan. That ledger will own task status, acceptance
  criteria, and checkpoint evidence. The existing range and compiled-tool
  ledgers continue to own their current acceptance work.
- Detailed task approval is pending. Implementation is outside the scope of
  this planning request.
