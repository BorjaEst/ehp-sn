from __future__ import annotations

import numpy as np
import pytest

from ehp_sn.mechanisms.control import (
    bounded_halt_decision,
    exploratory_minimum,
    reference_evaluation_budget,
)


def test_learned_halt_requires_strict_comparison() -> None:
    halt = bounded_halt_decision(2.0, 1.0, segment=2, max_segments=4)
    assert halt.halt and halt.reason == "learned"
    tie = bounded_halt_decision(1.0, 1.0, segment=2, max_segments=4)
    assert not tie.halt and tie.reason == "continue"


def test_minimum_and_maximum_bounds_are_enforced() -> None:
    below = bounded_halt_decision(5.0, 0.0, segment=1, max_segments=4, minimum_segments=2)
    assert not below.halt and below.reason == "below-minimum"
    forced = bounded_halt_decision(0.0, 5.0, segment=4, max_segments=4)
    assert forced.halt and forced.reason == "maximum"


def test_single_segment_and_reference_budget() -> None:
    decision = bounded_halt_decision(0.0, 1.0, segment=1, max_segments=1)
    assert decision.halt and decision.reason == "maximum"
    assert list(reference_evaluation_budget(3)) == [1, 2, 3]


def test_exploratory_minimum_range_and_single_segment_special_case() -> None:
    rng = np.random.default_rng(0)
    draws = {exploratory_minimum(4, 1.0, rng) for _ in range(50)}
    assert draws <= {2, 3, 4}
    assert exploratory_minimum(1, 0.5, rng) == 1
    assert exploratory_minimum(4, 0.0, rng) == 1


def test_invalid_budgets_and_probabilities_are_rejected() -> None:
    with pytest.raises(ValueError):
        bounded_halt_decision(0.0, 1.0, segment=0, max_segments=4)
    with pytest.raises(ValueError):
        exploratory_minimum(4, 1.5, np.random.default_rng(0))
