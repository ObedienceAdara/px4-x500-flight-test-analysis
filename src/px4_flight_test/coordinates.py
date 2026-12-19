"""PX4 coordinate and attitude conversion utilities."""

from __future__ import annotations

import numpy as np


def ned_down_to_altitude(down_m: np.ndarray) -> np.ndarray:
    return -np.asarray(down_m, dtype=float)


def quaternion_wxyz_to_euler(
    quaternion: np.ndarray,
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Convert Hamilton [w, x, y, z] quaternions to roll, pitch, yaw radians."""
    q = np.asarray(quaternion, dtype=float)
    if q.ndim != 2 or q.shape[1] != 4:
        raise ValueError("Quaternion input must have shape (n_samples, 4).")
    norms = np.linalg.norm(q, axis=1)
    valid = np.isfinite(q).all(axis=1) & (norms > 0)
    normalized = np.full_like(q, np.nan)
    normalized[valid] = q[valid] / norms[valid, None]
    w, x, y, z = normalized.T

    roll = np.arctan2(
        2.0 * (w * x + y * z),
        1.0 - 2.0 * (x * x + y * y),
    )
    pitch = np.arcsin(np.clip(2.0 * (w * y - z * x), -1.0, 1.0))
    yaw = np.arctan2(
        2.0 * (w * z + x * y),
        1.0 - 2.0 * (y * y + z * z),
    )
    roll[~valid] = np.nan
    pitch[~valid] = np.nan
    yaw[~valid] = np.nan
    return roll, pitch, yaw


def quaternion_norm_error(quaternion: np.ndarray) -> np.ndarray:
    q = np.asarray(quaternion, dtype=float)
    if q.ndim != 2 or q.shape[1] != 4:
        raise ValueError("Quaternion input must have shape (n_samples, 4).")
    return np.abs(np.linalg.norm(q, axis=1) - 1.0)
