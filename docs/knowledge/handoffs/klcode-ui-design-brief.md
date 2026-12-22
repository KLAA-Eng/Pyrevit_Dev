You are a Principal Design Systems Engineer specializing in high-density CAD, structural engineering software, and cross-platform desktop interfaces.

Create a complete, production-ready Design System in this claude design named **"KLCode UI"** that unifies a suite of structural engineering tools across **Avalonia UI (.NET)** and **pyRevit (WPF XAML)**, with a token foundation adaptable to web/Python frontends. Use the reference colors below as a starting point for the colors you use to create themes. Incorporate these colors into a klcDark and klcLight theme also keep a few themes from vscode as alternative options. For the themes, klcgreen should remain the main green, klccharcoal should be the window background color, klcwhite, should be the light theme background color. All other colors may be adjusted.

## Reference design colors

Brand names identify the visual palette. 

| Color | Hex | Use |
| --- | --- | --- |
| klcCharcoal | `#1A252B` | Window, chrome, fields and lists; dark ribbon variant |
| klcGreen | `#33714F` | Input borders, logo slash, scrollbar thumbs; green ribbon variant |
| klcGreen-dark | `#286048` | Actions, checked fills, section/list borders and grid lines |
| klcGreen-secondary | `#407058` | Action/dropdown hover and footer links |
| klcWhite | `#E5E4E2` | Body text, ordinary icons and logo letters; light ribbon variant |
| White | `#FFFFFF` | Text on accent-filled controls |
| Muted | `#B5C2BD` | Secondary information |
| Gray | `#808080` | Version, watermarks and disabled text |
| klcOrange | `#FF8000` | Ribbon/prototype artwork; no shared GUI orange brush |

## Reference repos and files

logo example: klcLogo.svg
VS Code repo: https://github.com/microsoft/vscode
Palantir blueprint repo: https://github.com/palantir/blueprint
Adobe Spectrum: https://spectrum.adobe.com

### 1. Design Philosophy & Visual Synthesis
Synthesize these four open-source design references into a single cohesive system, favor directly copying over the code onstead of recreating yourself, this first pass should mainly update colors. This system should be comprehensive, unless it is clear an element wouldnt be useful bring that element into our system. Additionaly follow this design guide (https://www.freecad.org/dev/design/):
1. **VS Code (Base Shell & Workbench Architecture):**
   - Clean, low-fatigue dark mode primary palette (`#1E1E1E` canvas/editor base, `#252526` sidebars, `#2D2D30` elevated panels, `#333333` title/activity bars) plus a crisp Light Mode counterpart (`#FFFFFF` / `#F3F3F3` / `#E8E8E8`) designed to blend natively inside Autodesk Revit.
   - Workbench layout rules: Activity Bar (`48px` wide), Primary/Secondary Sidebars (min `220px`), Bottom Solver/Console Panel, and a `22px` Status Bar for active units (`kN, m` / `kip, ft`), coordinate readouts, and grid/snap toggles.
   - Command Palette (`Ctrl+K` / `Cmd+K`) interaction pattern.
2. **Palantir Blueprint (Data Density, Inputs & Tabular Grids):**
   - High-density desktop sizing: `28px` standard input height, `24px` compact table row height, `2px`–`3px` sharp corner radii, and crisp `1px` structural borders (`#3C3C3C` dark / `#D4D4D4` light).
   - Recessed input wells (`#141414` dark / `#F8F9FA` light) with subtle inner focus rings (`#106BA3` / `#2B95D6` primary engineering blue).
   - Engineering table rules: spreadsheet-like gridlines, right-aligned numerical cells, sticky headers, and distinct semantic colors for structural checks (Pass/OK `#238551`, Warning/Utilization > 85% `#C87619`, Fail/Overstressed `#CD4246`).
3. **Adobe Spectrum (Viewport Framing & Precision Controls):**
   - Strictly neutral gray surface ramps around the central 3D/2D viewport so UI chrome never visually distorts structural stress/utilization color maps.
   - Floating semi-transparent HUD toolbars (`backdrop-blur`, `1px` subtle border) for 2D/3D viewport overlays (ViewCube/Axis gizmo, Orbit/Pan/Zoom, Display Modes: Wireframe, Extruded, Analytical, Stress Contour).
   - Precision numeric scrubbers/steppers with inline unit suffixes (`mm`, `in`, `kN`, `MPa`, `ksi`).
4. **Lucide Icons (Iconography Standard):**
   - Use **Lucide** (`1.5px` stroke width, `16px` standard UI size, `20px` Activity Bar size) as the sole icon set.
   - Map core structural engineering concepts to specific Lucide icon names (e.g., `box` for 3D model, `grid` for structural grid, `layers` for levels/stories, `arrow-down-to-line` for point loads, `sliders-horizontal` for section properties, `play` for run analysis, `terminal` for solver log).

### 2. Required Deliverables
Generate the following folder structure and complete files:

1. `/design-system/klctokens.json`
   - W3C Design Tokens format containing all semantic color tokens (Dark & Light themes), typography scales (`Inter` for UI, `JetBrains Mono` with `font-variant-numeric: tabular-nums` for engineering values), spacing scale (`2px`, `4px`, `8px`, `12px`, `16px`), border radii, elevation/shadows, and component sizing tokens.
2. `/design-system/DESIGN_SYSTEM.md`
   - A comprehensive rulebook for developers and AI assistants detailing layout anatomy, color usage rules, engineering input formatting (unit suffixes, precision, validation states), 3D/2D viewport HUD conventions, and keyboard shortcut standards.
3. `/design-system/icons/lucide-manifest.json`
   - A curated mapping of 40+ structural engineering actions/objects to exact Lucide icon identifiers and SVG path data.
4. `/design-system/avalonia/klcCoreTheme.axaml`
   - A complete Avalonia `ResourceDictionary` and control styles implementing the tokens (Window, Button, TextBox with unit suffix support, NumericUpDown, DataGrid, TreeView, TabControl, StatusBar, and floating Viewport HUD border styles) supporting both `Dark` and `Light` `ThemeVariant`.
5. `/design-system/wpf-pyrevit/klcCoreWpfTheme.xaml`
   - A WPF-compatible `ResourceDictionary` (compatible with IronPython/CPython `forms.WPFWindow` in pyRevit) that mirrors the Light and Dark token sets, compact `28px` inputs, `2px` corner radii, and Lucide SVG `Path` geometries so pyRevit dialogs visually match the standalone Avalonia tools.
6. `/design-system/showcase/`
   - Create a simple preview/test view in Avalonia (`.axaml` + `.axaml.cs`) demonstrating a realistic structural engineering workspace: Activity Bar, Model Tree (`Levels -> Beams -> Columns -> Nodes`), central 3D/2D Viewport placeholder with floating Spectrum-style HUD pills, Property Inspector with unit-suffixed inputs, and a Blueprint-style Load Combination / Member Utilization table.

### 3. Execution Instructions
- Inspect the current directory first to check for existing `.csproj`, `.sln`, or folder conventions before writing files.
- Ensure all XAML files are syntactically valid, use clean resource keys (`StructCore.Brush.Surface.Base`, `StructCore.Spacing.Compact`, etc.), and avoid external paid dependencies.
- Build `/design-system/tokens.json` first, and derive all hex values and dimensions in the Avalonia and WPF XAML files directly from those exact token values.
