"""ULog loading and robust topic/field extraction."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from pyulog import ULog


def load_ulog(path: str | Path) -> ULog:
    log_path = Path(path)
    if not log_path.is_file():
        raise FileNotFoundError(f"ULog file not found: {log_path}")
    if log_path.stat().st_size == 0:
        raise ValueError(f"ULog file is empty: {log_path}")
    try:
        return ULog(str(log_path))
    except Exception as exc:
        raise ValueError(f"Could not parse ULog '{log_path}': {exc}") from exc


def topic_instances(ulog: ULog, topic_name: str) -> list[Any]:
    return sorted(
        (item for item in ulog.data_list if item.name == topic_name),
        key=lambda item: getattr(item, "multi_id", 0),
    )


def get_topic(ulog: ULog, topic_name: str, instance: int = 0) -> Any:
    matches = topic_instances(ulog, topic_name)
    if not matches:
        available = sorted({item.name for item in ulog.data_list})
        raise KeyError(
            f"Topic '{topic_name}' is absent. Available topics: {available}"
        )
    for dataset in matches:
        if getattr(dataset, "multi_id", 0) == instance:
            return dataset
    if instance == 0:
        return matches[0]
    raise KeyError(
        f"Topic '{topic_name}' has no instance {instance}; "
        f"available instances: {[getattr(x, 'multi_id', 0) for x in matches]}"
    )


def list_topics(ulog: ULog) -> list[dict[str, Any]]:
    rows = []
    for dataset in sorted(
        ulog.data_list,
        key=lambda item: (item.name, getattr(item, "multi_id", 0)),
    ):
        timestamp = np.asarray(dataset.data.get("timestamp", []))
        rows.append(
            {
                "topic": dataset.name,
                "instance": int(getattr(dataset, "multi_id", 0)),
                "samples": int(timestamp.size),
                "fields": sorted(dataset.data.keys()),
                "first_timestamp_us": int(timestamp[0]) if timestamp.size else None,
                "last_timestamp_us": int(timestamp[-1]) if timestamp.size else None,
            }
        )
    return rows


def topic_frame(dataset: Any) -> pd.DataFrame:
    columns: dict[str, np.ndarray] = {}
    lengths = set()
    for name, values in dataset.data.items():
        arr = np.asarray(values)
        if arr.ndim == 0:
            arr = arr.reshape(1)
        columns[name] = arr
        lengths.add(len(arr))
    if not columns:
        return pd.DataFrame()
    if len(lengths) != 1:
        raise ValueError(
            f"Inconsistent field lengths in topic {dataset.name}: {sorted(lengths)}"
        )
    return pd.DataFrame(columns)


def scalar_field(dataset: Any, field: str) -> np.ndarray:
    if field not in dataset.data:
        raise KeyError(
            f"Field '{field}' is absent from {dataset.name}. "
            f"Available fields: {sorted(dataset.data.keys())}"
        )
    arr = np.asarray(dataset.data[field])
    if arr.ndim != 1:
        raise ValueError(
            f"Field '{field}' in {dataset.name} is not scalar (shape={arr.shape})"
        )
    return arr.astype(float, copy=False)


def vector_field(dataset: Any, field: str, width: int) -> np.ndarray:
    """Read a vector represented as an n×width array or indexed ULog fields."""
    if field in dataset.data:
        arr = np.asarray(dataset.data[field])
        if arr.ndim == 2 and arr.shape[1] == width:
            return arr.astype(float, copy=False)
        if arr.ndim == 1 and arr.dtype == object:
            try:
                result = np.vstack(arr)
                if result.shape[1] == width:
                    return result.astype(float, copy=False)
            except (TypeError, ValueError):
                pass

    pieces = []
    for index in range(width):
        key = f"{field}[{index}]"
        if key not in dataset.data:
            raise KeyError(
                f"Vector field '{field}' (width {width}) is absent from "
                f"{dataset.name}. Available fields: {sorted(dataset.data.keys())}"
            )
        pieces.append(np.asarray(dataset.data[key], dtype=float))
    return np.column_stack(pieces)
