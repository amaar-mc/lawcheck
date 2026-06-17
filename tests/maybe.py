"""Minimal Maybe type used only in tests.

This is not part of the public API. It exists to provide a concrete
functor/monad to run the functor and monad law tests against.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from typing import Generic, TypeVar

A = TypeVar("A")
B = TypeVar("B")


@dataclass(frozen=True)
class Just(Generic[A]):
    value: A

    def __repr__(self) -> str:
        return f"Just({self.value!r})"


@dataclass(frozen=True)
class Nothing:
    def __repr__(self) -> str:
        return "Nothing()"


Maybe = Just[A] | Nothing

NOTHING: Nothing = Nothing()


def maybe_return(a: A) -> Maybe[A]:
    """Monadic return for Maybe: wrap a value in Just."""
    return Just(a)


def maybe_fmap(f: Callable[[A], B], ma: Maybe[A]) -> Maybe[B]:
    """Functor map for Maybe."""
    if isinstance(ma, Just):
        return Just(f(ma.value))
    return NOTHING


def maybe_bind(ma: Maybe[A], f: Callable[[A], Maybe[B]]) -> Maybe[B]:
    """Monadic bind for Maybe."""
    if isinstance(ma, Just):
        return f(ma.value)
    return NOTHING


def maybe_eq(a: Maybe[A], b: Maybe[A]) -> bool:
    """Structural equality for Maybe values."""
    if isinstance(a, Just) and isinstance(b, Just):
        return a.value == b.value
    return isinstance(a, Nothing) and isinstance(b, Nothing)


def maybe_pure(a: A) -> Maybe[A]:
    """Applicative pure for Maybe: wrap a value in Just."""
    return Just(a)


def maybe_ap(mf: Maybe[Callable[[A], B]], ma: Maybe[A]) -> Maybe[B]:
    """Applicative ap for Maybe: apply a wrapped function to a wrapped value."""
    if isinstance(mf, Just) and isinstance(ma, Just):
        return Just(mf.value(ma.value))
    return NOTHING
