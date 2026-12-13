"""Configuration resolution assessment cases (``foundations.config``)."""

from __future__ import annotations

import pytest

from ehp_research.config import ConfigurationError, resolve_with_override


def test_defaults_then_preset_then_override_precedence() -> None:
    resolved = resolve_with_override(
        {"episodes": 1, "movement_budget": 1, "continuity": False},
        {"movement_budget": 5, "continuity": True},
        {"movement_budget": 9},
    )
    assert resolved == {"episodes": 1, "movement_budget": 9, "continuity": True}


def test_identical_same_rank_values_are_accepted() -> None:
    resolved = resolve_with_override(
        {},
        {"movement_budget": 4},
        {"movement_budget": 4},
        peers=({"movement_budget": 4},),
    )
    assert resolved == {"movement_budget": 4}


def test_different_same_rank_values_are_rejected() -> None:
    with pytest.raises(ConfigurationError):
        resolve_with_override(
            {},
            {"movement_budget": 4},
            {"movement_budget": 4},
            peers=({"movement_budget": 5},),
        )
