from __future__ import annotations

from datetime import datetime, timedelta
from pathlib import Path
import sys
import unittest

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from sais2026_energy.models.evaluate import (  # noqa: E402
    BLOCK_SIZE,
    POWER_VALUE,
    ROWS_PER_DAY,
    optimize_day_power_schedule,
    realized_daily_profit,
    validate_submission_rows,
)


def _times_for_day() -> list[str]:
    start = datetime(2026, 1, 1, 0, 0, 0)
    return [
        (start + timedelta(minutes=15 * idx)).strftime("%Y-%m-%d %H:%M:%S")
        for idx in range(ROWS_PER_DAY)
    ]


class DispatchRuleTest(unittest.TestCase):
    def test_realized_daily_profit_uses_official_point_sum_without_hour_factor(self) -> None:
        prices = np.ones(ROWS_PER_DAY, dtype=float)
        prices[16 : 16 + BLOCK_SIZE] = 3.0

        power = np.zeros(ROWS_PER_DAY, dtype=int)
        power[0:BLOCK_SIZE] = -POWER_VALUE
        power[16 : 16 + BLOCK_SIZE] = POWER_VALUE

        self.assertEqual(realized_daily_profit(prices, power), 16_000.0)

    def test_dispatch_optimizer_returns_one_charge_discharge_pair_or_noop(self) -> None:
        prices = np.ones(ROWS_PER_DAY, dtype=float)
        prices[8 : 8 + BLOCK_SIZE] = -5.0
        prices[48 : 48 + BLOCK_SIZE] = 7.0

        power = optimize_day_power_schedule(prices)

        self.assertEqual(power.shape, (ROWS_PER_DAY,))
        self.assertEqual(set(power.tolist()), {-POWER_VALUE, 0, POWER_VALUE})
        self.assertEqual(int(np.sum(power == -POWER_VALUE)), BLOCK_SIZE)
        self.assertEqual(int(np.sum(power == POWER_VALUE)), BLOCK_SIZE)
        self.assertLess(np.where(power == -POWER_VALUE)[0][0], np.where(power == POWER_VALUE)[0][0])

    def test_submission_validation_allows_no_operation_day(self) -> None:
        validate_submission_rows(
            _times_for_day(),
            np.zeros(ROWS_PER_DAY, dtype=float),
            np.zeros(ROWS_PER_DAY, dtype=int),
        )

    def test_submission_validation_rejects_unpaired_charge_or_discharge(self) -> None:
        prices = np.zeros(ROWS_PER_DAY, dtype=float)

        charge_only = np.zeros(ROWS_PER_DAY, dtype=int)
        charge_only[0:BLOCK_SIZE] = -POWER_VALUE
        with self.assertRaisesRegex(ValueError, "paired"):
            validate_submission_rows(_times_for_day(), prices, charge_only)

        discharge_only = np.zeros(ROWS_PER_DAY, dtype=int)
        discharge_only[16 : 16 + BLOCK_SIZE] = POWER_VALUE
        with self.assertRaisesRegex(ValueError, "paired"):
            validate_submission_rows(_times_for_day(), prices, discharge_only)

    def test_submission_validation_rejects_discharge_before_charge(self) -> None:
        power = np.zeros(ROWS_PER_DAY, dtype=int)
        power[16 : 16 + BLOCK_SIZE] = -POWER_VALUE
        power[0:BLOCK_SIZE] = POWER_VALUE

        with self.assertRaisesRegex(ValueError, "after charge"):
            validate_submission_rows(_times_for_day(), np.zeros(ROWS_PER_DAY, dtype=float), power)


if __name__ == "__main__":
    unittest.main()
