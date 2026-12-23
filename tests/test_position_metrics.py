import numpy as np
import pandas as pd
import pytest

from px4_flight_test.metrics.position import add_position_errors, position_metrics


def test_horizontal_tracking_metrics():
    frame = pd.DataFrame(
        {
            "north_m": [0.0, 1.0, 2.0],
            "east_m": [0.0, 0.0, 0.0],
            "north_setpoint_m": [0.0, 0.0, 0.0],
            "east_setpoint_m": [0.0, 0.0, 0.0],
            "altitude_m": [5.0, 5.0, 5.0],
            "altitude_setpoint_m": [5.0, 5.0, 5.0],
        }
    )
    result = add_position_errors(frame)
    metrics = position_metrics(result)
    assert result["horizontal_error_m"].tolist() == [0.0, 1.0, 2.0]
    assert metrics["horizontal_rmse_m"] == pytest.approx(np.sqrt(5.0 / 3.0))
    assert metrics["horizontal_max_error_m"] == 2.0
    assert metrics["vertical_rmse_m"] == 0.0


def test_invalid_samples_are_not_counted_as_zero():
    frame = pd.DataFrame(
        {
            "horizontal_error_m": [0.0, np.nan, 2.0],
            "vertical_error_m": [0.0, np.nan, 1.0],
        }
    )
    metrics = position_metrics(frame)
    assert metrics["horizontal_valid_samples"] == 2
    assert metrics["horizontal_coverage_percent"] == pytest.approx(200.0 / 3.0)
