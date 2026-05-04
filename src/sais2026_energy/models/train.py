from __future__ import annotations

import numpy as np


def train_baseline(x: np.ndarray, y: np.ndarray, ridge_alpha: float = 1e-3) -> dict[str, object]:
    x = np.asarray(x, dtype=float)
    y = np.asarray(y, dtype=float)

    feature_mean = x.mean(axis=0)
    feature_std = x.std(axis=0)
    feature_std = np.where(feature_std > 1e-12, feature_std, 1.0)

    x_norm = (x - feature_mean) / feature_std
    design = np.hstack([np.ones((x_norm.shape[0], 1), dtype=float), x_norm])

    gram = design.T @ design
    reg = np.eye(gram.shape[0], dtype=float) * ridge_alpha
    reg[0, 0] = 0.0

    system = gram + reg
    rhs = design.T @ y
    try:
        beta = np.linalg.solve(system, rhs)
    except np.linalg.LinAlgError:
        beta = np.linalg.lstsq(system, rhs, rcond=None)[0]

    return {
        "model_type": "ridge_linear_regression",
        "ridge_alpha": float(ridge_alpha),
        "intercept": float(beta[0]),
        "weights": beta[1:].astype(float).tolist(),
        "feature_mean": feature_mean.astype(float).tolist(),
        "feature_std": feature_std.astype(float).tolist(),
    }
