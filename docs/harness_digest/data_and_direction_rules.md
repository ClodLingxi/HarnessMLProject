# Data And Direction Rules

## 1. Data Contract Rules

1. Baseline code shall treat tabular CSV inputs as numpy-compatible rank-2 arrays.
2. Training feature source shall be `to_sais_new/train/mengxi_boundary_anon_filtered.csv` and training target source shall be `to_sais_new/train/mengxi_node_price_selected.csv`.
3. Predict feature source shall be `to_sais_new/test/test_in_feature_ori.csv`.
4. `times` shall be parsed as `%Y-%m-%d %H:%M:%S` and treated as the primary ID/timestamp key.
5. Local_test and final_output preprocessing shall use only columns available at inference time unless explicitly marked as ablation-only.
6. Predict schema contract is exactly:
- `times`
- `系统负荷预测值`
- `风光总加预测值`
- `联络线预测值`
- `风电预测值`
- `光伏预测值`
- `水电预测值`
- `非市场化机组预测值`
7. Training boundary columns ending with `实际值` shall be treated as leakage-prone for deployment and must not be required by final_output.
8. Target column is `A` and is unavailable in predict/final_output inputs.
9. Missing-cell handling rule: profiled CSV has no empty cells; pipeline still shall guard for future NaN/empty by deterministic fill policy and logging.
10. Timestamp integrity rule:
- Boundary train: continuous 15-minute cadence from `2025-01-01 00:15:00` to `2025-12-31 23:45:00`.
- Price train has 117 missing timestamps versus boundary timeline and must be joined/filtered explicitly.
- Predict features: continuous 15-minute cadence from `2026-01-01 00:00:00` to `2026-02-28 23:45:00`.
11. Alignment rule: all supervised rows shall be produced by inner join on `times`; unmatched feature rows shall be excluded or separately audited.
12. Distribution-shift rule: models shall be robust to upper-tail extrapolation in predict set for `风光总加预测值`, `风电预测值`, and `光伏预测值`.
13. NetCDF rule: `all_nc/*.nc` is available as auxiliary source, but in-file tensor shape introspection is currently unresolved in this step and must be treated as optional until reader-enabled audit is completed.

## 2. Metric And Validation Rules (local_test)

1. Primary optimization/evaluation target shall be daily storage profit under competition constraints, not only point forecast error.
2. local_test shall report both:
- price-forecast diagnostics (for debugging)
- decision metric: average daily profit
3. Validation must be time-ordered (rolling/forward chaining); random split is forbidden.
4. Validation folds shall include a temporal gap option when lag features are used, to avoid boundary leakage.
5. Days with incomplete 96-point target coverage shall be handled by an explicit policy (drop or deterministic imputation) and reported.
6. local_test must evaluate policy feasibility constraints (single cycle/day, 8-step contiguous charge/discharge blocks, SOC bounds).
7. local_test metric output shall include per-day profit distribution and overall mean profit.

## 3. final_output Rules

1. final_output preprocessing shall reuse the same fitted transformations from local_test/training logic for shared features.
2. final_output must generate:
- canonical harness artifact: `reports/final_output.json`
- submission artifact: `reports/submissions/output.csv`
3. final_output shall include audit metadata linking artifact hashes to:
- config snapshot
- model checkpoint/version
- local_test metric snapshot used for selection
4. final_output shall enforce predict schema validation before inference.
5. final_output shall fail fast if timestamp order, row count, or column names violate submission contract.

## 4. Submission-Format Rules

1. File type shall be CSV.
2. Filename for upload shall be `output.csv`.
3. Delimiter shall be comma.
4. Encoding shall be UTF-8.
5. Header row is required.
6. Column order shall be exactly: `times`, `实时价格`, `power`.
7. Row count shall equal `96 * D`; for current provided predict horizon this is `5664` rows (`D=59`).
8. Timestamp order shall strictly follow ascending Beijing-time sequence at 15-minute intervals.
9. ID alignment rule: submission `times` must exactly match predict feature `times` set and order.
10. `power` value domain rule: only `-1000`, `0`, `1000`.
11. `power` operation rule per day:
- each charge/discharge operation must be contiguous 8 points
- at most one charge and one discharge block per day
- discharge start index must be at least charge start + 8
12. `实时价格` column rule: keep numeric float output; if using pure decision submission, fill deterministic placeholder (`0.0`) consistently.
13. Compression rule: no compression unless platform explicitly requests it.
14. Multi-file packaging rule: forbidden for this stage; submit one CSV only.
15. Pre-submit validation checks are mandatory for columns, row count, timestamp cadence, power domain, and per-day rule feasibility.

## 5. Baseline Strategy Rules (Data + Direction Grounded)

1. Baseline shall be two-stage:
- stage A: day-ahead 96-point price forecast
- stage B: deterministic policy optimization under competition constraints
2. Baseline starting point should prioritize robust tabular/time-feature models with rolling validation before heavier deep models, because:
- dataset is moderate scale (~35k train rows)
- target has timestamp gaps
- predict feature schema is fixed and compact
3. Candidate baseline family order:
- first: strong tabular/linear/tree ensemble on leakage-safe features
- second: add sequence/deep model variants only if local_test profit gain is stable
4. Feature rules for first baseline:
- calendar features from `times`
- lag/rolling stats only from information available at prediction decision time
- no usage of unavailable future actual market prices
5. Decision layer rule: optimize directly for profit with exact charge/discharge constraints; do not map forecasts to power with ad-hoc thresholds only.
6. Robustness rule: include conservative policy fallback (no-trade day) when forecast spread confidence is weak.
7. Research-backed modeling direction (internet, accessed 2026-05-04):
- EPF evaluation must compare against strong simple baselines and use rigorous rolling evaluation.
- Hybrid/ensemble methods remain strong in day-ahead settings.
- Transformer variants (for example PatchTST) are viable optional upgrades after baseline stability.

## 6. Leakage And Anti-Overfitting Rules

1. Do not train or validate with any columns unavailable in predict/final_output unless clearly marked offline-only diagnostic.
2. Do not use future timestamps or future targets when creating lagged features.
3. Do not use previous-day realized test-period price if unavailable at inference (competition FAQ constraint).
4. Hyperparameter tuning shall be nested within time-aware validation, not tuned on a held-out period then re-scored on same period without guardrails.
5. Model selection must prioritize profit robustness across folds, not single-fold peak.
6. Any post-processing thresholds shall be fixed from training/validation only; no manual day-by-day tuning on test horizon.

## 7. Profiling Limits

1. CSV profiling is complete at full-row level for discovered CSV sources.
2. netCDF (`all_nc`) was profiled at container/file level only in this step because netCDF reader libraries were unavailable in the isolated run environment.
3. netCDF variable-level shape/value statistics remain pending and are not required to proceed with a non-NWP baseline.

## 8. Open Questions

1. For local_test official baseline, should incomplete target days (`2025-01-01`, `2025-01-06`, `2025-01-12`, `2025-09-29`, `2025-09-30`) be dropped entirely or partially imputed?
2. Should Step 3 baseline include `all_nc` features immediately, or defer until reader-enabled profiling resolves exact tensor extraction contract?
3. Should `实时价格` in submission always be `0.0` placeholder, or populated with model forecast values for traceability (both appear format-compatible)?

## 9. Citation Notes

- Competition task/submission contract and FAQ source: `/home/lingxi/PycharmProjects/MLProject/SaisNewEnergy/competition_sais.json` and `/home/lingxi/PycharmProjects/MLProject/SaisNewEnergy/output_demo.csv`
- Time-series validation guidance: https://scikit-learn.org/stable/modules/generated/sklearn.model_selection.TimeSeriesSplit.html
- Missing-value handling reference for tree baseline configuration: https://lightgbm.readthedocs.io/en/v4.0.0/Advanced-Topics.html
- EPF best-practice benchmark paper: https://www.sciencedirect.com/science/article/pii/S0306261921004529
- Recent EPF review (2025) on model families by market: https://www.mdpi.com/1996-1073/18/12/3097
- PatchTST reference for optional deep upgrade path: https://openreview.net/forum?id=Jbdc0vTOcol
