"""Small checks for the aggregation mistakes that could change conclusions."""

import unittest

import pandas as pd

from analysis import (DIRECT_GHG, STATE_CODES, UNIT_CO2, attach_fuel_groups,
                      load_population, ROOT, summarize_direct, summarize_rates)


class AnalysisTests(unittest.TestCase):
    def test_multiple_fuel_rows_do_not_duplicate_unit_emissions(self):
        units = pd.DataFrame({"Facility_Id": [1, 2], "State": ["TX", "TX"],
                              "Unit_Name": ["A", "B"], "Reporting_Year": [2021, 2021],
                              UNIT_CO2: [100., 50.]})
        fuels = pd.DataFrame({"Facility_Id": [1, 1, 1, 2], "State": ["TX"] * 4,
                              "Unit_Name": ["A", "A", "A", "B"],
                              "Reporting_Year": [2021] * 4,
                              "General_Fuel_Type": ["Coal", "Natural Gas", "Coal", "Natural Gas "]})
        result = attach_fuel_groups(units, fuels)
        self.assertEqual(len(result), 2)
        self.assertEqual(result[UNIT_CO2].sum(), 150)
        self.assertEqual(result["fuel_group"].tolist(), ["Multiple fuel types", "Natural Gas"])

    def test_duplicate_unit_identifiers_are_rejected(self):
        units = pd.DataFrame({"Facility_Id": [1, 1], "State": ["TX", "TX"],
                              "Unit_Name": ["A", "A"], "Reporting_Year": [2021, 2021]})
        fuels = units.assign(General_Fuel_Type="Coal")
        with self.assertRaisesRegex(ValueError, "duplicate"):
            attach_fuel_groups(units, fuels)

    def test_missing_direct_emissions_stay_missing_and_counts_use_reporting_year(self):
        frame = pd.DataFrame({"Facility_Id": [1, 2, 3], "State": ["TX", "TX", "VT"],
                              DIRECT_GHG: [100., None, None]})
        result = summarize_direct(frame).set_index("State")
        self.assertEqual(result.loc["TX", "facilities_reporting_2021"], 1)
        self.assertEqual(result.loc["TX", "facilities_without_2021_value"], 1)
        self.assertEqual(result.loc["TX", "reported_direct_ghg_2021_mt_co2e"], 100)
        self.assertTrue(pd.isna(result.loc["VT", "reported_direct_ghg_2021_mt_co2e"]))

    def test_zip_repetition_does_not_weight_rates(self):
        frame = pd.DataFrame({"eiaid": [1, 1, 1, 2, 3], "state": ["TX"] * 5,
                              "service_type": ["Bundled"] * 4 + ["Delivery"],
                              "comm_rate": [.1, .1, .1, .3, .9],
                              "ind_rate": [.1, .1, .1, .3, .9],
                              "res_rate": [.1, .1, .1, .3, .9]})
        result = summarize_rates(frame).iloc[0]
        self.assertAlmostEqual(result["mean_bundled_res_rate_2020"], .2)
        self.assertEqual(result["bundled_utility_count"], 2)

    def test_conflicting_rates_are_averaged_within_utility_first(self):
        frame = pd.DataFrame({"eiaid": [1, 1, 1, 2], "state": ["TX"] * 4,
                              "service_type": ["Bundled"] * 4,
                              "comm_rate": [.1, .3, .3, .4],
                              "ind_rate": [.1, .3, .3, .4],
                              "res_rate": [.1, .3, .3, .4]})
        self.assertAlmostEqual(summarize_rates(frame).iloc[0]["mean_bundled_res_rate_2020"], .3)

    def test_population_covers_50_states_and_dc(self):
        result = load_population(ROOT / "data/raw")
        self.assertEqual(len(STATE_CODES), 51)
        self.assertEqual(len(result), 51)
        self.assertEqual(result["State"].nunique(), 51)
        self.assertEqual(result.loc[result["State"].eq("DC"), "state_name"].iloc[0],
                         "District of Columbia")
        self.assertTrue(result["population_2021"].gt(0).all())


if __name__ == "__main__":
    unittest.main()
