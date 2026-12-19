# Steel Weight Breakdown

| Field | Value |
| --- | --- |
| Tool ID | `devsandbox.steel-weight-breakdown` |
| Path aliases | `KL&A Tools_dev.tab/05 DevSandbox.panel/Prototype.pulldown/Steel Weight Breakdown.pushbutton`; `KL&A Tools.tab/05 DevSandbox.panel/Prototype.pulldown/Steel Weight Breakdown.pushbutton` |
| Version inputs | `KL&A Tools_dev.tab/05 DevSandbox.panel/Prototype.pulldown/Steel Weight Breakdown.pushbutton/bundle.yaml`; `KL&A Tools_dev.tab/05 DevSandbox.panel/Prototype.pulldown/Steel Weight Breakdown.pushbutton/script.py`; `lib/steel_weight/takeoff.py` |
| Tool version | `v0.0` |
| Status/origin | Unreleased KL&A DevSandbox prototype |

## Workflow

Open a Revit project and choose **KL&A Tools_dev → DevSandbox → Prototypes →
Steel Weight Breakdown**. Pick a destination and open the CSV in Excel.
Each row shows the group, Revit type size, model instance count, known total
length in feet, known total weight in US short tons, missing quantity counts,
and the basis for the reported weight. A short ton is 2,000 pounds.

## Model scope and quantities

- The command reads structural steel framing and column family instances in the
  host document. It includes the main model and primary design options across
  project phases. Links, braces, purlins, and secondary options are outside its scope.
- Framing uses Revit's Girder and Joist structural usage. A joist girder name
  qualifies as a girder. Framing with Automatic, Undefined, or Other usage can
  qualify by its girder or joist name. Remaining ambiguous framing appears in
  `Review - unclassified framing` for review.
- Length uses Revit cut length, instance length, location curve length, or
  vertical column constraints in that order, as available. Instance counts
  include members with missing length or weight.
- Weight uses measured length times nominal weight per foot from the Revit
  instance or type. A dimensioned family linear-weight parameter can supply a
  fallback, followed by the weight suffix of a US customary AISC W designation.
  Missing weights remain visible in the missing-quantity column. A numeric
  quantity with a missing count is a partial total. An entirely unavailable
  quantity is blank. Open-web joist weights depend on available family weight data.
- The command reads the model and writes the chosen CSV. Cancelling at the
  save dialog leaves files untouched.

## Validation

Revit 2024+ is the design target. A mocked run passed the command-to-CSV
workflow, including classification, partial totals, and file replacement.
Live acceptance is pending with the active Revit connector unavailable.

## Tool version history

| Version | Main delivery | Date | Meaningful change | Git evidence |
| --- | --- | --- | --- | --- |
| `v0.0` | Unreleased | 12.18.2026 | Add a steel weight breakdown CSV by member group and size. | Pending first development commit. |
