import numpy as np
import pytest

from px4_flight_test.metrics.angular_rate import angular_rate_metrics


def test_per_axis_rate_rmse():
    measured = np.array([[1.0, 2.0, 3.0], [1.0, 2.0, 3.0]])
    target = np.zeros((2, 3))
    metrics = angular_rate_metrics(measured, target)
    assert metrics["roll_rate_rmse_rad_s"] == pytest.approx(1.0)
    assert metrics["pitch_rate_rmse_rad_s"] == pytest.approx(2.0)
    assert metrics["yaw_rate_rmse_rad_s"] == pytest.approx(3.0)
