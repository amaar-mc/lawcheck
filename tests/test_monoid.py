"""Tests for monoid primitives and runners.

Meta-test strategy:
- PASSES: int addition with unit 0; list concat with unit [].
- FAILS: int subtraction violates associativity; a wrong unit violates identity.
  The primitives and runners must detect these.
"""

from __future__ import annotations

import operator

import pytest
from hypothesis import strategies as st

from lawcheck import (
    assert_left_identity,
    assert_right_identity,
    holds_left_identity,
    holds_right_identity,
    verify_monoid,
)

# ---------------------------------------------------------------------------
# Pure primitive tests - lawful
# ---------------------------------------------------------------------------


def test_holds_left_identity_int_add() -> None:
    assert holds_left_identity(operator.add, 0, 42, eq=operator.eq) is True
    assert holds_left_identity(operator.add, 0, -7, eq=operator.eq) is True


def test_holds_right_identity_int_add() -> None:
    assert holds_right_identity(operator.add, 0, 42, eq=operator.eq) is True
    assert holds_right_identity(operator.add, 0, -7, eq=operator.eq) is True


def test_holds_left_identity_list_concat() -> None:
    assert holds_left_identity(operator.add, [], [1, 2], eq=operator.eq) is True


def test_holds_right_identity_list_concat() -> None:
    assert holds_right_identity(operator.add, [], [1, 2], eq=operator.eq) is True


def test_assert_left_identity_passes() -> None:
    assert_left_identity(operator.add, 0, 99, eq=operator.eq)


def test_assert_right_identity_passes() -> None:
    assert_right_identity(operator.add, 0, 99, eq=operator.eq)


# ---------------------------------------------------------------------------
# Pure primitive tests - unlawful
# ---------------------------------------------------------------------------


def test_holds_left_identity_wrong_unit_false() -> None:
    # unit=1 is wrong for addition
    assert holds_left_identity(operator.add, 1, 5, eq=operator.eq) is False


def test_assert_left_identity_raises() -> None:
    with pytest.raises(AssertionError, match="Left identity violated"):
        assert_left_identity(operator.add, 1, 5, eq=operator.eq)


def test_assert_right_identity_raises() -> None:
    with pytest.raises(AssertionError, match="Right identity violated"):
        assert_right_identity(operator.add, 1, 5, eq=operator.eq)


# ---------------------------------------------------------------------------
# Hypothesis runner tests - lawful
# ---------------------------------------------------------------------------


def test_verify_monoid_int_addition() -> None:
    verify_monoid(operator.add, 0, strategy=st.integers(), eq=operator.eq)


def test_verify_monoid_list_concat() -> None:
    verify_monoid(
        operator.add,
        [],
        strategy=st.lists(st.integers(), max_size=5),
        eq=operator.eq,
    )


def test_verify_monoid_string_concat() -> None:
    verify_monoid(operator.add, "", strategy=st.text(max_size=10), eq=operator.eq)


# ---------------------------------------------------------------------------
# Hypothesis runner tests - unlawful
# ---------------------------------------------------------------------------


def test_verify_monoid_subtraction_raises() -> None:
    """int subtraction is not a monoid; runner must find a counterexample."""
    with pytest.raises(AssertionError):
        verify_monoid(operator.sub, 0, strategy=st.integers(), eq=operator.eq)
