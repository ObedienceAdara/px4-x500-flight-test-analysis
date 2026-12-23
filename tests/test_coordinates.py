import numpy as np
import pytest

from px4_flight_test.coordinates import (
    ned_down_to_altitude,
    north_east_offset_to_lat_lon,
    quaternion_norm_error,
    quaternion_wxyz_to_euler,
)


def test_identity_quaternion_is_zero_attitude():
    roll, pitch, yaw = quaternion_wxyz_to_euler(
        np.array([[1.0, 0.0, 0.0, 0.0]])
    )
    assert roll[0] == pytest.approx(0.0)
    assert pitch[0] == pytest.approx(0.0)
    assert yaw[0] == pytest.approx(0.0)


def test_yaw_quaternion_conversion():
    angle = np.deg2rad(90.0)
    q = np.array([[np.cos(angle / 2), 0.0, 0.0, np.sin(angle / 2)]])
    _, _, yaw = quaternion_wxyz_to_euler(q)
    assert yaw[0] == pytest.approx(angle)


def test_quaternion_norm_error():
    q = np.array([[1.0, 0.0, 0.0, 0.0], [2.0, 0.0, 0.0, 0.0]])
    np.testing.assert_allclose(quaternion_norm_error(q), [0.0, 1.0])


def test_ned_down_sign():
    np.testing.assert_allclose(
        ned_down_to_altitude(np.array([0.0, -5.0, -8.0])),
        [0.0, 5.0, 8.0],
    )


def test_local_north_offset_increases_latitude():
    latitude, longitude = north_east_offset_to_lat_lon(0.0, 0.0, 20.0, 0.0)
    assert latitude > 0.0
    assert longitude == pytest.approx(0.0)
    assert (latitude - 0.0) * 111_000 == pytest.approx(20.0, rel=0.01)


def test_local_east_offset_increases_longitude():
    latitude, longitude = north_east_offset_to_lat_lon(0.0, 0.0, 0.0, 20.0)
    assert latitude == pytest.approx(0.0)
    assert longitude > 0.0
    assert longitude * 111_000 == pytest.approx(20.0, rel=0.01)


def test_local_offset_rejects_non_finite_input():
    with pytest.raises(ValueError):
        north_east_offset_to_lat_lon(0.0, 0.0, np.nan, 0.0)


def test_local_offset_rejects_invalid_latitude():
    with pytest.raises(ValueError):
        north_east_offset_to_lat_lon(91.0, 0.0, 1.0, 1.0)
