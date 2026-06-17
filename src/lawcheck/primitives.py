"""Pure assertion primitives over CONCRETE values.

These functions are deterministic, zero-Hypothesis, and accept concrete values.
Each returns a bool (the holds_* family) or raises AssertionError with a precise
message (the assert_* family). They are the ground truth that the Hypothesis
runners exercise at scale.

Design note on the equality oracle
-----------------------------------
Every predicate requires an explicit ``eq`` argument. There is no default.
Providing a default of ``operator.eq`` would silently break for types where
structural equality is undefined: effects, async wrappers, custom containers, or
any type where two logically equal values are physically distinct objects. The
cats-effect library learned this the hard way and introduced a formal
EqK/Eq type-class hierarchy. lawcheck asks the user to supply eq explicitly so
that the meaning of "equal" is always unambiguous.
"""

from __future__ import annotations

from collections.abc import Callable
from typing import TypeVar

T = TypeVar("T")
A = TypeVar("A")
B = TypeVar("B")


# ---------------------------------------------------------------------------
# Semigroup
# ---------------------------------------------------------------------------


def holds_associative(
    op: Callable[[T, T], T],
    a: T,
    b: T,
    c: T,
    *,
    eq: Callable[[T, T], bool],
) -> bool:
    """Return True iff (a op b) op c == a op (b op c) under eq."""
    lhs = op(op(a, b), c)
    rhs = op(a, op(b, c))
    return eq(lhs, rhs)


def assert_associative(
    op: Callable[[T, T], T],
    a: T,
    b: T,
    c: T,
    *,
    eq: Callable[[T, T], bool],
) -> None:
    """Assert associativity or raise AssertionError with the falsifying triple."""
    if not holds_associative(op, a, b, c, eq=eq):
        lhs = op(op(a, b), c)
        rhs = op(a, op(b, c))
        raise AssertionError(
            f"Associativity violated: "
            f"(op({a!r}, {b!r})) op {c!r} = {lhs!r}, "
            f"but {a!r} op (op({b!r}, {c!r})) = {rhs!r}"
        )


# ---------------------------------------------------------------------------
# Monoid identity laws
# ---------------------------------------------------------------------------


def holds_left_identity(
    op: Callable[[T, T], T],
    unit: T,
    a: T,
    *,
    eq: Callable[[T, T], bool],
) -> bool:
    """Return True iff op(unit, a) == a under eq."""
    return eq(op(unit, a), a)


def assert_left_identity(
    op: Callable[[T, T], T],
    unit: T,
    a: T,
    *,
    eq: Callable[[T, T], bool],
) -> None:
    """Assert left identity or raise AssertionError."""
    if not holds_left_identity(op, unit, a, eq=eq):
        result = op(unit, a)
        raise AssertionError(
            f"Left identity violated: op({unit!r}, {a!r}) = {result!r}, expected {a!r}"
        )


def holds_right_identity(
    op: Callable[[T, T], T],
    unit: T,
    a: T,
    *,
    eq: Callable[[T, T], bool],
) -> bool:
    """Return True iff op(a, unit) == a under eq."""
    return eq(op(a, unit), a)


def assert_right_identity(
    op: Callable[[T, T], T],
    unit: T,
    a: T,
    *,
    eq: Callable[[T, T], bool],
) -> None:
    """Assert right identity or raise AssertionError."""
    if not holds_right_identity(op, unit, a, eq=eq):
        result = op(a, unit)
        raise AssertionError(
            f"Right identity violated: op({a!r}, {unit!r}) = {result!r}, expected {a!r}"
        )


# ---------------------------------------------------------------------------
# Commutativity
# ---------------------------------------------------------------------------


def holds_commutative(
    op: Callable[[T, T], T],
    a: T,
    b: T,
    *,
    eq: Callable[[T, T], bool],
) -> bool:
    """Return True iff op(a, b) == op(b, a) under eq."""
    return eq(op(a, b), op(b, a))


def assert_commutative(
    op: Callable[[T, T], T],
    a: T,
    b: T,
    *,
    eq: Callable[[T, T], bool],
) -> None:
    """Assert commutativity or raise AssertionError with the falsifying pair."""
    if not holds_commutative(op, a, b, eq=eq):
        lhs = op(a, b)
        rhs = op(b, a)
        raise AssertionError(
            f"Commutativity violated: "
            f"op({a!r}, {b!r}) = {lhs!r}, but op({b!r}, {a!r}) = {rhs!r}"
        )


# ---------------------------------------------------------------------------
# Functor
# ---------------------------------------------------------------------------


def holds_functor_identity(
    fmap: Callable[[Callable[[A], A], object], object],
    fa: object,
    *,
    eq: Callable[[object, object], bool],
) -> bool:
    """Return True iff fmap(id, fa) == fa under eq.

    Parameters
    ----------
    fmap:
        A function (f, fa) -> fb that maps f over the structure fa.
    fa:
        A concrete value of the functor type.
    eq:
        Equality oracle for the functor type.
    """

    def identity(x: A) -> A:
        return x

    return eq(fmap(identity, fa), fa)


def assert_functor_identity(
    fmap: Callable[[Callable[[A], A], object], object],
    fa: object,
    *,
    eq: Callable[[object, object], bool],
) -> None:
    """Assert functor identity law or raise AssertionError."""
    if not holds_functor_identity(fmap, fa, eq=eq):

        def identity(x: A) -> A:
            return x

        result = fmap(identity, fa)
        raise AssertionError(
            f"Functor identity violated: fmap(id, {fa!r}) = {result!r}, expected {fa!r}"
        )


def holds_functor_composition(
    fmap: Callable[..., object],
    f: Callable[[B], object],
    g: Callable[[A], B],
    fa: object,
    *,
    eq: Callable[[object, object], bool],
) -> bool:
    """Return True iff fmap(f compose g, fa) == fmap(f, fmap(g, fa)) under eq.

    Parameters
    ----------
    fmap:
        A function (h, fa) -> fb that maps h over the structure fa.
    f:
        Outer function.
    g:
        Inner function.
    fa:
        A concrete value of the functor type.
    eq:
        Equality oracle for the functor type.
    """
    composed = fmap(lambda x: f(g(x)), fa)
    sequential = fmap(f, fmap(g, fa))
    return eq(composed, sequential)


def assert_functor_composition(
    fmap: Callable[..., object],
    f: Callable[[B], object],
    g: Callable[[A], B],
    fa: object,
    *,
    eq: Callable[[object, object], bool],
) -> None:
    """Assert functor composition law or raise AssertionError."""
    if not holds_functor_composition(fmap, f, g, fa, eq=eq):
        composed = fmap(lambda x: f(g(x)), fa)
        sequential = fmap(f, fmap(g, fa))
        raise AssertionError(
            f"Functor composition violated: "
            f"fmap(f.g, {fa!r}) = {composed!r}, "
            f"but fmap(f, fmap(g, {fa!r})) = {sequential!r}"
        )


# ---------------------------------------------------------------------------
# Monad
# ---------------------------------------------------------------------------


def holds_monad_left_identity(
    ret: Callable[[A], object],
    bind: Callable[[object, Callable[[A], object]], object],
    a: A,
    f: Callable[[A], object],
    *,
    eq: Callable[[object, object], bool],
) -> bool:
    """Return True iff bind(ret(a), f) == f(a) under eq.

    Parameters
    ----------
    ret:
        The monadic return/pure function.
    bind:
        The bind (>>=) function: (ma, f) -> mb.
    a:
        A plain value.
    f:
        A Kleisli arrow A -> M[B].
    eq:
        Equality oracle for the monad type.
    """
    return eq(bind(ret(a), f), f(a))


def assert_monad_left_identity(
    ret: Callable[[A], object],
    bind: Callable[[object, Callable[[A], object]], object],
    a: A,
    f: Callable[[A], object],
    *,
    eq: Callable[[object, object], bool],
) -> None:
    """Assert monad left identity or raise AssertionError."""
    if not holds_monad_left_identity(ret, bind, a, f, eq=eq):
        lhs = bind(ret(a), f)
        rhs = f(a)
        raise AssertionError(
            f"Monad left identity violated: "
            f"bind(ret({a!r}), f) = {lhs!r}, but f({a!r}) = {rhs!r}"
        )


def holds_monad_right_identity(
    ret: Callable[[A], object],
    bind: Callable[[object, Callable[[A], object]], object],
    ma: object,
    *,
    eq: Callable[[object, object], bool],
) -> bool:
    """Return True iff bind(ma, ret) == ma under eq.

    Parameters
    ----------
    ret:
        The monadic return/pure function.
    bind:
        The bind (>>=) function: (ma, f) -> mb.
    ma:
        A monadic value.
    eq:
        Equality oracle for the monad type.
    """
    return eq(bind(ma, ret), ma)


def assert_monad_right_identity(
    ret: Callable[[A], object],
    bind: Callable[[object, Callable[[A], object]], object],
    ma: object,
    *,
    eq: Callable[[object, object], bool],
) -> None:
    """Assert monad right identity or raise AssertionError."""
    if not holds_monad_right_identity(ret, bind, ma, eq=eq):
        result = bind(ma, ret)
        raise AssertionError(
            f"Monad right identity violated: "
            f"bind({ma!r}, ret) = {result!r}, expected {ma!r}"
        )


def holds_monad_associativity(
    bind: Callable[[object, Callable[..., object]], object],
    ma: object,
    f: Callable[[A], object],
    g: Callable[[object], object],
    *,
    eq: Callable[[object, object], bool],
) -> bool:
    """Return True iff bind(bind(ma, f), g) == bind(ma, x -> bind(f(x), g)) under eq.

    Parameters
    ----------
    bind:
        The bind (>>=) function: (ma, f) -> mb.
    ma:
        A monadic value.
    f:
        First Kleisli arrow.
    g:
        Second Kleisli arrow.
    eq:
        Equality oracle for the monad type.
    """
    lhs = bind(bind(ma, f), g)
    rhs = bind(ma, lambda x: bind(f(x), g))
    return eq(lhs, rhs)


def assert_monad_associativity(
    bind: Callable[[object, Callable[..., object]], object],
    ma: object,
    f: Callable[[A], object],
    g: Callable[[object], object],
    *,
    eq: Callable[[object, object], bool],
) -> None:
    """Assert monad associativity or raise AssertionError."""
    if not holds_monad_associativity(bind, ma, f, g, eq=eq):
        lhs = bind(bind(ma, f), g)
        rhs = bind(ma, lambda x: bind(f(x), g))
        raise AssertionError(
            f"Monad associativity violated: "
            f"bind(bind({ma!r}, f), g) = {lhs!r}, "
            f"but bind({ma!r}, x -> bind(f(x), g)) = {rhs!r}"
        )
