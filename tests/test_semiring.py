"""Tests for semiring primitives and runners.

Meta-test strategy:
- PASSES: int under (+, *) with zero=0, one=1 is a semiring.
- FAILS (distributivity, isolated): bitwise AND is a genuine associative
  operation with identity -1 (all bits set, so ``-1 & x == x`` for every
  int), and 0 annihilates it (``0 & x == 0`` always), but AND does not
  distribute over addition. Using it as ``mul`` alongside ordinary addition
  passes the additive monoid, multiplicative monoid, and annihilation checks,
  so the failure must come specifically from distributivity.
- FAILS (annihilation, isolated): a deliberately wrong ``mul`` (ordinary
  addition standing in for multiplication) breaks annihilation directly.
- FAILS (annihilation, isolated at the runner level): the classic (max, +)
  "tropical" semiring needs an actual negative infinity as its additive
  identity. A large finite stand-in is still a genuine additive commutative
  monoid identity for max, and ordinary addition still distributes correctly
  over max, but the stand-in does not annihilate under +, so only
  annihilation must fail.
"""

from __future__ import annotations

import operator

import pytest
from hypothesis import strategies as st

from lawcheck import (
    assert_left_annihilation,
    assert_left_distributive,
    assert_right_annihilation,
    assert_right_distributive,
    holds_left_annihilation,
    holds_left_distributive,
    holds_right_annihilation,
    holds_right_distributive,
    verify_semiring,
)

TROPICAL_ZERO = -1_000_000  # finite stand-in for -infinity; breaks annihilation


def broken_mul_as_add(a: int, b: int) -> int:
    """Deliberately wrong: uses addition where multiplication is expected."""
    return a + b


# ---------------------------------------------------------------------------
# Pure primitive tests - lawful
# ---------------------------------------------------------------------------


def test_holds_left_distributive_int_true() -> None:
    assert (
        holds_left_distributive(operator.add, operator.mul, 2, 3, 4, eq=operator.eq)
        is True
    )


def test_holds_right_distributive_int_true() -> None:
    assert (
        holds_right_distributive(operator.add, operator.mul, 2, 3, 4, eq=operator.eq)
        is True
    )


def test_holds_left_annihilation_int_true() -> None:
    assert holds_left_annihilation(operator.mul, 0, 42, eq=operator.eq) is True


def test_holds_right_annihilation_int_true() -> None:
    assert holds_right_annihilation(operator.mul, 0, 42, eq=operator.eq) is True


def test_assert_distributive_and_annihilation_pass() -> None:
    assert_left_distributive(operator.add, operator.mul, 2, 3, 4, eq=operator.eq)
    assert_right_distributive(operator.add, operator.mul, 2, 3, 4, eq=operator.eq)
    assert_left_annihilation(operator.mul, 0, 42, eq=operator.eq)
    assert_right_annihilation(operator.mul, 0, 42, eq=operator.eq)


# ---------------------------------------------------------------------------
# Pure primitive tests - unlawful
# ---------------------------------------------------------------------------


def test_holds_left_distributive_broken_mul_false() -> None:
    # mul(2, add(3, 4)) = 2 + 7 = 9, but add(mul(2, 3), mul(2, 4)) = 5 + 6 = 11
    assert (
        holds_left_distributive(
            operator.add, broken_mul_as_add, 2, 3, 4, eq=operator.eq
        )
        is False
    )


def test_assert_left_distributive_raises() -> None:
    with pytest.raises(AssertionError, match="Left distributivity violated"):
        assert_left_distributive(
            operator.add, broken_mul_as_add, 2, 3, 4, eq=operator.eq
        )


def test_holds_right_distributive_broken_mul_false() -> None:
    assert (
        holds_right_distributive(
            operator.add, broken_mul_as_add, 2, 3, 4, eq=operator.eq
        )
        is False
    )


def test_assert_right_distributive_raises() -> None:
    with pytest.raises(AssertionError, match="Right distributivity violated"):
        assert_right_distributive(
            operator.add, broken_mul_as_add, 2, 3, 4, eq=operator.eq
        )


def test_holds_left_annihilation_broken_mul_false() -> None:
    # mul(zero, x) = 0 + 5 = 5 != 0
    assert holds_left_annihilation(broken_mul_as_add, 0, 5, eq=operator.eq) is False


def test_holds_right_annihilation_broken_mul_false() -> None:
    assert holds_right_annihilation(broken_mul_as_add, 0, 5, eq=operator.eq) is False


def test_assert_left_annihilation_raises() -> None:
    with pytest.raises(AssertionError, match="Left annihilation violated"):
        assert_left_annihilation(broken_mul_as_add, 0, 5, eq=operator.eq)


def test_assert_right_annihilation_raises() -> None:
    with pytest.raises(AssertionError, match="Right annihilation violated"):
        assert_right_annihilation(broken_mul_as_add, 0, 5, eq=operator.eq)


# ---------------------------------------------------------------------------
# Hypothesis runner tests - lawful
# ---------------------------------------------------------------------------


def test_verify_semiring_int() -> None:
    verify_semiring(
        operator.add, operator.mul, 0, 1, strategy=st.integers(), eq=operator.eq
    )


# ---------------------------------------------------------------------------
# Hypothesis runner tests - unlawful (runner must detect and raise, for the
# right law, not incidentally)
# ---------------------------------------------------------------------------


def test_verify_semiring_and_raises_on_distributivity_not_incidentally() -> None:
    """Bitwise AND is a real associative operation with identity -1, and 0
    annihilates it, so the additive monoid, multiplicative monoid, and
    annihilation checks all pass; only distributivity must fail."""
    with pytest.raises(AssertionError, match="[Dd]istributivity violated"):
        verify_semiring(
            operator.add,
            operator.and_,
            0,
            -1,
            strategy=st.integers(min_value=0, max_value=50),
            eq=operator.eq,
        )


def test_verify_semiring_tropical_raises_on_annihilation_not_incidentally() -> None:
    """The (max, +) tropical semiring is associative, commutative under max,
    has identity TROPICAL_ZERO for max and 0 for +, and + distributes over
    max, so every law except annihilation holds; only annihilation must fail
    because a finite stand-in for -infinity does not absorb under +."""
    with pytest.raises(AssertionError, match="[Aa]nnihilation violated"):
        verify_semiring(
            max,
            operator.add,
            TROPICAL_ZERO,
            0,
            strategy=st.integers(min_value=-1000, max_value=1000),
            eq=operator.eq,
        )
