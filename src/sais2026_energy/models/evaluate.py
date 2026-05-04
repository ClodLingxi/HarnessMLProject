from __future__ import annotations

from datetime import datetime

import numpy as np

from sais2026_energy.data.load import TIME_FORMAT

ROWS_PER_DAY = 96
BLOCK_SIZE = 8
POWER_VALUE = 1000
SCORING_RULE = "daily_profit=sum_t(P_t * E_t); final_score=average_daily_profit"


def accuracy(y_true: np.ndarray, y_pred: np.ndarray) -> float:
    if y_true.size == 0:
        return 0.0
    return float(np.mean(y_true.astype(float) == y_pred.astype(float)))


def mae(y_true: np.ndarray, y_pred: np.ndarray) -> float:
    return float(np.mean(np.abs(np.asarray(y_true, dtype=float) - np.asarray(y_pred, dtype=float))))


def rmse(y_true: np.ndarray, y_pred: np.ndarray) -> float:
    err = np.asarray(y_true, dtype=float) - np.asarray(y_pred, dtype=float)
    return float(np.sqrt(np.mean(err * err)))


def optimize_day_power_schedule(predicted_prices: np.ndarray) -> np.ndarray:
    price = np.asarray(predicted_prices, dtype=float)
    if price.shape[0] != ROWS_PER_DAY:
        raise ValueError(f"Expected {ROWS_PER_DAY} prices per day, got {price.shape[0]}")

    best_profit = 0.0
    best_pair: tuple[int, int] | None = None
    for charge_start in range(0, ROWS_PER_DAY - (2 * BLOCK_SIZE) + 1):
        charge_cost = price[charge_start : charge_start + BLOCK_SIZE].sum() * POWER_VALUE
        for discharge_start in range(charge_start + BLOCK_SIZE, ROWS_PER_DAY - BLOCK_SIZE + 1):
            discharge_gain = price[discharge_start : discharge_start + BLOCK_SIZE].sum() * POWER_VALUE
            profit = discharge_gain - charge_cost
            if profit > best_profit:
                best_profit = float(profit)
                best_pair = (charge_start, discharge_start)

    if best_pair is None:
        return np.zeros(ROWS_PER_DAY, dtype=int)

    spread_threshold = max(80.0, 0.15 * float(np.std(price)) * POWER_VALUE * BLOCK_SIZE)
    if best_profit <= spread_threshold:
        return np.zeros(ROWS_PER_DAY, dtype=int)

    charge_start, discharge_start = best_pair
    power = np.zeros(ROWS_PER_DAY, dtype=int)
    power[charge_start : charge_start + BLOCK_SIZE] = -POWER_VALUE
    power[discharge_start : discharge_start + BLOCK_SIZE] = POWER_VALUE
    return power


def realized_daily_profit(true_prices: np.ndarray, power: np.ndarray) -> float:
    price = np.asarray(true_prices, dtype=float)
    dispatch = np.asarray(power, dtype=float)
    if price.shape[0] != ROWS_PER_DAY or dispatch.shape[0] != ROWS_PER_DAY:
        raise ValueError("Profit computation expects one full 96-step day")
    return float(np.sum(price * dispatch))


def summarize_distribution(values: np.ndarray) -> dict[str, float]:
    arr = np.asarray(values, dtype=float)
    if arr.size == 0:
        return {"count": 0, "mean": 0.0, "min": 0.0, "p25": 0.0, "median": 0.0, "p75": 0.0, "max": 0.0}
    return {
        "count": int(arr.size),
        "mean": float(arr.mean()),
        "min": float(arr.min()),
        "p25": float(np.percentile(arr, 25)),
        "median": float(np.percentile(arr, 50)),
        "p75": float(np.percentile(arr, 75)),
        "max": float(arr.max()),
    }


def validate_submission_rows(times: list[str], prices: np.ndarray, power: np.ndarray) -> None:
    price_arr = np.asarray(prices, dtype=float)
    power_arr = np.asarray(power, dtype=int)
    if len(times) != price_arr.shape[0] or len(times) != power_arr.shape[0]:
        raise ValueError("Submission arrays are not row-aligned")
    if len(times) % ROWS_PER_DAY != 0:
        raise ValueError("Submission row count must be divisible by 96")

    parsed = [datetime.strptime(t, TIME_FORMAT) for t in times]
    for i in range(1, len(parsed)):
        if parsed[i] <= parsed[i - 1]:
            raise ValueError("Submission timestamps must be strictly ascending")
        if (parsed[i] - parsed[i - 1]).total_seconds() != 15 * 60:
            raise ValueError("Submission cadence must be 15 minutes")

    allowed = {-POWER_VALUE, 0, POWER_VALUE}
    observed = set(int(v) for v in power_arr.tolist())
    if not observed.issubset(allowed):
        raise ValueError(f"Power values outside allowed domain: {sorted(observed - allowed)}")

    day_count = len(times) // ROWS_PER_DAY
    for day_idx in range(day_count):
        start = day_idx * ROWS_PER_DAY
        end = start + ROWS_PER_DAY
        _validate_single_day_power_constraints(power_arr[start:end])


def _validate_single_day_power_constraints(day_power: np.ndarray) -> None:
    day = np.asarray(day_power, dtype=int)
    charge_blocks = _find_contiguous_blocks(day, -POWER_VALUE)
    discharge_blocks = _find_contiguous_blocks(day, POWER_VALUE)

    if len(charge_blocks) > 1 or len(discharge_blocks) > 1:
        raise ValueError("Each day can have at most one charge block and one discharge block")
    if charge_blocks and charge_blocks[0][1] != BLOCK_SIZE:
        raise ValueError("Charge block must be exactly 8 contiguous steps")
    if discharge_blocks and discharge_blocks[0][1] != BLOCK_SIZE:
        raise ValueError("Discharge block must be exactly 8 contiguous steps")

    if bool(charge_blocks) != bool(discharge_blocks):
        raise ValueError("Charge and discharge operations must be paired on the same day")
    if not charge_blocks and not discharge_blocks:
        return

    charge_start = charge_blocks[0][0]
    discharge_start = discharge_blocks[0][0]
    if discharge_start < charge_start + BLOCK_SIZE:
        raise ValueError("Discharge must start at least 8 steps after charge start")


def _find_contiguous_blocks(arr: np.ndarray, value: int) -> list[tuple[int, int]]:
    blocks: list[tuple[int, int]] = []
    idx = 0
    while idx < arr.shape[0]:
        if int(arr[idx]) != value:
            idx += 1
            continue
        start = idx
        while idx < arr.shape[0] and int(arr[idx]) == value:
            idx += 1
        blocks.append((start, idx - start))
    return blocks
