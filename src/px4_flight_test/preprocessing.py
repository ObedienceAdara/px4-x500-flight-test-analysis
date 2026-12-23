"""Timestamp conversion and gap-aware interpolation."""

from __future__ import annotations

import numpy as np


def relative_seconds(
    timestamp_us: np.ndarray,
    origin_us: float | None = None,
) -> np.ndarray:
    values = np.asarray(timestamp_us, dtype=float)
    if values.ndim != 1:
        raise ValueError("Timestamp input must be one-dimensional.")
    if values.size == 0:
        return values
    origin = float(values[0]) if origin_us is None else float(origin_us)
    return (values - origin) * 1e-6


def interpolate_valid_segments(
    source_time_s: np.ndarray,
    source_values: np.ndarray,
    target_time_s: np.ndarray,
    max_gap_s: float = 0.5,
) -> np.ndarray:
    """Interpolate finite continuous segments; never extrapolate or bridge long gaps."""
    source_t = np.asarray(source_time_s, dtype=float)
    source_y = np.asarray(source_values, dtype=float)
    target_t = np.asarray(target_time_s, dtype=float)

    if source_t.ndim != 1 or source_y.ndim != 1 or target_t.ndim != 1:
        raise ValueError("Time and signal arrays must be one-dimensional.")
    if source_t.size != source_y.size:
        raise ValueError("Source time and value arrays must have equal length.")
    if max_gap_s <= 0:
        raise ValueError("max_gap_s must be positive.")

    output = np.full(target_t.shape, np.nan, dtype=float)
    valid_indices = np.flatnonzero(np.isfinite(source_t) & np.isfinite(source_y))
    if valid_indices.size < 2:
        return output

    # Break at invalid samples, long gaps or backwards timestamps. Equal timestamps
    # stay in one segment and are collapsed below.
    gaps = (
        (np.diff(valid_indices) > 1)
        | (np.diff(source_t[valid_indices]) > max_gap_s)
        | (np.diff(source_t[valid_indices]) < 0)
    )
    segments = np.split(valid_indices, np.flatnonzero(gaps) + 1)

    for indices in segments:
        if indices.size < 2:
            continue
        order = np.argsort(source_t[indices])
        t = source_t[indices][order]
        y = source_y[indices][order]
        unique_t, unique_indices = np.unique(t, return_index=True)
        t = unique_t
        y = y[unique_indices]
        if t.size < 2 or np.any(np.diff(t) > max_gap_s):
            continue
        mask = (
            np.isfinite(target_t)
            & (target_t >= t[0])
            & (target_t <= t[-1])
        )
        output[mask] = np.interp(target_t[mask], t, y)
    return output
