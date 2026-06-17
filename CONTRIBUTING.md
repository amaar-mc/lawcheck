# Contributing

Contributions are welcome. Please open an issue first to discuss significant changes.

## Setup

```
git clone https://github.com/amaar-mc/lawcheck
cd lawcheck
uv venv
uv pip install -e ".[dev]"
```

## Running checks

```
uv run pytest -q
uv run ruff check .
uv run mypy src
```

All three must pass before opening a pull request.

## Adding a new law suite

1. Add pure `holds_*` and `assert_*` primitives to `src/lawcheck/primitives.py`.
2. Add a `verify_*` runner to `src/lawcheck/runners.py`.
3. Export from `src/lawcheck/__init__.py` and add to `__all__`.
4. Add meta-tests: at least one lawful case and one unlawful case.

## Style

- Python 3.10+, strict mypy, ruff.
- No default parameter values. Provide a second named function where ergonomics require it.
- No em dash characters in code, comments, or commit messages.
- Commit format: `type(scope): description`.
