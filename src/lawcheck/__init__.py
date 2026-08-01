"""lawcheck: property-based algebraic law testing for Python.

Provides ready-made Hypothesis law suites for algebraic structures
(semigroup, monoid, commutative, group, abelian group, semiring, functor,
applicative, monad) and relational structures (Eq equivalence relations, Ord
total orders) with a pluggable equality oracle. The equality oracle is always
explicit; there is no default ``eq`` parameter anywhere in lawcheck.

Public API
----------
Pure primitives (deterministic, no Hypothesis):

    holds_associative, assert_associative
    holds_left_identity, assert_left_identity
    holds_right_identity, assert_right_identity
    holds_commutative, assert_commutative
    holds_left_inverse, assert_left_inverse
    holds_right_inverse, assert_right_inverse
    holds_left_distributive, assert_left_distributive
    holds_right_distributive, assert_right_distributive
    holds_left_annihilation, assert_left_annihilation
    holds_right_annihilation, assert_right_annihilation
    holds_functor_identity, assert_functor_identity
    holds_functor_composition, assert_functor_composition
    holds_applicative_identity, assert_applicative_identity
    holds_applicative_homomorphism, assert_applicative_homomorphism
    holds_applicative_interchange, assert_applicative_interchange
    holds_applicative_composition, assert_applicative_composition
    holds_monad_left_identity, assert_monad_left_identity
    holds_monad_right_identity, assert_monad_right_identity
    holds_monad_associativity, assert_monad_associativity
    holds_eq_reflexive, assert_eq_reflexive
    holds_eq_symmetric, assert_eq_symmetric
    holds_eq_transitive, assert_eq_transitive
    holds_order_reflexive, assert_order_reflexive
    holds_order_antisymmetric, assert_order_antisymmetric
    holds_order_transitive, assert_order_transitive
    holds_order_total, assert_order_total

Hypothesis runners (search for counterexamples):

    verify_semigroup
    verify_monoid
    verify_commutative
    verify_group
    verify_abelian_group
    verify_semiring
    verify_functor
    verify_applicative
    verify_monad
    verify_eq
    verify_order

Equality oracle helpers:

    value_eq
    by_repr_eq
    normalized_eq
    lifted_eq
"""

from __future__ import annotations

from lawcheck.oracle import by_repr_eq, lifted_eq, normalized_eq, value_eq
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
    holds_applicative_composition,
    holds_applicative_homomorphism,
    holds_applicative_identity,
    holds_applicative_interchange,
    holds_associative,
    holds_commutative,
    holds_eq_reflexive,
    holds_eq_symmetric,
    holds_eq_transitive,
    holds_functor_composition,
    holds_functor_identity,
    holds_left_annihilation,
    holds_left_distributive,
    holds_left_identity,
    holds_left_inverse,
    holds_monad_associativity,
    holds_monad_left_identity,
    holds_monad_right_identity,
    holds_order_antisymmetric,
    holds_order_reflexive,
    holds_order_total,
    holds_order_transitive,
    holds_right_annihilation,
    holds_right_distributive,
    holds_right_identity,
    holds_right_inverse,
)
from lawcheck.runners import (
    verify_abelian_group,
    verify_applicative,
    verify_commutative,
    verify_eq,
    verify_functor,
    verify_group,
    verify_monad,
    verify_monoid,
    verify_order,
    verify_semigroup,
    verify_semiring,
)

__all__ = [
    # primitives - holds_*
    "holds_associative",
    "holds_left_identity",
    "holds_right_identity",
    "holds_commutative",
    "holds_left_inverse",
    "holds_right_inverse",
    "holds_left_distributive",
    "holds_right_distributive",
    "holds_left_annihilation",
    "holds_right_annihilation",
    "holds_functor_identity",
    "holds_functor_composition",
    "holds_applicative_identity",
    "holds_applicative_homomorphism",
    "holds_applicative_interchange",
    "holds_applicative_composition",
    "holds_monad_left_identity",
    "holds_monad_right_identity",
    "holds_monad_associativity",
    "holds_eq_reflexive",
    "holds_eq_symmetric",
    "holds_eq_transitive",
    "holds_order_reflexive",
    "holds_order_antisymmetric",
    "holds_order_transitive",
    "holds_order_total",
    # primitives - assert_*
    "assert_associative",
    "assert_left_identity",
    "assert_right_identity",
    "assert_commutative",
    "assert_left_inverse",
    "assert_right_inverse",
    "assert_left_distributive",
    "assert_right_distributive",
    "assert_left_annihilation",
    "assert_right_annihilation",
    "assert_functor_identity",
    "assert_functor_composition",
    "assert_applicative_identity",
    "assert_applicative_homomorphism",
    "assert_applicative_interchange",
    "assert_applicative_composition",
    "assert_monad_left_identity",
    "assert_monad_right_identity",
    "assert_monad_associativity",
    "assert_eq_reflexive",
    "assert_eq_symmetric",
    "assert_eq_transitive",
    "assert_order_reflexive",
    "assert_order_antisymmetric",
    "assert_order_transitive",
    "assert_order_total",
    # runners
    "verify_semigroup",
    "verify_monoid",
    "verify_commutative",
    "verify_group",
    "verify_abelian_group",
    "verify_semiring",
    "verify_functor",
    "verify_applicative",
    "verify_monad",
    "verify_eq",
    "verify_order",
    # oracle helpers
    "value_eq",
    "by_repr_eq",
    "normalized_eq",
    "lifted_eq",
]

__version__ = "0.4.0"
