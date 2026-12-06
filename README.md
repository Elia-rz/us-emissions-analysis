# U.S. Facility Emissions: An Exploratory Data Analysis

**Elia Rezaeian · EM 624: Data Exploration and Informatics for Engineering Management · Stevens Institute of Technology**

How do reported facility emissions vary across U.S. states, and how do those patterns relate to population, electricity rates, and fuel use?

This course project combines Census population estimates, electricity-rate records, and EPA reporting data using Python. It demonstrates data cleaning, aggregation, joins, descriptive statistics, and visualization. The analysis is exploratory; it does not train a predictive model or identify causal effects.

![Reported direct greenhouse gas emissions by state](outputs/figures/state_direct_emissions.png)

## What the project does

- Builds a 2021 summary for all 50 states and the District of Columbia.
- Compares population, reporting-facility counts, and reported direct greenhouse gas emissions.
- Examines unit-level non-biogenic CO₂ emissions over 2011–2021.
- Summarizes 2021 unit emissions by unit type and reported fuel group.
- Explores state-level correlations, including 2020 electricity rates.
- Saves six CSV tables and five charts for inspection and reuse.

## Run it

Use **Python 3.10 or newer**. The supplied environment was tested with Python 3.12; dependency versions are recorded in `requirements.txt`.

Download or clone this repository, open a terminal in its folder, and run:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python analysis.py
```

On Windows, replace the activation command with `.venv\Scripts\activate`.

All five input data files are included. Reading the binary Excel workbook may take a minute or longer. Figures are saved to disk; no plotting window is required. Input paths are resolved relative to the script, so it also runs from another working directory.

Optional custom folders:

```bash
python analysis.py --data-dir /path/to/data --output-dir /path/to/results
```

Run the small aggregation checks:

```bash
python -m unittest discover -s tests -v
```

## Repository contents

| Path | Contents |
| --- | --- |
| `analysis.py` | Runnable analysis with named functions and validated joins |
| `requirements.txt` | Versions used for the verified run |
| `data/raw/` | Five supplied data files, unchanged |
| `data/README.md` | Data sources, file formats, units, and calculation definitions |
| `outputs/figures/` | Five generated PNG charts |
| `outputs/tables/` | State, year, fuel-group, unit-type, correlation, and sample-size tables |
| `original/Final_Project_last_version.py` | Original course script, unchanged |
| `docs/Final_Project_Report.pdf` | Original course report, unchanged |
| `docs/CODE_REVIEW.md` | Assessment of the original script and suggested learning priorities |
| `docs/GITHUB_UPLOAD.md` | Simple instructions for publishing the folder on GitHub |
| `tests/` | Checks for join duplication, rates, missing values, and state coverage |

## Figures and outputs

![Reported unit emissions over time](outputs/figures/unit_emissions_over_time.png)

![State-level correlation matrix](outputs/figures/correlation_heatmap.png)

Open `outputs/tables/state_summary.csv` for the complete state-level results. Additional tables provide the annual unit totals, 2021 fuel and unit-type summaries, correlations, and the number of state observations behind each correlation.

## Selected results from the revised run

| Observation | Result |
| --- | --- |
| Highest covered direct GHG total in 2021 | Texas, approximately 372.7 million metric tons CO₂e |
| Covered direct-emitting facilities with 2021 values, 50 states and DC | 6,455 |
| Reported unit non-biogenic CO₂ in 2011 versus 2021 | Approximately 2.710 versus 2.076 billion metric tons; 23.4% lower at the endpoint |
| Population versus reported direct GHG, across 51 states/DC | Pearson r ≈ 0.63 |
| Reporting-facility count versus reported direct GHG | Pearson r ≈ 0.95 |

Annual unit totals do not decline every year: the supplied series increases from 2020 to 2021. The endpoint comparison is descriptive and reflects the available reporting population in each year.

## How to interpret the analysis

**The facility and unit measures have different scopes.** Direct-emitter totals are greenhouse gases in metric tons of CO₂ equivalent. Unit totals are non-biogenic CO₂ from the supplied combustion-unit data. These are separate measures and must not be added together.

**The revised version changes several calculations from the course submission:**

- Reads the supplied workbooks directly instead of requiring three missing CSV exports.
- Uses observed 2021 direct-emission values; missing 2021 values remain missing rather than borrowing from older years.
- Counts facilities with an observed 2021 value, rather than counting every facility ever present in the workbook.
- Assigns each unit-year one fuel-group label. Units reporting several general fuel types form a separate group, preserving the unit emissions total.
- Uses 2021 fuel/unit summaries for comparison with 2021 population. Historical unit totals are calculated separately.
- Computes electricity-rate means from bundled-service utility records without weighting utilities by repeated ZIP listings.
- Retains every state and DC using validated left joins; missing data remain visible.

The original report describes the original calculations. Its figures and conclusions are preserved as coursework and are **not an exact description of the revised outputs**. In particular, the fuel rankings, facility averages, and claim that renewable fuel use is confined to three facilities should not be treated as validated findings. Fuel-type CO₂ shares cannot be recovered by copying a multi-fuel unit's entire emissions to each fuel.

## Limitations

- These data describe covered reporting facilities and units, rather than the complete U.S. greenhouse gas inventory.
- Only the `Direct Emitters` sheet is used for facility-level totals; other GHGRP workbook categories are outside this analysis.
- Historical totals use available reports in each year. Coverage and reporting populations can change; this is not a fixed-facility panel.
- Electricity rates are from 2020; population and state emission comparisons are from 2021.
- Rates are descriptive, unweighted utility averages, not statewide customer bills or sales-weighted prices. Source zeros are retained and warrant sensitivity analysis.
- Correlations use pairwise available state observations and do not establish causation. Population totals are not population density.
- A facility may have several units or appear in several fuel groups. Group facility counts should not be summed to obtain a national unique-facility count.
- The source's non-biogenic fuel classification is not a complete survey of renewable energy use. Biomass and other categories need context before drawing energy-policy conclusions.

## Data sources and attribution

The course report identifies the following sources. The supplied snapshots are included for reproducibility; they have not been replaced with newer downloads.

- [U.S. Census Bureau: 2020–2021 county population estimates](https://www2.census.gov/programs-surveys/popest/datasets/2020-2021/counties/totals/)
- [U.S. electric utility companies and rates, 2020: Data.gov catalog](https://catalog.data.gov/dataset/u-s-electric-utility-companies-and-rates-look-up-by-zipcode-2020)
- [EPA Greenhouse Gas Reporting Program datasets](https://www.epa.gov/ghgreporting/data-sets)

The electricity-rate catalog identifies NREL as the compiler and lists a [CC BY 4.0 license](https://creativecommons.org/licenses/by/4.0/). Source data remain subject to their providers' terms and attribution. No separate license for the project's code or report is assigned by this repository.

## Project history

The original script and report were created for EM 624. The main analysis was subsequently revised for reproducibility, clearer measurement definitions, and safer aggregation. The original submission remains available alongside the revised version for comparison.
