from __future__ import annotations

import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from sais2026_energy.pipelines.workflows import run_local_test  # noqa: E402


def main() -> int:
    result = run_local_test(ROOT)
    reports = ROOT / "reports"
    reports.mkdir(parents=True, exist_ok=True)
    (reports / "local_test_metrics.json").write_text(
        json.dumps(result["metrics"], indent=2) + "\n",
        encoding="utf-8",
    )
    (reports / "metrics.json").write_text(
        json.dumps(result["metrics"], indent=2) + "\n",
        encoding="utf-8",
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
