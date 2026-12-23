"""Combine per-run metrics JSON files into a comparison table."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pandas as pd


def _get(data: dict[str, Any], *path: str) -> Any:
    current: Any = data
    for key in path:
        if not isinstance(current, dict):
            return None
        current = current.get(key)
    return current


def compare_metrics(
    metric_paths: list[str | Path],
    output_dir: str | Path,
) -> pd.DataFrame:
    if not metric_paths:
        raise ValueError("Provide at least one metrics JSON file.")
    rows = []
    for item in metric_paths:
        path = Path(item)
        if not path.is_file():
            raise FileNotFoundError(path)
        data = json.loads(path.read_text(encoding="utf-8"))
        rows.append(
            {
                "run_label": path.parent.name,
                "metrics_file": str(path),
                "horizontal_rmse_m": _get(data, "position", "horizontal_rmse_m"),
                "horizontal_p95_error_m": _get(data, "position", "horizontal_p95_error_m"),
                "horizontal_max_error_m": _get(data, "position", "horizontal_max_error_m"),
                "vertical_rmse_m": _get(data, "altitude", "vertical_rmse_m"),
                "path_length_m": _get(data, "trajectory", "measured_path_length_m"),
                "flight_duration_s": _get(data, "trajectory", "flight_duration_s"),
                "core_quality_pass": _get(data, "quality", "core_pass"),
            }
        )
    frame = pd.DataFrame(rows)
    output = Path(output_dir)
    output.mkdir(parents=True, exist_ok=True)
    frame.to_csv(output / "comparison.csv", index=False)
    summary = frame.select_dtypes(include="number").agg(
        ["count", "mean", "std", "median", "min", "max"]
    )
    summary.to_csv(output / "comparison_summary.csv")
    return frame
