# Shared in-window icons

This folder owns approved GUI artwork. Ribbon icons remain in the parent folder.
The owner selected the Lucide family, mappings and lighter outline treatment on
2026-10-28. [source.json](source.json) pins the upstream revision and appearance;
[LICENSE.lucide.txt](LICENSE.lucide.txt) retains the upstream attribution/notices.

- `svg/` contains the approved SVG sources: the pinned Lucide artwork, which the owner rescaled on
  2026-11-01 so each symbol fills the 24-unit canvas, leaving about one unit for the stroke, and a
  16-unit icon reads at 16 units. Saved as plain Lucide-format SVG (the root attributes, then bare
  `path` / `circle` / `rect` / `line` elements with no transforms); an Inkscape save adds groups,
  transforms and editor metadata the generator rejects, so bake the transforms and strip the
  metadata before regenerating.
- [`lib/GUI/Resources/klIcons.xaml`](../../GUI/Resources/klIcons.xaml) is generated framework-native WPF geometry only — one
  `klicon<Role>` per role plus the KLCode logo as one self-contained `klcLogo` template — a leaf that defines no
  brushes. Windows need no SVG renderer or added runtime package.
- [generate_gui_icons.py](../../../scripts/generate_gui_icons.py) owns semantic
  role mappings and generation. From the repository root, regenerate with
  `python -B scripts/generate_gui_icons.py` and check the output with
  `python -B scripts/generate_gui_icons.py --check`.

[KLCodeFoundation.xaml](../../GUI/Resources/KLCodeFoundation.xaml) merges the
generated geometry and defines the presenter. Disabled icons use
`klcTextColorDisabled`. Keep artwork in the shared SVG sources. For presenter
sizes, markup and accessible naming, see the
[design-system icon guidance](../../../docs/DESIGNSYSTEM.md#in-window-gui-icons).

| Semantic role | Geometry | Status |
| --- | --- | --- |
| Search | kliconSearch | Shared dialogs and live windows |
| Group / sheet set | kliconGroup | Shared dialogs |
| Information | kliconInfoAlert | Shared dialogs and compiled alert |
| Warning | kliconWarnAlert | Shared dialogs and compiled alert |
| Error | kliconErrorAlert | Shared dialogs, compiled alert, Startup Importer blocking issues |
| Success | kliconSuccessAlert | Shared dialogs; the recall window's current-selection action |
| Collapsed Details | kliconChevRight | Shared dialogs |
| Expanded Details | kliconChevDown | Shared dialogs |
| List view | kliconList | Compiled Family Studio |
| Grid view | kliconGrid | Compiled Family Studio |
| Favorite | kliconFav | Compiled Family Studio |
| Text/filter mode | kliconFutureFilterList | Future |
| Regex | kliconFutureRegex | Future |
| Clear search | kliconFutureClearSearch | Future |
| Read element (tags) | kliconFutureTags | Future |
| Read view filters | kliconFutureRead | Future |
| Filter plus element | kliconFutureFilterFunnel | Future |
| Pick element | kliconFuturePointer | Future |
| Rectangle selection | kliconFutureRectSelect | Future |

The **Future** roles came from the retired Match Recall preview.

Message headings may use feedback symbols where applicable. Existing status
chips retain words and borders. Larger Browse/Reset/Copy/Open Folder actions
remain text-only. Icon artwork does not change a tool's classification or
operation. Compiled hosts package this same dictionary through their adapter.

Shared Message uses [Octagon Alert](https://lucide.dev/icons/octagon-alert) and
[Check Check](https://lucide.dev/icons/check-check) through its own error/success
roles. Since 2026-10-31 the error role also serves the compiled alert and the Startup Importer's blocking issues; Circle X is retired.
Information and Warning retain Info and Triangle Alert. Message severity symbols
render at 32 units (`klcIcon32`) in the severity color; Details uses 16-unit
[Right](https://lucide.dev/icons/chevron-right)/[Down](https://lucide.dev/icons/chevron-down)
chevrons for collapsed/expanded state. All 19 roles retain the existing pinned
source revision and license; the default presenter remains 16 units.

The Group role uses [Lucide Layers-2](https://lucide.dev/icons/layers-2), chosen
for the owner-requested shared-selector group dropdown on 2026-10-29. Its stack
of sheets distinguishes grouping from Search while using the same presenter
size, canvas and stroke. The [source SVG](https://github.com/lucide-icons/lucide/blob/be09619c1c1124ad09c19fc3e87ee3b939409bbd/icons/layers-2.svg)
comes from the existing pinned revision. It contains two paths, requires no
transform or renderer changes, and is covered by the retained Lucide ISC notice.
The original SVG keeps its upstream stroke attribute; generated WPF uses the
existing 2-unit token pen rather than that attribute.
