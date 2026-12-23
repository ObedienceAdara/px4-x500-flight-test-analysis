import numpy as np
import pandas as pd
import pytest

from px4_flight_test.metrics.altitude import altitude_metrics, detect_altitude_steps


def test_step_response_detects_step_and_settling():
    t = np.arange(0.0, 8.0, 0.1)
    sp = np.where(t < 1.0, 5.0, 8.0)
    h = np.where(t < 1.0, 5.0, 8.0)
    result = detect_altitude_steps(t, h, sp)
    assert len(result) == 1
    assert result[0]["direction"] == "up"
    assert result[0]["overshoot_percent"] == pytest.approx(0.0)
    assert result[0]["settled"] is True
    assert result[0]["settling_time_s"] == pytest.approx(0.0)


def test_step_response_overshoot():
    t = np.arange(0.0, 8.0, 0.1)
    sp = np.where(t < 1.0, 5.0, 8.0)
    h = np.where(t < 1.5, 5.0, np.where(t < 2.0, 8.6, 8.0))
    result = detect_altitude_steps(t, h, sp)
    assert len(result) == 1
    assert result[0]["overshoot_percent"] == pytest.approx(20.0)


def test_no_step_below_threshold():
    t = np.arange(0.0, 3.0, 0.1)
    sp = np.linspace(5.0, 5.2, len(t))
    h = sp.copy()
    assert detect_altitude_steps(t, h, sp, min_step_m=0.5) == []


def test_altitude_metrics_returns_error_summary():
    frame = pd.DataFrame(
        {
            "time_s": [0.0, 1.0, 2.0],
            "altitude_m": [5.0, 6.0, 7.0],
            "altitude_setpoint_m": [5.0, 5.0, 5.0],
        }
    )
    result = altitude_metrics(frame)
    assert result["vertical_rmse_m"] == pytest.approx(np.sqrt(5.0 / 3.0))
