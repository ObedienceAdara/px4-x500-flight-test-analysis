from types import SimpleNamespace

import numpy as np

from px4_flight_test.quality import validate_topics


class FakeULog:
    def __init__(self):
        timestamps = np.array([0, 20_000, 40_000])
        self.data_list = [
            SimpleNamespace(
                name="vehicle_local_position",
                multi_id=0,
                data={
                    "timestamp": timestamps,
                    "x": np.array([0.0, 0.1, 0.2]),
                    "y": np.array([0.0, 0.0, 0.0]),
                    "z": np.array([0.0, 0.0, 0.0]),
                    "xy_valid": np.array([True, True, True]),
                    "z_valid": np.array([True, True, True]),
                },
            ),
            SimpleNamespace(
                name="vehicle_local_position_setpoint",
                multi_id=0,
                data={
                    "timestamp": timestamps,
                    "x": np.array([0.0, 0.1, 0.2]),
                    "y": np.array([0.0, 0.0, 0.0]),
                    "z": np.array([0.0, 0.0, 0.0]),
                },
            ),
        ]
        self.dropouts = []


def test_core_topics_pass_and_recommended_topics_warn():
    result = validate_topics(FakeULog())
    assert result["core_pass"] is True
    assert result["core_topics"]["vehicle_local_position"]["present"] is True
    assert result["position_validity_flags"]["xy_valid"] is True
    assert result["position_validity_flags"]["z_valid"] is True
    assert result["recommended_topics"]["vehicle_attitude"]["present"] is False
    assert any("Missing recommended topic" in item for item in result["warnings"])
