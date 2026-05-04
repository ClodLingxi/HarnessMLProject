from __future__ import annotations

from datetime import datetime, timedelta
from typing import Any

import numpy as np

from sais2026_energy.data.load import PREDICT_FEATURE_COLUMNS, TIME_COLUMN, TIME_FORMAT

FIFTEEN_MINUTES = timedelta(minutes=15)


def validate_array(data: np.ndarray) -> None:
    if data.size == 0:
        raise ValueError("Dataset is empty")
    numeric = np.asarray(data, dtype=float)
    if not np.isfinite(numeric).all():
        raise ValueError("Dataset contains non-finite values")


def validate_training_dataset(dataset: dict[str, Any]) -> None:
    features = np.asarray(dataset["features"], dtype=float)
    target = np.asarray(dataset["target"], dtype=float)
    times = np.asarray(dataset["times"], dtype=object)

    if features.ndim != 2:
        raise ValueError(f"Training features must be rank-2. Got shape={features.shape}")
    if target.ndim != 1:
        raise ValueError(f"Training target must be rank-1. Got shape={target.shape}")
    if features.shape[0] != target.shape[0] or target.shape[0] != times.shape[0]:
        raise ValueError("Training arrays are not row-aligned")
    if features.shape[1] != len(PREDICT_FEATURE_COLUMNS):
        raise ValueError("Training features do not match predict-time schema")

    if features.shape[0] == 0:
        raise ValueError("Training dataset is empty after joins")

    parsed_times = parse_times(times)
    _validate_strictly_ascending(parsed_times)


def validate_predict_dataset(dataset: dict[str, Any]) -> None:
    features = np.asarray(dataset["features"], dtype=float)
    times = np.asarray(dataset["times"], dtype=object)

    if features.ndim != 2:
        raise ValueError(f"Predict features must be rank-2. Got shape={features.shape}")
    if features.shape[1] != len(PREDICT_FEATURE_COLUMNS):
        raise ValueError("Predict feature schema mismatch")
    if features.shape[0] != times.shape[0]:
        raise ValueError("Predict features/times row count mismatch")

    header = dataset.get("header")
    required_header = [TIME_COLUMN, *PREDICT_FEATURE_COLUMNS]
    if header != required_header:
        raise ValueError(
            f"Predict header mismatch. Expected {required_header}, got {header}"
        )

    parsed_times = parse_times(times)
    _validate_strictly_ascending(parsed_times)
    _validate_fixed_cadence(parsed_times)


def parse_times(times: np.ndarray) -> list[datetime]:
    parsed: list[datetime] = []
    for raw in times.tolist():
        parsed.append(datetime.strptime(str(raw), TIME_FORMAT))
    return parsed


def _validate_strictly_ascending(parsed_times: list[datetime]) -> None:
    for idx in range(1, len(parsed_times)):
        if parsed_times[idx] <= parsed_times[idx - 1]:
            raise ValueError("Timestamps must be strictly increasing")


def _validate_fixed_cadence(parsed_times: list[datetime]) -> None:
    for idx in range(1, len(parsed_times)):
        delta = parsed_times[idx] - parsed_times[idx - 1]
        if delta != FIFTEEN_MINUTES:
            raise ValueError(
                "Predict timestamps must follow strict 15-minute cadence. "
                f"Found delta={delta} at row {idx}."
            )
