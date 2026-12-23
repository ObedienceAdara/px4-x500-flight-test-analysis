import numpy as np
import pytest

from px4_flight_test.metrics.trajectory import trajectory_metrics


def test_path_length_on_simple_path():
    result = trajectory_metrics(
        np.array([0.0, 0.1, 0.2]),
        np.array([0.0, 1.0, 1.0]),
        np.array([0.0, 0.0, 1.0]),
        np.array([0.0, 0.0, 0.0]),
    )
    assert result["measured_path_length_m"] == pytest.approx(2.0)


def test_path_length_does_not_bridge_long_gap():
    result = trajectory_metrics(
        np.array([0.0, 0.1, 5.0, 5.1]),
        np.array([0.0, 1.0, 100.0, 101.0]),
        np.zeros(4),
        np.zeros(4),
        max_segment_gap_s=0.5,
    )
    assert result["measured_path_length_m"] == pytest.approx(2.0)
    assert result["skipped_segments"] == 1
