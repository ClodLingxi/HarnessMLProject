from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from sais2026_energy.utils.reporting import record_online_score  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser(description="Record an online score for a generated artifact.")
    parser.add_argument("--artifact", required=True, help="Path to the submitted artifact")
    parser.add_argument("--metric", required=True, help="Online metric name")
    parser.add_argument("--score", required=True, type=float, help="Online score value")
    parser.add_argument("--platform", help="Submission platform or benchmark name")
    parser.add_argument("--notes", help="Optional platform message or reviewer note")
    args = parser.parse_args()

    artifact_path = Path(args.artifact).expanduser()
    if not artifact_path.is_absolute():
        artifact_path = ROOT / artifact_path
    record = record_online_score(
        ROOT,
        artifact_path,
        args.metric,
        args.score,
        platform=args.platform,
        notes=args.notes,
    )
    print(json.dumps(record, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
