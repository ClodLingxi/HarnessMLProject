from __future__ import annotations

from datetime import datetime
from typing import Iterable

import numpy as np

from sais2026_energy.data.load import TIME_FORMAT


# Backward-compatible helper for existing basic tests.
def build_features(data: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    data = np.asarray(data, dtype=float)
    if data.ndim == 1:
        return data.reshape(-1, 1), np.zeros(shape=(data.shape[0],), dtype=float)
    if data.shape[-1] < 2:
        return data.reshape(data.shape[0], -1), np.zeros(shape=(data.shape[0],), dtype=float)
    flattened = data.reshape(data.shape[0], -1)
    return flattened[:, :-1], flattened[:, -1]


def build_design_matrix(times: Iterable[str], base_features: np.ndarray) -> np.ndarray:
    raw = np.asarray(base_features, dtype=float)
    calendar = _calendar_features(times)
    return np.hstack([raw, calendar])


def _calendar_features(times: Iterable[str]) -> np.ndarray:
    rows: list[list[float]] = []
    for raw_time in times:
        dt = datetime.strptime(str(raw_time), TIME_FORMAT)
        slot = dt.hour * 4 + dt.minute // 15
        day_of_week = dt.weekday()
        month_index = dt.month - 1

        slot_angle = 2.0 * np.pi * slot / 96.0
        week_angle = 2.0 * np.pi * day_of_week / 7.0
        month_angle = 2.0 * np.pi * month_index / 12.0

        rows.append(
            [
                float(np.sin(slot_angle)),
                float(np.cos(slot_angle)),
                float(np.sin(week_angle)),
                float(np.cos(week_angle)),
                float(np.sin(month_angle)),
                float(np.cos(month_angle)),
                1.0 if day_of_week >= 5 else 0.0,
            ]
        )
    return np.asarray(rows, dtype=float)
