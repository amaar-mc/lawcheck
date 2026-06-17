"""pytest configuration: load a deterministic Hypothesis profile for tests."""

from __future__ import annotations

from hypothesis import HealthCheck, Phase, settings

# Deterministic profile: reduced phases, suppress flakiness from timeouts in CI.
settings.register_profile(
    "lawcheck_ci",
    max_examples=100,
    phases=[Phase.generate, Phase.target],
    suppress_health_check=[HealthCheck.too_slow],
)

settings.register_profile(
    "lawcheck_fast",
    max_examples=50,
    phases=[Phase.generate],
    suppress_health_check=[HealthCheck.too_slow],
)

settings.load_profile("lawcheck_ci")
