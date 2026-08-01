"""Hypothesis-powered runners that search for counterexamples at scale.

Each runner accepts a Hypothesis strategy and an explicit equality oracle,
draws many examples, and applies the corresponding primitive. A counterexample
causes Hypothesis to raise ``hypothesis.errors.Flaky`` or, more commonly,
``AssertionError`` with the shrunk minimal falsifying example printed by
Hypothesis itself.

The runners do NOT call ``hypothesis.settings`` globally; callers can configure
Hypothesis via the standard ``@settings`` decorator on their own tests or by
calling ``hypothesis.settings.load_profile``.
"""

from __future__ import annotations

from collections.abc import Callable
from typing import TypeVar

from hypothesis import given
from hypothesis.strategies import SearchStrategy

from lawcheck.primitives import (
    assert_applicative_composition,
    assert_applicative_homomorphism,
    assert_applicative_identity,
    assert_applicative_interchange,
    assert_associative,
    assert_commutative,
    assert_eq_reflexive,
    assert_eq_symmetric,
    assert_eq_transitive,
    assert_functor_composition,
    assert_functor_identity,
    assert_left_annihilation,
    assert_left_distributive,
    assert_left_identity,
    assert_left_inverse,
    assert_monad_associativity,
    assert_monad_left_identity,
    assert_monad_right_identity,
    assert_order_antisymmetric,
    assert_order_reflexive,
    assert_order_total,
    assert_order_transitive,
    assert_right_annihilation,
    assert_right_distributive,
    assert_right_identity,
    assert_right_inverse,
)

T = TypeVar("T")
A = TypeVar("A")
B = TypeVar("B")


# ---------------------------------------------------------------------------
# Semigroup
# ---------------------------------------------------------------------------


def verify_semigroup(
    op: Callable[[T, T], T],
    *,
    strategy: SearchStrategy[T],
    eq: Callable[[T, T], bool],
) -> None:
    """Use Hypothesis to verify the semigroup associativity law.

    Raises on the first minimal counterexample found.

    Parameters
    ----------
    op:
        The binary operation to test.
    strategy:
        A Hypothesis strategy that produces values of the carrier type.
    eq:
        Equality oracle for the carrier type.
    """

    @given(a=strategy, b=strategy, c=strategy)
    def _check(a: T, b: T, c: T) -> None:
        assert_associative(op, a, b, c, eq=eq)

    _check()


# ---------------------------------------------------------------------------
# Monoid
# ---------------------------------------------------------------------------


def verify_monoid(
    op: Callable[[T, T], T],
    unit: T,
    *,
    strategy: SearchStrategy[T],
    eq: Callable[[T, T], bool],
) -> None:
    """Use Hypothesis to verify the monoid laws (associativity + both identities).

    Parameters
    ----------
    op:
        The binary operation to test.
    unit:
        The identity element.
    strategy:
        A Hypothesis strategy that produces values of the carrier type.
    eq:
        Equality oracle for the carrier type.
    """

    @given(a=strategy, b=strategy, c=strategy)
    def _check_assoc(a: T, b: T, c: T) -> None:
        assert_associative(op, a, b, c, eq=eq)

    @given(a=strategy)
    def _check_identity(a: T) -> None:
        assert_left_identity(op, unit, a, eq=eq)
        assert_right_identity(op, unit, a, eq=eq)

    _check_assoc()
    _check_identity()


# ---------------------------------------------------------------------------
# Commutative
# ---------------------------------------------------------------------------


def verify_commutative(
    op: Callable[[T, T], T],
    *,
    strategy: SearchStrategy[T],
    eq: Callable[[T, T], bool],
) -> None:
    """Use Hypothesis to verify commutativity.

    Combine with ``verify_semigroup`` or ``verify_monoid`` to assert a
    commutative semigroup or commutative monoid.

    Parameters
    ----------
    op:
        The binary operation to test.
    strategy:
        A Hypothesis strategy that produces values of the carrier type.
    eq:
        Equality oracle for the carrier type.
    """

    @given(a=strategy, b=strategy)
    def _check(a: T, b: T) -> None:
        assert_commutative(op, a, b, eq=eq)

    _check()


# ---------------------------------------------------------------------------
# Group (Monoid + inverse)
# ---------------------------------------------------------------------------


def verify_group(
    op: Callable[[T, T], T],
    unit: T,
    inverse: Callable[[T], T],
    *,
    strategy: SearchStrategy[T],
    eq: Callable[[T, T], bool],
) -> None:
    """Use Hypothesis to verify the group laws.

    A group is a monoid with an inverse, so this also verifies the underlying
    Monoid laws (associativity, left and right identity) in addition to left
    and right inverse, checking the group as a whole.

    Parameters
    ----------
    op:
        The binary operation to test.
    unit:
        The identity element.
    inverse:
        The inverse function: A -> A.
    strategy:
        A Hypothesis strategy that produces values of the carrier type.
    eq:
        Equality oracle for the carrier type.
    """

    @given(a=strategy)
    def _check_inverse(a: T) -> None:
        assert_left_inverse(op, inverse, unit, a, eq=eq)
        assert_right_inverse(op, inverse, unit, a, eq=eq)

    verify_monoid(op, unit, strategy=strategy, eq=eq)
    _check_inverse()


def verify_abelian_group(
    op: Callable[[T, T], T],
    unit: T,
    inverse: Callable[[T], T],
    *,
    strategy: SearchStrategy[T],
    eq: Callable[[T, T], bool],
) -> None:
    """Use Hypothesis to verify the abelian (commutative) group laws.

    Verifies the group laws (``verify_group``) plus commutativity, reusing
    the existing commutativity law rather than duplicating it.

    Parameters
    ----------
    op:
        The binary operation to test.
    unit:
        The identity element.
    inverse:
        The inverse function: A -> A.
    strategy:
        A Hypothesis strategy that produces values of the carrier type.
    eq:
        Equality oracle for the carrier type.
    """
    verify_group(op, unit, inverse, strategy=strategy, eq=eq)
    verify_commutative(op, strategy=strategy, eq=eq)


# ---------------------------------------------------------------------------
# Semiring (additive commutative monoid + multiplicative monoid +
# distributivity + annihilation)
# ---------------------------------------------------------------------------


def verify_semiring(
    add: Callable[[T, T], T],
    mul: Callable[[T, T], T],
    zero: T,
    one: T,
    *,
    strategy: SearchStrategy[T],
    eq: Callable[[T, T], bool],
) -> None:
    """Use Hypothesis to verify the semiring laws.

    A semiring is an additive commutative monoid ``(add, zero)``, a
    multiplicative monoid ``(mul, one)``, where ``mul`` distributes over
    ``add`` on both sides and ``zero`` annihilates ``mul`` on both sides.

    Parameters
    ----------
    add:
        The additive binary operation.
    mul:
        The multiplicative binary operation.
    zero:
        The additive identity and multiplicative annihilator.
    one:
        The multiplicative identity.
    strategy:
        A Hypothesis strategy that produces values of the carrier type.
    eq:
        Equality oracle for the carrier type.
    """

    @given(a=strategy, b=strategy, c=strategy)
    def _check_distributive(a: T, b: T, c: T) -> None:
        assert_left_distributive(add, mul, a, b, c, eq=eq)
        assert_right_distributive(add, mul, a, b, c, eq=eq)

    @given(a=strategy)
    def _check_annihilation(a: T) -> None:
        assert_left_annihilation(mul, zero, a, eq=eq)
        assert_right_annihilation(mul, zero, a, eq=eq)

    verify_monoid(add, zero, strategy=strategy, eq=eq)
    verify_commutative(add, strategy=strategy, eq=eq)
    verify_monoid(mul, one, strategy=strategy, eq=eq)
    _check_distributive()
    _check_annihilation()


# ---------------------------------------------------------------------------
# Functor
# ---------------------------------------------------------------------------


def verify_functor(
    fmap: Callable[..., object],
    f: Callable[[int], int],
    g: Callable[[int], int],
    *,
    strategy: SearchStrategy[object],
    eq: Callable[[object, object], bool],
) -> None:
    """Use Hypothesis to verify the functor laws (identity + composition).

    The composition law requires concrete ``f`` and ``g`` to compose. For
    polymorphic law checking over arbitrary carrier types, supply functions
    that map within the carrier element type.

    Parameters
    ----------
    fmap:
        A function ``(h, fa) -> fb`` that maps ``h`` over the structure.
    f:
        Outer composition function (element-level).
    g:
        Inner composition function (element-level).
    strategy:
        A Hypothesis strategy producing values of the functor type (not the
        element type).
    eq:
        Equality oracle for the functor type.
    """

    @given(fa=strategy)
    def _check(fa: object) -> None:
        assert_functor_identity(fmap, fa, eq=eq)
        assert_functor_composition(fmap, f, g, fa, eq=eq)

    _check()


# ---------------------------------------------------------------------------
# Monad
# ---------------------------------------------------------------------------


def verify_monad(
    ret: Callable[[A], object],
    bind: Callable[[object, Callable[..., object]], object],
    f_arrow: Callable[[A], object],
    g_arrow: Callable[[object], object],
    *,
    strategy: SearchStrategy[A],
    monad_strategy: SearchStrategy[object],
    eq: Callable[[object, object], bool],
) -> None:
    """Use Hypothesis to verify the three monad laws.

    Parameters
    ----------
    ret:
        Monadic return/pure: ``A -> M[A]``.
    bind:
        Bind: ``(M[A], A -> M[B]) -> M[B]``.
    f_arrow:
        A Kleisli arrow ``A -> M[B]`` used in left identity and associativity.
    g_arrow:
        A Kleisli arrow ``B -> M[C]`` used in associativity.
    strategy:
        A Hypothesis strategy producing plain ``A`` values (for left identity).
    monad_strategy:
        A Hypothesis strategy producing ``M[A]`` values (for right identity
        and associativity).
    eq:
        Equality oracle for the monad type.
    """

    @given(a=strategy)
    def _check_left_identity(a: A) -> None:
        assert_monad_left_identity(ret, bind, a, f_arrow, eq=eq)

    @given(ma=monad_strategy)
    def _check_right_identity(ma: object) -> None:
        assert_monad_right_identity(ret, bind, ma, eq=eq)

    @given(ma=monad_strategy)
    def _check_assoc(ma: object) -> None:
        assert_monad_associativity(bind, ma, f_arrow, g_arrow, eq=eq)

    _check_left_identity()
    _check_right_identity()
    _check_assoc()


# ---------------------------------------------------------------------------
# Applicative
# ---------------------------------------------------------------------------


def verify_applicative(
    pure: Callable[[object], object],
    ap: Callable[[object, object], object],
    f: Callable[[object], object],
    *,
    value_strategy: SearchStrategy[object],
    functor_strategy: SearchStrategy[object],
    ap_strategy: SearchStrategy[object],
    eq: Callable[[object, object], bool],
) -> None:
    """Use Hypothesis to verify the four applicative laws.

    Parameters
    ----------
    pure:
        The applicative pure/return function: ``A -> F[A]``.
    ap:
        The applicative ap function: ``(F[A -> B], F[A]) -> F[B]``.
    f:
        A plain function ``A -> B`` used in the homomorphism law.
    value_strategy:
        A Hypothesis strategy producing plain ``A`` values (for homomorphism
        and interchange).
    functor_strategy:
        A Hypothesis strategy producing ``F[A]`` values (for identity and
        composition).
    ap_strategy:
        A Hypothesis strategy producing ``F[A -> B]`` values (for interchange
        and composition). The same strategy is used for all function-carrying
        layers in the composition law.
    eq:
        Equality oracle for the applicative type.
    """

    @given(v=functor_strategy)
    def _check_identity(v: object) -> None:
        assert_applicative_identity(pure, ap, v, eq=eq)

    @given(x=value_strategy)
    def _check_homomorphism(x: object) -> None:
        assert_applicative_homomorphism(pure, ap, f, x, eq=eq)

    @given(u=ap_strategy, y=value_strategy)
    def _check_interchange(u: object, y: object) -> None:
        assert_applicative_interchange(pure, ap, u, y, eq=eq)

    @given(u=ap_strategy, v=ap_strategy, w=functor_strategy)
    def _check_composition(u: object, v: object, w: object) -> None:
        assert_applicative_composition(pure, ap, u, v, w, eq=eq)

    _check_identity()
    _check_homomorphism()
    _check_interchange()
    _check_composition()


# ---------------------------------------------------------------------------
# Eq (equivalence relation)
# ---------------------------------------------------------------------------


def verify_eq(
    eq: Callable[[T, T], bool],
    *,
    strategy: SearchStrategy[T],
) -> None:
    """Use Hypothesis to verify the three equivalence-relation laws for ``eq``.

    Checks reflexivity, symmetry, and transitivity. Raises on the first minimal
    counterexample found. Here ``eq`` is the relation under test, so it is not a
    separate oracle argument: it appears once.

    Parameters
    ----------
    eq:
        The equality predicate ``(a, b) -> bool`` to test.
    strategy:
        A Hypothesis strategy that produces values of the carrier type.
    """

    @given(x=strategy)
    def _check_reflexive(x: T) -> None:
        assert_eq_reflexive(eq, x)

    @given(x=strategy, y=strategy)
    def _check_symmetric(x: T, y: T) -> None:
        assert_eq_symmetric(eq, x, y)

    @given(x=strategy, y=strategy, z=strategy)
    def _check_transitive(x: T, y: T, z: T) -> None:
        assert_eq_transitive(eq, x, y, z)

    _check_reflexive()
    _check_symmetric()
    _check_transitive()


# ---------------------------------------------------------------------------
# Ord (total order)
# ---------------------------------------------------------------------------


def verify_order(
    le: Callable[[T, T], bool],
    *,
    strategy: SearchStrategy[T],
    eq: Callable[[T, T], bool],
) -> None:
    """Use Hypothesis to verify the four total-order laws for ``le``.

    Checks reflexivity, antisymmetry (up to ``eq``), transitivity, and totality
    (the connex property). Raises on the first minimal counterexample found.

    Parameters
    ----------
    le:
        The less-than-or-equal predicate ``(a, b) -> bool`` to test.
    strategy:
        A Hypothesis strategy that produces values of the carrier type.
    eq:
        Equality oracle for the carrier type, used by the antisymmetry law.
    """

    @given(x=strategy)
    def _check_reflexive(x: T) -> None:
        assert_order_reflexive(le, x)

    @given(x=strategy, y=strategy)
    def _check_antisymmetric(x: T, y: T) -> None:
        assert_order_antisymmetric(le, x, y, eq=eq)

    @given(x=strategy, y=strategy, z=strategy)
    def _check_transitive(x: T, y: T, z: T) -> None:
        assert_order_transitive(le, x, y, z)

    @given(x=strategy, y=strategy)
    def _check_total(x: T, y: T) -> None:
        assert_order_total(le, x, y)

    _check_reflexive()
    _check_antisymmetric()
    _check_transitive()
    _check_total()
