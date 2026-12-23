"""End-to-end ULog analysis orchestration."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from px4_flight_test.coordinates import quaternion_norm_error
from px4_flight_test.metrics.altitude import altitude_metrics
from px4_flight_test.metrics.angular_rate import angular_rate_metrics
from px4_flight_test.metrics.attitude import attitude_metrics
from px4_flight_test.metrics.position import add_position_errors, position_metrics
from px4_flight_test.metrics.trajectory import trajectory_metrics
from px4_flight_test.preprocessing import interpolate_valid_segments, relative_seconds
from px4_flight_test.quality import validate_topics
from px4_flight_test.ulog_reader import (
    get_topic,
    load_ulog,
    scalar_field,
    topic_instances,
    vector_field,
)


def _safe_json(value: Any) -> Any:
    if isinstance(value, dict):
        return {str(k): _safe_json(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [_safe_json(v) for v in value]
    if isinstance(value, np.ndarray):
        return [_safe_json(v) for v in value.tolist()]
    if isinstance(value, (np.floating, float)):
        return float(value) if np.isfinite(value) else None
    if isinstance(value, np.integer):
        return int(value)
    if isinstance(value, np.bool_):
        return bool(value)
    return value


def _align_scalar(
    dataset: Any,
    field: str,
    reference_time_s: np.ndarray,
    log_start_us: float,
    max_gap_s: float,
) -> np.ndarray:
    timestamp = scalar_field(dataset, "timestamp")
    source_time = relative_seconds(timestamp, origin_us=log_start_us)
    values = scalar_field(dataset, field)
    return interpolate_valid_segments(source_time, values, reference_time_s, max_gap_s)


def _optional_dataset(ulog: Any, name: str) -> Any | None:
    matches = topic_instances(ulog, name)
    return matches[0] if matches else None


def _position_frame(ulog: Any, max_gap_s: float) -> pd.DataFrame:
    pos = get_topic(ulog, "vehicle_local_position")
    setpoint = get_topic(ulog, "vehicle_local_position_setpoint")
    position_timestamp = scalar_field(pos, "timestamp")
    if position_timestamp.size == 0:
        raise ValueError("vehicle_local_position has no timestamps.")
    log_start_us = float(position_timestamp[0])
    time_s = relative_seconds(position_timestamp)

    frame = pd.DataFrame(
        {
            "time_s": time_s,
            "north_m": scalar_field(pos, "x"),
            "east_m": scalar_field(pos, "y"),
            "down_m": scalar_field(pos, "z"),
        }
    )
    if "xy_valid" in pos.data:
        xy_valid = scalar_field(pos, "xy_valid").astype(bool)
        frame.loc[~xy_valid, ["north_m", "east_m"]] = np.nan
    if "z_valid" in pos.data:
        z_valid = scalar_field(pos, "z_valid").astype(bool)
        frame.loc[~z_valid, "down_m"] = np.nan

    for field, output in (
        ("x", "north_setpoint_m"),
        ("y", "east_setpoint_m"),
        ("z", "down_setpoint_m"),
    ):
        frame[output] = _align_scalar(setpoint, field, time_s, log_start_us, max_gap_s)

    frame["altitude_m"] = -frame["down_m"]
    frame["altitude_setpoint_m"] = -frame["down_setpoint_m"]
    return add_position_errors(frame)


def _attitude_data(
    ulog: Any, log_start_us: float
) -> tuple[np.ndarray, np.ndarray] | None:
    dataset = _optional_dataset(ulog, "vehicle_attitude")
    if dataset is None:
        return None
    try:
        time_s = relative_seconds(
            scalar_field(dataset, "timestamp"), origin_us=log_start_us
        )
        quaternion = vector_field(dataset, "q", 4)
        return time_s, quaternion
    except KeyError:
        return None


def _rate_data(
    ulog: Any,
    log_start_us: float,
    reference_time_s: np.ndarray,
    max_gap_s: float,
) -> tuple[np.ndarray, np.ndarray] | None:
    measured = _optional_dataset(ulog, "vehicle_angular_velocity")
    setpoint = _optional_dataset(ulog, "vehicle_rates_setpoint")
    if measured is None or setpoint is None:
        return None
    try:
        measured_time = relative_seconds(
            scalar_field(measured, "timestamp"), origin_us=log_start_us
        )
        measured_xyz = vector_field(measured, "xyz", 3)
        aligned_measured = np.column_stack(
            [
                interpolate_valid_segments(
                    measured_time, measured_xyz[:, axis], reference_time_s, max_gap_s
                )
                for axis in range(3)
            ]
        )
        aligned_setpoint = np.column_stack(
            [
                _align_scalar(
                    setpoint, field, reference_time_s, log_start_us, max_gap_s
                )
                for field in ("roll", "pitch", "yaw")
            ]
        )
        return aligned_measured, aligned_setpoint
    except KeyError:
        return None


def analyze_ulog(
    log_path: str | Path,
    output_dir: str | Path,
    max_gap_s: float = 0.5,
) -> dict[str, Any]:
    path = Path(log_path)
    output = Path(output_dir)
    output.mkdir(parents=True, exist_ok=True)
    ulog = load_ulog(path)
    quality = validate_topics(ulog)
    if not quality["core_pass"]:
        raise ValueError(
            "ULog failed core topic validation. Run 'px4-flight-test validate' "
            "for details before analysis."
        )

    frame = _position_frame(ulog, max_gap_s)
    if frame["horizontal_error_m"].notna().sum() < 2:
        raise ValueError(
            "Fewer than two valid overlapping horizontal position/setpoint samples."
        )
    position_result = position_metrics(frame)
    altitude_result = altitude_metrics(frame)
    position_dataset = get_topic(ulog, "vehicle_local_position")
    log_start_us = float(scalar_field(position_dataset, "timestamp")[0])

    attitude = _attitude_data(ulog, log_start_us)
    attitude_result = None
    attitude_frame = None
    if attitude is not None:
        attitude_time, quaternion = attitude
        attitude_result, euler = attitude_metrics(quaternion)
        norms = quaternion_norm_error(quaternion)
        finite_norms = norms[np.isfinite(norms)]
        attitude_result["quaternion_norm_max_error"] = (
            float(np.max(finite_norms)) if finite_norms.size else None
        )
        attitude_frame = pd.DataFrame(
            {
                "time_s": attitude_time,
                "roll_rad": euler[:, 0],
                "pitch_rad": euler[:, 1],
                "yaw_rad": euler[:, 2],
            }
        )

    rates = _rate_data(ulog, log_start_us, frame["time_s"].to_numpy(), max_gap_s)
    rate_result = angular_rate_metrics(*rates) if rates is not None else None
    rate_frame = None
    if rates is not None:
        measured, target = rates
        rate_frame = pd.DataFrame(
            {
                "time_s": frame["time_s"],
                "p_rad_s": measured[:, 0],
                "q_rad_s": measured[:, 1],
                "r_rad_s": measured[:, 2],
                "p_sp_rad_s": target[:, 0],
                "q_sp_rad_s": target[:, 1],
                "r_sp_rad_s": target[:, 2],
            }
        )

    trajectory_result = trajectory_metrics(
        frame["time_s"].to_numpy(),
        frame["north_m"].to_numpy(),
        frame["east_m"].to_numpy(),
        frame["down_m"].to_numpy(),
        max_segment_gap_s=max_gap_s,
    )
    metrics: dict[str, Any] = {
        "log_file": path.name,
        "quality": quality,
        "position": position_result,
        "altitude": altitude_result,
        "attitude": attitude_result,
        "angular_rate": rate_result,
        "trajectory": trajectory_result,
        "analysis_settings": {"interpolation_max_gap_s": max_gap_s},
        "evidence_boundary": (
            "Metrics are derived from PX4 SITL ULog estimates/setpoints. "
            "They are not independent physical ground-truth measurements."
        ),
    }

    frame.to_csv(output / "position_analysis.csv", index=False)
    if attitude_frame is not None:
        attitude_frame.to_csv(output / "attitude_analysis.csv", index=False)
    if rate_frame is not None:
        rate_frame.to_csv(output / "angular_rate_analysis.csv", index=False)
    with (output / "metrics.json").open("w", encoding="utf-8") as stream:
        json.dump(_safe_json(metrics), stream, indent=2, allow_nan=False)

    from px4_flight_test.plotting import generate_plots
    from px4_flight_test.reporting import write_markdown_report

    generate_plots(frame, attitude_frame, rate_frame, output)
    write_markdown_report(metrics, output / "analysis_report.md")
    return metrics
