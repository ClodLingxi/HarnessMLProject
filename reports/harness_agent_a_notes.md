# Agent A Notes

Score-redacted loop 1 update.

- Aligned dispatch profit math with the official rule: daily Profit is
  `sum(P_t * E_t)` across 96 daily points, with no 15-minute hour conversion.
- Tightened submission validation so a day is either no-operation or has a
  paired same-day charge and discharge operation. Each operation must be exactly
  8 consecutive points, and discharge must occur after charge.
- Added local_test metric metadata and oracle daily-profit fields so future
  local audits use the same official rule without changing workflow names.
- Added final_output audit metadata for scoring rule and dispatch constraints
  while preserving the canonical harness JSON plus project-defined CSV artifact.
- Added data-free dispatch rule tests and a small numerical fallback in the
  ridge baseline training solve.

Validation performed: `python -m unittest tests.test_dispatch_rules tests.test_features`.
No local_test, final_output, training, validation, online feedback, or score
files were run or inspected.
