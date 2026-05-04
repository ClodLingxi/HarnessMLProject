from __future__ import annotations

import csv
from pathlib import Path
from typing import Any

import numpy as np

TIME_COLUMN = "times"
TARGET_COLUMN = "A"
TIME_FORMAT = "%Y-%m-%d %H:%M:%S"
PREDICT_FEATURE_COLUMNS = [
    "系统负荷预测值",
    "风光总加预测值",
    "联络线预测值",
    "风电预测值",
    "光伏预测值",
    "水电预测值",
    "非市场化机组预测值",
]


def load_raw_array(raw_path: Path) -> np.ndarray:
    dataset = load_training_dataset_from_raw(raw_path)
    x = dataset["features"]
    y = dataset["target"].reshape(-1, 1)
    return np.hstack([x, y])


def load_training_dataset(project_root: Path) -> dict[str, Any]:
    return load_training_dataset_from_raw(project_root / "data" / "raw")


def load_training_dataset_from_raw(raw_path: Path) -> dict[str, Any]:
    boundary_path = raw_path / "to_sais_new" / "train" / "mengxi_boundary_anon_filtered.csv"
    target_path = raw_path / "to_sais_new" / "train" / "mengxi_node_price_selected.csv"

    boundary_rows, boundary_header = _read_csv_rows(boundary_path)
    target_rows, _ = _read_csv_rows(target_path)

    _assert_required_columns(boundary_header, [TIME_COLUMN, *PREDICT_FEATURE_COLUMNS], boundary_path)

    target_by_time: dict[str, float] = {}
    for row in target_rows:
        target_by_time[row[TIME_COLUMN]] = _to_float(row[TARGET_COLUMN], target_path, TARGET_COLUMN)

    times: list[str] = []
    features: list[list[float]] = []
    target: list[float] = []
    dropped_without_target = 0

    for row in boundary_rows:
        time_key = row[TIME_COLUMN]
        label = target_by_time.get(time_key)
        if label is None:
            dropped_without_target += 1
            continue
        feature_row = [_to_float(row[col], boundary_path, col) for col in PREDICT_FEATURE_COLUMNS]
        times.append(time_key)
        features.append(feature_row)
        target.append(label)

    return {
        "times": np.asarray(times, dtype=object),
        "features": np.asarray(features, dtype=float),
        "target": np.asarray(target, dtype=float),
        "feature_columns": list(PREDICT_FEATURE_COLUMNS),
        "dropped_without_target": dropped_without_target,
        "raw_row_count": len(boundary_rows),
    }


def load_predict_dataset(project_root: Path) -> dict[str, Any]:
    predict_path = project_root / "data" / "raw" / "to_sais_new" / "test" / "test_in_feature_ori.csv"
    rows, header = _read_csv_rows(predict_path)
    _assert_required_columns(header, [TIME_COLUMN, *PREDICT_FEATURE_COLUMNS], predict_path)

    times: list[str] = []
    features: list[list[float]] = []
    for row in rows:
        times.append(row[TIME_COLUMN])
        feature_row = [_to_float(row[col], predict_path, col) for col in PREDICT_FEATURE_COLUMNS]
        features.append(feature_row)

    return {
        "times": np.asarray(times, dtype=object),
        "features": np.asarray(features, dtype=float),
        "feature_columns": list(PREDICT_FEATURE_COLUMNS),
        "header": header,
        "row_count": len(rows),
        "source_path": str(predict_path),
    }


def _read_csv_rows(path: Path) -> tuple[list[dict[str, str]], list[str]]:
    if not path.exists():
        raise FileNotFoundError(f"Required data file not found: {path}")
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        header = list(reader.fieldnames or [])
        rows = [dict(row) for row in reader]
    return rows, header


def _assert_required_columns(header: list[str], required: list[str], path: Path) -> None:
    missing = [col for col in required if col not in header]
    if missing:
        raise ValueError(f"Missing required columns in {path}: {missing}")


def _to_float(raw: str | None, path: Path, column: str) -> float:
    if raw is None or raw == "":
        return np.nan
    try:
        return float(raw)
    except ValueError as exc:
        raise ValueError(f"Invalid numeric value in {path} column {column!r}: {raw!r}") from exc
