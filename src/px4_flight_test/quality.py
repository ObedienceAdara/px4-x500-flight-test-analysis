"""ULog topic, field and timestamp quality checks."""

from __future__ import annotations

from typing import Any

import numpy as np

from px4_flight_test.ulog_reader import topic_instances

CORE_FIELDS = {
    "vehicle_local_position": ("timestamp", "x", "y", "z"),
    "vehicle_local_position_setpoint": ("timestamp", "x", "y", "z"),
}
CORE_TOPICS = tuple(CORE_FIELDS)
RECOMMENDED_TOPICS = (
    "vehicle_attitude",
    "vehicle_angular_velocity",
    "vehicle_rates_setpoint",
)


def _timestamp_summary(dataset: Any) -> dict[str, Any]:
    raw = np.asarray(dataset.data.get("timestamp", []), dtype=float)
    finite = raw[np.isfinite(raw)]
    if finite.size == 0:
        return {
            "samples": int(raw.size),
            "finite_timestamps": 0,
            "monotonic_non_decreasing": False,
            "duplicate_timestamps": 0,
            "median_interval_ms": None,
            "max_interval_ms": None,
        }
    diffs = np.diff(finite)
    positive = diffs[diffs > 0]
    return {
        "samples": int(raw.size),
        "finite_timestamps": int(finite.size),
        "monotonic_non_decreasing": bool(np.all(diffs >= 0)),
        "duplicate_timestamps": int(np.sum(diffs == 0)),
        "median_interval_ms": float(np.median(positive) / 1000.0) if positive.size else None,
        "max_interval_ms": float(np.max(diffs) / 1000.0) if diffs.size else None,
    }


def validate_topics(
    ulog: Any,
    core_topics: tuple[str, ...] = CORE_TOPICS,
    recommended_topics: tuple[str, ...] = RECOMMENDED_TOPICS,
) -> dict[str, Any]:
    report: dict[str, Any] = {
        "core_topics": {},
        "recommended_topics": {},
        "position_validity_flags": {},
        "dropout_count": len(getattr(ulog, "dropouts", []) or []),
        "core_pass": True,
        "warnings": [],
    }

    for topic in core_topics:
        instances = topic_instances(ulog, topic)
        if not instances:
            report["core_topics"][topic] = {"present": False}
            report["core_pass"] = False
            report["warnings"].append(f"Missing core topic: {topic}")
            continue

        dataset = instances[0]
        summary = _timestamp_summary(dataset)
        missing_fields = [
            field for field in CORE_FIELDS.get(topic, ())
            if field not in dataset.data
        ]
        report["core_topics"][topic] = {
            "present": True,
            "instance": int(getattr(dataset, "multi_id", 0)),
            "missing_fields": missing_fields,
            **summary,
        }
        if missing_fields:
            report["core_pass"] = False
            report["warnings"].append(
                f"Core topic {topic} is missing fields: {missing_fields}"
            )
        if summary["finite_timestamps"] < 2:
            report["core_pass"] = False
            report["warnings"].append(
                f"Core topic {topic} has fewer than two finite timestamps."
            )
        if not summary["monotonic_non_decreasing"]:
            report["core_pass"] = False
            report["warnings"].append(
                f"Core topic {topic} timestamps are not monotonic."
            )

    position_instances = topic_instances(ulog, "vehicle_local_position")
    if position_instances:
        fields = set(position_instances[0].data.keys())
        for flag in ("xy_valid", "z_valid"):
            present = flag in fields
            report["position_validity_flags"][flag] = present
            if not present:
                report["warnings"].append(
                    f"vehicle_local_position does not contain {flag}; "
                    "corresponding estimate validity cannot be checked from this log."
                )

    for topic in recommended_topics:
        instances = topic_instances(ulog, topic)
        if not instances:
            report["recommended_topics"][topic] = {"present": False}
            report["warnings"].append(f"Missing recommended topic: {topic}")
        else:
            dataset = instances[0]
            report["recommended_topics"][topic] = {
                "present": True,
                "instance": int(getattr(dataset, "multi_id", 0)),
                **_timestamp_summary(dataset),
            }
    return report
