# Verification record

- Interpreter: Python 3.12.16.
- Dependencies: exact versions in `requirements.txt`.
- `python analysis.py` completed with all five supplied inputs.
- `python -m unittest discover -s tests -v`: six tests passed.
- Outputs: 51 state/DC rows, six CSV tables, five PNG figures.
- All seven correlation variables have observations for all 51 state/DC rows in this run.
- Annual 2021 unit emissions reconcile to the sums of state, fuel-group, and unit-type emissions.
- Original script, PDF report, and raw inputs retain the supplied bytes.
- Figures and README image references were inspected before packaging.

The full analysis was tested in the existing Python 3.12 environment using the recorded versions. A separate clean-environment installation was not tested. This record verifies execution and internal aggregation checks, not an external audit of the reporting data or the original report's policy interpretations.
