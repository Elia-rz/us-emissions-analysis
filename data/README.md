# Data notes

Files in `raw/` are byte-for-byte copies of the supplied project inputs. No downloads are needed to run the analysis.

| File | Content and reading method |
| --- | --- |
| `2021 US Census Data.csv` | 3,194 state/county records; read with Windows-1252 encoding; retain `COUNTY == 0` for 51 state/DC rows |
| `US Electric Company Rates IOU 2020.csv` | 52,177 ZIP/utility listings for investor-owned utilities |
| `US Electric Company Rates non-IOU 2020.csv` | 28,027 ZIP/utility listings for other utilities |
| `ghgp_data_by_year.xlsx` | Read `Direct Emitters`, with headers on Excel row 4, using `openpyxl`; 8,546 facility rows across the supplied geography |
| `Carbon emisions for various fuel types.xlsx` | Actually an Excel binary workbook, despite its extension; use `pyxlsb`; `UNIT_DATA` headers are on row 7 and `FUEL_DATA` headers on row 6 |

The binary workbook contains 229,853 unit-year records and 276,960 fuel records across all supplied years and geographies. It includes 2010 records even though its introductory note says 2011–2021. This analysis deliberately selects 2011–2021, the historical period used for this project, and excludes territories for consistent comparison with Census state totals. The workbooks state that the underlying data were reported to EPA as of August 12, 2022.

## Measures

| Output | Definition |
| --- | --- |
| `population_2021` | State Census population estimate, people |
| `reported_direct_ghg_2021_mt_co2e` | Sum of numeric observed 2021 values in the Direct Emitters sheet, metric tons CO₂e |
| `facilities_reporting_2021` | Unique facilities with an observed numeric 2021 direct-emission value; observed zeros count as reports |
| `facilities_without_2021_value` | Facilities in that sheet without a 2021 value; this does not imply zero emissions or a reporting violation |
| `unit_co2_2021_mt` | Sum of 2021 non-biogenic CO₂ in the unit sheet, metric tons CO₂ |
| `reported_direct_ghg_per_capita_mt_co2e` | Covered facility direct GHG divided by the state's population; not a full personal carbon footprint |
| `mean_bundled_*_rate_2020` | Unweighted mean across utility/state records for bundled service, in the supplied rate scale (dollars/kWh); separate commercial, industrial, and residential columns |
| `bundled_utility_count` | Unique utility IDs contributing bundled-service rows in the state |
| `unit_co2_mt` | Non-biogenic CO₂ summed across the relevant units and period |
| `mean_co2_per_reporting_unit_mt` | Group unit CO₂ total divided by the number of unique unit records in 2021 |
| `reporting_facilities` | Unique `Facility_Id` values within a year, fuel group, or unit-type group |

### Rate processing

The rate catalog states that rates belong to utilities, with likely ZIP codes attached. Keeping every ZIP listing would weight utilities by how often they appear. The revised script retains bundled service, drops repeated identical utility/state/rate records, averages any remaining distinct rate records within each utility/state pair, and then averages utilities within each state. It combines both ownership classes directly rather than giving the two ownership classes equal weight. Delivery-only and energy-only records are excluded. Zero values are retained as supplied; their meaning has not been established and is a limitation of the rate correlations. Some states may have no bundled-service rate in a source class or in the combined table.

### Unit and fuel processing

A unit-year is identified by `Facility_Id`, `State`, `Unit_Name`, and `Reporting_Year`. The supplied unit data are unique on that key. The fuel data can have several entries on the same key. After trimming whitespace in general fuel labels, the script attaches a single category when a unit reports one general fuel type, or `Multiple fuel types` when it reports more than one. Units without a usable match are `Unknown`. The join is validated as one-to-one.

The fuel-group table describes emissions from units assigned to those groups. It does **not** allocate a multi-fuel unit's CO₂ to individual fuels. Distinct general labels count as separate types; the grouping is not based on individual specific-fuel records. A single facility can contribute units to several groups.

### Missingness and comparisons

No previous-year values are substituted into the 2021 direct-emission column. All-missing state sums remain missing. The state summary starts from all 51 Census rows and retains them when a rate or emissions source is unavailable. The correlation table uses pairwise available observations, with sample sizes recorded in `correlation_pair_counts.csv`.

The facility GHG and unit CO₂ tables overlap in coverage but measure different quantities. Do not add them together or interpret their difference as an estimate of omitted emissions.

## Provenance

The sources are identified in the original report and linked in the main README. Original download dates and the exact archived EPA download URLs were not supplied. The included workbook snapshots, rather than the current content of a source landing page, define this project's inputs. Their hashes are listed in `raw/SHA256SUMS.txt`.
