# Deployment Notes

Describe runtime requirements, inputs, outputs, monitoring, and rollback approach.

Default runtime dependencies are `torch`, `optuna`, `swanlab`, and `hydra-core`. Data engineering dependencies such as `datasets` are optional and should be added only when required by the source project. Document any source-project-specific additions or replacements here.

The final model or output file should come from `uv run --project . --directory . python scripts/final_output.py`.

`final_output` should write the canonical harness audit output and every project-specific or online-platform submission artifact after digest defines those artifact paths. Document the external submission format, upload path, row order, ID columns, prediction columns, delimiter, encoding, compression, and validation checks in `docs/final_output_format.md`.
