"""Shared type aliases used across lawcheck."""

from __future__ import annotations

from collections.abc import Callable
from typing import TypeVar

T = TypeVar("T")
A = TypeVar("A")
B = TypeVar("B")
C = TypeVar("C")

# A binary operation on a carrier type.
BinOp = Callable[[T, T], T]

# An equality predicate for a carrier type.
EqFn = Callable[[T, T], bool]

# A unary map from A to B.
MapFn = Callable[[A], B]

# A function returning a functor/applicative/monad value.
# These are left as generic Callable to avoid hard-coding structure types here.
