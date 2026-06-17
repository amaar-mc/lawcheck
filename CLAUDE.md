# lawcheck - CLAUDE.md

## Project overview

lawcheck is a property-based algebraic law testing library for Python. It provides ready-made Hypothesis law suites for semigroups, monoids, commutative structures, functors, and monads, with a pluggable equality oracle. The equality oracle is the central design point: `eq` is always required, never defaulted.

## Stack

- Python 3.10+
- Build: hatchling, src layout
- Runtime dep: hypothesis only
- Dev: pytest, ruff, mypy
- Package manager: uv

## Commands

```bash
uv venv
uv pip install -e ".[dev]"
uv run pytest -q
uv run ruff check .
uv run mypy src
uv build
uv run --with twine twine check dist/*
```

## Module layout

```
src/lawcheck/
    __init__.py      # public API, __all__
    _types.py        # TypeVar aliases
    primitives.py    # holds_* and assert_* (no Hypothesis)
    runners.py       # verify_* (Hypothesis-powered)
    oracle.py        # equality oracle helpers
    py.typed
tests/
    maybe.py         # minimal Maybe type for tests only
    conftest.py      # Hypothesis profile
    test_semigroup.py
    test_monoid.py
    test_commutative.py
    test_functor.py
    test_monad.py
    test_oracle.py
examples/
    int_monoid.py
```

## Key design rules

1. `eq` is required at every call site; no default.
2. No default parameter values anywhere. Use a second named function instead.
3. Pure primitives (`holds_*`, `assert_*`) in primitives.py; Hypothesis runners (`verify_*`) in runners.py.
4. No em dash characters anywhere.
5. Strict mypy, ruff clean.
6. Git author: Amaar Chughtai, no Co-authored-by trailers.

## Adding a new law suite

1. Add `holds_*` and `assert_*` to `primitives.py`.
2. Add `verify_*` to `runners.py`.
3. Export from `__init__.py`, add to `__all__`.
4. Add meta-tests: one lawful pass, one unlawful fail.

## Deferred

- Applicative laws (next addition after v0.1.0).
- pytest plugin for auto law collection.
