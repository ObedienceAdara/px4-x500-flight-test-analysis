"""Trajectory path-length metrics."""

from __future__ import annotations

import numpy as np


def trajectory_metrics(
    time_s: np.ndarray,
    north_m: np.ndarray,
    east_m: np.ndarray,
    down_m: np.ndarray,
    max_segment_gap_s: float = 0.5,
) -> dict[str, float | int | None]:
    t = np.asarray(time_s, dtype=float)
    x = np.asarray(north_m, dtype=float)
    y = np.asarray(east_m, dtype=float)
    z = np.asarray(down_m, dtype=float)
    if not (t.ndim == x.ndim == y.ndim == z.ndim == 1):
        raise ValueError("Trajectory inputs must be one-dimensional.")
    if not (len(t) == len(x) == len(y) == len(z)):
        raise ValueError("Trajectory inputs must have equal lengths.")
    finite = np.isfinite(t) & np.isfinite(x) & np.isfinite(y) & np.isfinite(z)
    dt = np.diff(t)
    pair_valid = finite[:-1] & finite[1:] & (dt > 0) & (dt <= max_segment_gap_s)
    distances = np.sqrt(np.diff(x) ** 2 + np.diff(y) ** 2 + np.diff(z) ** 2)
    length = float(np.sum(distances[pair_valid])) if np.any(pair_valid) else 0.0
    valid_times = t[finite]
    duration = float(valid_times[-1] - valid_times[0]) if valid_times.size >= 2 else None
    return {
        "measured_path_length_m": length,
        "trajectory_valid_samples": int(np.sum(finite)),
        "skipped_segments": int(np.sum(~pair_valid)),
        "flight_duration_s": duration,
    }
