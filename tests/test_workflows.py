from __future__ import annotations

from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from sais2026_energy.pipelines.workflows import run_final_output, run_local_test


class WorkflowTest(unittest.TestCase):
    def test_local_test_uses_test_dataloader(self) -> None:
        result = run_local_test(ROOT)
        self.assertEqual(result["metrics"]["dataloader"], "test_dataloader")

    def test_final_output_uses_predict_dataloader(self) -> None:
        result = run_final_output(ROOT)
        self.assertEqual(result["output"]["dataloader"], "predict_dataloader")


if __name__ == "__main__":
    unittest.main()
