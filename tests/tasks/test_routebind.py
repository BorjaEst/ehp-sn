"""Specification-based tests for the bounded RouteBind profile (``tasks.routebind``)."""

from __future__ import annotations

import networkx as nx
import numpy as np
import pytest
from hypothesis import HealthCheck, given, settings
from hypothesis import strategies as st

from ehp_research.tasks.routebind import (
    BOUNDED_CATEGORIES,
    BOUNDED_EDGE_COUNT,
    BOUNDED_TERMINAL,
    REFERENCE_ORDERING,
    RouteBindError,
    RouteBindQuery,
    SpatialRealization,
    bounded_hypothesis_family,
    build_routebind_corpus,
    build_routebind_corpus_multi,
    conditioned_uniform_assignment,
    eligibility_reason,
    eligible_queries,
    hypotheses_consistent_with,
    is_covering,
    uniform_query_sample,
)
from ehp_research.tasks.routing import (
    RoutingError,
    assess_route,
    common_optimum,
    normalized_quality,
    shortest_valid_route,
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
from ehp_sn.task.contracts import ReferenceRole

_DIAMOND: frozenset[tuple[str, str]] = frozenset({("A", "B"), ("A", "C"), ("B", "D"), ("C", "D")})
_LENGTH_LIMIT = 6


def _diamond() -> DirectedSemanticGraph:
    return _graph(_DIAMOND)


def _graph(edges) -> DirectedSemanticGraph:
    return DirectedSemanticGraph(
        id=ScientificId.create(IdKind.SEMANTIC_GRAPH),
        states=frozenset(BOUNDED_CATEGORIES),
        edges=frozenset(edges),
        interpretation="test semantic graph",
    )


def _domain(positions) -> PositionDomain:
    return PositionDomain(
        id=ScientificId.create(IdKind.POSITION_DOMAIN),
        reference_space="grid4:2x3",
        positions=frozenset(positions),
        dimensions=2,
    )


def _grid_edges(positions) -> list[tuple[tuple[int, int], tuple[int, int]]]:
    members = set(positions)
    edges: list[tuple[tuple[int, int], tuple[int, int]]] = []
    for x, y in sorted(members):
        for dx, dy in ((1, 0), (0, 1)):
            neighbour = (x + dx, y + dy)
            if neighbour in members:
                edges.append(((x, y), neighbour))
    return edges


def _topology(domain: PositionDomain) -> SpatialTopology:
    graph = nx.Graph()
    graph.add_nodes_from(domain.positions)
    graph.add_edges_from(_grid_edges(domain.positions))
    return SpatialTopology(
        id=ScientificId.create(IdKind.TOPOLOGY),
        domain_id=domain.id,
        graph=graph,
        directionality=Directionality.UNDIRECTED,
        interpretation="obstacle-free rectangular grid4 test topology",
        costs={(source, destination): 1.0 for source, destination in graph.edges},
        boundary="finite non-periodic",
    )


def _vocabulary() -> ObservationVocabulary:
    return ObservationVocabulary(
        id=ScientificId.create(IdKind.OBSERVATION_VOCABULARY),
        categories=BOUNDED_CATEGORIES,
        interpretation={category: "test category" for category in BOUNDED_CATEGORIES},
    )


def _field(
    domain: PositionDomain,
    assignment: dict[tuple[int, int], str],
    *,
    coverage: str = "total",
) -> CategoricalObservationField:
    return CategoricalObservationField(
        id=ScientificId.create(IdKind.OBSERVATION_FIELD),
        domain_id=domain.id,
        vocabulary_id=_vocabulary().id,
        assignments={position: (category,) for position, category in assignment.items()},
        coverage=coverage,
    )


def _scene(
    positions, assignment: dict[tuple[int, int], str]
) -> tuple[SpatialTopology, CategoricalObservationField]:
    domain = _domain(positions)
    return _topology(domain), _field(domain, assignment)


_TRAIN_POSITIONS = ((0, 0), (1, 0), (0, 1), (1, 1), (0, 2), (1, 2))
_TRAIN_ASSIGNMENT = {
    (0, 0): "A",
    (1, 0): "B",
    (0, 1): "C",
    (1, 1): "D",
    (0, 2): "A",
    (1, 2): "D",
}


def _training_scene() -> tuple[SpatialTopology, CategoricalObservationField]:
    return _scene(_TRAIN_POSITIONS, _TRAIN_ASSIGNMENT)


def _eligible_training(topology, field, graph) -> tuple[RouteBindQuery, ...]:
    return eligible_queries(
        topology=topology,
        field=field,
        graph=graph,
        intermediates=True,
        length_limit=_LENGTH_LIMIT,
    )


def _eligible_evaluation(topology, field, graph) -> tuple[RouteBindQuery, ...]:
    return eligible_queries(
        topology=topology,
        field=field,
        graph=graph,
        intermediates=False,
        length_limit=_LENGTH_LIMIT,
    )


def _corpus_arguments():
    topology, field = _training_scene()
    graph = _diamond()
    return (
        topology,
        field,
        graph,
        _eligible_training(topology, field, graph),
        _eligible_evaluation(topology, field, graph),
    )


def _build(topology, field, graph, training, evaluation, **kwargs):
    return build_routebind_corpus(
        topology=topology,
        field=field,
        graph=graph,
        training_queries=training,
        evaluation_queries=evaluation,
        length_limit=_LENGTH_LIMIT,
        **kwargs,
    )


def _query(start, goal: str) -> RouteBindQuery:
    return RouteBindQuery(id=ScientificId.create(IdKind.PROBLEM), start=start, goal=goal)


# --------------------------------------------------------------------------- family


def test_bounded_family_has_33_members_with_a_unique_terminal_d() -> None:
    family = bounded_hypothesis_family()

    assert len(family) == 33
    for member in family:
        assert member.states == frozenset(BOUNDED_CATEGORIES)
        assert len(member.edges) == BOUNDED_EDGE_COUNT
        sinks = {state for state in member.states if not member.successors(state)}
        assert sinks == {BOUNDED_TERMINAL}
        assert nx.is_directed_acyclic_graph(nx.DiGraph(list(member.edges)))
        for state in member.states - {BOUNDED_TERMINAL}:
            graph = nx.DiGraph(list(member.edges))
            assert nx.has_path(graph, state, BOUNDED_TERMINAL)
    assert len({member.edges for member in family}) == 33


def test_family_enumeration_is_deterministic() -> None:
    first = [member.edges for member in bounded_hypothesis_family()]
    second = [member.edges for member in bounded_hypothesis_family()]

    assert first == second


def test_four_witnesses_leave_one_hypothesis_and_a_missing_witness_leaves_five() -> None:
    family = bounded_hypothesis_family()

    full = hypotheses_consistent_with(family, _DIAMOND)
    assert len(full) == 1
    assert full[0].edges == _DIAMOND

    without_ab = hypotheses_consistent_with(family, {("A", "C"), ("B", "D"), ("C", "D")})
    assert len(without_ab) == 5
    assert any(
        (member.states, member.edges) == (frozenset(BOUNDED_CATEGORIES), _DIAMOND)
        for member in without_ab
    )
    assert sum(("A", "D") in member.edges for member in without_ab) == 1


@pytest.mark.parametrize(
    ("edges", "message"),
    [
        (
            {("A", "B"), ("B", "C"), ("C", "A"), ("C", "D")},
            "not acyclic",
        ),
        (
            {("A", "B"), ("A", "C"), ("A", "D"), ("B", "C")},
            "unique sink",
        ),
        (
            {("A", "B"), ("B", "C"), ("C", "D")},
            "exactly 4 edges",
        ),
        (
            {("A", "B"), ("A", "C"), ("A", "D"), ("B", "D"), ("C", "D")},
            "exactly 4 edges",
        ),
        (
            {("A", "B"), ("C", "B"), ("D", "B"), ("A", "D")},
            "unique sink",
        ),
    ],
    ids=["non-dag", "second-sink", "three-edges", "five-edges", "sink-not-terminal"],
)
def test_graphs_outside_the_bounded_profile_are_rejected(edges, message: str) -> None:
    topology, field = _training_scene()

    with pytest.raises(RouteBindError, match=message):
        _build(topology, field, _graph(edges), (), ())


def test_graph_outside_the_declared_family_is_rejected() -> None:
    topology, field = _training_scene()
    family = tuple(member for member in bounded_hypothesis_family() if ("A", "D") in member.edges)

    with pytest.raises(RouteBindError, match="outside the declared hypothesis family"):
        _build(topology, field, _diamond(), (), (), family=family)


# --------------------------------------------------------------------------- training


def test_training_family_witnesses_every_diamond_edge_in_one_movement() -> None:
    topology, field = _training_scene()
    graph = _diamond()
    training = _eligible_training(topology, field, graph)

    for edge in _DIAMOND:
        source, destination = edge
        witnesses = [
            query
            for query in training
            if query.goal == destination
            and field.single_value(query.start) == source
            and shortest_valid_route(
                topology=topology,
                field=field,
                graph=graph,
                start=query.start,
                goal=query.goal,
            ).length
            == 1
        ]
        assert witnesses, f"no one-movement witness for {edge}"

    corpus = _build(topology, field, graph, training, _eligible_evaluation(topology, field, graph))
    assert corpus.evidence.certified_edges == tuple(sorted(_DIAMOND, key=repr))
    assert corpus.evidence.missing_edge_witnesses == ()
    assert corpus.evidence.family_size == 33
    assert corpus.evidence.consistent_hypotheses == 1
    assert corpus.evidence.actual_graph_included
    assert corpus.evidence.common_optimum_proved


def test_missing_edge_witness_raises_and_is_reported() -> None:
    topology, field, graph, training, evaluation = _corpus_arguments()
    without_ab = tuple(query for query in training if query.goal != "B")

    with pytest.raises(RouteBindError) as info:
        _build(topology, field, graph, without_ab, evaluation)

    evidence = info.value.evidence
    assert evidence is not None
    assert evidence.missing_edge_witnesses == (("A", "B"),)
    assert len(evidence.certified_edges) == 3
    assert evidence.consistent_hypotheses == 5
    assert evidence.family_size == 33
    assert evidence.actual_graph_included
    assert not evidence.common_optimum_proved


# --------------------------------------------------------------------------- queries


def test_evaluation_eligibility_requires_a_semantic_spatial_shortcut() -> None:
    adjacency = {(0, 0): "A", (1, 0): "D", (0, 1): "B", (1, 1): "C"}
    topology, field = _scene(((0, 0), (1, 0), (0, 1), (1, 1)), adjacency)
    graph = _diamond()

    eligible = _eligible_evaluation(topology, field, graph)
    assert [(query.start, query.goal) for query in eligible] == [((0, 0), "D")]
    qualified = RouteBindQuery(id=ScientificId.create(IdKind.PROBLEM), start=(0, 0), goal="D")
    assert (
        eligibility_reason(
            topology=topology,
            field=field,
            graph=graph,
            query=qualified,
            intermediates=False,
            length_limit=_LENGTH_LIMIT,
        )
        is None
    )


def test_layout_without_an_invalid_shortcut_is_excluded_with_a_reason() -> None:
    positions = ((0, 0), (1, 0), (2, 0), (3, 0))
    assignment = dict(zip(positions, ("A", "B", "C", "D"), strict=True))
    topology, field = _scene(positions, assignment)
    graph = _diamond()

    assert _eligible_evaluation(topology, field, graph) == ()
    reason = eligibility_reason(
        topology=topology,
        field=field,
        graph=graph,
        query=_query((0, 0), "D"),
        intermediates=False,
        length_limit=_LENGTH_LIMIT,
    )
    assert reason is not None
    assert "shortcut" in reason


def test_build_rejects_an_ineligible_evaluation_query() -> None:
    positions = ((0, 0), (1, 0), (2, 0), (3, 0))
    assignment = dict(zip(positions, ("A", "B", "C", "D"), strict=True))
    topology, field = _scene(positions, assignment)

    with pytest.raises(RouteBindError, match="shortcut"):
        _build(topology, field, _diamond(), (), (_query((0, 0), "D"),))


def test_eligible_queries_are_deterministically_ordered() -> None:
    topology, field = _training_scene()
    graph = _diamond()

    first = _eligible_training(topology, field, graph)
    second = _eligible_training(topology, field, graph)

    pairs = [(query.start, query.goal) for query in first]
    assert pairs == [(query.start, query.goal) for query in second]
    assert pairs == sorted(pairs, key=repr)
    assert len(pairs) == 6


def test_uniform_sampling_is_without_replacement_and_rejects_bad_counts() -> None:
    topology, field = _training_scene()
    graph = _diamond()
    population = _eligible_training(topology, field, graph)

    sample = uniform_query_sample(population, 3, np.random.default_rng(7))
    assert len(set(query.id for query in sample)) == 3
    assert set(query.id for query in sample) <= set(query.id for query in population)
    assert sample == uniform_query_sample(population, 3, np.random.default_rng(7))
    assert len(
        set(
            query.id
            for query in uniform_query_sample(population, len(population), np.random.default_rng(1))
        )
    ) == len(population)

    with pytest.raises(RouteBindError):
        uniform_query_sample(population, len(population) + 1, np.random.default_rng(1))
    with pytest.raises(RouteBindError):
        uniform_query_sample(population, 0, np.random.default_rng(1))
    with pytest.raises(RouteBindError):
        uniform_query_sample(population, -1, np.random.default_rng(1))
    with pytest.raises(RouteBindError):
        uniform_query_sample(population, 1.5, np.random.default_rng(1))  # type: ignore[arg-type]
    with pytest.raises(RouteBindError):
        uniform_query_sample(population, True, np.random.default_rng(1))  # type: ignore[arg-type]


# --------------------------------------------------------------------------- assignments


def test_conditioned_uniform_assignment_covers_and_is_uniform_on_four_positions() -> None:
    # RB-08 conditions independent P(c) = 1/4 on full coverage: 4!/4^4 = 3/32 of
    # unconditioned draws are covering, so the 24 covering fields are equiprobable.
    positions = ((0, 0), (1, 0), (2, 0), (3, 0))
    rng = np.random.default_rng(20260612)
    draws = 6000
    frequencies: dict[tuple[str, ...], int] = {}
    for _ in range(draws):
        assignment = conditioned_uniform_assignment(positions, rng)
        assert is_covering(assignment)
        assert set(assignment) == set(positions)
        assert all(len(value) == 1 for value in assignment.values())
        key = tuple(assignment[position][0] for position in positions)
        frequencies[key] = frequencies.get(key, 0) + 1

    assert len(frequencies) == 24
    expected = draws / 24
    for frequency in frequencies.values():
        assert expected * 0.7 <= frequency <= expected * 1.3


def test_conditioned_uniform_assignment_raises_when_rejection_budget_is_exhausted() -> None:
    with pytest.raises(RouteBindError, match="rejection budget"):
        conditioned_uniform_assignment(((0, 0), (1, 0), (2, 0)), np.random.default_rng(0))


def test_is_covering_requires_all_four_categories() -> None:
    assert is_covering({0: ("A",), 1: ("B",), 2: ("C",), 3: ("D",)})
    assert not is_covering({0: ("A",), 1: ("B",), 2: ("C",), 3: ("A",)})


# --------------------------------------------------------------------------- references


def test_reference_routes_are_optimal_and_deterministic() -> None:
    topology, field, graph, training, evaluation = _corpus_arguments()
    corpus = _build(topology, field, graph, training, evaluation)

    assert set(corpus.references) == set(query.id for query in (*training, *evaluation))
    for query in (*training, *evaluation):
        route = corpus.references[query.id]
        assessment = assess_route(
            route,
            topology=topology,
            field=field,
            graph=graph,
            start=query.start,
            goal=query.goal,
        )
        assert assessment.jointly_valid
        optimum = shortest_valid_route(
            topology=topology,
            field=field,
            graph=graph,
            start=query.start,
            goal=query.goal,
        )
        assert optimum is not None
        assert len(route) - 1 == optimum.length

    again = _build(topology, field, graph, training, evaluation)
    assert dict(again.references) == dict(corpus.references)

    kinds: dict[ScientificId, set[str]] = {}
    for reference in corpus.reference_records:
        assert isinstance(reference.role, ReferenceRole)
        assert reference.applicability["ordering"] == REFERENCE_ORDERING  # type: ignore[index]
        kinds.setdefault(reference.subject_id, set()).add(
            reference.applicability["kind"]  # type: ignore[index]
        )
    assert all(values == {"complete-route", "waypoint"} for values in kinds.values())
    assert len(corpus.reference_records) == 2 * len(corpus.dataset.problems)


def test_evaluation_semantics_accept_alternatives_and_separate_outcomes() -> None:
    adjacency = {(0, 0): "A", (0, 1): "B", (1, 0): "C", (1, 1): "D"}
    topology, field = _scene(((0, 0), (0, 1), (1, 0), (1, 1)), adjacency)
    graph = _diamond()
    optimum = shortest_valid_route(
        topology=topology, field=field, graph=graph, start=(0, 0), goal="D"
    )
    assert optimum is not None
    assert optimum.length == 2

    for alternative in (
        ((0, 0), (0, 1), (1, 1)),
        ((0, 0), (1, 0), (1, 1)),
    ):
        assessment = assess_route(
            alternative,
            topology=topology,
            field=field,
            graph=graph,
            start=(0, 0),
            goal="D",
        )
        assert assessment.jointly_valid
        assert (
            normalized_quality(
                valid=True, length=len(alternative) - 1, optimum_length=optimum.length
            )
            == 1.0
        )

    suboptimal = ((0, 0), (0, 1), (0, 0), (1, 0), (1, 1))
    suboptimal_assessment = assess_route(
        suboptimal, topology=topology, field=field, graph=graph, start=(0, 0), goal="D"
    )
    assert suboptimal_assessment.jointly_valid
    assert normalized_quality(
        valid=True, length=len(suboptimal) - 1, optimum_length=optimum.length
    ) == pytest.approx(optimum.length / (len(suboptimal) - 1))

    invalid = ((0, 0), (0, 1), (0, 0))
    invalid_assessment = assess_route(
        invalid, topology=topology, field=field, graph=graph, start=(0, 0), goal="D"
    )
    assert not invalid_assessment.semantically_valid
    assert (
        normalized_quality(valid=False, length=len(invalid) - 1, optimum_length=optimum.length)
        == 0.0
    )
    with pytest.raises(RoutingError):
        assess_route((), topology=topology, field=field, graph=graph, start=(0, 0), goal="D")

    # The spatial shortcut into the goal is spatially valid but not jointly valid.
    shortcut_positions = ((0, 0), (1, 0), (0, 1), (1, 1))
    shortcut_assignment = {(0, 0): "A", (1, 0): "D", (0, 1): "B", (1, 1): "C"}
    shortcut_topology, shortcut_field = _scene(shortcut_positions, shortcut_assignment)
    shortcut_assessment = assess_route(
        ((0, 0), (1, 0)),
        topology=shortcut_topology,
        field=shortcut_field,
        graph=graph,
        start=(0, 0),
        goal="D",
    )
    assert shortcut_assessment.spatially_valid
    assert not shortcut_assessment.semantically_valid
    assert not shortcut_assessment.jointly_valid


# --------------------------------------------------------------------------- evidence


def test_common_optimum_is_established_for_the_diamond_corpus() -> None:
    topology, field, graph, training, evaluation = _corpus_arguments()
    corpus = _build(topology, field, graph, training, evaluation)

    assert corpus.evidence.common_optimum_proved
    assert corpus.evidence.consistent_hypotheses == 1
    for query in evaluation:
        shared = common_optimum(
            (graph,), topology=topology, field=field, start=query.start, goal=query.goal
        )
        assert shared


def test_common_optimum_is_reported_as_not_proved_with_disjoint_optima() -> None:
    topology, field, graph, training, evaluation = _corpus_arguments()
    family = bounded_hypothesis_family()
    consistent = hypotheses_consistent_with(family, {("A", "C"), ("B", "D"), ("C", "D")})
    assert len(consistent) == 5

    assert (
        common_optimum(consistent, topology=topology, field=field, start=(0, 2), goal="D")
        == frozenset()
    )

    without_ab = tuple(query for query in training if query.goal != "B")
    with pytest.raises(RouteBindError) as info:
        _build(topology, field, graph, without_ab, evaluation)
    evidence = info.value.evidence
    assert evidence is not None
    assert not evidence.common_optimum_proved


# --------------------------------------------------------------------------- applicability


def test_inapplicable_resources_are_rejected() -> None:
    domain = _domain(_TRAIN_POSITIONS)
    topology = _topology(domain)
    field = _field(domain, _TRAIN_ASSIGNMENT)
    graph = _diamond()

    other_domain = _domain(_TRAIN_POSITIONS)
    mismatched_field = _field(other_domain, _TRAIN_ASSIGNMENT)
    with pytest.raises(RouteBindError, match="domain identity"):
        _build(topology, mismatched_field, graph, (), ())

    partial_field = _field(domain, _TRAIN_ASSIGNMENT, coverage="partial")
    with pytest.raises(RouteBindError, match="total single-valued"):
        _build(topology, partial_field, graph, (), ())

    sparse_positions = ((0, 0), (1, 0), (0, 1), (1, 1))
    sparse_assignment = {(0, 0): "A", (1, 0): "B", (0, 1): "C", (1, 1): "A"}
    sparse_domain = _domain(sparse_positions)
    sparse_topology = _topology(sparse_domain)
    sparse_field = _field(sparse_domain, sparse_assignment)
    with pytest.raises(RouteBindError, match="does not cover"):
        _build(sparse_topology, sparse_field, graph, (), ())

    assert field.single_value((0, 0)) == "A"


# --------------------------------------------------------------------------- visibility


def test_problem_records_hide_the_semantic_graph() -> None:
    topology, field, graph, training, evaluation = _corpus_arguments()
    corpus = _build(topology, field, graph, training, evaluation)

    required = {"position-domain", "topology", "observation-field", "vocabulary", "query"}
    for problem in corpus.dataset.problems:
        assert required <= set(problem.context)
        assert graph.id not in problem.context.values()
        text = repr(dict(problem.context)) + repr(dict(problem.initial_conditions))
        assert str(graph.id) not in text
        for edge in graph.edges:
            assert str(edge) not in text
        assert "semantic-graph" not in problem.permitted_views
        assert "evaluator" not in problem.permitted_views
    assert corpus.dataset.validate().ok
    assert corpus.evaluation.validate().ok
    assert corpus.evaluation.access_scope == "evaluator"


def test_dataset_partitions_train_and_evaluation_problems_by_query_id() -> None:
    topology, field, graph, training, evaluation = _corpus_arguments()
    corpus = _build(topology, field, graph, training, evaluation)

    train_ids = frozenset(query.id for query in training)
    evaluation_ids = frozenset(query.id for query in evaluation)
    assert corpus.dataset.partitions["train"] == train_ids
    assert corpus.dataset.partitions["evaluation"] == evaluation_ids
    assert train_ids.isdisjoint(evaluation_ids)
    assert corpus.dataset.problem_ids() == train_ids | evaluation_ids
    assert set(corpus.dataset.references) == train_ids | evaluation_ids


# --------------------------------------------------------------------------- properties

_EDGE_POOL = tuple(
    (source, destination)
    for source in BOUNDED_CATEGORIES
    for destination in BOUNDED_CATEGORIES
    if source != destination
)


@settings(max_examples=50, deadline=None, suppress_health_check=[HealthCheck.too_slow])
@given(st.lists(st.sampled_from(_EDGE_POOL), max_size=6, unique=True))
def test_consistency_keeps_exactly_the_hypotheses_admitting_every_witness(edges) -> None:
    family = bounded_hypothesis_family()
    consistent = hypotheses_consistent_with(family, edges)
    required = set(edges)

    assert all(required <= member.edges for member in consistent)
    assert all(any(candidate is member for candidate in family) for member in consistent)
    assert len(consistent) <= len(family)


def test_bounded_profile_rejects_out_of_profile_spatial_settings() -> None:
    """Bounded fixed settings: 4-9 positions, non-periodic, no obstacles."""
    from dataclasses import replace

    graph = _diamond()
    topology, field = _training_scene()
    training = _eligible_training(topology, field, graph)
    evaluation = _eligible_evaluation(topology, field, graph)

    periodic = replace(topology, boundary="finite periodic")
    with pytest.raises(RouteBindError, match="non-periodic"):
        _build(periodic, field, graph, training, evaluation)

    restricted = replace(topology, restrictions={((0, 0), (1, 0)): "blocked"})
    with pytest.raises(RouteBindError, match="restriction"):
        _build(restricted, field, graph, training, evaluation)

    costly = replace(topology, costs={edge: 2.0 for edge in topology.costs})
    with pytest.raises(RouteBindError, match="unit-cost"):
        _build(costly, field, graph, training, evaluation)


def test_bounded_profile_rejects_a_ten_position_topology() -> None:
    topology, _unused_field = _training_scene()
    assert len(topology.positions) == 6
    graph = _diamond()
    positions = tuple((x, y) for x in range(2) for y in range(5))
    assignment = {position: "A" for position in positions}
    assignment[(0, 0)] = "A"
    assignment[(1, 0)] = "B"
    assignment[(0, 1)] = "C"
    assignment[(1, 1)] = "D"
    big_topology, big_field = _scene(positions, assignment)

    with pytest.raises(RouteBindError, match="between 4 and 9 positions"):
        _build(
            big_topology,
            big_field,
            graph,
            _eligible_training(big_topology, big_field, graph),
            (),
        )


def test_evaluation_query_must_be_withheld_from_training() -> None:
    """Withholding is a problem condition, not an identifier condition."""
    graph = _diamond()
    topology, field = _training_scene()
    training = _eligible_training(topology, field, graph)
    evaluation = _eligible_evaluation(topology, field, graph)
    assert evaluation
    leaked = _query(evaluation[0].start, evaluation[0].goal)
    with pytest.raises(RouteBindError, match="withheld from training"):
        _build(topology, field, graph, (*training, leaked), evaluation)


def test_empty_evaluation_family_is_reported_not_treated_as_proof() -> None:
    graph = _diamond()
    topology, field = _training_scene()
    training = _eligible_training(topology, field, graph)
    with pytest.raises(RouteBindError, match="held-out evaluation query") as excinfo:
        _build(topology, field, graph, training, ())
    assert excinfo.value.evidence is not None
    assert excinfo.value.evidence.common_optimum_proved is False


# ------------------------------------------------------- multi-realization corpora

_HELDOUT_POSITIONS = ((0, 0), (1, 0), (0, 1), (1, 1))
_HELDOUT_ASSIGNMENT = {(0, 0): "A", (1, 0): "D", (0, 1): "B", (1, 1): "C"}


def _heldout_scene() -> tuple[SpatialTopology, CategoricalObservationField]:
    return _scene(_HELDOUT_POSITIONS, _HELDOUT_ASSIGNMENT)


def _realization(
    topology: SpatialTopology, field: CategoricalObservationField
) -> SpatialRealization:
    return SpatialRealization(topology=topology, field=field)


def _multi_arguments():
    """A witnessed training layout and an independently identified held-out layout."""
    train_topology, train_field = _training_scene()
    eval_topology, eval_field = _heldout_scene()
    graph = _diamond()
    train = _realization(train_topology, train_field)
    heldout = _realization(eval_topology, eval_field)
    training = tuple(
        (train.key, query) for query in _eligible_training(train_topology, train_field, graph)
    )
    evaluation = tuple(
        (heldout.key, query) for query in _eligible_evaluation(eval_topology, eval_field, graph)
    )
    return graph, train, heldout, training, evaluation


def _build_multi(
    graph,
    realizations,
    training_realizations,
    evaluation_realizations,
    training,
    evaluation,
    **kwargs,
):
    return build_routebind_corpus_multi(
        realizations=realizations,
        training_realizations=training_realizations,
        evaluation_realizations=evaluation_realizations,
        graph=graph,
        training_queries=training,
        evaluation_queries=evaluation,
        length_limit=_LENGTH_LIMIT,
        **kwargs,
    )


def test_realization_identity_is_the_pair_of_supplied_resource_identities() -> None:
    topology, field = _training_scene()
    realization = _realization(topology, field)

    assert realization.key == (topology.id, field.id)


def test_multi_realization_corpus_attributes_every_problem_to_its_realization() -> None:
    graph, train, heldout, training, evaluation = _multi_arguments()
    assert train.topology.id != heldout.topology.id
    assert train.field.id != heldout.field.id
    assert train.key != heldout.key

    corpus = _build_multi(
        graph, (train, heldout), (train.key,), (heldout.key,), training, evaluation
    )

    assert corpus.dataset.partitions["train"]
    assert corpus.dataset.partitions["evaluation"]
    assert corpus.dataset.partitions["train"].isdisjoint(corpus.dataset.partitions["evaluation"])
    assert set(corpus.grouping) == {train.key, heldout.key}
    assert sum(len(ids) for ids in corpus.grouping.values()) == len(corpus.dataset.problems)
    attributed = {problem_id: key for key, ids in corpus.grouping.items() for problem_id in ids}
    assert set(attributed) == corpus.dataset.problem_ids()
    for problem in corpus.dataset.problems:
        key = (problem.context["topology"], problem.context["observation-field"])
        assert attributed[problem.id] == key
        assert key in {train.key, heldout.key}


def test_same_start_goal_in_a_different_realization_is_a_distinct_problem() -> None:
    graph, train, heldout, training, evaluation = _multi_arguments()
    assert [(query.start, query.goal) for _, query in evaluation] == [((0, 0), "D")]

    # Identical local labels, different realization: a different problem.
    shadow = (train.key, _query((0, 0), "D"))
    corpus = _build_multi(
        graph,
        (train, heldout),
        (train.key,),
        (heldout.key,),
        (*training, shadow),
        evaluation,
    )

    assert shadow[1].id != evaluation[0][1].id
    assert shadow[1].id in corpus.dataset.partitions["train"]
    assert evaluation[0][1].id in corpus.dataset.partitions["evaluation"]


def test_a_realization_declared_for_both_partitions_is_rejected() -> None:
    graph, train, heldout, training, evaluation = _multi_arguments()

    with pytest.raises(RouteBindError, match="withheld from training"):
        _build_multi(graph, (train, heldout), (train.key,), (train.key,), training, evaluation)


def test_query_realization_must_be_declared_for_its_partition() -> None:
    graph, train, heldout, training, evaluation = _multi_arguments()
    misplaced = ((train.key, evaluation[0][1]),)

    with pytest.raises(RouteBindError, match="not declared"):
        _build_multi(graph, (train, heldout), (train.key,), (heldout.key,), training, misplaced)


def test_out_of_profile_realization_is_rejected_and_names_its_key() -> None:
    from dataclasses import replace

    graph, train, heldout, training, evaluation = _multi_arguments()
    periodic_topology = replace(heldout.topology, boundary="finite periodic")
    broken = _realization(periodic_topology, heldout.field)

    with pytest.raises(RouteBindError) as info:
        _build_multi(graph, (train, broken), (train.key,), (broken.key,), training, evaluation)

    message = str(info.value)
    assert str(periodic_topology.id) in message
    assert str(heldout.field.id) in message
    assert "non-periodic" in message


def _two_training_scenes():
    """Two layouts whose one-movement witnesses are disjoint halves of the diamond."""
    line_positions = ((0, 0), (1, 0), (2, 0), (3, 0))
    line_assignment = dict(zip(line_positions, ("A", "B", "C", "D"), strict=True))
    line = _scene(line_positions, line_assignment)
    grid_positions = ((0, 0), (1, 0), (0, 1), (1, 1), (0, 2), (1, 2))
    grid_assignment = {
        (0, 0): "A",
        (1, 0): "C",
        (0, 1): "C",
        (1, 1): "B",
        (0, 2): "B",
        (1, 2): "D",
    }
    grid = _scene(grid_positions, grid_assignment)
    return line, grid


def _certified_edges(training, topology, field, graph) -> set[tuple[str, str]]:
    certified: set[tuple[str, str]] = set()
    for _, query in training:
        optimum = shortest_valid_route(
            topology=topology, field=field, graph=graph, start=query.start, goal=query.goal
        )
        if optimum is not None and optimum.length == 1:
            certified.add((field.single_value(query.start), query.goal))
    return certified


def test_training_evidence_accumulates_across_realizations() -> None:
    graph = _diamond()
    family = bounded_hypothesis_family()
    (line_topology, line_field), (grid_topology, grid_field) = _two_training_scenes()
    line = _realization(line_topology, line_field)
    grid = _realization(grid_topology, grid_field)
    eval_topology, eval_field = _heldout_scene()
    heldout = _realization(eval_topology, eval_field)

    line_training = tuple(
        (line.key, query) for query in _eligible_training(line_topology, line_field, graph)
    )
    grid_training = tuple(
        (grid.key, query) for query in _eligible_training(grid_topology, grid_field, graph)
    )
    evaluation = tuple(
        (heldout.key, query) for query in _eligible_evaluation(eval_topology, eval_field, graph)
    )

    # Neither realization witnesses more than half of the actual edges alone.
    assert _certified_edges(line_training, line_topology, line_field, graph) == {
        ("A", "B"),
        ("C", "D"),
    }
    assert _certified_edges(grid_training, grid_topology, grid_field, graph) == {
        ("A", "C"),
        ("B", "D"),
    }
    assert len(hypotheses_consistent_with(family, {("A", "B"), ("C", "D")})) > 1
    assert len(hypotheses_consistent_with(family, {("A", "C"), ("B", "D")})) > 1

    corpus = _build_multi(
        graph,
        (line, grid, heldout),
        (line.key, grid.key),
        (heldout.key,),
        (*line_training, *grid_training),
        evaluation,
    )

    assert corpus.evidence.certified_edges == tuple(sorted(_DIAMOND, key=repr))
    assert corpus.evidence.missing_edge_witnesses == ()
    assert corpus.evidence.consistent_hypotheses == 1


def test_empty_declared_realization_sets_are_rejected() -> None:
    graph, train, heldout, training, evaluation = _multi_arguments()

    with pytest.raises(RouteBindError, match="training spatial realization"):
        _build_multi(graph, (train, heldout), (), (heldout.key,), training, evaluation)
    with pytest.raises(RouteBindError, match="evaluation spatial realization"):
        _build_multi(graph, (train, heldout), (train.key,), (), training, evaluation)


def test_evidence_record_identifies_families_witnesses_and_ordering() -> None:
    graph, train, heldout, training, evaluation = _multi_arguments()
    corpus = _build_multi(
        graph, (train, heldout), (train.key,), (heldout.key,), training, evaluation
    )
    evidence = corpus.evidence

    assert evidence.family_size == len(evidence.declared_family) == 33
    assert all(len(member) == BOUNDED_EDGE_COUNT for member in evidence.declared_family)
    assert tuple(sorted(_DIAMOND, key=repr)) in evidence.declared_family
    assert evidence.consistent_hypotheses == len(evidence.consistent_family) == 1
    assert evidence.consistent_family[0] == tuple(sorted(_DIAMOND, key=repr))
    assert evidence.candidate_correspondence
    assert evidence.reference_ordering == REFERENCE_ORDERING
    assert set(evidence.common_optimum_witnesses) == frozenset(query.id for _, query in evaluation)
    assert not evidence.common_optimum_failures
    for _, query in evaluation:
        witness = evidence.common_optimum_witnesses[query.id]
        shared = common_optimum(
            (graph,),
            topology=heldout.topology,
            field=heldout.field,
            start=query.start,
            goal=query.goal,
        )
        assert shared
        assert witness in shared
        assessment = assess_route(
            witness,
            topology=heldout.topology,
            field=heldout.field,
            graph=graph,
            start=query.start,
            goal=query.goal,
        )
        assert assessment.jointly_valid


def test_query_without_a_common_optimum_records_failure_and_is_rejected() -> None:
    graph, train, heldout, training, evaluation = _multi_arguments()
    without_ab = tuple((key, query) for key, query in training if query.goal != "B")

    with pytest.raises(RouteBindError) as info:
        _build_multi(graph, (train, heldout), (train.key,), (heldout.key,), without_ab, evaluation)

    evidence = info.value.evidence
    assert evidence is not None
    assert not evidence.common_optimum_proved
    query_id = evaluation[0][1].id
    assert query_id in evidence.common_optimum_failures
    assert query_id not in evidence.common_optimum_witnesses


def test_incomplete_evidence_record_blocks_publication() -> None:
    from dataclasses import replace

    topology, field, graph, training, evaluation = _corpus_arguments()
    corpus = _build(topology, field, graph, training, evaluation)
    incomplete = replace(corpus.evidence, candidate_correspondence="")

    with pytest.raises(RouteBindError, match="incomplete"):
        replace(corpus, evidence=incomplete)


def test_single_realization_builder_delegates_and_rejects_nonconforming_corpus() -> None:
    topology, field, graph, training, evaluation = _corpus_arguments()

    corpus = _build(topology, field, graph, training, evaluation)
    assert set(corpus.grouping) == {(topology.id, field.id)}
    assert corpus.dataset.partitions["train"]
    assert corpus.dataset.partitions["evaluation"]

    nonconforming = _graph({("A", "B"), ("B", "C"), ("C", "D")})
    with pytest.raises(RouteBindError, match="exactly 4 edges"):
        _build(topology, field, nonconforming, training, evaluation)


def test_hidden_semantic_graph_is_confined_to_the_privileged_field() -> None:
    graph, train, heldout, training, evaluation = _multi_arguments()
    corpus = _build_multi(
        graph, (train, heldout), (train.key,), (heldout.key,), training, evaluation
    )
    dataset = corpus.dataset

    assert "semantic-graph" not in dataset.context
    surface = repr(dict(dataset.context)) + repr(dict(dataset.partitions))
    for problem in dataset.problems:
        surface += repr(dict(problem.context)) + repr(dict(problem.initial_conditions))
        assert "semantic-graph" not in problem.context
        assert "semantic-graph" not in problem.permitted_views
        assert "privileged" not in problem.permitted_views
        assert str(graph.id) not in repr(dict(problem.context))
        for edge in graph.edges:
            assert repr(edge) not in repr(dict(problem.context))

    assert str(graph.id) not in surface
    for edge in graph.edges:
        assert repr(edge) not in surface
    for value in dataset.context.values():
        assert value != graph.id

    assert corpus.privileged["semantic-graph"] == graph.id
    assert corpus.privileged["semantic-edges"] == frozenset(graph.edges)
    assert dataset.validate().ok


def test_publication_guard_rejects_each_nonconforming_evidence_element() -> None:
    """A directly constructed corpus cannot be nonconforming (an unproved condition is not a pass)."""
    from dataclasses import replace

    graph = _diamond()
    topology, field = _training_scene()
    corpus = _build(
        topology,
        field,
        graph,
        _eligible_training(topology, field, graph),
        _eligible_evaluation(topology, field, graph),
    )
    evidence = corpus.evidence

    broken = {
        "missing witness": replace(evidence, missing_edge_witnesses=(("A", "B"),)),
        "actual excluded": replace(evidence, actual_graph_included=False),
        "empty declared family": replace(evidence, family_size=0, declared_family=()),
        "empty consistent family": replace(evidence, consistent_hypotheses=0, consistent_family=()),
        "failed optimum": replace(
            evidence, common_optimum_failures={next(iter(evidence.common_optimum_witnesses)): "x"}
        ),
        "no training evidence": replace(evidence, training_evidence=()),
        "no optimality declaration": replace(evidence, optimality_declared=False),
        "no waypoint meaning": replace(evidence, waypoint_meaning=""),
    }
    for label, bad_evidence in broken.items():
        with pytest.raises(RouteBindError, match="publication is rejected"):
            try:
                replace(corpus, evidence=bad_evidence)
            except RouteBindError as exc:
                raise RouteBindError(f"{label}: {exc}") from exc


def test_content_identical_realization_under_fresh_identities_is_rejected() -> None:
    """A new identity does not establish a new spatial realization."""
    training, training_field = _training_scene()
    clone, clone_field = _training_scene()  # identical content, fresh identities
    graph = _diamond()
    train_real = SpatialRealization(topology=training, field=training_field)
    clone_real = SpatialRealization(topology=clone, field=clone_field)

    def _queries(realization, intermediates):
        return [
            (realization.key, query)
            for query in eligible_queries(
                topology=realization.topology,
                field=realization.field,
                graph=graph,
                intermediates=intermediates,
                length_limit=_LENGTH_LIMIT,
            )
        ]

    with pytest.raises(RouteBindError, match="duplicates a training realization"):
        build_routebind_corpus_multi(
            realizations=[train_real, clone_real],
            training_realizations=[train_real.key],
            evaluation_realizations=[clone_real.key],
            graph=graph,
            training_queries=_queries(train_real, True),
            evaluation_queries=_queries(clone_real, False),
            length_limit=_LENGTH_LIMIT,
        )


def test_evidence_records_training_provenance_and_hold_out_status() -> None:
    graph = _diamond()
    topology, field = _training_scene()
    training = _eligible_training(topology, field, graph)
    corpus = _build(topology, field, graph, training, _eligible_evaluation(topology, field, graph))
    evidence = corpus.evidence

    # Single-realization corpora support query generalization, not a new environment.
    assert evidence.realizations_withheld is False
    assert evidence.optimality_declared is True
    assert "ordered categorical progression" in evidence.waypoint_meaning
    assert set(evidence.training_evidence) == {query.id for query in training}
