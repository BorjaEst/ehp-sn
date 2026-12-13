"""Reusable spatial traversal computations (route assessment, progression, quality)."""

from __future__ import annotations

from collections.abc import Hashable, Sequence
from itertools import pairwise

from numpy.random import Generator

from ..contracts.resources import (
    CategoricalObservationField,
    DirectedSemanticGraph,
    PositionDomain,
    SpatialTopology,
)


def route_length(route: Sequence[Hashable]) -> int:
    """Number of movements in a finite candidate route."""
    return max(len(route) - 1, 0)


def spatial_route_valid(
    route: Sequence[Hashable],
    topology: SpatialTopology,
    domain: PositionDomain,
    *,
    start: Hashable | None = None,
    goal: Hashable | None = None,
) -> bool:
    """Membership and per-step movement admissibility under supplied connectivity."""
    if not route:
        return False
    if start is not None and route[0] != start:
        return False
    if goal is not None and route[-1] != goal:
        return False
    for position in route:
        if position not in domain.positions:
            return False
        if position not in topology.graph:
            return False
    return all(topology.permits(source, destination) for source, destination in pairwise(route))


def categorical_ordered_progression(
    route: Sequence[Hashable],
    field: CategoricalObservationField,
    semantic_graph: DirectedSemanticGraph,
    *,
    initial_state: str | None = None,
    goal_state: str,
) -> bool:
    """Categorical ordered progression with first-goal completion at the final position.

    Semantic states correspond directly to observation categories. Intervening
    observations need not advance the trace, but the final position must realize
    the requested goal.
    """
    if not route:
        return False
    categories: list[str] = []
    for position in route:
        category = field.single_value(position)
        if category is None:
            return False
        categories.append(category)
    if categories[0] not in semantic_graph.states:
        return False
    if initial_state is not None and categories[0] != initial_state:
        return False
    if categories[-1] != goal_state or goal_state not in semantic_graph.states:
        return False
    active: set[str] = {categories[0]}
    for category in categories[1:]:
        if category not in semantic_graph.states:
            continue
        for state in tuple(active):
            if (state, category) in semantic_graph.edges:
                active.add(category)
                break
    return goal_state in active


def joint_route_valid(
    route: Sequence[Hashable],
    topology: SpatialTopology,
    domain: PositionDomain,
    field: CategoricalObservationField,
    semantic_graph: DirectedSemanticGraph,
    *,
    start: Hashable,
    goal_state: str,
    initial_state: str | None = None,
) -> bool:
    """Joint spatial validity and semantic progression, with checks identified separately."""
    return spatial_route_valid(
        route, topology, domain, start=start
    ) and categorical_ordered_progression(
        route, field, semantic_graph, initial_state=initial_state, goal_state=goal_state
    )


def normalized_quality(length: int, valid: bool, optimum_length: int) -> float:
    """Normalized route quality in ``[0, 1]``; invalid routes score zero."""
    if optimum_length < 0 or length < 0:
        raise ValueError("route lengths must be nonnegative")
    if not valid:
        return 0.0
    if optimum_length == 0:
        return 1.0 if length == 0 else 0.0
    if length == 0:
        return 0.0
    return min(optimum_length / length, 1.0)


def uniform_eligible_movement(eligible: Sequence[Hashable], rng: Generator) -> Hashable:
    """Sample uniformly from a supplied eligible movement set; eligibility remains task-owned."""
    if not eligible:
        raise ValueError("no eligible movement is available")
    return eligible[int(rng.integers(0, len(eligible)))]
