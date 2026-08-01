# lawcheck Architecture

## The equality-oracle problem

The central design decision in lawcheck is that `eq` is required everywhere and has no default value.

Consider verifying the functor identity law:

```
fmap(id, fa) == fa
```

For `list`, Python's `==` works fine. But for:

- `IO[A]`: an effect type wrapping a computation. Two `IO` values are functions; they are never `==` even if they produce the same result when run.
- `Task` / coroutines: similarly, no structural equality.
- `Stream[A]`: a lazy sequence; equality requires materializing the stream first.
- Custom containers that intentionally omit `__eq__` to avoid accidental hashing bugs.

The [cats-effect](https://typelevel.org/cats-effect/) Scala library confronted this in production and introduced a formal `Eq[A]` / `EqK[F]` type-class hierarchy, plus a `TestContext` that runs effects to compare outcomes. Without this, law testing for `IO` was impossible.

lawcheck's answer is simpler: make `eq` explicit at every call site. The caller knows the domain, the caller supplies the equality. There is no global default to get wrong silently.

## The two-layer design

### Layer 1: pure primitives

`holds_*` and `assert_*` functions in `src/lawcheck/primitives.py`.

These are purely deterministic functions over concrete values:

```python
holds_associative(op, a, b, c, *, eq) -> bool
assert_associative(op, a, b, c, *, eq) -> None  # raises AssertionError on failure
```

Properties:
- Zero dependency on Hypothesis.
- Deterministic: same inputs always produce the same result.
- Easy to golden-test.
- Composable: higher-level laws call lower-level ones.

### Layer 2: Hypothesis runners

`verify_*` functions in `src/lawcheck/runners.py`.

These accept a Hypothesis `SearchStrategy` and call the corresponding primitives across many generated examples:

```python
verify_monoid(op, unit, *, strategy, eq) -> None
```

Properties:
- Use Hypothesis `@given` internally.
- Raise on any counterexample (Hypothesis provides the minimal shrunk example).
- Callers configure Hypothesis via `@settings` on their own test functions or via `settings.load_profile`.

## Law statements

### Semigroup

For all `a`, `b`, `c` in the carrier type:

```
eq(op(op(a, b), c), op(a, op(b, c)))  # associativity
```

### Monoid

Semigroup laws, plus for all `a`:

```
eq(op(unit, a), a)   # left identity
eq(op(a, unit), a)   # right identity
```

### Commutative

For all `a`, `b`:

```
eq(op(a, b), op(b, a))  # commutativity
```

Applicable to any binary operation: combine with `verify_semigroup` or `verify_monoid` to assert a commutative semigroup/monoid.

### Group

Monoid laws, plus for all `x`:

```
eq(op(x, inverse(x)), identity)   # left inverse
eq(op(inverse(x), x), identity)   # right inverse
```

`verify_group` checks the underlying Monoid laws (associativity, left and
right identity) in addition to both inverse laws, so a group is verified as a
whole rather than assuming the monoid part separately.

### Abelian group

Group laws, plus commutativity. `verify_abelian_group` calls `verify_group`
and `verify_commutative`, reusing the existing commutativity law rather than
duplicating it.

### Semiring

Given two binary operations `add` and `mul` with identities `zero` and `one`:

```
# additive commutative monoid (add, zero)
# multiplicative monoid (mul, one)
eq(mul(a, add(b, c)), add(mul(a, b), mul(a, c)))  # left distributivity
eq(mul(add(a, b), c), add(mul(a, c), mul(b, c)))  # right distributivity
eq(mul(zero, x), zero)                            # left annihilation
eq(mul(x, zero), zero)                            # right annihilation
```

`verify_semiring` checks the additive commutative monoid, the multiplicative
monoid, both distributivity laws, and both annihilation laws.

### Functor

For all `fa` in the functor type:

```
eq(fmap(id, fa), fa)                   # identity
eq(fmap(f . g, fa), fmap(f, fmap(g, fa)))  # composition
```

where `id = lambda x: x` and `f . g = lambda x: f(g(x))`.

### Applicative

An Applicative is given by `pure: A -> F[A]` and `ap: (F[A -> B], F[A]) -> F[B]`.

For all `u`, `v`, `w`, `x`, `y`:

```
eq(ap(pure(id), v), v)                          # identity
eq(ap(pure(f), pure(x)), pure(f(x)))            # homomorphism
eq(ap(u, pure(y)), ap(pure(lambda f: f(y)), u)) # interchange
eq(ap(ap(ap(pure(compose), u), v), w),
   ap(u, ap(v, w)))                             # composition
```

where `compose = lambda f: lambda g: lambda x: f(g(x))`.

### Monad

For all `a`, `ma`:

```
eq(bind(ret(a), f), f(a))               # left identity
eq(bind(ma, ret), ma)                   # right identity
eq(bind(bind(ma, f), g),
   bind(ma, lambda x: bind(f(x), g)))  # associativity of bind
```

## Module layout

```
src/lawcheck/
    __init__.py      # public API, __all__, re-exports
    _types.py        # shared TypeVar and Callable aliases
    primitives.py    # pure holds_* and assert_* functions
    runners.py       # Hypothesis-powered verify_* functions
    oracle.py        # equality oracle helpers
    py.typed         # PEP 561 marker
```

## No default parameter values

lawcheck follows a strict no-defaults rule for all domain-specific parameters. Where a default value would be ergonomic (e.g., `eq=operator.eq`), a named convenience function is provided instead (e.g., `value_eq`). This prevents silent incorrect behavior and makes the API's assumptions explicit at every call site.

## Deferred work

- A pytest plugin for automatic law test collection: possible but risks flakiness if the plugin introduces test isolation issues. Noted as future work.
