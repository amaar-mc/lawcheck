"""Tests for monad primitives and runners.

Uses the minimal Maybe type defined in tests/maybe.py.

Meta-test strategy:
- PASSES: Maybe monad satisfies all three monad laws.
- FAILS: A broken bind (that ignores the function) violates all three.
"""

from __future__ import annotations

import pytest
from hypothesis import strategies as st

from lawcheck import (
    assert_monad_associativity,
    assert_monad_left_identity,
    assert_monad_right_identity,
    holds_monad_associativity,
    holds_monad_left_identity,
    holds_monad_right_identity,
    verify_monad,
)
from tests.maybe import NOTHING, Just, Maybe, maybe_bind, maybe_eq, maybe_return

# ---------------------------------------------------------------------------
# Strategies
# ---------------------------------------------------------------------------


def maybe_int_strategy() -> st.SearchStrategy[Maybe[int]]:
    return st.one_of(
        st.just(NOTHING),
        st.integers(min_value=-100, max_value=100).map(Just),
    )


# Kleisli arrows used in tests
def double_if_positive(x: int) -> Maybe[int]:
    if x > 0:
        return Just(x * 2)
    return NOTHING


def add_ten(x: int) -> Maybe[int]:
    return Just(x + 10)


# ---------------------------------------------------------------------------
# Pure primitive tests - lawful (left identity)
# ---------------------------------------------------------------------------


def test_holds_monad_left_identity_just() -> None:
    assert (
        holds_monad_left_identity(
            maybe_return, maybe_bind, 5, double_if_positive, eq=maybe_eq
        )
        is True
    )


def test_holds_monad_left_identity_zero_to_nothing() -> None:
    # 0 is not positive so double_if_positive returns Nothing
    assert (
        holds_monad_left_identity(
            maybe_return, maybe_bind, 0, double_if_positive, eq=maybe_eq
        )
        is True
    )


def test_assert_monad_left_identity_passes() -> None:
    assert_monad_left_identity(maybe_return, maybe_bind, 3, add_ten, eq=maybe_eq)


# ---------------------------------------------------------------------------
# Pure primitive tests - lawful (right identity)
# ---------------------------------------------------------------------------


def test_holds_monad_right_identity_just() -> None:
    ma: Maybe[int] = Just(42)
    assert holds_monad_right_identity(maybe_return, maybe_bind, ma, eq=maybe_eq) is True


def test_holds_monad_right_identity_nothing() -> None:
    assert (
        holds_monad_right_identity(maybe_return, maybe_bind, NOTHING, eq=maybe_eq)
        is True
    )


def test_assert_monad_right_identity_passes() -> None:
    assert_monad_right_identity(maybe_return, maybe_bind, Just(7), eq=maybe_eq)


# ---------------------------------------------------------------------------
# Pure primitive tests - lawful (associativity)
# ---------------------------------------------------------------------------


def test_holds_monad_associativity_just() -> None:
    ma: Maybe[int] = Just(5)
    assert (
        holds_monad_associativity(
            maybe_bind, ma, double_if_positive, add_ten, eq=maybe_eq
        )
        is True
    )


def test_holds_monad_associativity_nothing() -> None:
    assert (
        holds_monad_associativity(
            maybe_bind, NOTHING, double_if_positive, add_ten, eq=maybe_eq
        )
        is True
    )


def test_assert_monad_associativity_passes() -> None:
    assert_monad_associativity(
        maybe_bind, Just(3), add_ten, double_if_positive, eq=maybe_eq
    )


# ---------------------------------------------------------------------------
# Pure primitive tests - unlawful (broken bind)
# ---------------------------------------------------------------------------


def broken_bind(ma: object, f: object) -> object:
    """Always returns Nothing regardless of input - violates all monad laws."""
    return NOTHING


def test_holds_monad_left_identity_broken_bind_false() -> None:
    # bind(ret(5), double_if_positive) = Nothing, but double_if_positive(5) = Just(10)
    assert (
        holds_monad_left_identity(
            maybe_return, broken_bind, 5, double_if_positive, eq=maybe_eq
        )
        is False
    )


def test_assert_monad_left_identity_broken_raises() -> None:
    with pytest.raises(AssertionError, match="Monad left identity violated"):
        assert_monad_left_identity(
            maybe_return, broken_bind, 5, double_if_positive, eq=maybe_eq
        )


def test_holds_monad_right_identity_broken_bind_false() -> None:
    # bind(Just(1), ret) = Nothing, but Just(1) != Nothing
    assert (
        holds_monad_right_identity(maybe_return, broken_bind, Just(1), eq=maybe_eq)
        is False
    )


def test_assert_monad_right_identity_broken_raises() -> None:
    with pytest.raises(AssertionError, match="Monad right identity violated"):
        assert_monad_right_identity(maybe_return, broken_bind, Just(1), eq=maybe_eq)


# ---------------------------------------------------------------------------
# Hypothesis runner tests - lawful
# ---------------------------------------------------------------------------


def test_verify_monad_maybe() -> None:
    verify_monad(
        maybe_return,
        maybe_bind,
        f_arrow=double_if_positive,
        g_arrow=add_ten,
        strategy=st.integers(min_value=-50, max_value=50),
        monad_strategy=maybe_int_strategy(),
        eq=maybe_eq,
    )


# ---------------------------------------------------------------------------
# Hypothesis runner tests - unlawful
# ---------------------------------------------------------------------------


def test_verify_monad_broken_bind_raises() -> None:
    with pytest.raises(AssertionError):
        verify_monad(
            maybe_return,
            broken_bind,
            f_arrow=double_if_positive,
            g_arrow=add_ten,
            strategy=st.integers(min_value=1, max_value=50),
            monad_strategy=maybe_int_strategy(),
            eq=maybe_eq,
        )
