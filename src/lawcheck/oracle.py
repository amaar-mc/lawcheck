"""Equality oracle helpers.

The equality-oracle problem
----------------------------
Every law in lawcheck requires an explicit ``eq: Callable[[T, T], bool]``
argument. There is no default. This is intentional.

For plain value types (int, str, tuple, frozenset), Python's built-in ``==``
via ``operator.eq`` is correct. But for many types that benefit most from
algebraic law testing, ``==`` is meaningless or absent:

- Effects and IO wrappers (e.g. ``IO[A]``) are functions; two separately
  constructed ``IO`` values are never ``==`` even if they produce the same
  result.
- Async values (``Coroutine``, ``Task``) have no structural equality.
- Custom containers may intentionally omit ``__eq__`` (avoiding accidental
  hashing bugs).
- Lazy sequences compare equal only after materialization.

The cats-effect Scala library confronted this exactly: without a formal
``Eq[A]`` type class, law testing for ``IO`` was impossible. Their solution
was a ``TestContext`` that runs effects and compares outcomes. lawcheck makes
the oracle explicit so you can supply the right comparison for your type.

This module provides:

- ``value_eq``: wraps ``==``; correct for int, str, list, etc.
- ``by_repr_eq``: compares repr strings; useful for debugging, NOT for
  production law testing (repr can collide).
- ``normalized_eq``: compares after applying a normalization function; useful
  for types with multiple canonical representations (e.g. rational numbers).
- ``lifted_eq``: lifts an element-level eq to a container by unwrapping;
  suitable for simple single-value wrappers.

None of these are ever injected as a default. They are offered as documented
starting points.
"""

from __future__ import annotations

from collections.abc import Callable
from typing import TypeVar

T = TypeVar("T")
A = TypeVar("A")


def value_eq(a: T, b: T) -> bool:
    """Equality via Python's built-in ``==``.

    Correct for int, str, list, tuple, frozenset, and any type that properly
    implements ``__eq__``. Wrong for effects, async types, and custom containers
    that intentionally omit ``__eq__``.
    """
    return bool(a == b)


def by_repr_eq(a: T, b: T) -> bool:
    """Equality by comparing ``repr`` strings.

    Useful for quick debugging. NOT suitable for production law testing: repr
    can collide (different objects producing the same repr) or differ for
    logically equal objects.
    """
    return repr(a) == repr(b)


def normalized_eq(
    normalize: Callable[[T], A],
) -> Callable[[T, T], bool]:
    """Return an equality predicate that compares via a normalization function.

    Parameters
    ----------
    normalize:
        A function that maps the carrier type to a canonical form. Two values
        are considered equal iff their normalized forms are equal under ``==``.

    Example
    -------
    For a ``Fraction``-like type that can represent 1/2 and 2/4 as distinct
    objects::

        eq = normalized_eq(lambda f: (f.numerator // gcd, f.denominator // gcd))
        holds_associative(add_fraction, a, b, c, eq=eq)
    """

    def _eq(a: T, b: T) -> bool:
        return bool(normalize(a) == normalize(b))

    return _eq


def lifted_eq(
    unwrap: Callable[[T], A],
    inner_eq: Callable[[A, A], bool],
) -> Callable[[T, T], bool]:
    """Return an equality predicate for a wrapper type by unwrapping first.

    Parameters
    ----------
    unwrap:
        A function that extracts the inner value from the wrapper.
    inner_eq:
        Equality for the inner type.

    Example
    -------
    For a simple ``Box(value)`` wrapper where law testing compares the
    contained values::

        eq = lifted_eq(lambda box: box.value, operator.eq)
        verify_monoid(box_concat, Box(""), strategy=..., eq=eq)
    """

    def _eq(a: T, b: T) -> bool:
        return inner_eq(unwrap(a), unwrap(b))

    return _eq
