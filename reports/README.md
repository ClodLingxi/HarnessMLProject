# Reports

Use this directory as the project audit trail for offline metrics, generated final outputs, online submission feedback, and iteration notes.

- `data_profile.json`: standardized machine-readable data statistics and schema checks generated during digest or data refresh.
- `data_profile.md`: audit-readable summary of the data profile, profiling limits, and train/predict schema differences.
- `metrics.json`: latest primary local metric summary.
- `local_test_metrics.json`: latest local_test metrics.
- `final_output.json`: latest canonical harness audit output.
- `submissions/`: project-specific or online-platform submission artifacts after digest defines their exact paths and formats.
- `final_output_manifest.json`: metadata for the latest canonical final_output artifact and all generated submission artifacts, including hashes and offline metrics.
- `final_output_history.jsonl`: append-only history of generated final_output artifacts.
- `final_output_local_test_audit.json`: machine-readable table linking each final_output artifact/hash to the local_test metrics snapshot/hash used for offline/online alignment.
- `artifacts/`: immutable snapshots of generated final_output artifacts, so later outputs do not overwrite the audit trail.
- `online_scores.jsonl`: append-only history of online scores for submitted artifacts.
- `latest_online_score.json`: latest recorded online score.
- `online_offline_alignment.md`: analysis of local_test versus final_output and online feedback.
- `iteration_summary.md`: summary of the latest AI-assisted project iteration.

Record a score returned by an online platform with:

```bash
uv run --project . --directory . python scripts/record_online_score.py --artifact <project-defined-submission-artifact> --metric <metric> --score <score>
```
