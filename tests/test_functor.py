"""Tests for functor primitives and runners.

Uses the minimal Maybe type defined in tests/maybe.py.

Meta-test strategy:
- PASSES: Maybe functor satisfies identity and composition laws.
- FAILS: A broken fmap that discards the value violates identity.
- Eq hook: the explicit maybe_eq oracle is used; demonstrating the oracle
  is threaded through to the comparison.
"""

from __future__ import annotations

import pytest
from hypothesis import strategies as st

from lawcheck import (
    assert_functor_composition,
    assert_functor_identity,
    holds_functor_composition,
    holds_functor_identity,
    verify_functor,
)
from tests.maybe import NOTHING, Just, Maybe, maybe_eq, maybe_fmap

# ---------------------------------------------------------------------------
# Strategies
# ---------------------------------------------------------------------------


def maybe_int_strategy() -> st.SearchStrategy[Maybe[int]]:
    """Strategy producing Maybe[int] values."""
    return st.one_of(
        st.just(NOTHING),
        st.integers(min_value=-100, max_value=100).map(Just),
    )


# ---------------------------------------------------------------------------
# Pure primitive tests - lawful
# ---------------------------------------------------------------------------


def test_holds_functor_identity_just() -> None:
    fa: Maybe[int] = Just(42)
    assert holds_functor_identity(maybe_fmap, fa, eq=maybe_eq) is True


def test_holds_functor_identity_nothing() -> None:
    assert holds_functor_identity(maybe_fmap, NOTHING, eq=maybe_eq) is True


def test_holds_functor_composition_just() -> None:
    fa: Maybe[int] = Just(5)
    assert holds_functor_composition(
        maybe_fmap, lambda x: x * 2, lambda x: x + 1, fa, eq=maybe_eq
    ) is True


def test_holds_functor_composition_nothing() -> None:
    assert holds_functor_composition(
        maybe_fmap, lambda x: x * 2, lambda x: x + 1, NOTHING, eq=maybe_eq
    ) is True


def test_assert_functor_identity_passes() -> None:
    assert_functor_identity(maybe_fmap, Just(10), eq=maybe_eq)


def test_assert_functor_composition_passes() -> None:
    assert_functor_composition(
        maybe_fmap,
        lambda x: x + 100,
        lambda x: x * 3,
        Just(2),
        eq=maybe_eq,
    )


# ---------------------------------------------------------------------------
# Pure primitive tests - unlawful (broken fmap)
# ---------------------------------------------------------------------------


def broken_fmap(f: object, fa: object) -> object:
    """A broken fmap that always returns Nothing - violates identity."""
    return NOTHING


def test_holds_functor_identity_broken_fmap_false() -> None:
    assert holds_functor_identity(broken_fmap, Just(1), eq=maybe_eq) is False


def test_assert_functor_identity_broken_fmap_raises() -> None:
    with pytest.raises(AssertionError, match="Functor identity violated"):
        assert_functor_identity(broken_fmap, Just(1), eq=maybe_eq)


# ---------------------------------------------------------------------------
# Equality oracle hook test
# ---------------------------------------------------------------------------


def test_eq_oracle_is_used() -> None:
    """Demonstrate that the eq oracle is actually consulted.

    We provide an eq that always returns True (trivially), and verify that
    even a broken fmap passes. This proves eq is the decision function.
    """
    trivial_eq = lambda a, b: True  # noqa: E731
    # broken_fmap always returns Nothing, which != Just(1) structurally,
    # but our trivial eq ignores that.
    assert holds_functor_identity(broken_fmap, Just(1), eq=trivial_eq) is True


def test_normalized_eq_oracle() -> None:
    """normalized_eq makes a law pass or fail based on the normalization.

    We use a negating fmap (maps Just(x) -> Just(-x)) and verify that:
    - Under maybe_eq (structural ==), identity fails.
    - Under abs_val_eq (abs of inner value), identity passes.
    This proves the oracle is threaded correctly.
    """
    from lawcheck import normalized_eq

    def negating_fmap(f: object, fa: object) -> object:
        if isinstance(fa, Just):
            return Just(-(fa.value))  # type: ignore[attr-defined]
        return NOTHING

    # abs_val_eq: two Maybe[int] are equal iff abs of their values match
    abs_val_eq = normalized_eq(
        lambda x: abs(x.value) if isinstance(x, Just) else None  # type: ignore[union-attr]
    )

    # negating_fmap(id, Just(5)) = Just(-5)
    # abs_val_eq(Just(-5), Just(5)) = (abs(-5) == abs(5)) = True
    assert holds_functor_identity(negating_fmap, Just(5), eq=abs_val_eq) is True

    # Under plain maybe_eq it fails: Just(-5) != Just(5)
    assert holds_functor_identity(negating_fmap, Just(5), eq=maybe_eq) is False


# ---------------------------------------------------------------------------
# Hypothesis runner tests - lawful
# ---------------------------------------------------------------------------


def test_verify_functor_maybe() -> None:
    verify_functor(
        maybe_fmap,
        f=lambda x: x * 2,
        g=lambda x: x + 1,
        strategy=maybe_int_strategy(),
        eq=maybe_eq,
    )


# ---------------------------------------------------------------------------
# Hypothesis runner tests - unlawful
# ---------------------------------------------------------------------------


def test_verify_functor_broken_fmap_raises() -> None:
    with pytest.raises(AssertionError):
        verify_functor(
            broken_fmap,
            f=lambda x: x * 2,
            g=lambda x: x + 1,
            strategy=maybe_int_strategy(),
            eq=maybe_eq,
        )
