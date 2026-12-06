"""EM 624: exploratory analysis of reported U.S. facility emissions.

Run: python analysis.py
Inputs are resolved relative to this file, independent of the working directory.
"""

import argparse
from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # Save figures without requiring a desktop window.
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

ROOT = Path(__file__).resolve().parent
YEAR = 2021
UNIT_KEY = ["Facility_Id", "State", "Unit_Name", "Reporting_Year"]
UNIT_CO2 = "Unit_CO2_emissions_(non-biogenic)"
DIRECT_GHG = "2021_Total_reported_direct_emissions"
STATE_NAMES = (
    "Alabama|Alaska|Arizona|Arkansas|California|Colorado|Connecticut|Delaware|"
    "District of Columbia|Florida|Georgia|Hawaii|Idaho|Illinois|Indiana|Iowa|Kansas|"
    "Kentucky|Louisiana|Maine|Maryland|Massachusetts|Michigan|Minnesota|Mississippi|"
    "Missouri|Montana|Nebraska|Nevada|New Hampshire|New Jersey|New Mexico|New York|"
    "North Carolina|North Dakota|Ohio|Oklahoma|Oregon|Pennsylvania|Rhode Island|"
    "South Carolina|South Dakota|Tennessee|Texas|Utah|Vermont|Virginia|Washington|"
    "West Virginia|Wisconsin|Wyoming".split("|")
)
STATE_CODES = dict(zip(STATE_NAMES,
    "AL AK AZ AR CA CO CT DE DC FL GA HI ID IL IN IA KS KY LA ME MD MA MI MN MS MO "
    "MT NE NV NH NJ NM NY NC ND OH OK OR PA RI SC SD TN TX UT VT VA WA WV WI WY".split()
))
REGIONS = {1: "Northeast", 2: "Midwest", 3: "South", 4: "West"}


def clean_columns(frame):
    frame = frame.copy()
    frame.columns = frame.columns.str.strip().str.replace(" ", "_", regex=False)
    return frame


def require_unique(frame, keys, label):
    if frame[keys].isna().any().any():
        raise ValueError(f"{label}: missing identifier values in {keys}")
    if frame.duplicated(keys).any():
        raise ValueError(f"{label}: duplicate identifiers in {keys}")


def load_population(data_dir):
    # The supplied Census export includes county names encoded with Windows-1252.
    frame = pd.read_csv(data_dir / "2021 US Census Data.csv", encoding="cp1252")
    frame = frame.loc[frame["COUNTY"].eq(0),
                      ["STNAME", "REGION", "DIVISION", "POPESTIMATE2021"]].copy()
    frame["State"] = frame["STNAME"].map(STATE_CODES)
    if frame["State"].isna().any() or len(frame) != 51:
        raise ValueError("Expected the 50 states and District of Columbia.")
    frame = frame.rename(columns={"STNAME": "state_name", "REGION": "region_code",
                                  "DIVISION": "division_code", "POPESTIMATE2021": "population_2021"})
    frame["region"] = frame["region_code"].map(REGIONS)
    require_unique(frame, ["State"], "Population")
    return frame


def summarize_rates(frame):
    """Mean bundled-service rates, giving each utility one weight per state."""
    rates = ["comm_rate", "ind_rate", "res_rate"]
    frame = frame.loc[frame["service_type"].eq("Bundled")].copy()
    frame[rates] = frame[rates].apply(pd.to_numeric, errors="raise")
    # Repeated ZIP listings must not give a utility additional weight. A handful
    # of utility/state pairs have conflicting values; average distinct records.
    records = frame[["eiaid", "state"] + rates].drop_duplicates()
    utilities = records.groupby(["eiaid", "state"])[rates].mean().reset_index()
    result = utilities.groupby("state")[rates].mean()
    result["bundled_utility_count"] = utilities.groupby("state")["eiaid"].nunique()
    return result.rename_axis("State").reset_index().rename(columns={
        name: f"mean_bundled_{name}_2020" for name in rates
    })


def summarize_direct(frame):
    """Use observed 2021 values only; missing reports are never backfilled."""
    require_unique(frame, ["Facility_Id"], "Direct emitters")
    frame = frame.copy()
    frame[DIRECT_GHG] = pd.to_numeric(frame[DIRECT_GHG], errors="raise")
    grouped = frame.groupby("State")[DIRECT_GHG]
    return pd.DataFrame({
        "reported_direct_ghg_2021_mt_co2e": grouped.sum(min_count=1),
        "facilities_reporting_2021": grouped.count(),
        "facilities_without_2021_value": grouped.size() - grouped.count(),
    }).reset_index()


def attach_fuel_groups(units, fuels):
    """Attach one label per unit/year without duplicating its CO2 emissions."""
    require_unique(units, UNIT_KEY, "Unit data")
    fuels = fuels.copy()
    fuels["General_Fuel_Type"] = fuels["General_Fuel_Type"].astype("string").str.strip()
    categories = fuels.groupby(UNIT_KEY)["General_Fuel_Type"].agg(
        lambda values: sorted(set(values.dropna()))
    ).reset_index(name="categories")
    categories["fuel_group"] = categories["categories"].apply(
        lambda values: values[0] if len(values) == 1
        else ("Multiple fuel types" if len(values) > 1 else "Unknown")
    )
    result = units.merge(categories[UNIT_KEY + ["fuel_group"]],
                         on=UNIT_KEY, how="left", validate="one_to_one")
    result["fuel_group"] = result["fuel_group"].fillna("Unknown")
    if len(result) != len(units):
        raise ValueError("Fuel join changed the number of unit records.")
    return result


def save_figure(fig, folder, name):
    fig.tight_layout()
    fig.savefig(folder / name, dpi=160, bbox_inches="tight")
    plt.close(fig)


def make_figures(state, annual, fuel_summary, figures):
    sns.set_theme(style="whitegrid")
    top = state.nlargest(15, "reported_direct_ghg_2021_mt_co2e").sort_values(
        "reported_direct_ghg_2021_mt_co2e")
    fig, ax = plt.subplots(figsize=(10, 7))
    ax.barh(top["State"], top["reported_direct_ghg_2021_mt_co2e"] / 1e6, color="#247b87")
    ax.set(title="Top 15 states: reported direct GHG emissions (2021)",
           xlabel="Million metric tons CO₂e · Direct Emitters sheet", ylabel="")
    save_figure(fig, figures, "state_direct_emissions.png")

    fig, ax = plt.subplots(figsize=(10, 5))
    ax.plot(annual["year"], annual["unit_co2_mt"] / 1e9, marker="o", color="#247b87")
    ax.set(title="Reported unit non-biogenic CO₂ emissions, 2011–2021",
           xlabel="Reporting year", ylabel="Billion metric tons CO₂")
    ax.set_xticks(annual["year"])
    save_figure(fig, figures, "unit_emissions_over_time.png")

    fig, ax = plt.subplots(figsize=(10, 6))
    view = fuel_summary.sort_values("unit_co2_mt")
    ax.barh(view["fuel_group"], view["unit_co2_mt"] / 1e6, color="#c17c3a")
    ax.set(title="2021 unit CO₂ by reported fuel group",
           xlabel="Million metric tons CO₂ · each unit counted once", ylabel="")
    save_figure(fig, figures, "unit_emissions_by_fuel_group.png")

    columns = {"population_2021": "Population", "facilities_reporting_2021": "Facilities",
               "mean_bundled_comm_rate_2020": "Commercial rate",
               "mean_bundled_ind_rate_2020": "Industrial rate",
               "mean_bundled_res_rate_2020": "Residential rate",
               "reported_direct_ghg_2021_mt_co2e": "Direct GHG",
               "unit_co2_2021_mt": "Unit CO₂"}
    matrix = state[list(columns)].rename(columns=columns).corr()
    fig, ax = plt.subplots(figsize=(10, 8))
    sns.heatmap(matrix, annot=True, fmt=".2f", cmap="coolwarm", center=0,
                vmin=-1, vmax=1, square=True, ax=ax)
    ax.set_title("State-level Pearson correlations (pairwise available observations)")
    save_figure(fig, figures, "correlation_heatmap.png")

    regional = state.groupby("region")[["population_2021", "facilities_reporting_2021",
                                        "reported_direct_ghg_2021_mt_co2e"]].sum(min_count=1)
    fig, axes = plt.subplots(1, 3, figsize=(14, 5))
    for ax, column, label, scale in zip(axes, regional.columns,
            ["Population (millions)", "Reporting facilities", "Direct GHG (Mt CO₂e)"],
            [1e6, 1, 1e6]):
        (regional[column] / scale).plot.bar(ax=ax, color="#247b87", rot=45)
        ax.set(title=label, xlabel="")
    fig.suptitle("Regional summaries, 2021 · 50 states and DC")
    save_figure(fig, figures, "regional_summary.png")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", type=Path, default=ROOT / "data/raw")
    parser.add_argument("--output-dir", type=Path, default=ROOT / "outputs")
    args = parser.parse_args()
    tables, figures = args.output_dir / "tables", args.output_dir / "figures"
    tables.mkdir(parents=True, exist_ok=True)
    figures.mkdir(parents=True, exist_ok=True)

    print("Reading population, utility rates, and direct emissions...", flush=True)
    population = load_population(args.data_dir)
    rate_frames = [pd.read_csv(args.data_dir / filename) for filename in [
        "US Electric Company Rates IOU 2020.csv", "US Electric Company Rates non-IOU 2020.csv"]]
    rates = summarize_rates(pd.concat(rate_frames, ignore_index=True))
    direct = clean_columns(pd.read_excel(args.data_dir / "ghgp_data_by_year.xlsx",
                                        sheet_name="Direct Emitters", header=3, engine="openpyxl"))
    direct = direct[direct["State"].isin(STATE_CODES.values())].copy()
    direct_summary = summarize_direct(direct)

    print("Reading unit and fuel workbook (this may take a minute)...", flush=True)
    # Despite its .xlsx name, this supplied workbook is Excel binary format.
    workbook = args.data_dir / "Carbon emisions for various fuel types.xlsx"
    units = clean_columns(pd.read_excel(workbook, sheet_name="UNIT_DATA", header=6, engine="pyxlsb"))
    fuels = clean_columns(pd.read_excel(workbook, sheet_name="FUEL_DATA", header=5, engine="pyxlsb"))
    units = units[units["State"].isin(STATE_CODES.values()) & units["Reporting_Year"].between(2011, YEAR)].copy()
    units[UNIT_CO2] = pd.to_numeric(units[UNIT_CO2], errors="raise")
    if units[UNIT_CO2].lt(0).any() or units[UNIT_CO2].isna().any():
        raise ValueError("Expected nonnegative, numeric unit CO2 emissions.")
    units = attach_fuel_groups(units, fuels)
    current = units[units["Reporting_Year"].eq(YEAR)]
    unit_state = current.groupby("State")[UNIT_CO2].sum(min_count=1).rename("unit_co2_2021_mt").reset_index()
    annual = units.groupby("Reporting_Year").agg(
        unit_co2_mt=(UNIT_CO2, "sum"), reporting_facilities=("Facility_Id", "nunique"),
        reporting_unit_records=("Unit_Name", "size")).reset_index().rename(columns={"Reporting_Year": "year"})
    fuel_summary = current.groupby("fuel_group").agg(
        unit_co2_mt=(UNIT_CO2, "sum"), reporting_facilities=("Facility_Id", "nunique"),
        reporting_units=("Unit_Name", "size")).reset_index()
    fuel_summary["mean_co2_per_reporting_unit_mt"] = fuel_summary["unit_co2_mt"] / fuel_summary["reporting_units"]
    unit_types = current.groupby("Unit_Type", dropna=False).agg(
        unit_co2_mt=(UNIT_CO2, "sum"), reporting_units=("Unit_Name", "size"),
        reporting_facilities=("Facility_Id", "nunique")).reset_index()
    unit_types["mean_co2_per_reporting_unit_mt"] = unit_types["unit_co2_mt"] / unit_types["reporting_units"]
    state = population.merge(rates, on="State", how="left", validate="one_to_one")
    state = state.merge(direct_summary, on="State", how="left", validate="one_to_one")
    state = state.merge(unit_state, on="State", how="left", validate="one_to_one")
    state["reported_direct_ghg_per_capita_mt_co2e"] = state["reported_direct_ghg_2021_mt_co2e"] / state["population_2021"]
    state = state.sort_values("reported_direct_ghg_2021_mt_co2e", ascending=False)

    for name, frame in {"state_summary": state, "annual_unit_emissions": annual,
                        "fuel_group_summary_2021": fuel_summary, "unit_type_summary_2021": unit_types}.items():
        frame.to_csv(tables / f"{name}.csv", index=False)
    numeric = ["population_2021", "facilities_reporting_2021", "mean_bundled_comm_rate_2020",
               "mean_bundled_ind_rate_2020", "mean_bundled_res_rate_2020",
               "reported_direct_ghg_2021_mt_co2e", "unit_co2_2021_mt"]
    state[numeric].corr().to_csv(tables / "correlations.csv")
    available = state[numeric].notna().astype(int)
    (available.T @ available).to_csv(tables / "correlation_pair_counts.csv")
    make_figures(state, annual, fuel_summary, figures)
    print(f"Saved {len(state)} state/DC rows, six tables, and five figures to {args.output_dir}")
    print(state[["State", "reported_direct_ghg_2021_mt_co2e"]].head().to_string(index=False))


if __name__ == "__main__":
    main()
