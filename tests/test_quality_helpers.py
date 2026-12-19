from types import SimpleNamespace

import numpy as np

from px4_flight_test.quality import validate_topics


class FakeULog:
    def __init__(self):
        self.data_list = [
            SimpleNamespace(
                name="vehicle_local_position",
                multi_id=0,
                data={"timestamp": np.array([0, 20_000, 40_000])},
            ),
            SimpleNamespace(
                name="vehicle_local_position_setpoint",
                multi_id=0,
                data={"timestamp": np.array([0, 20_000, 40_000])},
            ),
        ]
        self.dropouts = []


def test_core_topics_pass_and_recommended_topics_warn():
    result = validate_topics(FakeULog())
    assert result["core_pass"] is True
    assert result["core_topics"]["vehicle_local_position"]["present"] is True
    assert result["recommended_topics"]["vehicle_attitude"]["present"] is False
    assert any("Missing recommended topic" in item for item in result["warnings"])
