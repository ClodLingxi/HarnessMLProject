# Agent B Memory

Purpose: compact project-local memory for evaluation protocols, calculation tricks, diagnostics, and offline-proxy lessons.

## 2026-05-04T18:22:29Z 20260504T181317Z_iterate_project_Sais2026Energy

Goal: Align the project with the official
  competition scoring rule: daily Profit = sum_{t=0}^{95} P_t * E_t, and final Score = average daily Profit over test days. Do not apply any 15-minute hour
  conversion factor to Profit. The 15-minute resolution defines only 96 points per day and the 8-consecutive-point operation length. Preserve the official
  dispatch constraints: E_t in {-1000, 0, 1000}; at most one complete charge operation and one complete discharge operation per day; each operation is exactly 8
  consecutive points; if charging is used, the corresponding discharge must also occur on the same day after charging; no operation is allowed. Update code,
  tests, docs, local_test metrics, oracle metrics, final_output audit linkage, and submission validation to match this rule.

Evaluation and calculation notes:
# Agent B Evaluation

Agent B inspected `git diff -- .`, read the workspace memory snapshot, ran the unit suite, ran `local_test`, reran `final_output`, and checked the generated submission CSV plus final-output audit linkage.

## Runtime Results

- `UV_CACHE_DIR=.uv-cache uv run --project . --directory . python -m unittest discover tests`: passed, 10 tests.
- `UV_CACHE_DIR=.uv-cache uv run --project . --directory . python scripts/local_test.py`: passed.
- `UV_CACHE_DIR=.uv-cache uv run --project . --directory . python scripts/final_output.py`: passed after `local_test` completed.
- The default uv cache path was read-only in this sandbox; setting `UV_CACHE_DIR=.uv-cache` was required.

## Local Metrics

The current local decision metric is aligned with the official rule: daily `sum(P_t * E_t)` and final average daily Profit, with no 0.25 hour factor.

- Average daily Profit: `6701.650764915474`
- Daily Profit distribution over 90 validation days: min `-12601.374237563015`, p25 `3249.8478089165847`, median `7166.168653215596`, p75 `9907.05344665516`, max `22481.78059746891`
- Oracle average daily Profit: `10755.665633204617`
- Local/oracle capture ratio: `0.6230809875891185`
- Price forecast MAE/RMSE: `0.5160276935804805` / `0.731624968489959`
- Rolling-origin folds: 3 folds, each with 30 validation days and a 1-day train/validation gap.

## Final Output

`final_output` produced both required layers:

- Canonical audit JSON: `reports/final_output.json`
- Project submission CSV: `reports/submissions/output.csv`
- Final-output manifest: `reports/final_output_manifest.json`
- Local-test linkage audit: `reports/final_output_local_test_audit.json`

The CSV has columns `times`, `实时价格`, `power`, 5664 data rows, 59 complete days, strict 15-minute cadence from `2026-01-01 00:00:00` through `2026-02-28 23:45:00`, and observed power values exactly in `{-1000, 0, 1000}`. The validator passed the official dispatch contract: no more than one charge block and one discharge block per day, each 8 consecutive points, paired same-day operations, discharge after charge, with no-operation days allowed.

The latest manifest links to the current `reports/local_test_metrics.json` and records `average_daily_profit` under the no-hour-factor rule. One risk was observed: if `local_test` and `final_output` are launched concurrently, the manifest can capture an older local metrics snapshot. A sequential rerun corrected the latest manifest.

## Alignment Findings

Agent A’s scoring code is mostly aligned with the competition rule. `realized_daily_profit` now computes `sum(price * power)`, the dispatch optimizer no longer uses the 0.25 factor, and local/oracle metrics carry the official scoring-rule metadata. The same dispatch optimizer and submission validator are used by local and final-output paths.

The main regression is outside the numerical scoring code: several project-facing files contain literal Harness redaction placeholders. This affects `README.md`, `docs/final_output_format.md`, `docs/modeling_approach.md`, `configs/local_test.yaml`, and `configs/final_output.yaml`. The final output code writes `reports/submissions/output.csv`, but `docs/final_output_format.md` partially redacts the artifact-path contract and some rule constants, so the external artifact is produced but not cleanly documented.

Local and final-output preprocessing are compatible at the function/schema level, but local validation computes missing-value medians before creating rolling folds. That is a future-data leakage risk for offline metrics. A stronger protocol should compute fill values inside each fold’s training window, then apply them to that fold’s validation window.

## Proxy Improvements

Recommended local metrics to add:

- Fold-local preprocessing metrics to remove validation-window leakage from median fill values.
- Normalized decision metrics: model Profit divided by oracle Profit, model Profit minus no-op baseline, and per-fold capture ratio.
- Stability metrics across rolling-origin folds: fold standard deviation, coefficient of variation, worst-fold Profit, and capture-ratio range.
- Drift summaries by validation month or recent window, especially for wind/solar-related features and price-spread distributions.
- Audit freshness checks so `final_output` cannot link to stale local metrics.

No online score files were present, and no online score was used for model or artifact selection.

Score-redacted feedback generated for Agent A:
# Score-Redacted Evaluator Feedback For Agent A

Harness removed concrete local/test/online scores, artifact identifiers, and online-derived model-selection advice from this feedback.

# Agent B Feedback for Agent A
The latest audit linkage is correct after running `local_test` before `final_output`, but the workflow can link to a stale local metrics snapshot if both run concurrently or if `final_output` is run before refreshing metrics. Add a freshness guard or make the audit command require a current local metrics snapshot.
For a stronger offline proxy, move missing-value fill computation inside each rolling-origin training fold and apply that fold’s fill values to its validation window. Also report normalized decision diagnostics such as oracle-capture ratio, no-op-relative Profit, worst-fold behavior, and fold stability so local comparisons are less sensitive to split scale and market regime.

Do not infer hidden local or online metric values from this feedback.
