"""Tests for semigroup primitives and runners.

Meta-test strategy:
- PASSES: int addition and list concatenation are associative.
- FAILS: int subtraction is NOT associative; the primitive and runner must
  detect this and raise.
"""

from __future__ import annotations

import operator

import pytest
from hypothesis import strategies as st

from lawcheck import assert_associative, holds_associative, verify_semigroup

# ---------------------------------------------------------------------------
# Pure primitive tests - lawful (int addition)
# ---------------------------------------------------------------------------


def test_holds_associative_int_addition_true() -> None:
    assert holds_associative(operator.add, 1, 2, 3, eq=operator.eq) is True
    assert holds_associative(operator.add, 0, 0, 0, eq=operator.eq) is True
    assert holds_associative(operator.add, -5, 10, -3, eq=operator.eq) is True


def test_assert_associative_int_addition_passes() -> None:
    assert_associative(operator.add, 1, 2, 3, eq=operator.eq)


# ---------------------------------------------------------------------------
# Pure primitive tests - lawful (list concatenation)
# ---------------------------------------------------------------------------


def test_holds_associative_list_concat_true() -> None:
    assert holds_associative(operator.add, [1], [2], [3], eq=operator.eq) is True
    assert holds_associative(operator.add, [], [1, 2], [3], eq=operator.eq) is True


# ---------------------------------------------------------------------------
# Pure primitive tests - unlawful (int subtraction)
# ---------------------------------------------------------------------------


def test_holds_associative_subtraction_false() -> None:
    # (1 - 2) - 3 = -4, but 1 - (2 - 3) = 2
    assert holds_associative(operator.sub, 1, 2, 3, eq=operator.eq) is False


def test_assert_associative_subtraction_raises() -> None:
    with pytest.raises(AssertionError, match="Associativity violated"):
        assert_associative(operator.sub, 1, 2, 3, eq=operator.eq)


# ---------------------------------------------------------------------------
# Hypothesis runner tests - lawful
# ---------------------------------------------------------------------------


def test_verify_semigroup_int_addition() -> None:
    verify_semigroup(operator.add, strategy=st.integers(), eq=operator.eq)


def test_verify_semigroup_list_concat() -> None:
    verify_semigroup(
        operator.add,
        strategy=st.lists(st.integers(), max_size=5),
        eq=operator.eq,
    )


def test_verify_semigroup_max_int() -> None:
    """max is a commutative idempotent semigroup on integers."""
    verify_semigroup(max, strategy=st.integers(), eq=operator.eq)


# ---------------------------------------------------------------------------
# Hypothesis runner tests - unlawful (runner must detect and raise)
# ---------------------------------------------------------------------------


def test_verify_semigroup_subtraction_raises() -> None:
    """Hypothesis must find a counterexample for subtraction."""
    with pytest.raises(AssertionError):
        verify_semigroup(operator.sub, strategy=st.integers(), eq=operator.eq)
