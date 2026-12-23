import numpy as np
import pytest

from px4_flight_test.preprocessing import (
    interpolate_valid_segments,
    relative_seconds,
)


def test_relative_seconds_uses_first_sample_as_origin():
    ts = np.array([1_000_000, 1_020_000, 1_040_000])
    np.testing.assert_allclose(relative_seconds(ts), [0.0, 0.02, 0.04])


def test_relative_seconds_supports_shared_origin():
    ts = np.array([1_020_000, 1_040_000])
    np.testing.assert_allclose(
        relative_seconds(ts, origin_us=1_000_000), [0.02, 0.04]
    )


def test_interpolation_does_not_extrapolate():
    result = interpolate_valid_segments(
        np.array([1.0, 2.0]),
        np.array([10.0, 20.0]),
        np.array([0.0, 1.5, 2.0, 3.0]),
        max_gap_s=2.0,
    )
    assert np.isnan(result[0])
    assert result[1] == pytest.approx(15.0)
    assert result[2] == pytest.approx(20.0)
    assert np.isnan(result[3])


def test_interpolation_does_not_bridge_long_time_gap():
    result = interpolate_valid_segments(
        np.array([0.0, 0.1, 2.0, 2.1]),
        np.array([0.0, 1.0, 20.0, 21.0]),
        np.array([0.05, 1.0, 2.05]),
        max_gap_s=0.5,
    )
    assert result[0] == pytest.approx(0.5)
    assert np.isnan(result[1])
    assert result[2] == pytest.approx(20.5)


def test_interpolation_breaks_at_nan_source_sample():
    result = interpolate_valid_segments(
        np.array([0.0, 0.1, 0.2, 0.3]),
        np.array([0.0, 1.0, np.nan, 3.0]),
        np.array([0.05, 0.15, 0.3]),
        max_gap_s=0.5,
    )
    assert result[0] == pytest.approx(0.5)
    assert np.isnan(result[1])
    assert np.isnan(result[2])
