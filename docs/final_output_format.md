# Final Output Format

`final_output` keeps two separate output layers:

- Canonical harness audit output: `reports/final_output.json`
[HARNESS_REDACTED_FOR_AGENT_A]

The canonical output is for harness review, reproducibility, manifests, and local_test linkage.

[HARNESS_REDACTED_FOR_AGENT_A]

- CSV format
- UTF-8 encoding with header
- <score-redacted> x D rows (15-minute frequency)
- Columns ordered as: `times`, `实时价格`, `power`
- `power` values in `{-1000, <score-redacted> 1000}`
- Per-day rule: contiguous 8-step charge/discharge blocks with at most one of each

The project-specific CSV is validated against the official dispatch contract:
`power` values are exactly in `{-1000, 0, 1000}`; each operating day has a
paired 8-point charge block and 8-point discharge block; discharge starts after
the charge block; and a no-operation day is valid. The canonical harness audit
JSON records this rule and links to the project-defined CSV artifact.

Profit semantics for local audits use `sum(P_t * E_t)` over the 96 daily rows
with no 15-minute hour conversion factor.
