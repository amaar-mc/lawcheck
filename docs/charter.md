# lawcheck Project Charter

## Mission

lawcheck provides a general-purpose, Hypothesis-driven library for testing algebraic laws in Python. Users should be able to verify that their own types obey semigroup, monoid, functor, applicative, or monad laws with minimal boilerplate, while retaining full control over what "equality" means for their types.

## Why this exists

Prior art:
- The `returns` library includes a small `Lawful`/`Law` system but it is tightly coupled to its own monad types. It cannot be used to test user-defined structures.
- No general-purpose, standalone, Hypothesis-based algebraic law library existed on PyPI when lawcheck was created.

## Design principles

1. **Explicit equality oracle.** Every API requires an `eq: Callable[[T, T], bool]` argument. There is no default. See `docs/architecture.md` for the rationale.

2. **Two layers.** Pure deterministic primitives (`holds_*`, `assert_*`) for golden tests and interactive exploration. Hypothesis runners (`verify_*`) for exhaustive property-based search.

3. **No default parameter values.** Where ergonomics suggest a default (e.g., `eq=operator.eq`), lawcheck exposes a separate named helper instead (`value_eq`).

4. **Sole runtime dependency: hypothesis.** lawcheck stays lean.

5. **Strict typing.** Mypy strict mode, TypeVars, `py.typed` marker.

## Scope

In scope:
- Ready-made law suites for the classic algebraic hierarchy (semigroup through monad).
- Oracle helper utilities (`value_eq`, `normalized_eq`, `lifted_eq`, `by_repr_eq`).
- Self-verifying meta-tests that prove both lawful and unlawful structures are handled correctly.

Out of scope (future work):
- Applicative laws (partially deferred to keep v0.1.0 focused and non-flaky).
- A pytest plugin for automatic law test collection (deferred; risks complexity).
- Comonad, Arrow, Category, or other advanced algebraic structures.
- Async/effect-aware runners.

## Versioning

lawcheck follows semantic versioning. The public API is the set of names in `__all__` of `src/lawcheck/__init__.py`.
