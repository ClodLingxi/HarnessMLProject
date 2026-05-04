# Modeling Approach

Document the two workflow phases, feature construction, validation strategy, metrics, and known limitations.

- Use `numpy.ndarray` as the default data structure for data loading, preprocessing, feature arrays, targets, predictions, and metric calculation. Do not hard-code a universal array shape; document the project-specific shape contract.
- Default to `torch` for model implementation, `optuna` for parameter tuning, `swanlab` for experiment logging, and `hydra-core` for configuration management.
- Data engineering is project-defined. Add `datasets` or another data handling library only when needed to preserve the source project behavior.
- `local_test`: train, validate, and test on a local split of the complete training set. This workflow should default to `test_dataloader`.
- `final_output`: train and validate on available data, then produce a model artifact or output file. This workflow should default to `predict_dataloader`.
