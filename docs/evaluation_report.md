# Evaluation Report

Record local test metrics, slices, error analysis, and acceptance decision.

The local score should come from `uv run --project . --directory . python scripts/local_test.py` and be written to `reports/local_test_metrics.json`.

When `final_output` runs, `reports/final_output_local_test_audit.json` must link the generated artifact and hash to the exact `local_test` metrics snapshot and hash used for offline/online comparison.
