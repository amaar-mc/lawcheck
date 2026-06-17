"""Tests for commutativity primitives and runners.

Meta-test strategy:
- PASSES: int addition, max, min.
- FAILS: int subtraction and list concatenation are NOT commutative.
"""

from __future__ import annotations

import operator

import pytest
from hypothesis import strategies as st

from lawcheck import assert_commutative, holds_commutative, verify_commutative

# ---------------------------------------------------------------------------
# Pure primitive tests - lawful
# ---------------------------------------------------------------------------


def test_holds_commutative_int_addition_true() -> None:
    assert holds_commutative(operator.add, 3, 5, eq=operator.eq) is True
    assert holds_commutative(operator.add, -1, 100, eq=operator.eq) is True


def test_holds_commutative_max_true() -> None:
    assert holds_commutative(max, 3, 7, eq=operator.eq) is True


def test_assert_commutative_passes() -> None:
    assert_commutative(operator.add, 10, 20, eq=operator.eq)


# ---------------------------------------------------------------------------
# Pure primitive tests - unlawful
# ---------------------------------------------------------------------------


def test_holds_commutative_subtraction_false() -> None:
    assert holds_commutative(operator.sub, 1, 2, eq=operator.eq) is False


def test_holds_commutative_list_concat_false() -> None:
    assert holds_commutative(operator.add, [1], [2], eq=operator.eq) is False


def test_assert_commutative_subtraction_raises() -> None:
    with pytest.raises(AssertionError, match="Commutativity violated"):
        assert_commutative(operator.sub, 1, 2, eq=operator.eq)


# ---------------------------------------------------------------------------
# Hypothesis runner tests - lawful
# ---------------------------------------------------------------------------


def test_verify_commutative_int_addition() -> None:
    verify_commutative(operator.add, strategy=st.integers(), eq=operator.eq)


def test_verify_commutative_max() -> None:
    verify_commutative(max, strategy=st.integers(), eq=operator.eq)


# ---------------------------------------------------------------------------
# Hypothesis runner tests - unlawful
# ---------------------------------------------------------------------------


def test_verify_commutative_subtraction_raises() -> None:
    with pytest.raises(AssertionError):
        verify_commutative(operator.sub, strategy=st.integers(), eq=operator.eq)


def test_verify_commutative_list_concat_raises() -> None:
    with pytest.raises(AssertionError):
        verify_commutative(
            operator.add,
            strategy=st.lists(
                st.integers(min_value=0, max_value=5),
                min_size=1,
                max_size=3,
            ),
            eq=operator.eq,
        )
