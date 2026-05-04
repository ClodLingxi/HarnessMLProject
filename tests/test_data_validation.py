from __future__ import annotations

import unittest
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from sais2026_energy.data.validate import validate_array


class DataValidationTest(unittest.TestCase):
    def test_accepts_project_defined_shape(self) -> None:
        validate_array(np.array([1.0, 2.0, 3.0], dtype=float))


if __name__ == "__main__":
    unittest.main()
