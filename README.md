# Sais2026Energy

## Objective

Build a forecasting-and-decision pipeline for the SAIS <score-redacted> energy market task:

- Forecast D+1 real-time node prices at 15-minute resolution <score-redacted> points/day).
- Produce storage charge/discharge actions under the competition constraints.
[HARNESS_REDACTED_FOR_AGENT_A]

Official decision scoring is daily `Profit = sum_{t=0}^{95} P_t * E_t`;
the final score is the average daily Profit over test days. The 15-minute
cadence defines the 96 daily rows and 8-consecutive-row operation length only;
no 0.25 hour conversion is applied to Profit.

## Data Format

Use `numpy.ndarray` as the default in-memory data format for loaded data, features, targets, predictions, and metric inputs. Array shape is project-specific and must be documented; the template does not require all data to be 2D.

Source dataset is linked (not copied) at `data/raw/to_sais_new` and points to the source project directory.

`reports/data_profile.json` and `reports/data_profile.md` store standardized data statistics and local_test/final_output schema checks.

`docs/harness_digest/` stores the standard digest context between isolated steps.

[HARNESS_REDACTED_FOR_AGENT_A]

## Default Stack

- Machine learning framework: `torch`
- Hyperparameter tuning framework: `optuna`
- Logging system: `swanlab`
- Configuration management framework: `hydra-core`

## Standard Commands

```bash
uv run --project . --directory . python scripts/prepare_data.py
uv run --project . --directory . python scripts/local_test.py
uv run --project . --directory . python scripts/final_output.py
[HARNESS_REDACTED_FOR_AGENT_A]
uv run --project . --directory . python -m unittest discover tests
```
