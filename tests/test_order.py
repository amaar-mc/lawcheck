"""Tests for Ord (total order) primitives and runners.

Meta-test strategy:
- PASSES: integer <= is reflexive, antisymmetric, transitive, and total.
- FAILS: divisibility (a divides b) is a partial order. On {2, 3} it is NOT
  total because 2 and 3 are incomparable, so the totality law must raise.
- FAILS: a non-antisymmetric relation (e.g. comparing absolute values, where
  -1 <= 1 and 1 <= -1 but -1 != 1) must be caught by the antisymmetry law.
"""

from __future__ import annotations

import operator

import pytest
from hypothesis import strategies as st

from lawcheck import (
    assert_order_antisymmetric,
    assert_order_reflexive,
    assert_order_total,
    assert_order_transitive,
    holds_order_antisymmetric,
    holds_order_reflexive,
    holds_order_total,
    holds_order_transitive,
    verify_order,
)


def divides(a: int, b: int) -> bool:
    """Partial order: a divides b. Incomparable on coprime pairs like 2 and 3."""
    return b % a == 0


def le_on_abs(a: int, b: int) -> bool:
    """Preorder by absolute value: reflexive and transitive but NOT antisymmetric."""
    return abs(a) <= abs(b)


# ---------------------------------------------------------------------------
# Pure primitive tests - lawful (integer <=)
# ---------------------------------------------------------------------------


def test_holds_order_reflexive_true() -> None:
    assert holds_order_reflexive(operator.le, 7) is True


def test_holds_order_antisymmetric_true() -> None:
    assert holds_order_antisymmetric(operator.le, 3, 5, eq=operator.eq) is True
    assert holds_order_antisymmetric(operator.le, 4, 4, eq=operator.eq) is True


def test_holds_order_transitive_true() -> None:
    assert holds_order_transitive(operator.le, 1, 2, 3) is True


def test_holds_order_total_true() -> None:
    assert holds_order_total(operator.le, 1, 2) is True
    assert holds_order_total(operator.le, 5, 5) is True


def test_assert_order_laws_pass() -> None:
    assert_order_reflexive(operator.le, 9)
    assert_order_antisymmetric(operator.le, 2, 8, eq=operator.eq)
    assert_order_transitive(operator.le, 1, 2, 3)
    assert_order_total(operator.le, 1, 2)


# ---------------------------------------------------------------------------
# Pure primitive tests - unlawful (divisibility is not total)
# ---------------------------------------------------------------------------


def test_holds_order_total_divides_false() -> None:
    # 2 does not divide 3 and 3 does not divide 2: incomparable.
    assert holds_order_total(divides, 2, 3) is False


def test_assert_order_total_divides_raises() -> None:
    with pytest.raises(AssertionError, match="Order totality violated"):
        assert_order_total(divides, 2, 3)


# ---------------------------------------------------------------------------
# Pure primitive tests - unlawful (abs preorder is not antisymmetric)
# ---------------------------------------------------------------------------


def test_holds_order_antisymmetric_abs_false() -> None:
    # -1 <= 1 and 1 <= -1 under abs, but -1 != 1.
    assert holds_order_antisymmetric(le_on_abs, -1, 1, eq=operator.eq) is False


def test_assert_order_antisymmetric_abs_raises() -> None:
    with pytest.raises(AssertionError, match="Order antisymmetry violated"):
        assert_order_antisymmetric(le_on_abs, -1, 1, eq=operator.eq)


# ---------------------------------------------------------------------------
# Hypothesis runner tests - lawful
# ---------------------------------------------------------------------------


def test_verify_order_int_le() -> None:
    verify_order(operator.le, strategy=st.integers(), eq=operator.eq)


def test_verify_order_str_le() -> None:
    verify_order(operator.le, strategy=st.text(max_size=5), eq=operator.eq)


# ---------------------------------------------------------------------------
# Hypothesis runner tests - unlawful (runner must detect and raise)
# ---------------------------------------------------------------------------


def test_verify_order_divides_raises_on_totality() -> None:
    """Divisibility on small ints is not total; the runner must find it."""
    with pytest.raises(AssertionError):
        verify_order(
            divides,
            strategy=st.integers(min_value=2, max_value=12),
            eq=operator.eq,
        )


def test_verify_order_abs_raises_on_antisymmetry() -> None:
    """The abs preorder is not antisymmetric; the runner must find it."""
    with pytest.raises(AssertionError):
        verify_order(
            le_on_abs,
            strategy=st.integers(min_value=-5, max_value=5),
            eq=operator.eq,
        )
