# Steel Weight Breakdown

| Field | Value |
| --- | --- |
| Tool ID | `devsandbox.steel-weight-breakdown` |
| Path aliases | `KL&A Tools_dev.tab/05 DevSandbox.panel/Prototype.pulldown/Steel Weight Breakdown.pushbutton`; `KL&A Tools.tab/05 DevSandbox.panel/Prototype.pulldown/Steel Weight Breakdown.pushbutton` |
| Version inputs | `KL&A Tools_dev.tab/05 DevSandbox.panel/Prototype.pulldown/Steel Weight Breakdown.pushbutton/bundle.yaml`; `KL&A Tools_dev.tab/05 DevSandbox.panel/Prototype.pulldown/Steel Weight Breakdown.pushbutton/script.py`; `lib/steel_weight/takeoff.py`; `lib/steel_weight/drafting.py` |
| Tool version | `v0.0` |
| Status/origin | Unreleased KL&A DevSandbox prototype |

## Workflow

Open a Revit project and choose **KL&A Tools_dev → DevSandbox → Prototypes →
Steel Weight Breakdown**. Find the three views prefixed **Steel Weight
Breakdown** in the Project Browser. Each table has a row per
size, a count, and a length rounded to whole feet. Girders and columns also
show weight in US short tons rounded to one decimal place. Each table ends
with a total row calculated from the unrounded values.

After the views update, choose one folder for two optional CSVs.
`Steel Weight Breakdown - Beams.csv` contains the Girders table data.
`Steel Weight Breakdown - Columns.csv` contains the Columns table data.
Each file has size rows, counts, and a group total. Numeric values retain
three decimal places for feet and four for US short tons. Separate columns
count members with missing quantities, and cells with no available quantity
are blank. The command prompts before replacing existing exports. Cancelling
the export keeps the updated views.

The tables use editable Revit text and detail lines styled after
`051200-TD16-TYP HSS COL SPLICE`. Projects without its KL&A styles use their
default annotation styles. Run the command again to refresh the three tables.
Refresh uses the existing drafting views and their sheet viewports. It updates
managed table annotations and recognizes the original Omaha table layout for
its first refresh. A conflicting view name or an unrecognized table stops
the update so the existing content can be reviewed.

## Model scope and quantities

- The command reads structural steel framing and column family instances in the
  host document. It includes the main model and primary design options across
  project phases. Links, braces, purlins, and secondary options are outside its scope.
- Framing uses Revit's Girder and Joist structural usage. A joist girder name
  qualifies as a girder. Framing with Automatic, Undefined, or Other usage can
  qualify by its girder or joist name. The completion message reports
  unclassified members outside the three tables.
- Length uses Revit cut length, instance length, location curve length, or
  vertical column constraints in that order, as available. Instance counts
  include members with missing length or weight.
- Girder and column weight uses measured length times nominal weight per foot
  from the Revit instance or type. Fallbacks include a dimensioned family
  linear-weight parameter and the suffix of a US customary AISC W designation.
  The `2L5x5x3/8` fallback uses a
  [published nominal weight of 24.6 lb/ft](https://tools.huntingtonsteel.com/steel-beam-size-chart/2l5x5x3-8x3-8/).
- An asterisk in a quantity cell marks a partial total. A dash marks a
  quantity with no available data. Empty groups show zero totals.
- The three tables are updated in one Revit transaction.

## Validation

Revit 2024+ is the design target. For manual acceptance, run the button in
Omaha Hotel and verify the three existing views still occupy their sheet
viewports. Check row counts, rounded totals, and the joist table's three
columns. Run it again to verify the tables refresh without duplication.
Save both CSVs and compare each file's rows and total to its drafting table
at the respective display precision.

## Tool version history

| Version | Main delivery | Date | Meaningful change | Git evidence |
| --- | --- | --- | --- | --- |
| `v0.0` | Unreleased | 12.21.2026 | Create and refresh drafting tables by member group and size, with separate optional Beams and Columns CSVs. | `9cd181f` drafting output; CSV update pending development commit. |
