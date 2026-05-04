# Project Alignment

## Scope

Step 1 aligned `/home/lingxi/PycharmProjects/HarnessMLProject/ml_projects/Sais2026Energy` to the template contract at `/home/lingxi/PycharmProjects/HarnessMLProject/templates/ml_project` using only project-level structural migration.

## Source Project Observations

Source inspected: `/home/lingxi/PycharmProjects/MLProject/SaisNewEnergy`

- Top-level files:
  - `competition_sais.json` (competition/task specification)
  - `output_demo.csv` (submission format example)
- Dataset directory:
  - `to_sais_new/`
    - `all_nc/` (NWP `.nc` files)
    - `train/` (historical price and boundary-condition CSVs)
    - `test/` (test feature CSV)
- No existing package/module/workflow scaffold equivalent to the harness template.

## Target Structure Decisions

Template-constrained scaffold was created in the target, including:

- `configs/`, `scripts/`, `src/`, `tests/`, `docs/`, `reports/`, `models/`, `data/`, `database/`, `runs/`
- Exactly two workflow families retained:
  - `local_test`
  - `final_output`

No top-level `train`/`inference` workflow families were introduced, and no `stage1`/`stage2` naming was used.

## Package and Naming Alignment

- Python package path: `src/sais2026_energy`
- Project metadata updated in `project.yaml` and `pyproject.toml`
- Default stack preserved as required:
  - `torch`, `optuna`, `swanlab`, `hydra-core`

## Data Migration Policy

Large source data was not copied.

A symlink was created:

- `data/raw/to_sais_new -> /home/lingxi/PycharmProjects/MLProject/SaisNewEnergy/to_sais_new`

This keeps dataset access consistent while avoiding runtime artifact duplication.

## Final Output Contract Alignment

`final_output` reserves separate paths for:

- Canonical harness audit artifact: `reports/final_output.json`
- Project-specific submission artifacts: `reports/submissions/` (run-defined file names)

No default submission filename is enforced inside the target project.

## Files Updated for Step 1

- Template scaffold copied into target (excluding runtime cache directories).
- Placeholder substitution completed for package/import references.
- Project metadata and docs updated:
  - `project.yaml`
  - `README.md`
  - `docs/final_output_format.md`
  - `docs/harness_digest/project_alignment.md`

## Out of Scope for Step 1

- Baseline algorithm implementation details
- Data profiling and leakage rules (Step 2)
- Experiment baseline plan and results (Step 3)
