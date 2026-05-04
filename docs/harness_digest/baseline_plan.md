# Baseline Plan

## Implemented Baseline

- Data: use `data/raw/to_sais_new/train/mengxi_boundary_anon_filtered.csv` joined with `train/mengxi_node_price_selected.csv` on `times` (inner join).
- Features: predict-available 7 forecast columns only (`*预测值`) plus calendar signals (day-slot/week/month sin-cos and weekend flag).
- Model: ridge linear regression (`numpy.linalg.solve`) trained on all joined rows.
- Local decision layer: per-day constrained dispatch optimizer over 96 points with one optional 8-step charge block and one optional 8-step discharge block.
- Leakage control: no `*实际值` columns, no random split, no future-target usage.

## Workflow Behavior

- `local_test`: forward-chaining folds with a 1-day temporal gap; evaluates both forecast diagnostics and daily-profit decision metric.
- Incomplete target days are explicitly dropped from local decision evaluation and reported.
- `final_output`: retrain on all joined train rows, predict on `test_in_feature_ori.csv`, generate:
  - canonical artifact: `reports/final_output.json`
  - submission artifact: `reports/submissions/output.csv` (upload filename `output.csv`)

## Commands

- Local test:
  - `UV_NO_CACHE=1 uv run --project /home/lingxi/PycharmProjects/HarnessMLProject/ml_projects/Sais2026Energy --directory /home/lingxi/PycharmProjects/HarnessMLProject/ml_projects/Sais2026Energy python scripts/local_test.py`
- Final output:
  - `UV_NO_CACHE=1 uv run --project /home/lingxi/PycharmProjects/HarnessMLProject/ml_projects/Sais2026Energy --directory /home/lingxi/PycharmProjects/HarnessMLProject/ml_projects/Sais2026Energy python scripts/final_output.py`
- Tests:
  - `UV_NO_CACHE=1 uv run --project /home/lingxi/PycharmProjects/HarnessMLProject/ml_projects/Sais2026Energy --directory /home/lingxi/PycharmProjects/HarnessMLProject/ml_projects/Sais2026Energy python -m unittest discover tests`

## Known Limitations

- Baseline uses tabular predicted-boundary features only; netCDF weather tensors are not yet integrated.
- Price model is linear; nonlinear/ensemble methods may improve spread ranking for dispatch.
- Dispatch threshold is heuristic and not calibrated with uncertainty models.

## Next Experiments

1. Replace linear model with tree ensemble and compare rolling-fold profit robustness.
2. Add lagged and rolling-stat features with strict temporal construction.
3. Introduce confidence-aware no-trade gating tuned on rolling validation only.
4. Add netCDF-derived daily weather summary features after reader-enabled profiling.
