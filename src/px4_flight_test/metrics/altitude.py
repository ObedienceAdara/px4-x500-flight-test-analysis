"""Altitude step-response metrics."""

from __future__ import annotations

import numpy as np
import pandas as pd


def detect_altitude_steps(
    time_s: np.ndarray,
    altitude_m: np.ndarray,
    setpoint_m: np.ndarray,
    min_step_m: float = 0.5,
    absolute_tolerance_m: float = 0.2,
    relative_tolerance: float = 0.02,
    dwell_time_s: float = 2.0,
    max_sample_gap_s: float = 0.25,
) -> list[dict[str, float | bool | None]]:
    t = np.asarray(time_s, dtype=float)
    h = np.asarray(altitude_m, dtype=float)
    sp = np.asarray(setpoint_m, dtype=float)
    if not (t.ndim == h.ndim == sp.ndim == 1):
        raise ValueError("Step-response inputs must be one-dimensional.")
    if not (len(t) == len(h) == len(sp)):
        raise ValueError("Step-response inputs must have equal lengths.")
    if min_step_m <= 0 or absolute_tolerance_m <= 0 or dwell_time_s <= 0:
        raise ValueError("Step threshold, tolerance and dwell time must be positive.")
    if relative_tolerance < 0 or max_sample_gap_s <= 0:
        raise ValueError("Relative tolerance and sample-gap settings are invalid.")

    valid_sp = np.flatnonzero(np.isfinite(sp))
    if valid_sp.size < 2:
        return []

    step_indices: list[int] = []
    previous = valid_sp[0]
    for idx in valid_sp[1:]:
        if idx != previous + 1:
            previous = idx
            continue
        if abs(sp[idx] - sp[previous]) >= min_step_m:
            step_indices.append(int(idx))
        previous = idx

    results: list[dict[str, float | bool | None]] = []
    for number, idx in enumerate(step_indices):
        next_step = step_indices[number + 1] if number + 1 < len(step_indices) else len(t)
        initial = float(sp[idx - 1])
        target = float(sp[idx])
        delta = target - initial
        magnitude = abs(delta)
        direction = 1.0 if delta > 0 else -1.0
        tolerance = max(absolute_tolerance_m, relative_tolerance * magnitude)

        response_t = t[idx:next_step]
        response_h = h[idx:next_step]
        finite = np.isfinite(response_t) & np.isfinite(response_h)
        response_t = response_t[finite]
        response_h = response_h[finite]

        overshoot = None
        settling_time = None
        settled = False
        if response_h.size:
            excursion = direction * (response_h - target)
            overshoot = 100.0 * max(0.0, float(np.max(excursion))) / magnitude
            inside = np.abs(response_h - target) <= tolerance
            for local_idx in range(response_h.size):
                if not inside[local_idx]:
                    continue
                remaining_t = response_t[local_idx:]
                if (
                    remaining_t.size >= 2
                    and remaining_t[-1] - remaining_t[0] >= dwell_time_s
                    and np.all(np.diff(remaining_t) > 0)
                    and np.all(np.diff(remaining_t) <= max_sample_gap_s)
                    and np.all(inside[local_idx:])
                ):
                    settling_time = float(remaining_t[0] - t[idx])
                    settled = True
                    break

        results.append(
            {
                "step_time_s": float(t[idx]),
                "initial_altitude_m": initial,
                "target_altitude_m": target,
                "step_magnitude_m": magnitude,
                "direction": "up" if direction > 0 else "down",
                "tolerance_m": tolerance,
                "overshoot_percent": overshoot,
                "settling_time_s": settling_time,
                "settled": settled,
            }
        )
    return results


def altitude_metrics(frame: pd.DataFrame) -> dict[str, object]:
    required = {"time_s", "altitude_m", "altitude_setpoint_m"}
    missing = required - set(frame.columns)
    if missing:
        raise KeyError(f"Missing altitude columns: {sorted(missing)}")
    error = (
        frame["altitude_m"].to_numpy(dtype=float)
        - frame["altitude_setpoint_m"].to_numpy(dtype=float)
    )
    valid = error[np.isfinite(error)]
    return {
        "vertical_valid_samples": int(valid.size),
        "vertical_rmse_m": float(np.sqrt(np.mean(valid**2))) if valid.size else None,
        "vertical_mean_signed_error_m": float(np.mean(valid)) if valid.size else None,
        "vertical_p95_absolute_error_m": (
            float(np.percentile(np.abs(valid), 95)) if valid.size else None
        ),
        "vertical_max_absolute_error_m": (
            float(np.max(np.abs(valid))) if valid.size else None
        ),
        "step_responses": detect_altitude_steps(
            frame["time_s"].to_numpy(dtype=float),
            frame["altitude_m"].to_numpy(dtype=float),
            frame["altitude_setpoint_m"].to_numpy(dtype=float),
        ),
    }
