"""Specification-based tests for shared routing semantics (``tasks.routing``)."""

from __future__ import annotations

from itertools import pairwise

import networkx as nx
import pytest
from hypothesis import given, settings
from hypothesis import strategies as st

from ehp_research.tasks.routing import (
    RoutingError,
    assess_route,
    common_optimum,
    normalized_quality,
    route_is_spatially_valid,
    route_length,
    semantic_progression,
    shortest_valid_route,
    solution_space,
)
from ehp_sn.contracts.identity import IdKind, ScientificId
from ehp_sn.contracts.resources import (
    CategoricalObservationField,
    DirectedSemanticGraph,
    Directionality,
    ObservationVocabulary,
    PositionDomain,
    SpatialTopology,
)

_CATEGORIES = ("A", "B", "C", "D")


def _positions(width: int, height: int) -> list[tuple[int, int]]:
    return [(x, y) for y in range(height) for x in range(width)]


def _grid_edges(width: int, height: int) -> list[tuple[tuple[int, int], tuple[int, int]]]:
    positions = set(_positions(width, height))
    edges: list[tuple[tuple[int, int], tuple[int, int]]] = []
    for x, y in positions:
        for dx, dy in ((1, 0), (0, 1)):
            neighbour = (x + dx, y + dy)
            if neighbour in positions:
                edges.append(((x, y), neighbour))
    return edges


def _domain(positions) -> PositionDomain:
    return PositionDomain(
        id=ScientificId.create(IdKind.POSITION_DOMAIN),
        reference_space="grid:test",
        positions=frozenset(positions),
        dimensions=2,
    )


def _topology(domain: PositionDomain, edges) -> SpatialTopology:
    graph = nx.Graph()
    graph.add_nodes_from(domain.positions)
    graph.add_edges_from(edges)
    return SpatialTopology(
        id=ScientificId.create(IdKind.TOPOLOGY),
        domain_id=domain.id,
        graph=graph,
        directionality=Directionality.UNDIRECTED,
        interpretation="test topology",
        boundary="finite non-periodic",
    )


def _vocabulary(categories=_CATEGORIES) -> ObservationVocabulary:
    return ObservationVocabulary(
        id=ScientificId.create(IdKind.OBSERVATION_VOCABULARY),
        categories=tuple(categories),
        interpretation={category: "test category" for category in categories},
    )


def _field(
    domain: PositionDomain,
    vocabulary: ObservationVocabulary,
    assignment: dict[tuple[int, int], str],
) -> CategoricalObservationField:
    return CategoricalObservationField(
        id=ScientificId.create(IdKind.OBSERVATION_FIELD),
        domain_id=domain.id,
        vocabulary_id=vocabulary.id,
        assignments={position: (category,) for position, category in assignment.items()},
        coverage="total",
    )


def _semantic_graph(edges) -> DirectedSemanticGraph:
    return DirectedSemanticGraph(
        id=ScientificId.create(IdKind.SEMANTIC_GRAPH),
        states=frozenset(state for edge in edges for state in edge),
        edges=frozenset(edges),
        interpretation="test semantic graph",
    )


def _scene(
    width: int,
    height: int,
    assignment: dict[tuple[int, int], str],
    semantic_edges,
):
    domain = _domain(_positions(width, height))
    topology = _topology(domain, _grid_edges(width, height))
    vocabulary = _vocabulary()
    field = _field(domain, vocabulary, assignment)
    graph = _semantic_graph(semantic_edges)
    return topology, field, graph


def _diamond():
    assignment = {
        (0, 0): "A",
        (1, 0): "B",
        (0, 1): "C",
        (1, 1): "D",
    }
    edges = {("A", "B"), ("A", "C"), ("B", "D"), ("C", "D")}
    return _scene(2, 2, assignment, edges)


def test_diamond_accepts_both_branches_and_rejects_shortcut() -> None:
    _, field, graph = _diamond()

    left = semantic_progression([(0, 0), (1, 0), (1, 1)], field, graph, goal="D")
    right = semantic_progression([(0, 0), (0, 1), (1, 1)], field, graph, goal="D")
    shortcut = semantic_progression([(0, 0), (1, 1)], field, graph, goal="D")

    assert left is not None and left.states == ("A", "B", "D")
    assert left.indices == (0, 1, 2)
    assert right is not None and right.states == ("A", "C", "D")
    assert right.indices == (0, 1, 2)
    assert shortcut is None


def test_irrelevant_intervening_observation_does_not_advance() -> None:
    assignment = {
        (0, 0): "A",
        (1, 0): "X",
        (2, 0): "B",
        (0, 1): "X",
        (1, 1): "X",
        (2, 1): "D",
    }
    topology, field, graph = _scene(3, 2, assignment, {("A", "B"), ("B", "D")})
    route = [(0, 0), (1, 0), (2, 0), (2, 1)]

    progression = semantic_progression(route, field, graph, goal="D")

    assert progression is not None
    assert progression.states == ("A", "B", "D")
    assert progression.indices == (0, 2, 3)
    assert assess_route(
        route, topology=topology, field=field, graph=graph, start=(0, 0), goal="D"
    ).jointly_valid


def test_required_intermediate_cannot_be_skipped_by_standing_on_successor() -> None:
    assignment = {
        (0, 0): "A",
        (1, 0): "D",
        (0, 1): "B",
        (1, 1): "C",
    }
    edges = {("A", "B"), ("A", "C"), ("B", "D"), ("C", "D")}
    topology, field, graph = _scene(2, 2, assignment, edges)

    direct = [(0, 0), (1, 0)]
    assert route_is_spatially_valid(direct, topology, start=(0, 0))
    assert semantic_progression(direct, field, graph, goal="D") is None

    via_b = [(0, 0), (0, 1), (1, 1), (1, 0)]
    assert route_is_spatially_valid(via_b, topology, start=(0, 0))
    progression = semantic_progression(via_b, field, graph, goal="D")
    assert progression is not None
    assert progression.states == ("A", "B", "D")
    assert progression.indices == (0, 1, 3)


def test_repeated_category_occurrences_require_distinct_increasing_indices() -> None:
    assignment = {
        (0, 0): "A",
        (1, 0): "B",
        (2, 0): "A",
        (0, 1): "X",
        (1, 1): "X",
        (2, 1): "B",
    }
    _, field, graph = _scene(3, 2, assignment, {("A", "B"), ("B", "A")})
    route = [(0, 0), (1, 0), (2, 0), (2, 1)]

    progression = semantic_progression(route, field, graph, goal="B")

    assert progression is not None
    assert progression.states == ("A", "B", "A", "B")
    assert progression.indices == (0, 1, 2, 3)
    assert all(left < right for left, right in pairwise(progression.indices))


def test_goal_must_be_realized_at_the_final_index() -> None:
    assignment = {(0, 0): "A", (1, 0): "B", (0, 1): "X", (1, 1): "B"}
    topology, field, graph = _scene(2, 2, assignment, {("A", "B")})
    route = [(0, 0), (1, 0), (1, 1)]

    progression = semantic_progression(route, field, graph, goal="B")

    assert progression is not None
    assert progression.states == ("A", "B")
    assert progression.indices == (0, 2)
    assert assess_route(
        route, topology=topology, field=field, graph=graph, start=(0, 0), goal="B"
    ).jointly_valid


def test_initially_satisfied_goal_admits_zero_length_route() -> None:
    topology, field, graph = _scene(
        2, 2, {(0, 0): "A", (1, 0): "B", (0, 1): "X", (1, 1): "X"}, {("A", "B")}
    )
    route = [(0, 0)]

    progression = semantic_progression(route, field, graph, goal="A")
    assert progression is not None
    assert progression.states == ("A",)
    assert progression.indices == (0,)
    assert route_length(route) == 0
    assert normalized_quality(valid=True, length=0, optimum_length=0) == 1.0

    optimal = shortest_valid_route(
        topology=topology, field=field, graph=graph, start=(0, 0), goal="A"
    )
    assert optimal is not None
    assert (optimal.length, optimal.route, optimal.truncated) == (0, ((0, 0),), False)


def test_spatial_validity_rejects_unpermitted_diagonal() -> None:
    topology, _, _ = _diamond()

    assert not route_is_spatially_valid([(0, 0), (1, 1)], topology, start=(0, 0))
    assert route_is_spatially_valid([(0, 0), (1, 0)], topology, start=(0, 0))
    assert not route_is_spatially_valid([(1, 0), (1, 1)], topology, start=(0, 0))
    assert not route_is_spatially_valid([], topology, start=(0, 0))


def test_normalized_quality_reproduces_definition() -> None:
    assert normalized_quality(valid=False, length=5, optimum_length=2) == 0.0
    assert normalized_quality(valid=True, length=0, optimum_length=0) == 1.0
    assert normalized_quality(valid=True, length=3, optimum_length=0) == 0.0
    assert normalized_quality(valid=True, length=10, optimum_length=10) == 1.0
    assert normalized_quality(valid=True, length=11, optimum_length=10) == pytest.approx(10 / 11)
    assert normalized_quality(valid=True, length=15, optimum_length=10) == pytest.approx(2 / 3)
    assert normalized_quality(valid=True, length=30, optimum_length=10) == pytest.approx(1 / 3)

    with pytest.raises(RoutingError):
        normalized_quality(valid=True, length=-1, optimum_length=0)
    with pytest.raises(RoutingError):
        normalized_quality(valid=True, length=1, optimum_length=2)
    with pytest.raises(RoutingError):
        normalized_quality(valid=True, length=0, optimum_length=5)
    # An invalid shortcut is shorter than the optimum by construction and is
    # simply invalid: ``tasks.routing`` assigns it 0, not a malformed-input error.
    assert normalized_quality(valid=False, length=1, optimum_length=2) == 0.0


def test_shortest_route_beats_spatially_permitted_semantic_shortcut() -> None:
    assignment = {
        (0, 0): "A",
        (1, 0): "D",
        (0, 1): "B",
        (1, 1): "C",
    }
    edges = {("A", "B"), ("A", "C"), ("B", "D"), ("C", "D")}
    topology, field, graph = _scene(2, 2, assignment, edges)

    shortcut = [(0, 0), (1, 0)]
    assert route_is_spatially_valid(shortcut, topology, start=(0, 0))
    assert semantic_progression(shortcut, field, graph, goal="D") is None

    optimal = shortest_valid_route(
        topology=topology, field=field, graph=graph, start=(0, 0), goal="D"
    )

    assert optimal is not None
    assert optimal.length == 3
    assert optimal.route == ((0, 0), (0, 1), (1, 1), (1, 0))
    assert not optimal.truncated
    assert assess_route(
        optimal.route, topology=topology, field=field, graph=graph, start=(0, 0), goal="D"
    ).jointly_valid


def test_shortest_route_returns_none_when_unsolvable() -> None:
    topology, field, graph = _scene(
        2, 2, {(0, 0): "A", (1, 0): "B", (0, 1): "X", (1, 1): "D"}, {("A", "B")}
    )

    assert (
        shortest_valid_route(topology=topology, field=field, graph=graph, start=(0, 0), goal="D")
        is None
    )


def test_shortest_route_bound_reports_truncation() -> None:
    assignment = {
        (0, 0): "A",
        (1, 0): "D",
        (0, 1): "B",
        (1, 1): "C",
    }
    edges = {("A", "B"), ("A", "C"), ("B", "D"), ("C", "D")}
    topology, field, graph = _scene(2, 2, assignment, edges)

    bounded = shortest_valid_route(
        topology=topology, field=field, graph=graph, start=(0, 0), goal="D", max_length=1
    )
    proven = shortest_valid_route(
        topology=topology, field=field, graph=graph, start=(0, 0), goal="D", max_length=3
    )

    assert bounded is not None and bounded.truncated
    assert proven is not None and not proven.truncated and proven.length == 3


def test_shortest_route_tie_breaking_is_deterministic() -> None:
    topology, field, graph = _diamond()

    runs = [
        shortest_valid_route(topology=topology, field=field, graph=graph, start=(0, 0), goal="D")
        for _ in range(5)
    ]

    assert all(run is not None and run.length == 2 for run in runs)
    assert len({run.route for run in runs if run is not None}) == 1


def test_solution_space_tied_optima_without_longer_route() -> None:
    topology, field, graph = _diamond()

    space = solution_space(
        topology=topology, field=field, graph=graph, start=(0, 0), goal="D", length_limit=3
    )

    assert (space.valid, space.optimal) == (2, 2)
    assert space.best_length == 2
    # The second-best distinct route ties at the optimum, so the gap is zero.
    assert space.second_best_length == 2
    assert space.relative_gap == 0.0
    assert space.strict_suboptimal_gap is None


def test_solution_space_counts_distinct_routes_and_longer_second_best() -> None:
    assignment = {
        (0, 0): "A",
        (1, 0): "B",
        (2, 0): "X",
        (0, 1): "C",
        (1, 1): "D",
        (2, 1): "X",
    }
    edges = {("A", "B"), ("A", "C"), ("B", "D"), ("C", "D")}
    topology, field, graph = _scene(3, 2, assignment, edges)

    space = solution_space(
        topology=topology, field=field, graph=graph, start=(0, 0), goal="D", length_limit=4
    )

    assert space.best_length == 2
    assert space.optimal == 2
    # Tied optima give a zero relative gap (``tasks.routing`` "Routing
    # solution-space properties"); the gap to the best strictly suboptimal
    # route is a separate quantity.
    assert space.second_best_length == 2
    assert space.relative_gap == 0.0
    assert space.strict_suboptimal_gap == pytest.approx(1.0)
    assert space.valid >= 5


def test_solution_space_zero_best_length_leaves_gap_undefined() -> None:
    topology, field, graph = _scene(
        2, 2, {(0, 0): "A", (1, 0): "B", (0, 1): "C", (1, 1): "D"}, {("A", "B"), ("B", "A")}
    )

    space = solution_space(
        topology=topology, field=field, graph=graph, start=(0, 0), goal="A", length_limit=2
    )

    assert space.best_length == 0
    assert space.second_best_length == 2
    assert space.relative_gap is None


def test_common_optimum_shared_disjoint_and_empty_family() -> None:
    topology, field, _ = _diamond()
    diamond = {("A", "B"), ("A", "C"), ("B", "D"), ("C", "D")}

    shared = common_optimum(
        [_semantic_graph(diamond), _semantic_graph(diamond)],
        topology=topology,
        field=field,
        start=(0, 0),
        goal="D",
    )
    assert shared == frozenset({((0, 0), (1, 0), (1, 1)), ((0, 0), (0, 1), (1, 1))})

    disjoint = common_optimum(
        [
            _semantic_graph({("A", "B"), ("B", "D")}),
            _semantic_graph({("A", "C"), ("C", "D")}),
        ],
        topology=topology,
        field=field,
        start=(0, 0),
        goal="D",
    )
    assert disjoint == frozenset()

    assert common_optimum([], topology=topology, field=field, start=(0, 0), goal="D") is None


@st.composite
def _routing_cases(draw):
    width = draw(st.integers(min_value=2, max_value=3))
    height = draw(st.integers(min_value=2, max_value=3))
    positions = _positions(width, height)
    semantic_pairs = [
        (source, destination)
        for source in _CATEGORIES
        for destination in _CATEGORIES
        if source != destination
    ]
    assignment = {position: draw(st.sampled_from(_CATEGORIES)) for position in positions}
    semantic_edges = set(draw(st.lists(st.sampled_from(semantic_pairs), unique=True, max_size=4)))
    route = tuple(draw(st.lists(st.sampled_from(positions), min_size=1, max_size=6)))
    goal = draw(st.sampled_from(_CATEGORIES))
    domain = _domain(positions)
    topology = _topology(domain, _grid_edges(width, height))
    field = _field(domain, _vocabulary(), assignment)
    return topology, field, _semantic_graph(semantic_edges), route, goal


@settings(max_examples=50, deadline=None)
@given(case=_routing_cases())
def test_route_properties(case) -> None:
    topology, field, graph, route, goal = case
    start = route[0]

    assert route_length(route) == len(route) - 1

    validity = assess_route(
        route, topology=topology, field=field, graph=graph, start=start, goal=goal
    )
    if validity.jointly_valid:
        assert route_is_spatially_valid(route, topology, start=start)

    if validity.jointly_valid:
        optimal = shortest_valid_route(
            topology=topology, field=field, graph=graph, start=start, goal=goal
        )
        assert optimal is not None
        assert optimal.length <= route_length(route)
        quality = normalized_quality(
            valid=True, length=route_length(route), optimum_length=optimal.length
        )
    else:
        quality = normalized_quality(
            valid=False, length=route_length(route), optimum_length=route_length(route)
        )
    assert 0.0 <= quality <= 1.0


def test_invalid_shortcut_shorter_than_the_optimum_scores_zero() -> None:
    """An invalid shortcut is shorter than the optimum by construction, not malformed."""
    assert normalized_quality(valid=False, length=1, optimum_length=3) == 0.0
    assert normalized_quality(valid=False, length=0, optimum_length=5) == 0.0
    # A *valid* route shorter than the optimum is still an inconsistency.
    with pytest.raises(RoutingError):
        normalized_quality(valid=True, length=1, optimum_length=3)
