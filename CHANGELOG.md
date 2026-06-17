# Changelog

All notable changes to lawcheck are documented in this file.

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.0.0/).
lawcheck uses [semantic versioning](https://semver.org/).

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
