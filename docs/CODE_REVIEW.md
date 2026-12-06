# Review of the original EM 624 Python script

## Overall assessment

This is a solid exploratory course project. You demonstrate practical pandas skills: cleaning columns, grouping and aggregating data, combining sources, building pivot tables, and producing several kinds of charts. The workflow connects a meaningful research question with real public data.

Based on this script alone, I would describe the pandas work as **early-intermediate data analysis**, with code organization and reproducibility still developing. That is an assessment of this artifact, not a judgment of your overall programming ability. The original needs methodological corrections before its numerical results should be presented as dependable portfolio findings.

## What you did well

| Strength | Evidence in the original |
| --- | --- |
| Combined multiple sources | Population, utility rates, facility GHG, and unit/fuel records |
| Worked at different aggregation levels | State, region/division, year, fuel category, and unit type |
| Used appropriate exploratory tools | `groupby`, `agg`, `merge`, `pivot_table`, and a correlation matrix |
| Communicated results visually | Bar charts, a historical line chart, and a heatmap |
| Kept a recognizable workflow | Loading → preprocessing → aggregation → analysis |

## Issues that matter most

### 1. The supplied original cannot run as-is

It expects `GHGP.csv`, `Emissions_by_fueltype.csv`, and `Fuel_Type.csv`, which were not supplied. The corresponding information is available in the two provided workbooks. It also assumes the terminal's current working directory contains all files. Finally, reading the supplied Census CSV as UTF-8 raises a decoding error because of accented county names.

The revised script reads the actual inputs, handles the Census encoding, specifies workbook header rows, and resolves default paths relative to the script. The fuel workbook is binary Excel internally even though its name ends in `.xlsx`; `pyxlsb` is required.

### 2. The fuel join repeats unit emissions

The original aggregates unit CO₂ and then joins it to fuel records. One unit can have several fuel records, so a join can repeat the same unit's full emissions several times.

In the supplied workbook, there are **229,853 unit-year rows**, **276,960 fuel rows**, and **47,107 fuel rows beyond the first row per unit-year key**. Applying the original join keys to these workbook tables produces a unit CO₂ sum about **51.8% higher** than the unjoined unit total. This comparison covers all supplied years and geographies; it does not establish that any missing CSV export had identical contents.

The revised script attaches one fuel label per unit-year and labels multi-category units `Multiple fuel types`. Its fuel-group emissions sum back to the original unit total. This avoids assigning a unit's total to every fuel it lists.

### 3. Row counts are labeled as facility counts

`groupby(...).agg({'State': 'count'})` counts records. After the fuel join, one facility can contribute multiple units, fuels, and years. Dividing by this count does not give emissions per facility.

Use `Facility_Id.nunique()` for distinct facilities. Define the year and the denominator before computing an average. The revised 2021 unit summaries distinguish unique facilities from unit counts and calculate mean emissions per unit. Counts of facilities across fuel groups can overlap.

### 4. Missing 2021 values are replaced without recording the substitution

The original applies backward filling across whole rows. In this workbook, that can substitute an earlier year's emissions into the 2021 field. In the complete Direct Emitters sheet, **2,065 of 8,546 facilities** have no 2021 value. Older reports may refer to a different operating period; missing does not mean zero and does not automatically justify using the latest available value.

The revised script uses observed 2021 reports and exports the number of facilities without a 2021 value. If imputation is studied later, make it a separate sensitivity analysis and record the substituted year.

### 5. Electricity-rate averages need a stated weighting rule

The raw tables repeat utility rates across ZIP listings. Taking a state mean over every row gives extra weight to utilities with more listings. Averaging the IOU and non-IOU means then gives the two ownership classes equal weight regardless of utility count, and yields missing values where either class is absent. Different service types also describe different parts of electric service.

The revised analysis uses bundled service, removes repeated ZIP rate records, averages distinct rate records within a utility/state pair, and then gives each utility equal weight. This remains a descriptive average, not a sales- or customer-weighted statewide price. Zero rates are retained and remain a limitation.

### 6. Some comparisons mix periods or remove states silently

The original combines 2021 population and facility data with 2020 rates and unit emissions pooled over multiple years. Its default inner joins can remove states without an audit. It also assigns `DOC` to the District of Columbia instead of `DC`.

The revision uses 2021 state/unit comparisons, labels the 2020 rate vintage, analyzes historical totals separately, and retains all 51 state/DC rows with validated left joins.

### 7. Some report interpretations exceed what the data establish

The report refers to population density, but the script uses population counts and contains no area measurement. Correlation cannot establish that population or policy causes emissions changes. The fuel classification and the three matching biomass/byproduct records do not establish that renewable fuel is used in only three facilities nationally. The historical series also changes in reporting coverage, so it should not be interpreted as a controlled estimate of policy success.

The revised documentation distinguishes covered facility GHG from unit non-biogenic CO₂, avoids causal claims, and states the limits of the data.

## Learning priorities

| Priority | Practice using this project | Why it matters |
| --- | --- | --- |
| 1 | Before each merge, write down what one row represents and whether keys are unique | Prevents duplicated totals and wrong denominators |
| 2 | Compare row counts, unique IDs, and total emissions before and after a join | Makes numerical errors visible immediately |
| 3 | Put one task in each named function | Makes loading, cleaning, summarizing, and plotting easier to understand |
| 4 | Use `pathlib`, a dependency file, and a main entry point | Lets another person run your work |
| 5 | State units, years, missing-value rules, and weighting rules | Makes results interpretable and reproducible |
| 6 | Save tables and charts and explain their limits | Turns a script into a reviewable portfolio project |

You do not need JSON files, configuration frameworks, classes, or a large package structure for this project. The optional command-line folder arguments are enough. A good next exercise is to trace one state through each processing function, then manually confirm a few facility/unit totals against the source workbook.

## Changes provided

The original script and PDF are preserved unchanged. The top-level `analysis.py` contains the revised runnable version. The README distinguishes the course submission from the revised analysis so that readers can see exactly what the project now supports. No machine-learning results or additional accomplishments have been added.

## Verification

The revised script completed on all five supplied datasets with Python 3.12. It generated 51 state/DC rows, six CSV tables, and five charts. Six focused checks passed, covering multi-fuel duplication, duplicate unit identifiers, missing direct reports, repeated ZIP rates, conflicting utility rates, and population coverage. Output totals were also reconciled across the annual, state, fuel-group, and unit-type tables.
