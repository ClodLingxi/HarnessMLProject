from __future__ import annotations

import unittest
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from sais2026_energy.features.build import build_features


class FeatureTest(unittest.TestCase):
    def test_build_features_from_2d_sample(self) -> None:
        x, y = build_features(np.array([[1.0, 0.0]], dtype=float))
        np.testing.assert_array_equal(x, np.array([[1.0]], dtype=float))
        np.testing.assert_array_equal(y, np.array([0.0], dtype=float))

    def test_build_features_from_1d_sample(self) -> None:
        x, y = build_features(np.array([1.0, 2.0], dtype=float))
        np.testing.assert_array_equal(x, np.array([[1.0], [2.0]], dtype=float))
        np.testing.assert_array_equal(y, np.array([0.0, 0.0], dtype=float))


if __name__ == "__main__":
    unittest.main()
