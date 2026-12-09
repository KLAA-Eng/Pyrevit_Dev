# ModernWPF component adoption tasks

Revision 8 · 2026-12-05 · DevSandbox smoke preview ready for live Revit review

[The plan](modernwpf-component-adoption.md) defines scope and review decisions.
This ledger owns task and checkpoint completion. Attach evidence to each
completed item. Record which runtime or host produced each result.

## Verification commands

From the Studio checkout, use the Visual Studio Developer Command Prompt.

```cmd
MSBuild.exe KLCodeWPF.sln /restore /p:Configuration=Debug /p:Platform=x64 /p:SkipDesignerSampleExport=true /m:1
```

From the extension checkout, run the applicable commands.

```powershell
dotnet test src/KLCode.Wpf/Tests/KLCode.Wpf.Source.Tests/KLCode.Wpf.Source.Tests.csproj --filter "FullyQualifiedName~DesignSystemResourceContractTests"
dotnet build src/KLCode.Wpf/KLCode.Wpf.csproj -c Debug -f net48
dotnet build src/KLCode.Wpf/KLCode.Wpf.csproj -c Debug -f net8.0-windows
```

The owner runs Studio F5 and live Revit checks. Use **KLCodeWPF.sln**,
**KLCodePreview**, and **Debug | x64** for F5. Compare the designer sample file
before and after guarded Studio builds. For source brought over from ModernWPF
or an upstream template, capture the path, revision, and applicable notices.

<a id="task-1"></a>

## Task 1 — Preview Slider in Studio

**Delivers** a native WPF Slider example styled for KLCode.

**Acceptance criteria**

- [x] Browse search and Components open a live Slider sample. Its horizontal continuous and five-percentage-point stepped variants share the fictional 50% to 150% scale and show their current values.
- [x] Mouse and arrow keys update each slider and its readout together. Keyboard focus and disabled state are visible, and the bounds and readout remain readable in the stacked layout.
- [x] Copy XAML and the source link match the loaded example. The candidate style is local to the sample.

**Verification**

- [x] Run the guarded Studio build and confirm it preserves DesignerSamples.json.
- [x] Owner checks dragging, arrow keys, bounds, step size, keyboard focus, disabled state, narrow layout, and source parity at the native preview review.

**Studio evidence · 2026-12-05**  
The .NET Framework 4.8 Gallery opened Slider from Browse and Components.
The stacked preview rendered at the Gallery's minimum width. Native command and
drag-event checks covered the 50% and 150% bounds, the five-point snap, the
disabled state, and the bound readouts. The source pane, Copy XAML input, and
source link matched the preview file. See the native preview review for build
evidence. Owner reported the Slider passed F5 review on 2026-12-05.

**Dependencies** · Existing Studio Gallery.

**Likely files** · Studio Gallery catalog and a new Slider sample XAML. **Scope** · Small.

<a id="task-2"></a>

## Task 2 — Preview ProgressBar in Studio

**Delivers** the standard WPF ProgressBar in two modes with KLCode styling.

**Acceptance criteria**

- [x] Browse search and Components open a live sample that shows measurable progress such as 17 of 40 fictional sheets and an indeterminate example.
- [x] Text identifies each mode, determinate fill follows the stated value, and the unknown-duration example uses the native indeterminate state.
- [x] Copy XAML and the source link match the loaded example. The candidate style is local and the text remains readable in the stacked layout.

**Verification**

- [x] Run the guarded Studio build and confirm it preserves DesignerSamples.json.
- [x] Owner checks both modes, source parity, and narrow layout at the native preview review.

**Studio evidence · 2026-12-05**  
The .NET Framework 4.8 Gallery opened ProgressBar from Browse and Components.
The stacked preview showed 17 of 40 with the corresponding fill and the moving
native indeterminate indicator with a separate status. The source pane, Copy
XAML input, and source link matched the preview file. See the native preview
review for build evidence. Owner reported the ProgressBar passed F5 review on 2026-12-05.

**Dependencies** · Task 1 preview pattern.

**Likely files** · Studio Gallery catalog and a new ProgressBar sample XAML. **Scope** · Small.

<a id="checkpoint-native"></a>

## Native preview review — After Tasks 1–2

- [x] Review the guarded Studio build, sample provenance, and canonical dictionary isolation.
- [x] Owner checks both native examples in F5 and confirms the results or records defects to resolve.
- [x] Owner approves moving on to the compiled previews.

**Build and source evidence · 2026-12-05**

- Visual Studio Community MSBuild passed the guarded Debug | x64 solution build
  in a writable temporary copy with an offline restore from the existing package
  cache. The pilot built for net48 and net8.0-windows. The original checkout build
  could not write the sibling extension's intermediate files.
- SHA-256 of DesignerSamples.json before and after the build was
  EB4FEB025E34E864CF199284F0824573AAA27C0162A5CF1A49E40F50F4A6F310
  in both checkouts.
- The candidate templates are original sample-local XAML and use the existing
  KLCode tokens. The ref.ModernWpf Gallery Slider and ProgressBar examples at
  23555a6c were reviewed for behavior. No upstream template code was copied.

<a id="task-3"></a>

## Task 3 — Preview NumberBox in Studio

**Delivers** a separate compiled example for exact entry of the same fictional scale.

**Acceptance criteria**

- [x] The searchable NumberBox preview opens through the existing compiled pilot using the pinned ModernWPF dependency. It shows a 50% to 150% range, one-point stepping, and the currently committed value.
- [x] Enter and moving focus away both commit valid input, including 113 and 113%. Unparseable text restores the prior value, numeric inputs outside the range clamp to the nearer bound, and clearing the field shows no value.
- [x] The displayed and copied XAML matches the embedded source. The Gallery identifies the compiled dependency and leaves the other entries available if this preview fails.

**Verification**

- [x] Build the pilot for net48 and net8.0-windows, then run the guarded Studio build.
- [x] Owner compares Slider and NumberBox with the same scale and checks steps, direct entry, commit, invalid input, and both bounds at the Studio comparison review.

**Studio evidence · 2026-12-05**

The .NET Framework 4.8 Gallery opened NumberBox from Browse and Components.
Routed keyboard and focus checks covered Enter and focus departure, whole-number
entry with and without a percent sign, invalid-input restoration, both bounds,
one-point stepping, and clearing. The readout tracked the committed value. The
displayed XAML, Copy XAML input, and extension source matched the embedded
resource. The Gallery identified ModernWpfUI 1.0.0-rc.1.

**Dependencies** · Native preview review and the existing Sheet Review pilot.

**Likely files** · Studio Gallery catalog and routing, pilot project, NumberBox XAML and code-behind. **Scope** · Medium.

<a id="task-4"></a>

## Task 4 — Preview InfoBar in Studio

**Delivers** a compiled inline notice example with severity and dismissal.

**Acceptance criteria**

- [x] The searchable InfoBar preview uses a window-scoped template. It shows informational, success, warning, and error notices with visible severity text.
- [x] The persistent notice stays visible. The dismissible notice has a named close control, closes by mouse or keyboard, and returns focus to the control that showed it.
- [x] The displayed and copied XAML matches the embedded source. Sheet Review and other Gallery entries remain available.

**Verification**

- [x] Build the pilot for net48 and net8.0-windows, then run the guarded Studio build.
- [x] Owner checks severity without relying on color, both visibility modes, keyboard dismissal, focus return, and source parity at the Studio comparison review.

**Studio evidence · 2026-12-05**

The .NET Framework 4.8 Gallery opened InfoBar from Browse and Components. The
window-scoped template displayed all four severity labels. The persistent
notice stayed visible while the warning closed by the Dismiss button's click
and Space actions. Both returned focus to Show warning, which reopened the
notice. The displayed XAML, Copy XAML input, and extension source matched the
embedded resource.

**Dependencies** · Task 3 compiled preview path.

**Likely files** · Studio Gallery catalog and routing, pilot project, InfoBar XAML and code-behind. **Scope** · Medium.

<a id="checkpoint-comparison"></a>

## Studio comparison review — After Tasks 3–4

- [x] Review the guarded Studio build, both pilot targets, and preview-specific failure handling.
- [x] Owner checks NumberBox and InfoBar in F5 and confirms the results or records defects to resolve.
- [x] Record whether Slider and ProgressBar are selected for promotion. Record the owner’s follow-up decision for NumberBox and InfoBar before proposing a wider compiled dependency.

**Owner decision · 2026-12-05**

NumberBox and InfoBar passed the owner F5 review and remain compiled
Studio previews. The owner selected Slider and ProgressBar for promotion
to opt-in shared styles under Tasks 5 and 6.

The later pilot retirement supersedes the NumberBox disposition above. The
[design system](../DESIGNSYSTEM.md#numeric-entry-range-input-and-progress-feedback)
describes the shared native WPF implementation.

**Build, recovery, and source evidence · 2026-12-05**

- The standalone pilot Debug build passed for net48 and net8.0-windows with
  zero warnings and zero errors. The guarded Visual Studio MSBuild Debug | x64
  solution build passed in the Studio checkout using cached packages.
- DesignerSamples.json retained SHA-256
  EB4FEB025E34E864CF199284F0824573AAA27C0162A5CF1A49E40F50F4A6F310
  across the guarded build.
- In the .NET Framework 4.8 Gallery, missing embedded markup and a missing window
  type produced preview-specific recovery messages. Slider and NumberBox stayed
  available, InfoBar reopened after recovery, and Sheet Review opened with its
  four fictional rows.
- The new windows use original pilot XAML and code-behind. The local ModernWpf
  checkout at 23555a6c provided the public contract references in
  ModernWpf.Controls/NumberBox/NumberBox.cs and ModernWpf.Controls/InfoBar/InfoBar.cs
  (MIT, ref.ModernWpf/LICENSE).

<a id="task-5"></a>

## Task 5 — Publish the Slider style contract

**Delivers** the selected Slider style as an opt-in shared resource. If the
owner keeps Slider preview-only, record that disposition at this task.

**Acceptance criteria**

- [x] The approved template uses the shared dictionary chain and exposes a documented public Slider style key. The design system lists its target type, intended role, supported hosts, and a usage example.
- [x] The resource contract tests check the new key and target type and preserve existing key and dictionary conventions. Template details remain internal, and shared XAML uses native WPF types.
- [x] Studio resolves the canonical key after normal source sync. The accepted appearance, keyboard behavior, readout, and source parity are retained.

**Verification**

- [x] Run the focused resource contract tests, build the shared WPF project for net48 and net8.0-windows, and run the guarded Studio build after source sync.
- [x] Owner spot-checks the promoted Slider in F5. Task 7 records separate live Revit evidence.

**Studio evidence · 2026-12-05**

The .NET Framework 4.8 Gallery resolved the canonical klcSlider key in
Browse and Components. The stacked layout, source and Copy XAML input matched
the sample. Native command and drag-event checks covered the continuous and
stepped values, 50% and 150% bounds, five-point snap, disabled appearance,
readouts, and keyboard focus ring. The [design system](../DESIGNSYSTEM.md#range-input-and-progress-feedback)
documents the contract and usage.

**Dependencies** · Studio comparison review selects Slider.

**Likely files** · Shared Foundation and Components dictionaries, the Studio Slider sample, design-system documentation, and resource contract tests. **Scope** · Medium.

<a id="task-6"></a>

## Task 6 — Publish the ProgressBar style contract

**Delivers** the selected ProgressBar style as an opt-in shared resource. If the
owner keeps ProgressBar preview-only, record that disposition at this task.

**Acceptance criteria**

- [x] The approved template uses the shared dictionary chain and exposes a documented public ProgressBar style key. The design system lists its target type, intended role, supported hosts, and a usage example.
- [x] The resource contract tests check the new key and target type and preserve existing key and dictionary conventions. Template details remain internal, and shared XAML uses native WPF types.
- [x] Studio resolves the canonical key after normal source sync. The measurable and unknown-duration states and their labels remain clear.

**Verification**

- [x] Run the focused resource contract tests, build the shared WPF project for net48 and net8.0-windows, and run the guarded Studio build after source sync.
- [x] Owner spot-checks the promoted ProgressBar in F5. Task 7 records separate live Revit evidence.

**Studio evidence · 2026-12-05**

The .NET Framework 4.8 Gallery resolved the canonical klcProgressBar key in
Browse and Components. The stacked layout retained 17 of 40 and the
unknown-duration status, and the XAML pane and Copy XAML input matched the
sample. The determinate fill matched 17/40, the indeterminate animation ran,
and switching modes in both directions preserved those behaviors. The
[design system](../DESIGNSYSTEM.md#range-input-and-progress-feedback) documents
the contract and usage.

**Dependencies** · Studio comparison review selects ProgressBar. Coordinate edits to the shared dictionaries with Task 5.

**Likely files** · Shared Foundation and Components dictionaries, the Studio ProgressBar sample, design-system documentation, and resource contract tests. **Scope** · Medium.

**Shared verification for Tasks 5 and 6 · 2026-12-05**

- Both new cases failed against the original dictionaries for their missing
  keys. After promotion, all 11 DesignSystemResourceContractTests cases passed.
- The shared KLCode.Wpf Debug builds passed for net48 and net8.0-windows with
  zero warnings and errors. Windows desktop probes on .NET Framework 4.8 and
  .NET 8 resolved and applied both public styles through the canonical loose
  dictionaries and the compiled ThemeBootstrapper.
- Studio source sync updated the three canonical dictionary copies, retained the
  existing designer sample IDs, and reported zero pending preview edits. The
  guarded Visual Studio MSBuild Debug | x64 build passed. DesignerSamples.json
  retained SHA-256 EB4FEB025E34E864CF199284F0824573AAA27C0162A5CF1A49E40F50F4A6F310.
- Owner reported that Slider and ProgressBar passed the F5 spot-check on 2026-12-05. Live Revit evidence is pending.

<a id="task-7"></a>

## Task 7 — Verify the shared styles in live Revit

**Delivers** a smoke check through the existing DevSandbox UI Gallery with
fictional inputs. If the owner selects zero shared styles, record that the
check does not apply to this comparison.

**Acceptance criteria**

- [x] A reviewed, allowlisted example in **DevSandbox → Prototypes → UI Gallery** loads the selected public styles from the extension through its normal loader. It uses fictional inputs and leaves the Revit model unchanged.
- [ ] On the intended installed Revit host, open and close the example. For a selected Slider, confirm its range, value readout, mouse and keyboard interaction, and visible focus. For a selected ProgressBar, confirm both modes and readable status text.
- [ ] Record the Revit version, pyRevit version, control and state results, and any defects separately from Studio evidence. Untested hosts stay identified as pending.

**Verification**

- [x] Review the preview source, resource loading, and allowlist against the [UI Gallery specification](<../../KL&A Tools_dev.tab/05 DevSandbox.panel/Prototype.pulldown/UI Gallery.pushbutton/SPEC.md>). If the fixture or registry changes, run `python -m unittest discover -s tests -p "ui_gallery_*_test.py"` from the extension checkout.
- [ ] Owner runs the smoke check in Revit and attaches the result to this task.

**Dependencies** · Each selected style has passed its shared contract and Studio checks.

**Likely files** · Existing DevSandbox Gallery fixture or dedicated preview XAML, reviewed adapter or registry as needed, and the adjacent UI Gallery specification if its visible behavior changes. **Scope** · Medium.

**Smoke check preparation · 2026-12-05**

- In **DevSandbox → Prototypes → UI Gallery**, search for **Shared Slider and
  ProgressBar**, choose **Normal**, and select **Open preview**. The reviewed
  window uses the standard shared resource loader. Its window state and data
  are local to the fixture. The [Gallery specification](<../../KL&A Tools_dev.tab/05 DevSandbox.panel/Prototype.pulldown/UI Gallery.pushbutton/SPEC.md#shared-slider-and-progressbar-smoke-check>)
  lists the live checks.
- CPython 3.14.8 ran the Gallery suite with 79 passed and one Windows symlink
  test skipped for missing privilege. All 8 window background checks passed.
- The focused IronPython 2.7.12 / .NET Framework 4.8 WPF probe found the entry
  through the Gallery filter, constructed it with the real shared loader,
  resolved the canonical styles, checked Slider commands and drag readouts at
  both bounds, verified the progress fill and both states, rendered the
  minimum-size layout, and closed through the shared Close action.
- The aggregate WPF validator stopped at the existing compiled Sheet Review
  entry. The shared token lint reported the same three Components literals as
  the baseline. The focused smoke probe completed independently.

**Live Revit results**

Installed executable versions are listed for reference. Record the actual
Revit build, active pyRevit version, Slider and ProgressBar results, and any
defects when the smoke check runs.

| Installed Revit | Executable version | Live status |
| --- | --- | --- |
| 2024 | 24.3.60.12 | Pending |
| 2025 | 25.5.0.57 | Pending |
| 2026 | 26.5.0.55 | Pending |
| 2027 | 27.3.0.28 | Pending |

<a id="checkpoint-shared"></a>

## Shared resources review — After selected styles and live smoke

- [ ] Review documented style contracts, focused test results, compiled builds, and the owner’s Studio checks for each selected control.
- [ ] Review separate live Revit smoke evidence before marking a style Revit-verified.
- [ ] Record which styles were adopted and the disposition of preview-only candidates.
