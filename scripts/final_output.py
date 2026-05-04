from __future__ import annotations

import csv
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from sais2026_energy.pipelines.workflows import run_final_output  # noqa: E402
from sais2026_energy.utils.reporting import record_final_output  # noqa: E402


def main() -> int:
    result = run_final_output(ROOT)
    models = ROOT / "models" / "exported"
    reports = ROOT / "reports"
    models.mkdir(parents=True, exist_ok=True)
    reports.mkdir(parents=True, exist_ok=True)
    submissions = reports / "submissions"
    submissions.mkdir(parents=True, exist_ok=True)

    model_path = models / "final_model.json"
    canonical_output_path = reports / "final_output.json"
    submission_output_path = submissions / "output.csv"

    model_path.write_text(
        json.dumps(result["model"], indent=2) + "\n",
        encoding="utf-8",
    )
    canonical_output_path.write_text(
        json.dumps(result["output"], indent=2) + "\n",
        encoding="utf-8",
    )

    with submission_output_path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=["times", "实时价格", "power"])
        writer.writeheader()
        for row in result["submission_rows"]:
            writer.writerow(row)

    record_final_output(
        ROOT,
        canonical_output_path,
        {
            "rows": result["output"].get("rows"),
            "dataloader": result["output"].get("dataloader"),
            "scoring_rule": result["output"].get("scoring_rule"),
            "dispatch_constraints": result["output"].get("dispatch_constraints"),
            "submission_format": "csv",
        },
        model_path,
        submission_artifact_paths=[submission_output_path],
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
