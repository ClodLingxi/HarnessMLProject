# Evaluation

Run `uv run --project . --directory . python scripts/local_test.py` to refresh local test metrics.
Run `uv run --project . --directory . python scripts/final_output.py` to refresh the final model or output file.
Run `uv run --project . --directory . python scripts/record_online_score.py --artifact <project-defined-submission-artifact> --metric <metric> --score <score>` after receiving an online score.

Use `final_output_manifest.json`, `final_output_history.jsonl`, `reports/artifacts/`, and `online_scores.jsonl` to map each canonical audit output and submitted artifact to its offline metrics, artifact hash, immutable snapshot, and online feedback.
