"""Tests for group primitives and runners.

Meta-test strategy:
- PASSES: int addition with inverse = negation is a group (and an abelian
  group, since addition is commutative).
- FAILS: the non-negative integers (naturals) under addition are a genuine
  monoid, but no function N -> N can satisfy the group inverse laws (there is
  no natural number that "undoes" 5 by addition and stays in N). Modeling the
  best a caller could do -- returning 0 for every input -- must falsify the
  inverse law specifically, with the underlying monoid laws still holding.
"""

from __future__ import annotations

import operator

import pytest
from hypothesis import strategies as st

from lawcheck import (
    assert_left_inverse,
    assert_right_inverse,
    holds_left_inverse,
    holds_right_inverse,
    verify_abelian_group,
    verify_group,
)


def naturals_inverse(x: int) -> int:
    """The only value a function N -> N can return; wrong for every x != 0."""
    return 0


# ---------------------------------------------------------------------------
# Pure primitive tests - lawful
# ---------------------------------------------------------------------------


def test_holds_left_inverse_int_addition_true() -> None:
    assert holds_left_inverse(operator.add, operator.neg, 0, 5, eq=operator.eq) is True
    assert holds_left_inverse(operator.add, operator.neg, 0, -3, eq=operator.eq) is True


def test_holds_right_inverse_int_addition_true() -> None:
    assert holds_right_inverse(operator.add, operator.neg, 0, 5, eq=operator.eq) is True


def test_assert_left_inverse_passes() -> None:
    assert_left_inverse(operator.add, operator.neg, 0, 7, eq=operator.eq)


def test_assert_right_inverse_passes() -> None:
    assert_right_inverse(operator.add, operator.neg, 0, 7, eq=operator.eq)


# ---------------------------------------------------------------------------
# Pure primitive tests - unlawful
# ---------------------------------------------------------------------------


def test_holds_left_inverse_naturals_false() -> None:
    result = holds_left_inverse(operator.add, naturals_inverse, 0, 5, eq=operator.eq)
    assert result is False


def test_holds_right_inverse_naturals_false() -> None:
    result = holds_right_inverse(operator.add, naturals_inverse, 0, 5, eq=operator.eq)
    assert result is False


def test_assert_left_inverse_raises() -> None:
    with pytest.raises(AssertionError, match="Left inverse violated"):
        assert_left_inverse(operator.add, naturals_inverse, 0, 5, eq=operator.eq)


def test_assert_right_inverse_raises() -> None:
    with pytest.raises(AssertionError, match="Right inverse violated"):
        assert_right_inverse(operator.add, naturals_inverse, 0, 5, eq=operator.eq)


# ---------------------------------------------------------------------------
# Hypothesis runner tests - lawful
# ---------------------------------------------------------------------------


def test_verify_group_int_addition() -> None:
    verify_group(operator.add, 0, operator.neg, strategy=st.integers(), eq=operator.eq)


def test_verify_abelian_group_int_addition() -> None:
    verify_abelian_group(
        operator.add, 0, operator.neg, strategy=st.integers(), eq=operator.eq
    )


# ---------------------------------------------------------------------------
# Hypothesis runner tests - unlawful (runner must detect and raise, for the
# right law)
# ---------------------------------------------------------------------------


def test_verify_group_naturals_raises_on_inverse_not_incidentally() -> None:
    """Non-negative ints under addition form a real monoid (verify_monoid
    inside verify_group would pass on its own), so the failure must come
    specifically from the inverse check, not an incidental monoid failure."""
    with pytest.raises(AssertionError, match="inverse violated"):
        verify_group(
            operator.add,
            0,
            naturals_inverse,
            strategy=st.integers(min_value=0, max_value=100),
            eq=operator.eq,
        )


def test_verify_abelian_group_naturals_raises_on_inverse() -> None:
    with pytest.raises(AssertionError, match="inverse violated"):
        verify_abelian_group(
            operator.add,
            0,
            naturals_inverse,
            strategy=st.integers(min_value=0, max_value=100),
            eq=operator.eq,
        )
