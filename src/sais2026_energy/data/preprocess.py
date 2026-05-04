from __future__ import annotations

from typing import Any

import numpy as np


def preprocess_array(data: np.ndarray) -> np.ndarray:
    return np.asarray(data, dtype=float)


def preprocess_training_dataset(dataset: dict[str, Any]) -> dict[str, Any]:
    features = np.asarray(dataset["features"], dtype=float)
    processed, fill_values = _fill_missing(features, fill_values=None)
    return {
        **dataset,
        "features": processed,
        "fill_values": fill_values,
        "missing_cells_filled": int(np.size(features) - np.isfinite(features).sum()),
    }


def preprocess_predict_dataset(dataset: dict[str, Any], fill_values: np.ndarray) -> dict[str, Any]:
    features = np.asarray(dataset["features"], dtype=float)
    processed, _ = _fill_missing(features, fill_values=fill_values)
    return {
        **dataset,
        "features": processed,
        "missing_cells_filled": int(np.size(features) - np.isfinite(features).sum()),
    }


def _fill_missing(features: np.ndarray, fill_values: np.ndarray | None) -> tuple[np.ndarray, np.ndarray]:
    work = np.asarray(features, dtype=float).copy()
    if fill_values is None:
        computed = np.nanmedian(np.where(np.isfinite(work), work, np.nan), axis=0)
        computed = np.where(np.isfinite(computed), computed, 0.0)
        fill_values = computed

    for col_idx in range(work.shape[1]):
        bad_mask = ~np.isfinite(work[:, col_idx])
        if np.any(bad_mask):
            work[bad_mask, col_idx] = float(fill_values[col_idx])

    return work, np.asarray(fill_values, dtype=float)
