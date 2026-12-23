"""Horizontal and vertical position tracking metrics."""

from __future__ import annotations

import numpy as np
import pandas as pd


def _rmse(values: np.ndarray) -> float | None:
    arr = np.asarray(values, dtype=float)
    arr = arr[np.isfinite(arr)]
    return float(np.sqrt(np.mean(arr**2))) if arr.size else None


def add_position_errors(frame: pd.DataFrame) -> pd.DataFrame:
    result = frame.copy()
    required = ("north_m", "east_m", "north_setpoint_m", "east_setpoint_m")
    missing = [name for name in required if name not in result.columns]
    if missing:
        raise KeyError(f"Missing position columns: {missing}")
    dx = result["north_m"] - result["north_setpoint_m"]
    dy = result["east_m"] - result["east_setpoint_m"]
    result["horizontal_error_m"] = np.hypot(dx, dy)
    if {"altitude_m", "altitude_setpoint_m"}.issubset(result.columns):
        result["vertical_error_m"] = (
            result["altitude_m"] - result["altitude_setpoint_m"]
        )
    return result


def position_metrics(frame: pd.DataFrame) -> dict[str, float | int | None]:
    error = frame["horizontal_error_m"].to_numpy(dtype=float)
    finite = error[np.isfinite(error)]
    result: dict[str, float | int | None] = {
        "horizontal_valid_samples": int(finite.size),
        "horizontal_coverage_percent": (
            float(100.0 * finite.size / len(error)) if len(error) else 0.0
        ),
        "horizontal_rmse_m": _rmse(finite),
        "horizontal_mean_error_m": float(np.mean(finite)) if finite.size else None,
        "horizontal_p95_error_m": float(np.percentile(finite, 95)) if finite.size else None,
        "horizontal_max_error_m": float(np.max(finite)) if finite.size else None,
    }
    if "vertical_error_m" in frame:
        vertical = frame["vertical_error_m"].to_numpy(dtype=float)
        v = vertical[np.isfinite(vertical)]
        result.update(
            {
                "vertical_valid_samples": int(v.size),
                "vertical_coverage_percent": (
                    float(100.0 * v.size / len(vertical)) if len(vertical) else 0.0
                ),
                "vertical_rmse_m": _rmse(v),
                "vertical_mean_signed_error_m": float(np.mean(v)) if v.size else None,
                "vertical_p95_absolute_error_m": (
                    float(np.percentile(np.abs(v), 95)) if v.size else None
                ),
                "vertical_max_absolute_error_m": (
                    float(np.max(np.abs(v))) if v.size else None
                ),
            }
        )
    return result
