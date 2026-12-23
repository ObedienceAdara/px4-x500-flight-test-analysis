"""Attitude conversion and descriptive statistics."""

from __future__ import annotations

import numpy as np

from px4_flight_test.coordinates import quaternion_wxyz_to_euler


def attitude_metrics(
    quaternion_wxyz: np.ndarray,
) -> tuple[dict[str, float | int | None], np.ndarray]:
    roll, pitch, yaw = quaternion_wxyz_to_euler(np.asarray(quaternion_wxyz, dtype=float))
    result: dict[str, float | int | None] = {}
    for name, values in (("roll", roll), ("pitch", pitch), ("yaw", yaw)):
        finite = values[np.isfinite(values)]
        result[f"{name}_valid_samples"] = int(finite.size)
        result[f"{name}_mean_deg"] = (
            float(np.degrees(np.mean(finite))) if finite.size else None
        )
        result[f"{name}_std_deg"] = (
            float(np.degrees(np.std(finite))) if finite.size else None
        )
        result[f"{name}_max_abs_deg"] = (
            float(np.degrees(np.max(np.abs(finite)))) if finite.size else None
        )
    return result, np.column_stack([roll, pitch, yaw])
