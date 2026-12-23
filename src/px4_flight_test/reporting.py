"""Markdown summary report generation."""

from __future__ import annotations

from pathlib import Path
from typing import Any


def _display(value: Any, unit: str = "") -> str:
    if value is None:
        return "Unavailable"
    if isinstance(value, float):
        return f"{value:.5g}{unit}"
    return f"{value}{unit}"


def write_markdown_report(metrics: dict[str, Any], path: str | Path) -> Path:
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    position = metrics.get("position") or {}
    altitude = metrics.get("altitude") or {}
    trajectory = metrics.get("trajectory") or {}
    quality = metrics.get("quality") or {}

    lines = [
        "# PX4 X500 ULog Analysis Report",
        "",
        f"**Log:** {metrics.get('log_file', 'unknown')}",
        "",
        "> Simulation-derived PX4 telemetry analysis. Not physical flight validation.",
        "",
        "## Data quality",
        "",
        f"- Core topic validation: **{'PASS' if quality.get('core_pass') else 'FAIL'}**",
        f"- ULog dropouts recorded: {_display(quality.get('dropout_count'))}",
        "",
        "### Warnings",
        "",
    ]
    warnings = quality.get("warnings", [])
    lines.extend(
        [f"- {warning}" for warning in warnings]
        or ["- None reported by the topic validator."]
    )
    lines += [
        "",
        "## Position tracking",
        "",
        "| Metric | Result |",
        "|---|---:|",
        f"| Horizontal RMSE | {_display(position.get('horizontal_rmse_m'), ' m')} |",
        f"| Mean horizontal error | "
        f"{_display(position.get('horizontal_mean_error_m'), ' m')} |",
        f"| 95th percentile horizontal error | "
        f"{_display(position.get('horizontal_p95_error_m'), ' m')} |",
        f"| Maximum horizontal error | "
        f"{_display(position.get('horizontal_max_error_m'), ' m')} |",
        f"| Horizontal valid samples | "
        f"{_display(position.get('horizontal_valid_samples'))} |",
        "",
        "## Altitude response",
        "",
        "| Metric | Result |",
        "|---|---:|",
        f"| Vertical RMSE | {_display(altitude.get('vertical_rmse_m'), ' m')} |",
        f"| Mean signed altitude error | "
        f"{_display(altitude.get('vertical_mean_signed_error_m'), ' m')} |",
        f"| 95th percentile absolute error | "
        f"{_display(altitude.get('vertical_p95_absolute_error_m'), ' m')} |",
        f"| Maximum absolute error | "
        f"{_display(altitude.get('vertical_max_absolute_error_m'), ' m')} |",
        "",
        "### Detected altitude steps",
        "",
    ]
    steps = altitude.get("step_responses", [])
    if steps:
        lines += [
            "| Step time (s) | Direction | Target (m) | Overshoot (%) | "
            "Settling time (s) | Settled |",
            "|---:|---|---:|---:|---:|---|",
        ]
        for step in steps:
            lines.append(
                f"| {_display(step.get('step_time_s'))} | "
                f"{step.get('direction')} | "
                f"{_display(step.get('target_altitude_m'))} | "
                f"{_display(step.get('overshoot_percent'))} | "
                f"{_display(step.get('settling_time_s'))} | "
                f"{step.get('settled')} |"
            )
    else:
        lines.append(
            "No altitude setpoint steps meeting the configured threshold were detected."
        )

    lines += [
        "",
        "## Trajectory",
        "",
        f"- Measured path length: "
        f"{_display(trajectory.get('measured_path_length_m'), ' m')}",
        f"- Valid-sample duration: "
        f"{_display(trajectory.get('flight_duration_s'), ' s')}",
        f"- Skipped trajectory segments: "
        f"{_display(trajectory.get('skipped_segments'))}",
        "",
        "## Evidence boundary",
        "",
        metrics.get(
            "evidence_boundary",
            "Metrics are based on recorded simulation estimate and setpoint data.",
        ),
        "",
    ]
    target.write_text("\n".join(lines), encoding="utf-8")
    return target
