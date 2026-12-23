"""PX4 coordinate and attitude conversion utilities."""

from __future__ import annotations

import numpy as np

WGS84_SEMI_MAJOR_AXIS_M = 6_378_137.0


def ned_down_to_altitude(down_m: np.ndarray) -> np.ndarray:
    """Convert local NED down coordinates to relative altitude."""
    return -np.asarray(down_m, dtype=float)


def north_east_offset_to_lat_lon(
    origin_latitude_deg: float,
    origin_longitude_deg: float,
    north_m: float,
    east_m: float,
) -> tuple[float, float]:
    """Convert a small local N/E offset to geodetic coordinates.

    Uses a first-order WGS-84 local tangent approximation. This is intended
    for the small X500 test area (tens of metres), not surveying or long routes.
    """
    values = np.asarray(
        [origin_latitude_deg, origin_longitude_deg, north_m, east_m],
        dtype=float,
    )
    if not np.isfinite(values).all():
        raise ValueError("Origin coordinates and offsets must be finite.")
    if not -90.0 <= origin_latitude_deg <= 90.0:
        raise ValueError("Origin latitude must be between -90 and 90 degrees.")
    if not -180.0 <= origin_longitude_deg <= 180.0:
        raise ValueError("Origin longitude must be between -180 and 180 degrees.")

    latitude_rad = np.deg2rad(origin_latitude_deg)
    cos_latitude = float(np.cos(latitude_rad))
    if abs(cos_latitude) < 1e-8:
        raise ValueError("Local east-offset conversion is ill-conditioned near the poles.")

    latitude = origin_latitude_deg + np.rad2deg(
        north_m / WGS84_SEMI_MAJOR_AXIS_M
    )
    longitude = origin_longitude_deg + np.rad2deg(
        east_m / (WGS84_SEMI_MAJOR_AXIS_M * cos_latitude)
    )
    longitude = (longitude + 180.0) % 360.0 - 180.0
    return float(latitude), float(longitude)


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
