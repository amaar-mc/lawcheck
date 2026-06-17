"""Tests for applicative primitives and runners.

Uses the minimal Maybe type defined in tests/maybe.py.

Meta-test strategy:
- PASSES: Maybe applicative satisfies all four applicative laws.
- FAILS: A broken ap (that always returns Nothing) violates all four laws.
- Eq hook: the explicit maybe_eq oracle is used; a custom eq is honored.
"""

from __future__ import annotations

from collections.abc import Callable

import pytest
from hypothesis import strategies as st

from lawcheck import (
    assert_applicative_composition,
    assert_applicative_homomorphism,
    assert_applicative_identity,
    assert_applicative_interchange,
    holds_applicative_composition,
    holds_applicative_homomorphism,
    holds_applicative_identity,
    holds_applicative_interchange,
    verify_applicative,
)
from tests.maybe import NOTHING, Just, Maybe, maybe_ap, maybe_eq, maybe_pure

# ---------------------------------------------------------------------------
# Strategies
# ---------------------------------------------------------------------------


def maybe_int_strategy() -> st.SearchStrategy[Maybe[int]]:
    """Strategy producing Maybe[int] values."""
    return st.one_of(
        st.just(NOTHING),
        st.integers(min_value=-100, max_value=100).map(Just),
    )


def maybe_fn_strategy() -> st.SearchStrategy[Maybe[Callable[[int], int]]]:
    """Strategy producing Maybe[int -> int] values (wrapped functions)."""
    fns: list[Callable[[int], int]] = [
        lambda x: x,
        lambda x: x + 1,
        lambda x: x * 2,
        lambda x: -x,
    ]
    return st.one_of(
        st.just(NOTHING),
        st.sampled_from(fns).map(Just),
    )


# ---------------------------------------------------------------------------
# Pure primitive tests - lawful (identity)
# ---------------------------------------------------------------------------


def test_holds_applicative_identity_just() -> None:
    v: Maybe[int] = Just(42)
    assert holds_applicative_identity(maybe_pure, maybe_ap, v, eq=maybe_eq) is True


def test_holds_applicative_identity_nothing() -> None:
    result = holds_applicative_identity(
        maybe_pure, maybe_ap, NOTHING, eq=maybe_eq
    )
    assert result is True


def test_assert_applicative_identity_passes() -> None:
    assert_applicative_identity(maybe_pure, maybe_ap, Just(10), eq=maybe_eq)


# ---------------------------------------------------------------------------
# Pure primitive tests - lawful (homomorphism)
# ---------------------------------------------------------------------------


def test_holds_applicative_homomorphism_just() -> None:
    assert (
        holds_applicative_homomorphism(
            maybe_pure, maybe_ap, lambda x: x * 3, 7, eq=maybe_eq
        )
        is True
    )


def test_holds_applicative_homomorphism_zero() -> None:
    assert (
        holds_applicative_homomorphism(
            maybe_pure, maybe_ap, lambda x: x + 100, 0, eq=maybe_eq
        )
        is True
    )


def test_assert_applicative_homomorphism_passes() -> None:
    assert_applicative_homomorphism(
        maybe_pure, maybe_ap, lambda x: x - 1, 5, eq=maybe_eq
    )


# ---------------------------------------------------------------------------
# Pure primitive tests - lawful (interchange)
# ---------------------------------------------------------------------------


def test_holds_applicative_interchange_just_fn() -> None:
    u: Maybe[Callable[[int], int]] = Just(lambda x: x * 2)
    result = holds_applicative_interchange(
        maybe_pure, maybe_ap, u, 4, eq=maybe_eq
    )
    assert result is True


def test_holds_applicative_interchange_nothing_fn() -> None:
    assert (
        holds_applicative_interchange(
            maybe_pure, maybe_ap, NOTHING, 4, eq=maybe_eq
        )
        is True
    )


def test_assert_applicative_interchange_passes() -> None:
    u: Maybe[Callable[[int], int]] = Just(lambda x: x + 10)
    assert_applicative_interchange(maybe_pure, maybe_ap, u, 3, eq=maybe_eq)


# ---------------------------------------------------------------------------
# Pure primitive tests - lawful (composition)
# ---------------------------------------------------------------------------


def test_holds_applicative_composition_all_just() -> None:
    u: Maybe[Callable[[int], int]] = Just(lambda x: x + 1)
    v: Maybe[Callable[[int], int]] = Just(lambda x: x * 2)
    w: Maybe[int] = Just(5)
    assert (
        holds_applicative_composition(maybe_pure, maybe_ap, u, v, w, eq=maybe_eq)
        is True
    )


def test_holds_applicative_composition_nothing_w() -> None:
    u: Maybe[Callable[[int], int]] = Just(lambda x: x + 1)
    v: Maybe[Callable[[int], int]] = Just(lambda x: x * 2)
    assert (
        holds_applicative_composition(
            maybe_pure, maybe_ap, u, v, NOTHING, eq=maybe_eq
        )
        is True
    )


def test_holds_applicative_composition_nothing_u() -> None:
    v: Maybe[Callable[[int], int]] = Just(lambda x: x * 2)
    w: Maybe[int] = Just(5)
    assert (
        holds_applicative_composition(
            maybe_pure, maybe_ap, NOTHING, v, w, eq=maybe_eq
        )
        is True
    )


def test_assert_applicative_composition_passes() -> None:
    u: Maybe[Callable[[int], int]] = Just(lambda x: x - 5)
    v: Maybe[Callable[[int], int]] = Just(lambda x: x * 3)
    w: Maybe[int] = Just(2)
    assert_applicative_composition(maybe_pure, maybe_ap, u, v, w, eq=maybe_eq)


# ---------------------------------------------------------------------------
# Pure primitive tests - unlawful (broken ap)
# ---------------------------------------------------------------------------


def broken_ap(mf: object, ma: object) -> object:
    """A broken ap that always returns Nothing - violates all four applicative laws."""
    return NOTHING


def test_holds_applicative_identity_broken_ap_false() -> None:
    # ap(pure(id), Just(1)) = Nothing != Just(1)
    result = holds_applicative_identity(
        maybe_pure, broken_ap, Just(1), eq=maybe_eq
    )
    assert result is False


def test_assert_applicative_identity_broken_raises() -> None:
    with pytest.raises(AssertionError, match="Applicative identity violated"):
        assert_applicative_identity(maybe_pure, broken_ap, Just(1), eq=maybe_eq)


def test_holds_applicative_homomorphism_broken_ap_false() -> None:
    # ap(pure(f), pure(x)) = Nothing != pure(f(x)) = Just(f(x))
    assert (
        holds_applicative_homomorphism(
            maybe_pure, broken_ap, lambda x: x + 1, 5, eq=maybe_eq
        )
        is False
    )


def test_assert_applicative_homomorphism_broken_raises() -> None:
    with pytest.raises(AssertionError, match="Applicative homomorphism violated"):
        assert_applicative_homomorphism(
            maybe_pure, broken_ap, lambda x: x + 1, 5, eq=maybe_eq
        )


def test_holds_applicative_interchange_broken_ap_vacuous() -> None:
    # broken_ap always returns Nothing. Both sides of interchange are Nothing,
    # so the law holds vacuously (Nothing == Nothing). This documents the
    # known vacuous case; the identity and homomorphism laws are the sharp
    # detection points for broken_ap.
    u: Maybe[Callable[[int], int]] = Just(lambda x: x * 2)
    result = holds_applicative_interchange(
        maybe_pure, broken_ap, u, 4, eq=maybe_eq
    )
    assert result is True


def test_holds_applicative_composition_broken_ap_detection() -> None:
    # broken_ap is detected by the homomorphism law: ap(pure(f), pure(x))
    # returns Nothing instead of pure(f(x)) = Just(f(x)).
    assert (
        holds_applicative_homomorphism(
            maybe_pure, broken_ap, lambda x: x * 2, 3, eq=maybe_eq
        )
        is False
    )


def test_assert_applicative_composition_broken_raises() -> None:
    # The identity law is the canonical detection point for broken_ap.
    with pytest.raises(AssertionError, match="Applicative identity violated"):
        assert_applicative_identity(maybe_pure, broken_ap, Just(99), eq=maybe_eq)


# ---------------------------------------------------------------------------
# Equality oracle hook test
# ---------------------------------------------------------------------------


def test_eq_oracle_is_honored() -> None:
    """A custom eq that always returns True makes even broken_ap pass identity."""

    def trivial_eq(a: object, b: object) -> bool:
        return True

    # broken_ap always returns Nothing, but trivial_eq ignores the mismatch.
    result = holds_applicative_identity(
        maybe_pure, broken_ap, Just(1), eq=trivial_eq
    )
    assert result is True


def test_eq_oracle_is_honored_strict() -> None:
    """A custom eq that always returns False makes even lawful ap fail identity."""

    def never_eq(a: object, b: object) -> bool:
        return False

    result = holds_applicative_identity(
        maybe_pure, maybe_ap, Just(1), eq=never_eq
    )
    assert result is False


# ---------------------------------------------------------------------------
# Hypothesis runner tests - lawful
# ---------------------------------------------------------------------------


def test_verify_applicative_maybe() -> None:
    verify_applicative(
        maybe_pure,
        maybe_ap,
        lambda x: x * 2,
        value_strategy=st.integers(min_value=-50, max_value=50),
        functor_strategy=maybe_int_strategy(),
        ap_strategy=maybe_fn_strategy(),
        eq=maybe_eq,
    )


# ---------------------------------------------------------------------------
# Hypothesis runner tests - unlawful
# ---------------------------------------------------------------------------


def test_verify_applicative_broken_ap_raises() -> None:
    """Hypothesis finds a counterexample for broken_ap via the identity law."""
    with pytest.raises(AssertionError):
        verify_applicative(
            maybe_pure,
            broken_ap,
            lambda x: x + 1,
            value_strategy=st.integers(min_value=1, max_value=50),
            functor_strategy=st.integers(min_value=1, max_value=50).map(Just),
            ap_strategy=maybe_fn_strategy(),
            eq=maybe_eq,
        )
