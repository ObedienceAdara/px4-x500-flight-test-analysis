"""Body angular-rate tracking metrics."""

from __future__ import annotations

import numpy as np


def angular_rate_metrics(
    measured_xyz: np.ndarray,
    setpoint_rpy: np.ndarray,
) -> dict[str, float | int | None]:
    measured = np.asarray(measured_xyz, dtype=float)
    target = np.asarray(setpoint_rpy, dtype=float)
    if measured.shape != target.shape or measured.ndim != 2 or measured.shape[1] != 3:
        raise ValueError("Measured and setpoint rates must both have shape (n_samples, 3).")
    result: dict[str, float | int | None] = {}
    for i, name in enumerate(("roll", "pitch", "yaw")):
        error = measured[:, i] - target[:, i]
        valid = error[np.isfinite(error)]
        result[f"{name}_rate_valid_samples"] = int(valid.size)
        result[f"{name}_rate_rmse_rad_s"] = (
            float(np.sqrt(np.mean(valid**2))) if valid.size else None
        )
        result[f"{name}_rate_max_abs_error_rad_s"] = (
            float(np.max(np.abs(valid))) if valid.size else None
        )
    return result
