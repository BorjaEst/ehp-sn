"""Shared spatial and semantic-spatial routing semantics (``tasks.routing``).

Implements the selected categorical ordered progression, spatial validity,
joint route validity, normalized route quality, solution-space characterization
and common-optimum evidence defined by ``docs/specs/tasks/routing.md``. This
module owns only the shared semantics; concrete task profiles (RouteBind,
Prospect, MazeHard) own their configurations, outputs and supervision.
"""

from __future__ import annotations

from collections import deque
from collections.abc import Hashable, Iterator, Sequence
from dataclasses import dataclass
from functools import cache
from itertools import pairwise

from ehp_sn.contracts.resources import (
    CategoricalObservationField,
    DirectedSemanticGraph,
    SpatialTopology,
)


class RoutingError(ValueError):
    """Raised for malformed routes or internally inconsistent quality data."""


@dataclass(frozen=True, slots=True)
class SemanticProgression:
    """An accepted semantic trace and the trajectory indices realizing it."""

    states: tuple[str, ...]
    indices: tuple[int, ...]


def _observations(
    route: Sequence[Hashable], field: CategoricalObservationField
) -> tuple[str | None, ...]:
    return tuple(field.single_value(position) for position in route)


def semantic_progression(
    route: Sequence[Hashable],
    field: CategoricalObservationField,
    graph: DirectedSemanticGraph,
    *,
    goal: str,
) -> SemanticProgression | None:
    """Return the first accepted categorical ordered progression, if any.

    Follows the initial reference query family: ``i_0 = 0``, ``z_0 = o(p_0)``,
    ``i_m = n`` and ``o(p_{i_j}) = z_j`` with ``(z_j, z_{j+1}) in E_M``. For
    each required next state the earliest later index carrying that category is
    tried first; later occurrences are tried only when earlier matches cannot
    complete the progression. Branches are explored deterministically, so the
    first accepted progression is stable. Malformed (empty) routes raise
    ``RoutingError``; structurally inadmissible routes return ``None``.
    """

    if not route:
        raise RoutingError("route must contain at least one position")
    observations = _observations(route, field)
    final_index = len(route) - 1
    initial_state = observations[0]
    if initial_state is None or initial_state not in graph.states:
        return None
    if observations[final_index] != goal:
        return None

    @cache
    def extend(index: int, state: str) -> tuple[tuple[str, ...], tuple[int, ...]] | None:
        if index == final_index:
            return ((state,), (index,)) if state == goal else None
        candidates: list[tuple[int, str]] = [
            (later, successor)
            for successor in graph.successors(state)
            for later in range(index + 1, final_index + 1)
            if observations[later] == successor
        ]
        for match, successor in sorted(candidates):
            tail = extend(match, successor)
            if tail is not None:
                states, indices = tail
                return (state, *states), (index, *indices)
        return None

    accepted = extend(0, initial_state)
    if accepted is None:
        return None
    states, indices = accepted
    return SemanticProgression(states=states, indices=indices)


def route_is_spatially_valid(
    route: Sequence[Hashable], topology: SpatialTopology, *, start: Hashable
) -> bool:
    """Return whether ``route`` is nonempty, starts at ``start`` and follows the topology."""

    if not route or route[0] != start:
        return False
    positions = topology.positions
    if any(position not in positions for position in route):
        return False
    return all(topology.permits(source, destination) for source, destination in pairwise(route))


@dataclass(frozen=True, slots=True)
class RouteValidity:
    """Spatial and semantic validity of a complete candidate route."""

    spatially_valid: bool
    semantically_valid: bool
    progression: SemanticProgression | None

    @property
    def jointly_valid(self) -> bool:
        return self.spatially_valid and self.semantically_valid


def assess_route(
    route: Sequence[Hashable],
    *,
    topology: SpatialTopology,
    field: CategoricalObservationField,
    graph: DirectedSemanticGraph,
    start: Hashable,
    goal: str,
) -> RouteValidity:
    """Assess the spatial, semantic and joint validity of a complete route."""

    spatially_valid = route_is_spatially_valid(route, topology, start=start)
    progression = semantic_progression(route, field, graph, goal=goal)
    return RouteValidity(
        spatially_valid=spatially_valid,
        semantically_valid=progression is not None,
        progression=progression,
    )


def route_length(route: Sequence[Hashable]) -> int:
    """Return the number of movements in ``route`` (``len(route) - 1``)."""

    return len(route) - 1


def normalized_quality(*, valid: bool, length: int, optimum_length: int) -> float:
    """Return the selected normalized route quality ``J`` in ``[0, 1]``.

    An invalid route scores zero regardless of its length: a spatial shortcut
    that skips the required semantic progression is *by construction* shorter
    than the optimum, and ``tasks.routing`` "Definition — Normalized route
    quality (Selected)" assigns it ``0`` (for example "an invalid shortcut
    receives 0"). Only a **valid** route shorter than the declared optimum
    contradicts the definition of the optimum; that, and a negative length, are
    malformed inputs and raise ``RoutingError``.
    """

    if length < 0 or optimum_length < 0:
        raise RoutingError("route lengths must be nonnegative")
    if not valid:
        return 0.0
    if length < optimum_length:
        raise RoutingError(
            f"valid route length {length} is shorter than the declared optimum {optimum_length}"
        )
    if length == 0:
        return 1.0 if optimum_length == 0 else 0.0
    return optimum_length / length


@dataclass(frozen=True, slots=True)
class OptimalRoute:
    """A deterministic optimal route and whether the search proved optimality.

    ``truncated`` is ``True`` only when a supplied ``max_length`` stopped the
    search without a proof; the empty route and the bound are then recorded in
    ``route`` and ``length``, so callers must inspect ``truncated`` first.
    """

    length: int
    route: tuple[Hashable, ...]
    truncated: bool


def _reconstruct(
    parents: dict[tuple[Hashable, str, bool], tuple[Hashable, str, bool] | None],
    node: tuple[Hashable, str, bool],
) -> tuple[Hashable, ...]:
    positions: list[Hashable] = []
    current: tuple[Hashable, str, bool] | None = node
    while current is not None:
        positions.append(current[0])
        current = parents[current]
    return tuple(reversed(positions))


def shortest_valid_route(
    *,
    topology: SpatialTopology,
    field: CategoricalObservationField,
    graph: DirectedSemanticGraph,
    start: Hashable,
    goal: str,
    max_length: int | None = None,
) -> OptimalRoute | None:
    """Return a minimum-movement jointly valid route, if one exists.

    Breadth-first search over ``(position, matched semantic state, realized
    here)`` respects ordered-subsequence progression while keeping the matched
    prefix explicit. Neighbours are expanded sorted by ``repr`` so the first
    optimum found is deterministic. Without ``max_length`` the finite state
    space is exhausted and ``None`` proves absence; with a bound, an unproved
    search returns a ``truncated`` ``OptimalRoute`` instead of claiming
    optimality.
    """

    if max_length is not None and max_length < 0:
        raise RoutingError("max_length must be nonnegative")
    if start not in topology.positions:
        return None
    initial_state = field.single_value(start)
    if initial_state is None or initial_state not in graph.states:
        return None
    if initial_state == goal:
        return OptimalRoute(length=0, route=(start,), truncated=False)

    root: tuple[Hashable, str, bool] = (start, initial_state, True)
    parents: dict[tuple[Hashable, str, bool], tuple[Hashable, str, bool] | None] = {root: None}
    depths: dict[tuple[Hashable, str, bool], int] = {root: 0}
    queue: deque[tuple[Hashable, str, bool]] = deque([root])

    while queue:
        node = queue.popleft()
        depth = depths[node]
        if max_length is not None and depth >= max_length:
            continue
        position, state, _ = node
        for neighbour in sorted(topology.movements(position), key=repr):
            observation = field.single_value(neighbour)
            candidates: list[tuple[Hashable, str, bool]] = [(neighbour, state, False)]
            if observation is not None and observation in graph.successors(state):
                candidates.append((neighbour, observation, True))
            for candidate in candidates:
                if candidate in parents:
                    continue
                parents[candidate] = node
                depths[candidate] = depth + 1
                if candidate[1] == goal and candidate[2] and observation == goal:
                    route = _reconstruct(parents, candidate)
                    return OptimalRoute(length=depth + 1, route=route, truncated=False)
                queue.append(candidate)

    if max_length is None:
        return None
    return OptimalRoute(length=max_length, route=(), truncated=True)


@dataclass(frozen=True, slots=True)
class SolutionSpace:
    """Characterization of the finite candidate route space of a query.

    ``second_best_length`` is the length of the **second-best distinct route**,
    which equals ``best_length`` when several routes tie at the optimum. The gap
    to the best *strictly suboptimal* route is a separate quantity exposed by
    :attr:`strict_suboptimal_gap` (``tasks.routing`` "Routing solution-space
    properties").
    """

    valid: int
    optimal: int
    best_length: int
    second_best_length: int | None
    best_longer_length: int | None = None

    @property
    def relative_gap(self) -> float | None:
        """``(L2 - L1) / L1`` with ``L2`` the second-best distinct-route length.

        Tied optima give ``0``; no alternative leaves the gap undefined
        (``None``); an already-satisfied zero-length goal needs another measure.
        """

        if self.best_length == 0:
            return None
        if self.second_best_length is None:
            return None
        return (self.second_best_length - self.best_length) / self.best_length

    @property
    def strict_suboptimal_gap(self) -> float | None:
        """Gap to the best route strictly longer than the optimum, if any."""

        if self.best_length == 0 or self.best_longer_length is None:
            return None
        return (self.best_longer_length - self.best_length) / self.best_length


def _all_routes(
    topology: SpatialTopology, start: Hashable, length_limit: int
) -> Iterator[tuple[Hashable, ...]]:
    """Yield the single-position route and every walk up to ``length_limit`` movements."""

    yield (start,)
    frontier: list[tuple[Hashable, ...]] = [(start,)]
    for _ in range(length_limit):
        following: list[tuple[Hashable, ...]] = []
        for route in frontier:
            for neighbour in sorted(topology.movements(route[-1]), key=repr):
                extension = (*route, neighbour)
                yield extension
                following.append(extension)
        frontier = following


def solution_space(
    *,
    topology: SpatialTopology,
    field: CategoricalObservationField,
    graph: DirectedSemanticGraph,
    start: Hashable,
    goal: str,
    length_limit: int,
) -> SolutionSpace:
    """Count jointly valid routes of length at most ``length_limit``.

    The count is finite only because ``length_limit`` bounds the candidate
    space; unbounded valid walks may be infinite when the topology cycles.
    Raises ``RoutingError`` when no jointly valid route exists in the bound,
    because no best length is then defined.
    """

    if length_limit < 0:
        raise RoutingError("length_limit must be nonnegative")
    lengths: list[int] = []
    for route in _all_routes(topology, start, length_limit):
        progression = semantic_progression(route, field, graph, goal=goal)
        if progression is None:
            continue
        if route_is_spatially_valid(route, topology, start=start):
            lengths.append(len(route) - 1)
    if not lengths:
        raise RoutingError("no jointly valid route exists within the length limit")
    best_length = min(lengths)
    optimal = sum(1 for length in lengths if length == best_length)
    # The second-best *distinct route* length keeps ties: two routes at the
    # optimum give ``second_best == best`` and therefore a zero gap.
    ordered = sorted(lengths)
    second_best = ordered[1] if len(ordered) > 1 else None
    best_longer = min((length for length in lengths if length > best_length), default=None)
    return SolutionSpace(
        valid=len(lengths),
        optimal=optimal,
        best_length=best_length,
        second_best_length=second_best,
        best_longer_length=best_longer,
    )


def _routes_of_length(
    topology: SpatialTopology, start: Hashable, length: int
) -> list[tuple[Hashable, ...]]:
    routes: list[tuple[Hashable, ...]] = [(start,)]
    for _ in range(length):
        routes = [
            (*route, neighbour)
            for route in routes
            for neighbour in sorted(topology.movements(route[-1]), key=repr)
        ]
    return routes


def common_optimum(
    hypotheses: Sequence[DirectedSemanticGraph],
    *,
    topology: SpatialTopology,
    field: CategoricalObservationField,
    start: Hashable,
    goal: str,
) -> frozenset[tuple[Hashable, ...]] | None:
    """Return routes optimal under every hypothesis (epistemic solvability).

    ``None`` denotes an empty (undetermined) hypothesis family; an empty
    frozenset denotes a nonempty family without a common optimum. Routes are
    compared as position sequences, so agreement is identity of trajectories
    rather than equality of lengths.
    """

    if not hypotheses:
        return None
    shared: set[tuple[Hashable, ...]] | None = None
    for graph in hypotheses:
        optimum = shortest_valid_route(
            topology=topology,
            field=field,
            graph=graph,
            start=start,
            goal=goal,
        )
        if optimum is None:
            return frozenset()
        optimal_routes = {
            route
            for route in _routes_of_length(topology, start, optimum.length)
            if semantic_progression(route, field, graph, goal=goal) is not None
        }
        shared = optimal_routes if shared is None else shared & optimal_routes
        if not shared:
            return frozenset()
    return frozenset(shared or ())


__all__ = [
    "OptimalRoute",
    "RouteValidity",
    "RoutingError",
    "SemanticProgression",
    "SolutionSpace",
    "assess_route",
    "common_optimum",
    "normalized_quality",
    "route_is_spatially_valid",
    "route_length",
    "semantic_progression",
    "shortest_valid_route",
    "solution_space",
]
