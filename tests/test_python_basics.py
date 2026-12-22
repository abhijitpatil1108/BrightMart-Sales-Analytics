"""Self-check tests for PART 1. Run:  pytest tests/test_python_basics.py -v"""
import math

import numpy as np
import pytest

from src.python_basics import (
    array_stats,
    chunk_list,
    count_by_key,
    is_valid_email,
    min_max_scale,
    moving_average,
    normalize_city,
)


@pytest.mark.parametrize(
    "email, expected",
    [
        ("priya.sharma@gmail.com", True),
        ("  a@b.in ", True),
        ("no-at-symbol.com", False),
        ("two@@signs.com", False),
        ("@missinglocal.com", False),
        ("user@nodot", False),
        ("user@.com", False),
        ("", False),
        (None, False),
        (float("nan"), False),
    ],
)
def test_is_valid_email(email, expected):
    assert is_valid_email(email) is expected


@pytest.mark.parametrize(
    "raw, expected",
    [("kolkata", "Kolkata"), ("  MUMBAI ", "Mumbai"), ("new   delhi", "New Delhi"), ("Pune", "Pune")],
)
def test_normalize_city(raw, expected):
    assert normalize_city(raw) == expected


def test_count_by_key():
    records = [{"city": "Pune"}, {"city": "Delhi"}, {"city": "Pune"}, {"name": "no city"}]
    assert count_by_key(records, "city") == {"Pune": 2, "Delhi": 1}


def test_chunk_list():
    assert chunk_list([1, 2, 3, 4, 5], 2) == [[1, 2], [3, 4], [5]]
    assert chunk_list([], 3) == []
    with pytest.raises(ValueError):
        chunk_list([1, 2], 0)


def test_array_stats_ignores_nan():
    stats = array_stats([10, 20, float("nan"), 30, 40])
    assert stats == {"count": 4, "mean": 25.0, "median": 25.0, "std": 11.18, "min": 10.0, "max": 40.0}


def test_min_max_scale():
    result = min_max_scale([10, 20, 30])
    assert isinstance(result, np.ndarray)
    assert np.allclose(result, [0.0, 0.5, 1.0])
    assert np.allclose(min_max_scale([5, 5, 5]), [0, 0, 0])


def test_moving_average():
    result = moving_average([1, 2, 3, 4, 5], 3)
    assert isinstance(result, np.ndarray)
    assert np.allclose(result, [2.0, 3.0, 4.0])
    with pytest.raises(ValueError):
        moving_average([1, 2], 5)
    assert math.isclose(moving_average([4, 8], 2)[0], 6.0)
