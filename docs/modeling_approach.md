# Modeling Approach

Document the two workflow phases, feature construction, validation strategy, metrics, and known limitations.

- Use `numpy.ndarray` as the default data structure for data loading, preprocessing, feature arrays, targets, predictions, and metric calculation. Do not hard-code a universal array shape; document the project-specific shape contract.
- Default to `torch` for model implementation, `optuna` for parameter tuning, `swanlab` for experiment logging, and `hydra-core` for configuration management.
- Data engineering is project-defined. Add `datasets` or another data handling library only when needed to preserve the source project behavior.
- `local_test`: train, validate, and test on a local split of the complete training set. This workflow should default to `test_dataloader`.
[HARNESS_REDACTED_FOR_AGENT_A]

Decision scoring and dispatch are implemented as a second stage after price
forecasting. `local_test` optimizes a daily dispatch from predicted prices,
scores it on true prices with `sum(P_t * E_t)`, reports average daily Profit,
and also reports an oracle daily Profit upper-bound using true validation prices
for the dispatch stage. Both local and final-output paths use the same 96-row
daily optimizer and the same submission validator.
