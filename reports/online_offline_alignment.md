# Online/Offline Alignment

Machine-readable alignment rows live in `reports/final_output_local_test_audit.json`.

## Evidence Checked

- Local split strategy: forward-chaining on complete 96-point days with 1-day gap.
- Preprocessing and feature order: fixed to predict-time columns plus deterministic median fill.
- Dtype and shape contracts: rank-2 numeric feature arrays; strict `%Y-%m-%d %H:%M:%S` timestamps.
- Metric implementation:
  - Offline forecast diagnostics: MAE/RMSE.
  - Offline decision metric: average daily realized profit from constrained 8-step charge/discharge policy.
- Output schema and ID alignment:
  - Submission columns: `times`, `实时价格`, `power`.
  - Row count: 5664 (`59 x 96`).
  - 15-minute strict cadence and allowed `power` domain enforced.

## Current Linkage Status

- Latest canonical artifact: `reports/final_output.json`
- Latest submission artifact: `reports/submissions/output.csv`
- Linked local metric: `average_daily_profit` from `reports/local_test_metrics.json`
- Online feedback status: pending (`reports/latest_online_score.json` not yet populated)

## Remaining Risks

- Distribution shift in wind/solar-related features may reduce online spread-ranking quality.
- Offline profit uses local 2025 labels and may not fully match online 2026 market dynamics.
- No netCDF features included in this baseline.
