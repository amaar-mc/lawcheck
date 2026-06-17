"""Tests for the oracle helper module."""

from __future__ import annotations

import operator
from dataclasses import dataclass

from lawcheck import by_repr_eq, lifted_eq, normalized_eq, value_eq


def test_value_eq_integers() -> None:
    assert value_eq(1, 1) is True
    assert value_eq(1, 2) is False


def test_value_eq_lists() -> None:
    assert value_eq([1, 2], [1, 2]) is True
    assert value_eq([1], [2]) is False


def test_by_repr_eq() -> None:
    assert by_repr_eq(42, 42) is True
    assert by_repr_eq([1, 2], [1, 2]) is True
    assert by_repr_eq(1, 2) is False


def test_normalized_eq_abs_value() -> None:
    abs_eq = normalized_eq(abs)
    assert abs_eq(-5, 5) is True
    assert abs_eq(3, 3) is True
    assert abs_eq(1, 2) is False


def test_normalized_eq_lower() -> None:
    lower_eq = normalized_eq(str.lower)
    assert lower_eq("Hello", "hello") is True
    assert lower_eq("ABC", "abc") is True
    assert lower_eq("a", "b") is False


def test_lifted_eq() -> None:
    @dataclass
    class Box:
        value: int

    box_eq = lifted_eq(lambda b: b.value, operator.eq)
    assert box_eq(Box(1), Box(1)) is True
    assert box_eq(Box(1), Box(2)) is False
