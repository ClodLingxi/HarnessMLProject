# Final Output Format

`final_output` keeps two separate output layers:

- Canonical harness audit output: `reports/final_output.json`
- Submission artifact for this project: `reports/submissions/output.csv` (upload as `output.csv`)

The canonical output is for harness review, reproducibility, manifests, and local_test linkage.

Submission artifact contract:

- CSV format
- UTF-8 encoding with header
- 96 x D rows (15-minute frequency)
- Columns ordered as: `times`, `实时价格`, `power`
- `power` values in `{-1000, 0, 1000}`
- Per-day rule: contiguous 8-step charge/discharge blocks with at most one of each
