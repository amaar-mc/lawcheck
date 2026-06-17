"""Example: verifying that int addition is a monoid and subtraction is not.

Run with:
    uv run python examples/int_monoid.py
"""

from __future__ import annotations

import operator

from hypothesis import settings
from hypothesis import strategies as st

import lawcheck


def main() -> None:
    print("lawcheck example: int addition monoid")
    print("=" * 40)

    # --- Pure primitive checks (deterministic) ---

    print("\nPure primitive checks (concrete values):")

    ok = lawcheck.holds_associative(operator.add, 1, 2, 3, eq=operator.eq)
    print(f"  holds_associative(add, 1, 2, 3): {ok}")

    ok = lawcheck.holds_left_identity(operator.add, 0, 42, eq=operator.eq)
    print(f"  holds_left_identity(add, 0, 42):  {ok}")

    ok = lawcheck.holds_right_identity(operator.add, 0, 42, eq=operator.eq)
    print(f"  holds_right_identity(add, 0, 42): {ok}")

    ok = lawcheck.holds_commutative(operator.add, 3, 7, eq=operator.eq)
    print(f"  holds_commutative(add, 3, 7):     {ok}")

    # Subtraction is not associative
    ok = lawcheck.holds_associative(operator.sub, 1, 2, 3, eq=operator.eq)
    print(f"\n  holds_associative(sub, 1, 2, 3):  {ok}  (expected False)")

    ok = lawcheck.holds_commutative(operator.sub, 1, 2, eq=operator.eq)
    print(f"  holds_commutative(sub, 1, 2):     {ok}  (expected False)")

    # --- Hypothesis-powered runners ---

    print("\nHypothesis runner checks (100 random examples each):")

    with settings(max_examples=100):
        try:
            lawcheck.verify_monoid(
                operator.add, 0, strategy=st.integers(), eq=operator.eq
            )
            print("  verify_monoid(add, unit=0):  PASSED")
        except Exception as e:
            print(f"  verify_monoid(add, unit=0):  FAILED - {e}")

        try:
            lawcheck.verify_commutative(
                operator.add, strategy=st.integers(), eq=operator.eq
            )
            print("  verify_commutative(add):     PASSED")
        except Exception as e:
            print(f"  verify_commutative(add):     FAILED - {e}")

        try:
            lawcheck.verify_semigroup(
                operator.sub, strategy=st.integers(), eq=operator.eq
            )
            print("  verify_semigroup(sub):       PASSED (unexpected!)")
        except Exception:
            print("  verify_semigroup(sub):       counterexample found (expected)")

    print("\nDone.")


if __name__ == "__main__":
    main()
