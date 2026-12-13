from __future__ import annotations

from dataclasses import replace

import networkx as nx
import numpy as np
import pytest

from ehp_research.substrates.flatworld import FlatWorldConfig, build_flatworld
from ehp_research.substrates.obsfield import ObsFieldConfig, build_observation_field
from ehp_research.tasks.arena import (
    ArenaApplicabilityError,
    ArenaConfig,
    ArenaConfigurationError,
    ArenaRandomness,
    _grid_family,
    _verify_grid_structure,
    build_arena_experience,
    check_applicability,
    classify_cross_episode,
    cross_episode_history,
    revisit_group,
    validate_experience,
)
from ehp_sn.contracts.conformance import Outcome
from ehp_sn.contracts.identity import IdKind, ScientificId
from ehp_sn.contracts.resources import (
    CategoricalObservationField,
    Directionality,
    PositionDomain,
    SpatialTopology,
)
from ehp_sn.task.episode import (
    BoundaryReason,
    Episode,
    EpisodicExperienceDataset,
    GenerationContext,
)

_CONFIG = ArenaConfig(episodes=1, movement_budget=1, continuity=False, policy="uniform-random-walk")


def _world(width: int = 3, height: int = 3, size: int = 3):
    flat = build_flatworld(FlatWorldConfig(family="grid4", width=width, height=height))
    obs = build_observation_field(
        flat.domain,
        ObsFieldConfig(vocabulary_source="generated", size=size),
        np.random.default_rng(0),
    )
    return flat, obs


def _randomness(seed: int | None) -> ArenaRandomness:
    return ArenaRandomness(generator="numpy.random.Generator", seed=seed, stream=0)


def _domain(positions, reference_space: str = "grid4:test") -> PositionDomain:
    return PositionDomain(
        id=ScientificId.create(IdKind.POSITION_DOMAIN),
        reference_space=reference_space,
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
        costs={(source, destination): 1.0 for source, destination in graph.edges},
        boundary="finite non-periodic",
    )


def _field(domain, vocabulary, *, cardinality: str = "single-valued", count=None):
    if cardinality == "single-valued":
        assignments = {position: (vocabulary.categories[0],) for position in domain.positions}
    else:
        assignments = {
            position: tuple(vocabulary.categories[:count]) for position in domain.positions
        }
    return CategoricalObservationField(
        id=ScientificId.create(IdKind.OBSERVATION_FIELD),
        domain_id=domain.id,
        vocabulary_id=vocabulary.id,
        assignments=assignments,
        coverage="total",
        cardinality=cardinality,
        cardinality_count=count,
    )


def _episode(positions, field, previous: Episode | None = None) -> Episode:
    return Episode(
        id=ScientificId.create(IdKind.EPISODE),
        observations=tuple(field.single_value(position) for position in positions),
        actions=tuple(("move", position) for position in positions[1:]),
        positions=tuple(positions),
        continued_from=previous.id if previous is not None else None,
    )


def _dataset(flat, obs, episodes) -> EpisodicExperienceDataset:
    return EpisodicExperienceDataset(
        id=ScientificId.create(IdKind.DATASET),
        episodes=tuple(episodes),
        context=GenerationContext(
            task="tasks.arena",
            domain_id=flat.domain.id,
            vocabulary_id=obs.vocabulary.id,
            topology_id=flat.topology.id,
            field_id=obs.field.id,
        ),
    )


def test_single_move_episode_has_two_observations_and_one_target() -> None:
    (flat, obs) = _world()
    config = ArenaConfig(
        episodes=1, movement_budget=1, continuity=False, policy="uniform-random-walk"
    )
    result = build_arena_experience(
        flat.domain,
        obs.vocabulary,
        flat.topology,
        obs.field,
        config,
        np.random.default_rng(1),
        randomness=_randomness(1),
    )
    episode = result.dataset.episodes[0]
    assert len(episode.observations) == 2
    assert len(episode.actions) == 1
    assert episode.targets() == (episode.observations[1],)
    assert result.dataset.validate().ok
    assert result.evaluation.validate().ok


def test_six_moves_give_seven_observations_and_six_targets() -> None:
    (flat, obs) = _world(4, 4)
    config = ArenaConfig(
        episodes=1, movement_budget=6, continuity=False, policy="uniform-random-walk"
    )
    result = build_arena_experience(
        flat.domain,
        obs.vocabulary,
        flat.topology,
        obs.field,
        config,
        np.random.default_rng(2),
        randomness=_randomness(2),
    )
    episode = result.dataset.episodes[0]
    assert episode.boundary_reason is BoundaryReason.COMPLETION
    assert len(episode.observations) == 7
    assert len(episode.targets()) == 6


def test_continuity_inherits_actual_preceding_endpoint() -> None:
    (flat, obs) = _world(4, 4)
    config = ArenaConfig(
        episodes=3, movement_budget=2, continuity=True, policy="uniform-random-walk"
    )
    result = build_arena_experience(
        flat.domain,
        obs.vocabulary,
        flat.topology,
        obs.field,
        config,
        np.random.default_rng(3),
        randomness=_randomness(3),
    )
    first, second, third = result.dataset.episodes
    assert second.positions[0] == first.positions[-1]
    assert third.positions[0] == second.positions[-1]
    assert second.continued_from == first.id


def test_independent_episodes_start_on_eligible_positions() -> None:
    (flat, obs) = _world(3, 3)
    config = ArenaConfig(
        episodes=5, movement_budget=2, continuity=False, policy="uniform-random-walk"
    )
    result = build_arena_experience(
        flat.domain,
        obs.vocabulary,
        flat.topology,
        obs.field,
        config,
        np.random.default_rng(4),
        randomness=_randomness(4),
    )
    for episode in result.dataset.episodes:
        assert episode.positions[0] in result.eligible_positions


def test_generated_experience_uses_only_permitted_movements_and_field_observations() -> None:
    (flat, obs) = _world(4, 4)
    config = ArenaConfig(
        episodes=4, movement_budget=8, continuity=False, policy="uniform-random-walk"
    )
    result = build_arena_experience(
        flat.domain,
        obs.vocabulary,
        flat.topology,
        obs.field,
        config,
        np.random.default_rng(5),
        randomness=_randomness(5),
    )
    assessment = validate_experience(
        result.dataset, flat.domain, obs.vocabulary, flat.topology, obs.field
    )
    assert assessment.ok
    for episode in result.dataset.episodes:
        assert len(episode.observations) == len(episode.actions) + 1


def test_singleton_topology_is_inapplicable_to_positive_length_experience() -> None:
    (flat, obs) = _world(1, 1)
    config = ArenaConfig(
        episodes=1, movement_budget=1, continuity=False, policy="uniform-random-walk"
    )
    with pytest.raises(ArenaApplicabilityError):
        build_arena_experience(
            flat.domain,
            obs.vocabulary,
            flat.topology,
            obs.field,
            config,
            np.random.default_rng(0),
            randomness=_randomness(0),
        )


def test_revisit_group_excludes_the_evaluated_transition() -> None:
    (_, obs) = _world(3, 3)
    episode = _episode(((0, 0), (1, 0), (0, 0), (1, 0), (0, 1)), obs.field)
    assert revisit_group(episode, 0) == {
        "target_position_seen": False,
        "directed_transition_seen": False,
    }
    assert revisit_group(episode, 1) == {
        "target_position_seen": True,
        "directed_transition_seen": False,
    }
    assert revisit_group(episode, 2) == {
        "target_position_seen": True,
        "directed_transition_seen": True,
    }
    assert revisit_group(episode, 3) == {
        "target_position_seen": False,
        "directed_transition_seen": False,
    }


def test_multivalued_field_is_incompatible_for_arena() -> None:
    (flat, obs) = _world(3, 3)
    field = _field(flat.domain, obs.vocabulary, cardinality="multivalued", count=2)
    assert field.validate(flat.domain, obs.vocabulary).ok
    _, assessment = check_applicability(flat.domain, obs.vocabulary, flat.topology, field, _CONFIG)
    assert assessment.outcome is Outcome.INCOMPATIBLE
    assert any("single-valued" in reason for reason in assessment.reasons)


def test_mislabelled_grid_family_is_incompatible_by_structure() -> None:
    (_, obs) = _world(3, 3)
    domain = _domain({(0, 0), (3, 0)}, reference_space="grid4:misleading")
    topology = _topology(domain, [((0, 0), (3, 0))])
    field = _field(domain, obs.vocabulary)
    _, assessment = check_applicability(domain, obs.vocabulary, topology, field, _CONFIG)
    assert assessment.outcome is Outcome.INCOMPATIBLE
    assert any("grid4" in reason for reason in assessment.reasons)


def test_correctly_built_grid4_passes_structural_applicability() -> None:
    (flat, obs) = _world(3, 3)
    eligible, assessment = check_applicability(
        flat.domain, obs.vocabulary, flat.topology, obs.field, _CONFIG
    )
    assert assessment.ok
    assert eligible


def test_l_shape_declared_grid4_is_incompatible() -> None:
    (_, obs) = _world(3, 3)
    domain = _domain({(0, 0), (1, 0), (0, 1)}, reference_space="grid4:2x2")
    topology = _topology(domain, [((0, 0), (1, 0)), ((0, 0), (0, 1))])
    field = _field(domain, obs.vocabulary)
    _, assessment = check_applicability(domain, obs.vocabulary, topology, field, _CONFIG)
    assert assessment.outcome is Outcome.INCOMPATIBLE
    assert any("grid4:2x2" in reason for reason in assessment.reasons)


def test_grid4_with_extra_isolated_position_is_incompatible() -> None:
    (_, obs) = _world(3, 3)
    domain = _domain({(0, 0), (1, 0), (0, 1), (1, 1), (2, 0)}, reference_space="grid4:2x2")
    topology = _topology(
        domain,
        [((0, 0), (1, 0)), ((0, 0), (0, 1)), ((1, 0), (1, 1)), ((0, 1), (1, 1))],
    )
    field = _field(domain, obs.vocabulary)
    _, assessment = check_applicability(domain, obs.vocabulary, topology, field, _CONFIG)
    assert assessment.outcome is Outcome.INCOMPATIBLE
    assert any("outside its rectangle" in reason for reason in assessment.reasons)


def test_single_position_grid4_is_structural_but_inapplicable() -> None:
    (_, obs) = _world(3, 3)
    domain = _domain({(0, 0)}, reference_space="grid4:1x1")
    topology = _topology(domain, [])
    assert _verify_grid_structure("grid4", "grid4:1x1", topology) == []
    field = _field(domain, obs.vocabulary)
    _, assessment = check_applicability(domain, obs.vocabulary, topology, field, _CONFIG)
    assert assessment.outcome is Outcome.INCOMPATIBLE
    assert any("no position offers" in reason for reason in assessment.reasons)


def test_single_row_grid4_is_structurally_accepted() -> None:
    (_, obs) = _world(3, 3)
    domain = _domain({(0, 0), (1, 0), (2, 0)}, reference_space="grid4:3x1")
    topology = _topology(domain, [((0, 0), (1, 0)), ((1, 0), (2, 0))])
    assert _verify_grid_structure("grid4", "grid4:3x1", topology) == []
    field = _field(domain, obs.vocabulary)
    _, assessment = check_applicability(domain, obs.vocabulary, topology, field, _CONFIG)
    assert assessment.ok


@pytest.mark.parametrize(("width", "height"), [(11, 2), (2, 11), (11, 11)])
def test_multi_digit_grid4_dimensions_are_applicable(width: int, height: int) -> None:
    """Edge canonicalization must be numeric, not ``repr``-ordered, at 9->10 boundaries."""
    flat, obs = _world(width, height)
    assert _verify_grid_structure("grid4", flat.domain.reference_space, flat.topology) == []
    _, assessment = check_applicability(
        flat.domain, obs.vocabulary, flat.topology, obs.field, _CONFIG
    )
    assert assessment.outcome is Outcome.VALID, assessment.reasons
    assert assessment.ok


def test_grid6_missing_induced_edge_is_incompatible() -> None:
    (_, obs) = _world(3, 3)
    axial = frozenset({(0, 0), (1, 0), (0, 1), (-1, 1), (-1, 0), (0, -1), (1, -1)})
    base = build_flatworld(FlatWorldConfig(family="grid6", axial_domain=axial))
    edges = list(base.topology.graph.edges)
    domain = _domain(set(base.domain.positions), reference_space="grid6:finite-axial-domain")
    topology = _topology(domain, edges[1:])
    assert any(
        "hexagonal adjacency" in reason
        for reason in _verify_grid_structure("grid6", "grid6:finite-axial-domain", topology)
    )
    field = _field(domain, obs.vocabulary)
    _, assessment = check_applicability(domain, obs.vocabulary, topology, field, _CONFIG)
    assert assessment.outcome is Outcome.INCOMPATIBLE


def test_disconnected_grid6_is_incompatible() -> None:
    (_, obs) = _world(3, 3)
    axial = frozenset({(0, 0), (1, 0), (0, 1), (-1, 1), (-1, 0), (0, -1), (1, -1)})
    base = build_flatworld(FlatWorldConfig(family="grid6", axial_domain=axial))
    domain = _domain(
        set(base.domain.positions) | {(5, 5)}, reference_space="grid6:finite-axial-domain"
    )
    topology = _topology(domain, base.topology.graph.edges)
    field = _field(domain, obs.vocabulary)
    assert topology.validate(domain).ok
    _, assessment = check_applicability(domain, obs.vocabulary, topology, field, _CONFIG)
    assert assessment.outcome is Outcome.INCOMPATIBLE
    assert any("connected component" in reason for reason in assessment.reasons)


def test_declared_structural_restrictions_are_incompatible() -> None:
    (flat, obs) = _world(3, 3)
    restricted = replace(flat.topology, restrictions={((0, 0), (1, 0)): "permanent obstacle"})
    assert restricted.validate(flat.domain).ok
    _, assessment = check_applicability(flat.domain, obs.vocabulary, restricted, obs.field, _CONFIG)
    assert assessment.outcome is Outcome.INCOMPATIBLE
    assert any("restriction" in reason for reason in assessment.reasons)


def test_grid_family_parsing() -> None:
    assert _grid_family("grid4:3x3") == "grid4"
    assert _grid_family("grid6:finite-axial-domain") == "grid6"
    assert _grid_family("triangle:3x3") is None
    assert _grid_family("grid4") is None


def test_verify_grid_structure_accepts_valid_grids() -> None:
    flat4 = build_flatworld(FlatWorldConfig(family="grid4", width=3, height=3))
    assert _verify_grid_structure("grid4", flat4.domain.reference_space, flat4.topology) == []
    axial = frozenset({(0, 0), (1, 0), (0, 1), (-1, 1), (-1, 0), (0, -1), (1, -1)})
    flat6 = build_flatworld(FlatWorldConfig(family="grid6", axial_domain=axial))
    assert _verify_grid_structure("grid6", flat6.domain.reference_space, flat6.topology) == []


def test_verify_grid_structure_rejects_wrong_displacement() -> None:
    domain = _domain({(0, 0), (2, 0)}, reference_space="grid4:2x1")
    topology = _topology(domain, [((0, 0), (2, 0))])
    grid4_reasons = _verify_grid_structure("grid4", "grid4:2x1", topology)
    assert grid4_reasons and any("grid4" in reason for reason in grid4_reasons)
    hex_domain = _domain({(0, 0), (2, 0)}, reference_space="grid6:finite-axial-domain")
    hex_topology = _topology(hex_domain, [((0, 0), (2, 0))])
    grid6_reasons = _verify_grid_structure("grid6", "grid6:finite-axial-domain", hex_topology)
    assert grid6_reasons and any("grid6" in reason for reason in grid6_reasons)


def test_verify_grid_structure_rejects_degree_overflow() -> None:
    flat = build_flatworld(FlatWorldConfig(family="grid4", width=3, height=3))
    graph = flat.topology.graph.copy()
    graph.add_edges_from([((1, 1), (0, 0)), ((1, 1), (2, 0)), ((1, 1), (0, 2)), ((1, 1), (2, 2))])
    topology = SpatialTopology(
        id=flat.topology.id,
        domain_id=flat.domain.id,
        graph=graph,
        directionality=Directionality.UNDIRECTED,
        interpretation="test topology with diagonal edges",
        costs={(source, destination): 1.0 for source, destination in graph.edges},
        boundary="finite non-periodic",
    )
    reasons = _verify_grid_structure("grid4", flat.domain.reference_space, topology)
    assert any("degree" in reason for reason in reasons)


def test_generation_context_retains_declared_randomness_conditions() -> None:
    (flat, obs) = _world(3, 3)
    result = build_arena_experience(
        flat.domain,
        obs.vocabulary,
        flat.topology,
        obs.field,
        _CONFIG,
        np.random.default_rng(7),
        randomness=ArenaRandomness(generator="numpy.random.Generator", seed=None, stream=None),
    )
    record = dict(result.dataset.context.randomness)
    assert record["generator"] == "numpy.random.Generator"
    assert record["seed"] is None
    assert record["stream"] is None
    assert record["procedure"] == "numpy.random.Generator integer sampling"
    assert record["coordinated_by"] == "experiment"


def test_randomness_descriptor_rejects_invalid_declarations() -> None:
    with pytest.raises(ArenaConfigurationError):
        ArenaRandomness(generator="")
    with pytest.raises(ArenaConfigurationError):
        ArenaRandomness(generator="numpy.random.Generator", seed=True)


def test_cross_episode_history_counts_positions_from_prior_continuing_episode() -> None:
    (flat, obs) = _world(3, 3)
    first = _episode(((0, 0), (1, 0)), obs.field)
    second = _episode(((1, 0), (0, 0)), obs.field, previous=first)
    dataset = _dataset(flat, obs, (first, second))
    cumulative, since_reset = cross_episode_history(dataset, 1, 0, reset_after_episode=0)
    assert (0, 0) in cumulative.positions
    assert ((1, 0), (0, 0)) not in cumulative.edges
    assert (0, 0) not in since_reset.positions
    assert classify_cross_episode(dataset, 1, 0, reset_after_episode=0) == {
        "cumulative_target_position_seen": True,
        "cumulative_directed_transition_seen": False,
        "since_reset_target_position_seen": False,
        "since_reset_directed_transition_seen": False,
    }


def test_independent_episodes_share_realization_history_without_bridging_edge() -> None:
    (flat, obs) = _world(3, 3)
    first = _episode(((0, 0), (1, 0)), obs.field)
    second = _episode(((0, 1), (0, 0)), obs.field)
    dataset = _dataset(flat, obs, (first, second))

    cumulative, since_reset = cross_episode_history(dataset, 1, 0)
    assert cumulative.positions == frozenset({(0, 0), (1, 0), (0, 1)})
    assert cumulative.edges == frozenset({((0, 0), (1, 0))})
    assert ((1, 0), (0, 1)) not in cumulative.edges
    assert since_reset == cumulative
    assert classify_cross_episode(dataset, 1, 0) == {
        "cumulative_target_position_seen": True,
        "cumulative_directed_transition_seen": False,
        "since_reset_target_position_seen": True,
        "since_reset_directed_transition_seen": False,
    }

    cumulative, since_reset = cross_episode_history(dataset, 1, 0, reset_after_episode=0)
    assert (0, 0) in cumulative.positions
    assert (1, 0) in cumulative.positions
    assert ((0, 0), (1, 0)) in cumulative.edges
    assert since_reset.positions == frozenset({(0, 1)})
    assert since_reset.edges == frozenset()
    assert classify_cross_episode(dataset, 1, 0, reset_after_episode=0) == {
        "cumulative_target_position_seen": True,
        "cumulative_directed_transition_seen": False,
        "since_reset_target_position_seen": False,
        "since_reset_directed_transition_seen": False,
    }


def test_forward_continuity_reference_is_rejected() -> None:
    (flat, obs) = _world(3, 3)
    second = _episode(((1, 0), (0, 0)), obs.field)
    first = replace(_episode(((0, 0), (1, 0)), obs.field), continued_from=second.id)
    dataset = _dataset(flat, obs, (first, second))
    with pytest.raises(ValueError):
        cross_episode_history(dataset, 1, 0)


def test_cross_episode_history_rejects_invalid_references_and_ranges() -> None:
    (flat, obs) = _world(3, 3)
    first = _episode(((0, 0), (1, 0)), obs.field)
    second = _episode(((1, 0), (0, 0)), obs.field, previous=first)
    dataset = _dataset(flat, obs, (first, second))
    with pytest.raises(IndexError):
        cross_episode_history(dataset, 2, 0)
    with pytest.raises(IndexError):
        cross_episode_history(dataset, 1, 3)
    unknown = _episode(((1, 0), (0, 0)), obs.field)
    unknown = replace(unknown, continued_from=ScientificId.create(IdKind.EPISODE))
    with pytest.raises(ValueError):
        cross_episode_history(_dataset(flat, obs, (first, unknown)), 1, 0)
    cyclic_first = replace(first, continued_from=second.id)
    cyclic_second = replace(second, continued_from=first.id)
    with pytest.raises(ValueError):
        cross_episode_history(_dataset(flat, obs, (cyclic_first, cyclic_second)), 1, 0)


def test_arena_configuration_rejections() -> None:
    for values in (
        {"episodes": 0, "movement_budget": 1, "continuity": False, "policy": "uniform-random-walk"},
        {
            "episodes": 1,
            "movement_budget": -2,
            "continuity": False,
            "policy": "uniform-random-walk",
        },
        {"episodes": 1, "movement_budget": 1, "continuity": "no", "policy": "uniform-random-walk"},
        {"episodes": 1, "movement_budget": 1, "continuity": False, "policy": "persistent"},
        {
            "episodes": 1,
            "movement_budget": 1,
            "continuity": False,
            "policy": "uniform-random-walk",
            "persistence_weight": 4.0,
        },
    ):
        with pytest.raises(ArenaConfigurationError):
            ArenaConfig.from_mapping(values)


def test_reset_after_episode_must_precede_the_evaluated_episode() -> None:
    (flat, obs) = _world(3, 3)
    first = _episode(((0, 0), (1, 0)), obs.field)
    second = _episode(((1, 0), (0, 0)), obs.field, previous=first)
    dataset = _dataset(flat, obs, (first, second))
    for invalid in (1, 2, 99):
        with pytest.raises(ValueError):
            cross_episode_history(dataset, 1, 0, reset_after_episode=invalid)
    # A reset before the first episode is well formed and equals no prior exposure.
    cumulative, since_reset = cross_episode_history(dataset, 1, 0, reset_after_episode=-1)
    assert cumulative == since_reset
    assert (1, 0) in cumulative.positions
