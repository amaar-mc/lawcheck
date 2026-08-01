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
# Group (inverse laws, on top of Monoid)
# ---------------------------------------------------------------------------


def holds_left_inverse(
    op: Callable[[T, T], T],
    inverse: Callable[[T], T],
    identity: T,
    x: T,
    *,
    eq: Callable[[T, T], bool],
) -> bool:
    """Return True iff op(x, inverse(x)) == identity under eq."""
    return eq(op(x, inverse(x)), identity)


def assert_left_inverse(
    op: Callable[[T, T], T],
    inverse: Callable[[T], T],
    identity: T,
    x: T,
    *,
    eq: Callable[[T, T], bool],
) -> None:
    """Assert the left inverse law or raise AssertionError."""
    if not holds_left_inverse(op, inverse, identity, x, eq=eq):
        result = op(x, inverse(x))
        raise AssertionError(
            f"Left inverse violated: op({x!r}, inverse({x!r})) = {result!r}, "
            f"expected identity {identity!r}"
        )


def holds_right_inverse(
    op: Callable[[T, T], T],
    inverse: Callable[[T], T],
    identity: T,
    x: T,
    *,
    eq: Callable[[T, T], bool],
) -> bool:
    """Return True iff op(inverse(x), x) == identity under eq."""
    return eq(op(inverse(x), x), identity)


def assert_right_inverse(
    op: Callable[[T, T], T],
    inverse: Callable[[T], T],
    identity: T,
    x: T,
    *,
    eq: Callable[[T, T], bool],
) -> None:
    """Assert the right inverse law or raise AssertionError."""
    if not holds_right_inverse(op, inverse, identity, x, eq=eq):
        result = op(inverse(x), x)
        raise AssertionError(
            f"Right inverse violated: op(inverse({x!r}), {x!r}) = {result!r}, "
            f"expected identity {identity!r}"
        )


# ---------------------------------------------------------------------------
# Semiring (distributivity and annihilation, over add/mul with zero/one)
# ---------------------------------------------------------------------------


def holds_left_distributive(
    add: Callable[[T, T], T],
    mul: Callable[[T, T], T],
    a: T,
    b: T,
    c: T,
    *,
    eq: Callable[[T, T], bool],
) -> bool:
    """Return True iff mul(a, add(b, c)) == add(mul(a, b), mul(a, c)) under eq."""
    lhs = mul(a, add(b, c))
    rhs = add(mul(a, b), mul(a, c))
    return eq(lhs, rhs)


def assert_left_distributive(
    add: Callable[[T, T], T],
    mul: Callable[[T, T], T],
    a: T,
    b: T,
    c: T,
    *,
    eq: Callable[[T, T], bool],
) -> None:
    """Assert left distributivity of mul over add or raise AssertionError."""
    if not holds_left_distributive(add, mul, a, b, c, eq=eq):
        lhs = mul(a, add(b, c))
        rhs = add(mul(a, b), mul(a, c))
        raise AssertionError(
            f"Left distributivity violated: "
            f"mul({a!r}, add({b!r}, {c!r})) = {lhs!r}, "
            f"but add(mul({a!r}, {b!r}), mul({a!r}, {c!r})) = {rhs!r}"
        )


def holds_right_distributive(
    add: Callable[[T, T], T],
    mul: Callable[[T, T], T],
    a: T,
    b: T,
    c: T,
    *,
    eq: Callable[[T, T], bool],
) -> bool:
    """Return True iff mul(add(a, b), c) == add(mul(a, c), mul(b, c)) under eq."""
    lhs = mul(add(a, b), c)
    rhs = add(mul(a, c), mul(b, c))
    return eq(lhs, rhs)


def assert_right_distributive(
    add: Callable[[T, T], T],
    mul: Callable[[T, T], T],
    a: T,
    b: T,
    c: T,
    *,
    eq: Callable[[T, T], bool],
) -> None:
    """Assert right distributivity of mul over add or raise AssertionError."""
    if not holds_right_distributive(add, mul, a, b, c, eq=eq):
        lhs = mul(add(a, b), c)
        rhs = add(mul(a, c), mul(b, c))
        raise AssertionError(
            f"Right distributivity violated: "
            f"mul(add({a!r}, {b!r}), {c!r}) = {lhs!r}, "
            f"but add(mul({a!r}, {c!r}), mul({b!r}, {c!r})) = {rhs!r}"
        )


def holds_left_annihilation(
    mul: Callable[[T, T], T],
    zero: T,
    x: T,
    *,
    eq: Callable[[T, T], bool],
) -> bool:
    """Return True iff mul(zero, x) == zero under eq."""
    return eq(mul(zero, x), zero)


def assert_left_annihilation(
    mul: Callable[[T, T], T],
    zero: T,
    x: T,
    *,
    eq: Callable[[T, T], bool],
) -> None:
    """Assert left annihilation by zero or raise AssertionError."""
    if not holds_left_annihilation(mul, zero, x, eq=eq):
        result = mul(zero, x)
        raise AssertionError(
            f"Left annihilation violated: mul({zero!r}, {x!r}) = {result!r}, "
            f"expected zero {zero!r}"
        )


def holds_right_annihilation(
    mul: Callable[[T, T], T],
    zero: T,
    x: T,
    *,
    eq: Callable[[T, T], bool],
) -> bool:
    """Return True iff mul(x, zero) == zero under eq."""
    return eq(mul(x, zero), zero)


def assert_right_annihilation(
    mul: Callable[[T, T], T],
    zero: T,
    x: T,
    *,
    eq: Callable[[T, T], bool],
) -> None:
    """Assert right annihilation by zero or raise AssertionError."""
    if not holds_right_annihilation(mul, zero, x, eq=eq):
        result = mul(x, zero)
        raise AssertionError(
            f"Right annihilation violated: mul({x!r}, {zero!r}) = {result!r}, "
            f"expected zero {zero!r}"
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
# Applicative
# ---------------------------------------------------------------------------


def holds_applicative_identity(
    pure: Callable[[object], object],
    ap: Callable[[object, object], object],
    v: object,
    *,
    eq: Callable[[object, object], bool],
) -> bool:
    """Return True iff ap(pure(id), v) == v under eq.

    Parameters
    ----------
    pure:
        The applicative pure/return function: A -> F[A].
    ap:
        The applicative ap function: (F[A -> B], F[A]) -> F[B].
    v:
        A concrete value of the applicative type F[A].
    eq:
        Equality oracle for the applicative type.
    """

    def identity(x: object) -> object:
        return x

    return eq(ap(pure(identity), v), v)


def assert_applicative_identity(
    pure: Callable[[object], object],
    ap: Callable[[object, object], object],
    v: object,
    *,
    eq: Callable[[object, object], bool],
) -> None:
    """Assert applicative identity law or raise AssertionError."""
    if not holds_applicative_identity(pure, ap, v, eq=eq):

        def identity(x: object) -> object:
            return x

        result = ap(pure(identity), v)
        raise AssertionError(
            "Applicative identity violated: "
            f"ap(pure(id), {v!r}) = {result!r}, expected {v!r}"
        )


def holds_applicative_homomorphism(
    pure: Callable[[object], object],
    ap: Callable[[object, object], object],
    f: Callable[[object], object],
    x: object,
    *,
    eq: Callable[[object, object], bool],
) -> bool:
    """Return True iff ap(pure(f), pure(x)) == pure(f(x)) under eq.

    Parameters
    ----------
    pure:
        The applicative pure/return function: A -> F[A].
    ap:
        The applicative ap function: (F[A -> B], F[A]) -> F[B].
    f:
        A plain function A -> B.
    x:
        A plain value of type A.
    eq:
        Equality oracle for the applicative type.
    """
    lhs = ap(pure(f), pure(x))
    rhs = pure(f(x))
    return eq(lhs, rhs)


def assert_applicative_homomorphism(
    pure: Callable[[object], object],
    ap: Callable[[object, object], object],
    f: Callable[[object], object],
    x: object,
    *,
    eq: Callable[[object, object], bool],
) -> None:
    """Assert applicative homomorphism law or raise AssertionError."""
    if not holds_applicative_homomorphism(pure, ap, f, x, eq=eq):
        lhs = ap(pure(f), pure(x))
        rhs = pure(f(x))
        raise AssertionError(
            f"Applicative homomorphism violated: "
            f"ap(pure(f), pure({x!r})) = {lhs!r}, but pure(f({x!r})) = {rhs!r}"
        )


def holds_applicative_interchange(
    pure: Callable[[object], object],
    ap: Callable[[object, object], object],
    u: object,
    y: object,
    *,
    eq: Callable[[object, object], bool],
) -> bool:
    """Return True iff ap(u, pure(y)) == ap(pure(lambda f: f(y)), u) under eq.

    Parameters
    ----------
    pure:
        The applicative pure/return function: A -> F[A].
    ap:
        The applicative ap function: (F[A -> B], F[A]) -> F[B].
    u:
        A concrete value of the applicative type F[A -> B].
    y:
        A plain value of type A.
    eq:
        Equality oracle for the applicative type.
    """
    lhs = ap(u, pure(y))

    def apply_to_y(fn: object) -> object:
        assert callable(fn)
        return fn(y)

    rhs = ap(pure(apply_to_y), u)
    return eq(lhs, rhs)


def assert_applicative_interchange(
    pure: Callable[[object], object],
    ap: Callable[[object, object], object],
    u: object,
    y: object,
    *,
    eq: Callable[[object, object], bool],
) -> None:
    """Assert applicative interchange law or raise AssertionError."""
    if not holds_applicative_interchange(pure, ap, u, y, eq=eq):
        lhs = ap(u, pure(y))

        def apply_to_y(fn: object) -> object:
            assert callable(fn)
            return fn(y)

        rhs = ap(pure(apply_to_y), u)
        raise AssertionError(
            f"Applicative interchange violated: "
            f"ap({u!r}, pure({y!r})) = {lhs!r}, "
            f"but ap(pure(lambda f: f({y!r})), {u!r}) = {rhs!r}"
        )


def holds_applicative_composition(
    pure: Callable[[object], object],
    ap: Callable[[object, object], object],
    u: object,
    v: object,
    w: object,
    *,
    eq: Callable[[object, object], bool],
) -> bool:
    """Return True iff ap(ap(ap(pure(compose), u), v), w) == ap(u, ap(v, w)) under eq.

    Here compose = lambda f: lambda g: lambda x: f(g(x)).

    Parameters
    ----------
    pure:
        The applicative pure/return function: A -> F[A].
    ap:
        The applicative ap function: (F[A -> B], F[A]) -> F[B].
    u:
        A concrete value F[B -> C].
    v:
        A concrete value F[A -> B].
    w:
        A concrete value F[A].
    eq:
        Equality oracle for the applicative type.
    """

    def compose(f: object) -> object:
        assert callable(f)

        def with_g(g: object) -> object:
            assert callable(g)

            def applied(x: object) -> object:
                return f(g(x))

            return applied

        return with_g

    lhs = ap(ap(ap(pure(compose), u), v), w)
    rhs = ap(u, ap(v, w))
    return eq(lhs, rhs)


def assert_applicative_composition(
    pure: Callable[[object], object],
    ap: Callable[[object, object], object],
    u: object,
    v: object,
    w: object,
    *,
    eq: Callable[[object, object], bool],
) -> None:
    """Assert applicative composition law or raise AssertionError."""
    if not holds_applicative_composition(pure, ap, u, v, w, eq=eq):

        def compose(f: object) -> object:
            assert callable(f)

            def with_g(g: object) -> object:
                assert callable(g)

                def applied(x: object) -> object:
                    return f(g(x))

                return applied

            return with_g

        lhs = ap(ap(ap(pure(compose), u), v), w)
        rhs = ap(u, ap(v, w))
        raise AssertionError(
            f"Applicative composition violated: "
            f"ap(ap(ap(pure(compose), {u!r}), {v!r}), {w!r}) = {lhs!r}, "
            f"but ap({u!r}, ap({v!r}, {w!r})) = {rhs!r}"
        )


# ---------------------------------------------------------------------------
# Eq (equivalence relation)
# ---------------------------------------------------------------------------
#
# An equality predicate ``eq(a, b) -> bool`` is itself the object under test
# here, so unlike the algebraic bundles above there is no separate equality
# oracle argument: ``eq`` plays both roles. The three laws below are exactly
# the axioms of an equivalence relation.


def holds_eq_reflexive(
    eq: Callable[[T, T], bool],
    x: T,
) -> bool:
    """Return True iff eq(x, x)."""
    return eq(x, x)


def assert_eq_reflexive(
    eq: Callable[[T, T], bool],
    x: T,
) -> None:
    """Assert reflexivity of eq or raise AssertionError with the witness."""
    if not holds_eq_reflexive(eq, x):
        raise AssertionError(
            f"Eq reflexivity violated: eq({x!r}, {x!r}) = False, expected True"
        )


def holds_eq_symmetric(
    eq: Callable[[T, T], bool],
    x: T,
    y: T,
) -> bool:
    """Return True iff eq(x, y) == eq(y, x)."""
    return eq(x, y) == eq(y, x)


def assert_eq_symmetric(
    eq: Callable[[T, T], bool],
    x: T,
    y: T,
) -> None:
    """Assert symmetry of eq or raise AssertionError with the falsifying pair."""
    if not holds_eq_symmetric(eq, x, y):
        forward = eq(x, y)
        backward = eq(y, x)
        raise AssertionError(
            f"Eq symmetry violated: "
            f"eq({x!r}, {y!r}) = {forward!r}, but eq({y!r}, {x!r}) = {backward!r}"
        )


def holds_eq_transitive(
    eq: Callable[[T, T], bool],
    x: T,
    y: T,
    z: T,
) -> bool:
    """Return True iff (eq(x, y) and eq(y, z)) implies eq(x, z)."""
    if eq(x, y) and eq(y, z):
        return eq(x, z)
    return True


def assert_eq_transitive(
    eq: Callable[[T, T], bool],
    x: T,
    y: T,
    z: T,
) -> None:
    """Assert transitivity of eq or raise AssertionError with the witness triple."""
    if not holds_eq_transitive(eq, x, y, z):
        raise AssertionError(
            f"Eq transitivity violated: "
            f"eq({x!r}, {y!r}) = True and eq({y!r}, {z!r}) = True, "
            f"but eq({x!r}, {z!r}) = False"
        )


# ---------------------------------------------------------------------------
# Ord (total order)
# ---------------------------------------------------------------------------
#
# Given a less-than-or-equal predicate ``le(a, b) -> bool`` and an equality
# predicate ``eq``, these are the axioms of a total (linear) order. Antisymmetry
# is stated up to ``eq`` (le(x, y) and le(y, x) implies eq(x, y)), so the
# equality oracle is threaded through exactly as it is in the algebraic bundles.


def holds_order_reflexive(
    le: Callable[[T, T], bool],
    x: T,
) -> bool:
    """Return True iff le(x, x)."""
    return le(x, x)


def assert_order_reflexive(
    le: Callable[[T, T], bool],
    x: T,
) -> None:
    """Assert reflexivity of le or raise AssertionError with the witness."""
    if not holds_order_reflexive(le, x):
        raise AssertionError(
            f"Order reflexivity violated: le({x!r}, {x!r}) = False, expected True"
        )


def holds_order_antisymmetric(
    le: Callable[[T, T], bool],
    x: T,
    y: T,
    *,
    eq: Callable[[T, T], bool],
) -> bool:
    """Return True iff (le(x, y) and le(y, x)) implies eq(x, y)."""
    if le(x, y) and le(y, x):
        return eq(x, y)
    return True


def assert_order_antisymmetric(
    le: Callable[[T, T], bool],
    x: T,
    y: T,
    *,
    eq: Callable[[T, T], bool],
) -> None:
    """Assert antisymmetry of le up to eq or raise AssertionError."""
    if not holds_order_antisymmetric(le, x, y, eq=eq):
        raise AssertionError(
            f"Order antisymmetry violated: "
            f"le({x!r}, {y!r}) = True and le({y!r}, {x!r}) = True, "
            f"but eq({x!r}, {y!r}) = False"
        )


def holds_order_transitive(
    le: Callable[[T, T], bool],
    x: T,
    y: T,
    z: T,
) -> bool:
    """Return True iff (le(x, y) and le(y, z)) implies le(x, z)."""
    if le(x, y) and le(y, z):
        return le(x, z)
    return True


def assert_order_transitive(
    le: Callable[[T, T], bool],
    x: T,
    y: T,
    z: T,
) -> None:
    """Assert transitivity of le or raise AssertionError with the witness triple."""
    if not holds_order_transitive(le, x, y, z):
        raise AssertionError(
            f"Order transitivity violated: "
            f"le({x!r}, {y!r}) = True and le({y!r}, {z!r}) = True, "
            f"but le({x!r}, {z!r}) = False"
        )


def holds_order_total(
    le: Callable[[T, T], bool],
    x: T,
    y: T,
) -> bool:
    """Return True iff le(x, y) or le(y, x) (the connex / totality property)."""
    return le(x, y) or le(y, x)


def assert_order_total(
    le: Callable[[T, T], bool],
    x: T,
    y: T,
) -> None:
    """Assert totality of le or raise AssertionError with the incomparable pair."""
    if not holds_order_total(le, x, y):
        raise AssertionError(
            f"Order totality violated: "
            f"le({x!r}, {y!r}) = False and le({y!r}, {x!r}) = False; "
            f"{x!r} and {y!r} are incomparable"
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
