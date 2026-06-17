# Changelog

All notable changes to lawcheck are documented in this file.

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.0.0/).
lawcheck uses [semantic versioning](https://semver.org/).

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

### Note

PyPI publication is pending new-project quota approval. The dist artifact
is built and twine-checked; publication will proceed once the quota clears.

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
