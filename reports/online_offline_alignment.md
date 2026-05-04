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

## Agent C Audit Addendum

- Agent C approval: `true`.
- Latest final_output generation is fresh per `reports/harness_final_output_generation.json`; Harness found required reports present and newer than candidate changes.
- Latest manifest/history record is `2026-05-04T18:19:44Z` and links the current canonical JSON plus `reports/submissions/output.csv`.
- Submission artifact schema and dispatch constraints were rechecked: 5664 rows, `59 x 96` days, columns `times`, `实时价格`, `power`, allowed power values exactly `{-1000, 0, 1000}`, and zero invalid dispatch days.
- Leakage check found no online score files and no evidence that Agent A used concrete local/online feedback for model or artifact selection.
- Non-blocking follow-ups: remove project-facing redaction placeholders, make missing-value fill fold-local, and add a final_output/local_test freshness guard.
