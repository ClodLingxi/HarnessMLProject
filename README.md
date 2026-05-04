# Sais2026Energy

## Objective

Build a forecasting-and-decision pipeline for the SAIS 2026 energy market task:

- Forecast D+1 real-time node prices at 15-minute resolution (96 points/day).
- Produce storage charge/discharge actions under the competition constraints.
- Track local_test and final_output reproducibly with harness audit artifacts.

## Data Format

Use `numpy.ndarray` as the default in-memory data format for loaded data, features, targets, predictions, and metric inputs. Array shape is project-specific and must be documented; the template does not require all data to be 2D.

Source dataset is linked (not copied) at `data/raw/to_sais_new` and points to the source project directory.

`reports/data_profile.json` and `reports/data_profile.md` store standardized data statistics and local_test/final_output schema checks.

`docs/harness_digest/` stores the standard digest context between isolated steps.

`final_output` writes a canonical harness audit output (`reports/final_output.json`) and may additionally write one or more project-specific submission artifacts under `reports/submissions/`.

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
uv run --project . --directory . python scripts/record_online_score.py --artifact <project-defined-submission-artifact> --metric <metric> --score <score>
uv run --project . --directory . python -m unittest discover tests
```
