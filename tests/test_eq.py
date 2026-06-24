"""Tests for Eq (equivalence relation) primitives and runners.

Meta-test strategy:
- PASSES: built-in == on int, float, and str is reflexive, symmetric, and
  transitive.
- FAILS: a "within 1" closeness relation is reflexive and symmetric but NOT
  transitive (1 ~ 2 and 2 ~ 3 but not 1 ~ 3); the primitive and runner must
  detect this and raise on the transitivity law.
"""

from __future__ import annotations

import operator

import pytest
from hypothesis import strategies as st

from lawcheck import (
    assert_eq_reflexive,
    assert_eq_symmetric,
    assert_eq_transitive,
    holds_eq_reflexive,
    holds_eq_symmetric,
    holds_eq_transitive,
    verify_eq,
)


def within_one(a: int, b: int) -> bool:
    """Closeness relation: reflexive and symmetric, but not transitive."""
    return abs(a - b) <= 1


# ---------------------------------------------------------------------------
# Pure primitive tests - lawful
# ---------------------------------------------------------------------------


def test_holds_eq_reflexive_true() -> None:
    assert holds_eq_reflexive(operator.eq, 5) is True
    assert holds_eq_reflexive(operator.eq, "abc") is True


def test_holds_eq_symmetric_true() -> None:
    assert holds_eq_symmetric(operator.eq, 1, 1) is True
    assert holds_eq_symmetric(operator.eq, 1, 2) is True


def test_holds_eq_transitive_true() -> None:
    assert holds_eq_transitive(operator.eq, 1, 1, 1) is True
    assert holds_eq_transitive(operator.eq, 1, 2, 3) is True


def test_assert_eq_reflexive_passes() -> None:
    assert_eq_reflexive(operator.eq, 42)


def test_assert_eq_symmetric_passes() -> None:
    assert_eq_symmetric(operator.eq, "a", "b")


def test_assert_eq_transitive_passes() -> None:
    assert_eq_transitive(operator.eq, 1, 2, 3)


# ---------------------------------------------------------------------------
# Pure primitive tests - unlawful (within_one is not transitive)
# ---------------------------------------------------------------------------


def test_within_one_is_reflexive_and_symmetric() -> None:
    assert holds_eq_reflexive(within_one, 5) is True
    assert holds_eq_symmetric(within_one, 1, 2) is True


def test_holds_eq_transitive_within_one_false() -> None:
    # 1 ~ 2 and 2 ~ 3, but 1 is not within 1 of 3.
    assert holds_eq_transitive(within_one, 1, 2, 3) is False


def test_assert_eq_transitive_within_one_raises() -> None:
    with pytest.raises(AssertionError, match="Eq transitivity violated"):
        assert_eq_transitive(within_one, 1, 2, 3)


# ---------------------------------------------------------------------------
# Hypothesis runner tests - lawful
# ---------------------------------------------------------------------------


def test_verify_eq_int() -> None:
    verify_eq(operator.eq, strategy=st.integers())


def test_verify_eq_float() -> None:
    verify_eq(
        operator.eq,
        strategy=st.floats(allow_nan=False, allow_infinity=False),
    )


def test_verify_eq_str() -> None:
    verify_eq(operator.eq, strategy=st.text(max_size=5))


# ---------------------------------------------------------------------------
# Hypothesis runner tests - unlawful (runner must detect and raise)
# ---------------------------------------------------------------------------


def test_verify_eq_within_one_raises() -> None:
    """The within_one relation is not transitive; the runner must find it."""
    with pytest.raises(AssertionError):
        verify_eq(within_one, strategy=st.integers(min_value=0, max_value=2))
