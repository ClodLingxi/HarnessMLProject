from __future__ import annotations

from datetime import datetime
from pathlib import Path
from typing import Any

import numpy as np

from sais2026_energy.data.load import load_predict_dataset, load_training_dataset
from sais2026_energy.data.preprocess import preprocess_predict_dataset, preprocess_training_dataset
from sais2026_energy.data.validate import parse_times, validate_predict_dataset, validate_training_dataset
from sais2026_energy.features.build import build_design_matrix
from sais2026_energy.models.evaluate import (
    BLOCK_SIZE,
    POWER_VALUE,
    ROWS_PER_DAY,
    SCORING_RULE,
    mae,
    optimize_day_power_schedule,
    realized_daily_profit,
    rmse,
    summarize_distribution,
    validate_submission_rows,
)
from sais2026_energy.models.predict import predict_baseline
from sais2026_energy.models.train import train_baseline


def run_local_test(project_root: Path) -> dict[str, Any]:
    train = load_training_dataset(project_root)
    validate_training_dataset(train)
    train = preprocess_training_dataset(train)

    complete = _select_complete_days(train["times"], train["features"], train["target"])
    folds = _build_forward_folds(complete["days"])

    fold_rows: list[dict[str, Any]] = []
    all_day_profits: list[float] = []
    all_oracle_day_profits: list[float] = []
    all_mae: list[float] = []
    all_rmse: list[float] = []

    last_model: dict[str, Any] | None = None

    for fold_index, fold in enumerate(folds):
        train_idx = _indices_for_days(complete["day_order"], fold["train_days"])
        val_idx = _indices_for_days(complete["day_order"], fold["val_days"])

        x_train = build_design_matrix(complete["times"][train_idx], complete["features"][train_idx])
        y_train = complete["target"][train_idx]
        x_val = build_design_matrix(complete["times"][val_idx], complete["features"][val_idx])
        y_val = complete["target"][val_idx]

        model = train_baseline(x_train, y_train)
        last_model = model
        pred_val = predict_baseline(model, x_val)

        fold_mae = mae(y_val, pred_val)
        fold_rmse = rmse(y_val, pred_val)
        all_mae.append(fold_mae)
        all_rmse.append(fold_rmse)

        daily_profits = _evaluate_daily_profit(complete["times"][val_idx], y_val, pred_val)
        oracle_daily_profits = _evaluate_daily_profit(complete["times"][val_idx], y_val, y_val)
        all_day_profits.extend(daily_profits)
        all_oracle_day_profits.extend(oracle_daily_profits)

        fold_rows.append(
            {
                "fold_index": fold_index,
                "train_days": len(fold["train_days"]),
                "val_days": len(fold["val_days"]),
                "mae": fold_mae,
                "rmse": fold_rmse,
                "average_daily_profit": float(np.mean(daily_profits)) if daily_profits else 0.0,
                "daily_profit_distribution": summarize_distribution(np.asarray(daily_profits, dtype=float)),
                "oracle_average_daily_profit": (
                    float(np.mean(oracle_daily_profits)) if oracle_daily_profits else 0.0
                ),
                "oracle_daily_profit_distribution": summarize_distribution(
                    np.asarray(oracle_daily_profits, dtype=float)
                ),
            }
        )

    if last_model is None:
        x_full = build_design_matrix(complete["times"], complete["features"])
        last_model = train_baseline(x_full, complete["target"])

    profit_summary = summarize_distribution(np.asarray(all_day_profits, dtype=float))
    oracle_profit_summary = summarize_distribution(np.asarray(all_oracle_day_profits, dtype=float))
    metrics = {
        "dataloader": "test_dataloader",
        "primary_metric": "average_daily_profit",
        "scoring_rule": SCORING_RULE,
        "dispatch_constraints": _dispatch_constraint_summary(),
        "average_daily_profit": float(profit_summary["mean"]),
        "daily_profit_distribution": profit_summary,
        "oracle_average_daily_profit": float(oracle_profit_summary["mean"]),
        "oracle_daily_profit_distribution": oracle_profit_summary,
        "price_forecast_mae": float(np.mean(all_mae)) if all_mae else 0.0,
        "price_forecast_rmse": float(np.mean(all_rmse)) if all_rmse else 0.0,
        "folds": fold_rows,
        "dropped_incomplete_days": complete["dropped_days"],
        "dropped_without_target_rows": int(train["dropped_without_target"]),
        "rows_used": int(complete["features"].shape[0]),
        "days_used": int(len(complete["days"])),
        "gap_days_between_train_and_val": 1,
    }
    return {"model": last_model, "metrics": metrics}


def run_final_output(project_root: Path) -> dict[str, Any]:
    train = load_training_dataset(project_root)
    validate_training_dataset(train)
    train = preprocess_training_dataset(train)

    x_train = build_design_matrix(train["times"], train["features"])
    y_train = np.asarray(train["target"], dtype=float)
    model = train_baseline(x_train, y_train)

    predict = load_predict_dataset(project_root)
    validate_predict_dataset(predict)
    predict = preprocess_predict_dataset(predict, np.asarray(train["fill_values"], dtype=float))

    x_predict = build_design_matrix(predict["times"], predict["features"])
    price_predictions = predict_baseline(model, x_predict)

    times = [str(v) for v in predict["times"].tolist()]
    power = _dispatch_for_horizon(price_predictions)
    validate_submission_rows(times, price_predictions, power)

    submission_rows = [
        {
            "times": t,
            "实时价格": float(p),
            "power": int(w),
        }
        for t, p, w in zip(times, price_predictions.tolist(), power.tolist())
    ]

    output = {
        "dataloader": "predict_dataloader",
        "rows": int(len(submission_rows)),
        "days": int(len(submission_rows) // ROWS_PER_DAY),
        "canonical_schema_version": "harness.final_output.v1",
        "submission_artifacts": ["reports/submissions/output.csv"],
        "scoring_rule": SCORING_RULE,
        "dispatch_constraints": _dispatch_constraint_summary(),
        "price_prediction_summary": summarize_distribution(price_predictions),
        "power_summary": {
            "count_charge_steps": int(np.sum(power == -1000)),
            "count_discharge_steps": int(np.sum(power == 1000)),
            "count_idle_steps": int(np.sum(power == 0)),
        },
        "source": {
            "train_rows": int(train["features"].shape[0]),
            "predict_rows": int(predict["features"].shape[0]),
        },
    }

    return {
        "model": model,
        "output": output,
        "submission_rows": submission_rows,
    }


def _select_complete_days(
    times: np.ndarray,
    features: np.ndarray,
    target: np.ndarray,
) -> dict[str, Any]:
    parsed_times = parse_times(times)
    day_to_indices: dict[str, list[int]] = {}
    for idx, dt in enumerate(parsed_times):
        day_key = dt.strftime("%Y-%m-%d")
        day_to_indices.setdefault(day_key, []).append(idx)

    kept_days: list[str] = []
    dropped_days: list[str] = []
    kept_indices: list[int] = []
    day_order: np.ndarray = np.empty(0, dtype=object)

    for day, indices in sorted(day_to_indices.items()):
        if len(indices) != ROWS_PER_DAY:
            dropped_days.append(day)
            continue
        kept_days.append(day)
        kept_indices.extend(indices)

    kept_indices_arr = np.asarray(kept_indices, dtype=int)
    day_order_list: list[str] = []
    for day in kept_days:
        day_order_list.extend([day] * ROWS_PER_DAY)

    day_order = np.asarray(day_order_list, dtype=object)
    return {
        "times": np.asarray(times, dtype=object)[kept_indices_arr],
        "features": np.asarray(features, dtype=float)[kept_indices_arr],
        "target": np.asarray(target, dtype=float)[kept_indices_arr],
        "days": kept_days,
        "dropped_days": dropped_days,
        "day_order": day_order,
    }


def _build_forward_folds(days: list[str]) -> list[dict[str, list[str]]]:
    total_days = len(days)
    if total_days < 90:
        split = max(1, int(total_days * 0.2))
        return [{"train_days": days[:-split], "val_days": days[-split:]}]

    val_days = 30
    gap_days = 1
    folds: list[dict[str, list[str]]] = []

    for anchor in range(3, 0, -1):
        val_end = total_days - (anchor - 1) * val_days
        val_start = val_end - val_days
        train_end = val_start - gap_days
        if train_end <= 0 or val_start < 0:
            continue
        folds.append(
            {
                "train_days": days[:train_end],
                "val_days": days[val_start:val_end],
            }
        )

    if not folds:
        folds.append({"train_days": days[:-val_days], "val_days": days[-val_days:]})
    return folds


def _indices_for_days(day_order: np.ndarray, days: list[str]) -> np.ndarray:
    wanted = set(days)
    return np.asarray([idx for idx, day in enumerate(day_order.tolist()) if day in wanted], dtype=int)


def _evaluate_daily_profit(times: np.ndarray, y_true: np.ndarray, y_pred: np.ndarray) -> list[float]:
    day_to_rows: dict[str, list[int]] = {}
    for idx, raw_time in enumerate(times.tolist()):
        day_key = datetime.strptime(str(raw_time), "%Y-%m-%d %H:%M:%S").strftime("%Y-%m-%d")
        day_to_rows.setdefault(day_key, []).append(idx)

    profits: list[float] = []
    for _, indices in sorted(day_to_rows.items()):
        if len(indices) != ROWS_PER_DAY:
            continue
        idx_arr = np.asarray(indices, dtype=int)
        power = optimize_day_power_schedule(y_pred[idx_arr])
        profit = realized_daily_profit(y_true[idx_arr], power)
        profits.append(profit)
    return profits


def _dispatch_for_horizon(price_predictions: np.ndarray) -> np.ndarray:
    if price_predictions.shape[0] % ROWS_PER_DAY != 0:
        raise ValueError(
            "Predict horizon row count must be divisible by 96 for daily constrained dispatch"
        )
    day_count = price_predictions.shape[0] // ROWS_PER_DAY
    pieces: list[np.ndarray] = []
    for day_idx in range(day_count):
        start = day_idx * ROWS_PER_DAY
        end = start + ROWS_PER_DAY
        pieces.append(optimize_day_power_schedule(price_predictions[start:end]))
    return np.concatenate(pieces, axis=0)


def _dispatch_constraint_summary() -> dict[str, object]:
    return {
        "allowed_power_values": [-POWER_VALUE, 0, POWER_VALUE],
        "rows_per_day": ROWS_PER_DAY,
        "operation_length_points": BLOCK_SIZE,
        "max_charge_operations_per_day": 1,
        "max_discharge_operations_per_day": 1,
        "charge_discharge_pair_required": True,
        "discharge_after_charge": True,
        "no_operation_allowed": True,
    }
