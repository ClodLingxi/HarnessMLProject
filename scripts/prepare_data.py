from __future__ import annotations

from pathlib import Path


def main() -> int:
    root = Path(__file__).resolve().parents[1]
    processed = root / "data" / "processed"
    processed.mkdir(parents=True, exist_ok=True)
    (processed / "README.md").write_text("Generated processed data artifacts.\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
