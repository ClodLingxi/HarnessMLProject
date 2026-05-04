from __future__ import annotations

import numpy as np


def predict_baseline(model: dict[str, object], x: np.ndarray) -> np.ndarray:
    x = np.asarray(x, dtype=float)
    mean = np.asarray(model["feature_mean"], dtype=float)
    std = np.asarray(model["feature_std"], dtype=float)
    weights = np.asarray(model["weights"], dtype=float)
    intercept = float(model["intercept"])

    x_norm = (x - mean) / std
    return intercept + x_norm @ weights
