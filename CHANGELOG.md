# Changelog

All notable changes to lawcheck are documented in this file.

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.0.0/).
lawcheck uses [semantic versioning](https://semver.org/).

## [0.4.0] - 2026-08-01

### Added

- Group laws (Monoid + inverse): two pure primitives (`holds_left_inverse`,
  `holds_right_inverse`, `op(x, inverse(x)) == identity` and
  `op(inverse(x), x) == identity`) and their `assert_*` counterparts, plus
  the `verify_group` Hypothesis runner. `verify_group` also checks the
  underlying Monoid laws (associativity, left and right identity), so a
  group is verified as a whole.
- Abelian group as the commutative variant: `verify_abelian_group` composes
  `verify_group` with the existing `verify_commutative`, reusing the
  commutativity law rather than duplicating it.
- Semiring laws over two operations (`add`, `mul`) with identities (`zero`,
  `one`): four pure primitives (`holds_left_distributive`,
  `holds_right_distributive`, `holds_left_annihilation`,
  `holds_right_annihilation`) and their `assert_*` counterparts, plus the
  `verify_semiring` Hypothesis runner, which checks the additive commutative
  monoid, the multiplicative monoid, both distributivity laws, and both
  annihilation-by-zero laws.
- Meta-tests: `int` under addition with `inverse = neg` is a group and an
  abelian group; the non-negative integers under addition are a genuine
  monoid but not a group, so the inverse law (and only the inverse law) is
  caught failing. `int` under `+` and `*` with zero and one is a semiring;
  bitwise AND (a genuine associative operation with identity `-1` that is
  annihilated by zero) is caught failing distributivity specifically; the
  `(max, +)` tropical semiring with a finite stand-in for negative infinity
  is caught failing annihilation specifically, with every other law passing
  in both cases.

## [0.3.0] - 2026-06-23

### Added

- Eq laws (equivalence relation on a type given an equality predicate
  `eq(a, b) -> bool`): three pure primitives (`holds_eq_reflexive`,
  `holds_eq_symmetric`, `holds_eq_transitive`) and their `assert_*`
  counterparts, plus the `verify_eq` Hypothesis runner. Because `eq` is itself
  the relation under test, it is not a separate oracle argument here.
- Ord / total-order laws (given a `le(a, b) -> bool`): four pure primitives
  (`holds_order_reflexive`, `holds_order_antisymmetric`,
  `holds_order_transitive`, `holds_order_total`) and their `assert_*`
  counterparts, plus the `verify_order` Hypothesis runner. Antisymmetry is
  stated up to `eq` (`le(x, y) and le(y, x) implies eq(x, y)`), so the equality
  oracle is threaded through consistently with the algebraic bundles.
- Meta-tests: int/float/str equality passes all three Eq laws; a "within 1"
  relation is caught failing transitivity; integer `<=` passes all four Ord
  laws; divisibility is caught failing totality and an absolute-value preorder
  is caught failing antisymmetry.

## [0.2.0] - 2026-06-17

### Added

- Applicative laws: four pure primitives (`holds_applicative_identity`,
  `holds_applicative_homomorphism`, `holds_applicative_interchange`,
  `holds_applicative_composition`) and their `assert_*` counterparts.
- `verify_applicative` Hypothesis runner: verifies all four applicative laws
  given `pure`, `ap`, a homomorphism function, and three strategies.
- The applicative law suite accepts `pure: Callable[[object], object]` and
  `ap: Callable[[object, object], object]`, consistent with the existing
  functor/monad object-typed signatures.
- `eq` is required everywhere; no default.
- Meta-tests: Maybe extended with `maybe_pure` and `maybe_ap`; lawful Maybe
  passes all four laws; `broken_ap` (always returns Nothing) is caught by
  identity and homomorphism; custom eq oracle is honored.

## [0.1.0] - 2026-06-17

### Added

- Pure assertion primitives for semigroup, monoid, commutativity, functor, and monad laws.
- Hypothesis-powered runners: `verify_semigroup`, `verify_monoid`, `verify_commutative`, `verify_functor`, `verify_monad`.
- Pluggable equality oracle: `eq` is required everywhere, no default.
- Oracle helpers: `value_eq`, `by_repr_eq`, `normalized_eq`, `lifted_eq`.
- Self-verifying meta-tests: lawful structures pass, unlawful structures are caught.
- Full strict mypy typing, `py.typed` marker.
- Example script (`examples/int_monoid.py`) demonstrating both layers.
- CI: pytest, ruff, mypy on Python 3.10-3.13.
