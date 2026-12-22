"""
PART 1 — Python & NumPy fundamentals
====================================
Implement every function marked TODO. Do not change function names or signatures.
Check your work with:   pytest tests/test_python_basics.py -v
"""
from __future__ import annotations

from typing import Any, Dict, Iterable, List

import numpy as np


# --------------------------------------------------------------------------- #
# 1A. Core Python  (no pandas / numpy in this section)
# --------------------------------------------------------------------------- #
def is_valid_email(email: Any) -> bool:
    """
    Return True if `email` looks like a valid email address, else False.

    Rules (apply after stripping surrounding whitespace):
      * it must be a string (None / NaN / numbers -> False)
      * it must contain exactly one "@"
      * the part before "@" must not be empty
      * the part after "@" must contain a "." that is not its first or last character

    >>> is_valid_email("priya@gmail.com")   -> True
    >>> is_valid_email("priya.gmail.com")   -> False
    >>> is_valid_email("priya@mail")        -> False
    """




def is_valid_email(email):
    if not isinstance(email, str):
        return False

    email = email.strip()

    if email.count("@") != 1:
        return False

    local, domain = email.split("@")

    if not local:
        return False

    if "." not in domain:
        return False

    if domain.startswith(".") or domain.endswith("."):
        return False

    return True


def normalize_city(city):
    if not isinstance(city, str):
        return city

    return " ".join(city.strip().split()).title()


def count_by_key(records, key):
    result = {}

    for record in records:
        if key in record:
            value = record[key]
            result[value] = result.get(value, 0) + 1

    return result


def chunk_list(items, size):
    if size <= 0:
        raise ValueError("Size must be greater than zero")

    return [items[i:i + size] for i in range(0, len(items), size)]


def array_stats(values):
    arr = np.asarray(values, dtype=float)
    arr = arr[~np.isnan(arr)]

    if arr.size == 0:
        raise ValueError("No valid numbers")

    return {
        "count": int(arr.size),
        "mean": round(float(np.mean(arr)), 2),
        "median": round(float(np.median(arr)), 2),
        "std": round(float(np.std(arr)), 2),
        "min": round(float(np.min(arr)), 2),
        "max": round(float(np.max(arr)), 2)
    }


def min_max_scale(values):
    arr = np.asarray(values, dtype=float)

    minimum = np.min(arr)
    maximum = np.max(arr)

    if maximum == minimum:
        return np.zeros_like(arr)

    return (arr - minimum) / (maximum - minimum)


def moving_average(values, window):
    arr = np.asarray(values, dtype=float)

    if window < 1 or window > len(arr):
        raise ValueError("Invalid window size")

    return np.convolve(
        arr,
        np.ones(window) / window,
        mode="valid"
    )
