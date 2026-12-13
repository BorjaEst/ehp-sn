"""Arena task: dataset-first sequential spatial experience from substrate instances.

Owns trajectory generation, observation semantics, episode construction,
prediction targets and evaluation conditions. It consumes supplied
``PositionDomain``, ``SpatialTopology``, ``ObservationVocabulary`` and
``CategoricalObservationField`` instances and never generates substrates.

Cross-episode history is scoped to the supplied environmental realization in
dataset order: every earlier dataset episode contributes its observed positions
and within-episode movements, while independently resampled starts contribute
no connecting movement edge. The initial profile has no blocked-action strategy
and baseline movements do not honour structural restrictions, so a topology
that declares restrictions is rejected as inapplicable rather than traversed.
"""

from __future__ import annotations

import re
from collections.abc import Hashable, Iterable, Mapping, Sequence
from dataclasses import dataclass
from typing import Any

import networkx as nx
from numpy.random import Generator

from ehp_sn.contracts.conformance import Assessment, Outcome, incompatible, invalid, valid
from ehp_sn.contracts.identity import IdKind, ScientificId
from ehp_sn.contracts.resources import (
    CategoricalObservationField,
    Directionality,
    ObservationVocabulary,
    PositionDomain,
    SpatialTopology,
)
from ehp_sn.task.contracts import EvaluationSpecification, Measurement
from ehp_sn.task.episode import (
    BoundaryReason,
    Episode,
    EpisodicExperienceDataset,
    GenerationContext,
)

_ALLOWED_KEYS = {"episodes", "movement_budget", "continuity", "policy"}
_POLICY = "uniform-random-walk"
_GRID_FAMILIES = ("grid4", "grid6")
_GRID4_DIMENSIONS = re.compile(r"grid4:([1-9][0-9]*)x([1-9][0-9]*)")
_GRID6_STEPS = frozenset({(1, 0), (0, 1), (-1, 1), (-1, 0), (0, -1), (1, -1)})
_MAX_GRID_DEGREE = {"grid4": 4, "grid6": 6}


class ArenaConfigurationError(ValueError):
    """Raised when Arena configuration is missing, inactive or invalid."""


class ArenaApplicabilityError(ValueError):
    """Raised when supplied resources are valid but inapplicable to Arena."""


@dataclass(frozen=True, slots=True)
class ArenaConfig:
    episodes: int
    movement_budget: int
    continuity: bool
    policy: str

    @classmethod
    def from_mapping(cls, values: Mapping[str, object]) -> ArenaConfig:
        unknown = set(values) - _ALLOWED_KEYS
        if unknown:
            raise ArenaConfigurationError(f"unsupported Arena settings: {sorted(unknown)}")
        config = cls(
            episodes=values.get("episodes"),  # type: ignore[arg-type]
            movement_budget=values.get("movement_budget"),  # type: ignore[arg-type]
            continuity=values.get("continuity"),  # type: ignore[arg-type]
            policy=values.get("policy"),  # type: ignore[arg-type]
        )
        config.validate()
        return config

    def validate(self) -> None:
        for name, value in (
            ("episode count", self.episodes),
            ("movement budget", self.movement_budget),
        ):
            if not isinstance(value, int) or isinstance(value, bool) or value < 1:
                raise ArenaConfigurationError(f"{name} must be a positive integer")
        if not isinstance(self.continuity, bool):
            raise ArenaConfigurationError("spatial continuity must be a Boolean")
        if self.policy != _POLICY:
            raise ArenaConfigurationError(
                f"unsupported generation policy {self.policy!r}; only {_POLICY!r} is initial"
            )

    def as_effective_settings(self) -> dict[str, Any]:
        return {
            "episodes": self.episodes,
            "movement_budget": self.movement_budget,
            "continuity": self.continuity,
            "policy": self.policy,
            "initial_position": "uniform-eligible",
        }


@dataclass(frozen=True, slots=True)
class ArenaRandomness:
    """Declared randomness conditions coordinated by the experiment.

    A seed alone is insufficient; the generator, stream and generation procedure
    remain visible, and an absent seed is recorded as ``None`` rather than invented.
    """

    generator: str
    seed: int | None = None
    stream: int | None = None
    procedure: str = "numpy.random.Generator integer sampling"

    def __post_init__(self) -> None:
        for name, value in (("generator", self.generator), ("procedure", self.procedure)):
            if not isinstance(value, str) or not value:
                raise ArenaConfigurationError(f"randomness {name} must be a nonempty string")
        for name, value in (("seed", self.seed), ("stream", self.stream)):
            if value is not None and (not isinstance(value, int) or isinstance(value, bool)):
                raise ArenaConfigurationError(f"randomness {name} must be an integer or None")

    def as_record(self) -> dict[str, object]:
        return {
            "generator": self.generator,
            "seed": self.seed,
            "stream": self.stream,
            "procedure": self.procedure,
            "coordinated_by": "experiment",
        }


@dataclass(frozen=True, slots=True)
class ArenaResult:
    dataset: EpisodicExperienceDataset
    evaluation: EvaluationSpecification
    eligible_positions: frozenset[object]


def _eligible_positions(topology: SpatialTopology) -> frozenset[object]:
    return frozenset(position for position in topology.graph.nodes if topology.movements(position))


def _movement_label(source: object, destination: object) -> object:
    if (
        isinstance(source, tuple)
        and isinstance(destination, tuple)
        and len(source) == len(destination)
        and all(isinstance(value, int) for value in (*source, *destination))
    ):
        return tuple(destination[index] - source[index] for index in range(len(source)))
    return ("move", destination)


def _integer_pair(position: object) -> tuple[int, int] | None:
    if not isinstance(position, tuple) or len(position) != 2:
        return None
    first, second = position
    if not all(isinstance(value, int) and not isinstance(value, bool) for value in (first, second)):
        return None
    return first, second


def _grid_family(reference_space: str) -> str | None:
    """Return the supported grid family declared before ``:``, if any."""
    family, separator, _ = reference_space.partition(":")
    if not separator or family not in _GRID_FAMILIES:
        return None
    return family


def _grid4_dimensions(reference_space: str) -> tuple[int, int] | None:
    """Parse a canonical ``grid4:{w}x{h}`` declaration with positive dimensions."""
    match = _GRID4_DIMENSIONS.fullmatch(reference_space)
    if match is None:
        return None
    return int(match.group(1)), int(match.group(2))


def _edge_order_key(position: object) -> tuple[int, object]:
    """Total endpoint ordering used to normalize undirected edges.

    Structural comparison requires that the expected and supplied edge sets be
    canonicalized through the *same* total order; otherwise an undirected edge
    whose endpoints are stored in the opposite orientation is reported as both
    missing and extra. Integer-pair endpoints are ordered by coordinate for a
    stable, human-readable normalization; any other hashable falls back to
    ``repr``. Both choices are total orders, so either satisfies the contract.
    """
    pair = _integer_pair(position)
    if pair is not None:
        return (0, pair)
    return (1, repr(position))


def _canonical_edges(
    edges: Iterable[tuple[object, object]],
) -> set[tuple[object, object]]:
    canonical: set[tuple[object, object]] = set()
    for source, destination in edges:
        if _edge_order_key(source) <= _edge_order_key(destination):
            canonical.add((source, destination))
        else:
            canonical.add((destination, source))
    return canonical


def _verify_grid_structure(
    family: str, reference_space: str, topology: SpatialTopology
) -> list[str]:
    """Check the declared grid family's positions, edges, degree and connectivity."""
    positions = topology.positions
    if not positions:
        return [f"{family} requires a nonempty position set"]
    malformed = [position for position in positions if _integer_pair(position) is None]
    if malformed:
        return [f"{family} requires integer-pair positions, found {malformed[0]!r}"]
    reasons: list[str] = []
    if family == "grid4":
        dimensions = _grid4_dimensions(reference_space)
        if dimensions is None:
            return [
                "grid4 reference space must declare grid4:{w}x{h} with positive integers, "
                f"got {reference_space!r}"
            ]
        width, height = dimensions
        expected_positions = frozenset((x, y) for x in range(width) for y in range(height))
        missing_positions = expected_positions - positions
        if missing_positions:
            reasons.append(
                f"grid4:{width}x{height} is missing rectangle positions: "
                f"{sorted(missing_positions, key=repr)[:5]}"
            )
        extra_positions = positions - expected_positions
        if extra_positions:
            reasons.append(
                f"grid4:{width}x{height} declares positions outside its rectangle: "
                f"{sorted(extra_positions, key=repr)[:5]}"
            )
        expected_edges = _canonical_edges(
            {
                ((x, y), (x + dx, y + dy))
                for x in range(width)
                for y in range(height)
                for dx, dy in ((1, 0), (0, 1))
                if x + dx < width and y + dy < height
            }
        )
        actual_edges = _canonical_edges(topology.graph.edges)
        missing_edges = expected_edges - actual_edges
        if missing_edges:
            reasons.append(
                f"grid4:{width}x{height} is missing unit-step edges: "
                f"{sorted(missing_edges, key=repr)[:5]}"
            )
        extra_edges = actual_edges - expected_edges
        if extra_edges:
            reasons.append(
                f"grid4:{width}x{height} declares edges outside its unit-step adjacency: "
                f"{sorted(extra_edges, key=repr)[:5]}"
            )
    else:
        for source, destination in topology.graph.edges:
            source_pair = _integer_pair(source)
            destination_pair = _integer_pair(destination)
            if source_pair is None or destination_pair is None:  # pragma: no cover
                continue
            displacement = (
                destination_pair[0] - source_pair[0],
                destination_pair[1] - source_pair[1],
            )
            if (
                displacement not in _GRID6_STEPS
                and (-displacement[0], -displacement[1]) not in _GRID6_STEPS
            ):
                reasons.append(f"grid6 edge displacement {displacement} is not a hexagonal step")
                break
        # The declared family is the full six-connected adjacency of the declared
        # axial membership; a missing induced edge would be an undeclared blocked
        # action, which the initial Arena profile does not support.
        pairs = [pair for pair in map(_integer_pair, positions) if pair is not None]
        expected_edges = _canonical_edges(
            {
                ((x, y), (x + dx, y + dy))
                for x, y in pairs
                for dx, dy in _GRID6_STEPS
                if (x + dx, y + dy) in positions
            }
        )
        actual_edges = _canonical_edges(topology.graph.edges)
        missing_edges = expected_edges - actual_edges
        if missing_edges:
            reasons.append(
                "grid6 is missing induced hexagonal adjacency edges: "
                f"{sorted(missing_edges, key=repr)[:5]}"
            )
        extra_edges = actual_edges - expected_edges
        if extra_edges:
            reasons.append(
                "grid6 declares edges outside its induced hexagonal adjacency: "
                f"{sorted(extra_edges, key=repr)[:5]}"
            )
    max_degree = _MAX_GRID_DEGREE[family]
    excess = [(node, degree) for node, degree in topology.graph.degree() if degree > max_degree]
    if excess:
        node, degree = max(excess, key=lambda item: item[1])
        reasons.append(f"{family} degree {degree} at {node!r} exceeds the maximum of {max_degree}")
    if family == "grid6" and nx.number_connected_components(topology.graph.to_undirected()) > 1:
        reasons.append("grid6 positions do not form a single connected component")
    return reasons


def check_applicability(
    domain: PositionDomain,
    vocabulary: ObservationVocabulary,
    topology: SpatialTopology,
    field: CategoricalObservationField,
    config: ArenaConfig,
) -> tuple[frozenset[object], Assessment]:
    """Assess task applicability and return eligible starts with a scoped assessment.

    Correspondence and conformance failures on supplied resources are reported as
    ``INCOMPATIBLE`` or ``INVALID`` respectively; a resource that is independently
    valid but does not satisfy the selected Arena protocol is ``INCOMPATIBLE``.
    Substrate validity is never conflated with task applicability.
    """
    config.validate()
    clauses = (
        "resource-correspondence",
        "resource-conformance",
        "grid-structure",
        "topology-profile",
        "field-profile",
        "initial-position-eligibility",
    )
    mismatches: list[str] = []
    if topology.domain_id != domain.id:
        mismatches.append("topology domain reference does not match the supplied domain")
    if field.domain_id != domain.id:
        mismatches.append("field domain reference does not match the supplied domain")
    if field.vocabulary_id != vocabulary.id:
        mismatches.append("field vocabulary reference does not match the supplied vocabulary")
    if mismatches:
        return frozenset(), incompatible(
            str(field.id), "tasks.arena", clauses, *mismatches, scope="Arena applicability"
        )

    topology_assessment = topology.validate(domain)
    if topology_assessment.outcome is Outcome.INVALID:
        return frozenset(), invalid(
            str(field.id),
            "tasks.arena",
            clauses,
            *topology_assessment.reasons,
            scope="Arena applicability",
        )
    field_assessment = field.validate(domain, vocabulary)
    if field_assessment.outcome is Outcome.INVALID:
        return frozenset(), invalid(
            str(field.id),
            "tasks.arena",
            clauses,
            *field_assessment.reasons,
            scope="Arena applicability",
        )

    unsuitable: list[str] = []
    family = _grid_family(domain.reference_space)
    if family is None:
        unsuitable.append("domain does not declare a supported grid4/grid6 family")
    else:
        unsuitable.extend(_verify_grid_structure(family, domain.reference_space, topology))
    if topology.directionality is not Directionality.UNDIRECTED:
        unsuitable.append("initial Arena requires undirected deterministic movement")
    if topology.boundary != "finite non-periodic":
        unsuitable.append("initial Arena requires a finite non-periodic boundary")
    if any(cost != 1.0 for cost in topology.costs.values()):
        unsuitable.append("initial Arena requires deterministic unit movement cost")
    if topology.restrictions:
        unsuitable.append(
            "initial Arena does not support declared structural movement restrictions"
        )
    if field.coverage != "total":
        unsuitable.append("initial Arena requires total single-valued observation coverage")
    if field.cardinality != "single-valued":
        unsuitable.append("initial Arena requires a declared single-valued observation cardinality")
    if topology.positions != domain.positions:
        unsuitable.append("topology positions do not equal the declared domain")
    if unsuitable:
        return frozenset(), incompatible(
            str(field.id), "tasks.arena", clauses, *unsuitable, scope="Arena applicability"
        )

    eligible = _eligible_positions(topology)
    if not eligible:
        return frozenset(), incompatible(
            str(field.id),
            "tasks.arena",
            clauses,
            "no position offers a permitted movement for a positive-length trajectory",
            scope="Arena applicability",
        )
    return eligible, valid(str(field.id), "tasks.arena", clauses, scope="Arena applicability")


def _uniform_choice[T](candidates: Sequence[T], rng: Generator) -> T:
    return candidates[int(rng.integers(0, len(candidates)))]


def build_arena_experience(
    domain: PositionDomain,
    vocabulary: ObservationVocabulary,
    topology: SpatialTopology,
    field: CategoricalObservationField,
    config: ArenaConfig,
    rng: Generator,
    *,
    randomness: ArenaRandomness,
) -> ArenaResult:
    """Generate and validate an ``EpisodicExperienceDataset`` from compatible resources."""
    eligible, assessment = check_applicability(domain, vocabulary, topology, field, config)
    if not assessment.ok:
        raise ArenaApplicabilityError(f"Arena is inapplicable: {assessment.reasons}")
    ordered_eligible = sorted(eligible, key=repr)
    episodes: list[Episode] = []
    previous: Episode | None = None
    for _ in range(config.episodes):
        if config.continuity and previous is not None and previous.positions:
            start = previous.positions[-1]
        else:
            start = _uniform_choice(ordered_eligible, rng)
        positions: list[object] = [start]
        actions: list[object] = []
        observations: list[object] = [field.single_value(start)]
        boundary = BoundaryReason.COMPLETION
        current = start
        for _ in range(config.movement_budget):
            candidates = sorted(topology.movements(current), key=repr)
            if not candidates:
                boundary = BoundaryReason.NO_PERMITTED_MOVEMENT
                break
            destination = _uniform_choice(candidates, rng)
            actions.append(_movement_label(current, destination))
            positions.append(destination)
            observations.append(field.single_value(destination))
            current = destination
        episode = Episode(
            id=ScientificId.create(IdKind.EPISODE),
            observations=tuple(observations),
            actions=tuple(actions),
            positions=tuple(positions),
            boundary_reason=boundary,
            continued_from=previous.id if (config.continuity and previous is not None) else None,
        )
        episodes.append(episode)
        previous = episode
    dataset = EpisodicExperienceDataset(
        id=ScientificId.create(IdKind.DATASET),
        episodes=tuple(episodes),
        context=GenerationContext(
            task="tasks.arena",
            domain_id=domain.id,
            vocabulary_id=vocabulary.id,
            topology_id=topology.id,
            field_id=field.id,
            effective_settings=config.as_effective_settings(),
            randomness=randomness.as_record(),
            contract_definitions={
                "episode-dataset": "contracts.task.episode-dataset",
                "topology": "contracts.resources.topology",
                "obs-field": "contracts.resources.obs-field",
            },
        ),
    )
    dataset_assessment = dataset.validate()
    if not dataset_assessment.ok:
        raise ArenaConfigurationError(
            f"generated dataset is nonconforming: {dataset_assessment.reasons}"
        )
    experience_assessment = validate_experience(dataset, domain, vocabulary, topology, field)
    if not experience_assessment.ok:
        raise ArenaConfigurationError(
            f"generated experience is nonconforming: {experience_assessment.reasons}"
        )
    evaluation = EvaluationSpecification(
        id=ScientificId.create(IdKind.EVALUATION),
        task="tasks.arena",
        measurements=(
            Measurement(
                "prediction-correctness",
                "categorical equality of next-observation prediction",
                "category",
            ),
            Measurement(
                "target-position-revisit",
                "whether the resulting target position was already observed",
                "boolean",
            ),
            Measurement(
                "directed-transition-novelty",
                "whether the evaluated directed transition was previously experienced",
                "boolean",
            ),
        ),
        acceptance={"categorical-equality": True, "revisit-truth": "evaluator-side"},
        required_capabilities=("categorical-comparison", "revisit-classification"),
        unavailable_cases=("withheld-target-unavailable",),
        access_scope="evaluator",
    )
    return ArenaResult(dataset=dataset, evaluation=evaluation, eligible_positions=eligible)


def validate_experience(
    dataset: EpisodicExperienceDataset,
    domain: PositionDomain,
    vocabulary: ObservationVocabulary,
    topology: SpatialTopology,
    field: CategoricalObservationField,
) -> Assessment:
    """Reject movements outside connectivity and observations inconsistent with the field."""
    clauses = ("movement-connectivity", "observation-field-consistency", "temporal-completeness")
    reasons: list[str] = []
    for episode in dataset.episodes:
        if episode.positions is None:
            reasons.append("Arena experience must retain privileged positions")
            break
        for source, destination in zip(episode.positions, episode.positions[1:], strict=False):
            if not topology.permits(source, destination):
                reasons.append(
                    f"movement outside supplied connectivity: {source!r} -> {destination!r}"
                )
                break
        for position, observation in zip(episode.positions, episode.observations, strict=True):
            if position not in domain.positions:
                reasons.append(f"position outside the declared domain: {position!r}")
                break
            if observation not in vocabulary.categories:
                reasons.append(f"observation outside the declared vocabulary: {observation!r}")
                break
            if field.single_value(position) != observation:
                reasons.append(f"observation differs from the field assignment at {position!r}")
                break
        if len(episode.observations) != len(episode.actions) + 1:
            reasons.append("executed transition lacks its resulting observation")
            break
    if reasons:
        return invalid(str(dataset.id), "tasks.arena", clauses, *reasons)
    return valid(str(dataset.id), "tasks.arena", clauses)


def revisit_group(episode: Episode, step: int) -> dict[str, bool]:
    """Single-episode reduction of cross-episode classification.

    Reduces to ``Episode.revisit_and_transition_history`` when the continuity scope
    is one uninterrupted episode; the evaluated transition is never counted.
    """
    if episode.positions is None:
        raise ValueError("revisit grouping requires retained positions")
    seen_positions, seen_edges = episode.revisit_and_transition_history(step)
    target = episode.positions[step + 1]
    transition = (episode.positions[step], target)
    return {
        "target_position_seen": target in seen_positions,
        "directed_transition_seen": transition in seen_edges,
    }


@dataclass(frozen=True, slots=True)
class SeenHistory:
    """Evaluator-side positions and directed transitions observed before a transition."""

    positions: frozenset[Hashable]
    edges: frozenset[tuple[Hashable, Hashable]]


def _validate_continuity_links(dataset: EpisodicExperienceDataset) -> None:
    """Reject continuity references to unknown or non-preceding dataset episodes."""
    index_by_id = {episode.id: index for index, episode in enumerate(dataset.episodes)}
    for index, episode in enumerate(dataset.episodes):
        parent = episode.continued_from
        if parent is None:
            continue
        if parent not in index_by_id:
            raise ValueError(f"continued_from references an unknown episode: {parent}")
        if index_by_id[parent] >= index:
            raise ValueError(
                f"continued_from at episode index {index} does not reference a preceding episode"
            )


def _history_from(
    episode: Episode, step: int | None
) -> tuple[set[Hashable], set[tuple[Hashable, Hashable]]]:
    positions = episode.positions
    if positions is None:
        raise ValueError("cross-episode history requires retained positions")
    observed_limit = len(positions) if step is None else step + 1
    movement_limit = len(positions) - 1 if step is None else step
    observed = set(positions[:observed_limit])
    movements = {(positions[index], positions[index + 1]) for index in range(movement_limit)}
    return observed, movements


def cross_episode_history(
    dataset: EpisodicExperienceDataset,
    episode_index: int,
    step: int,
    *,
    reset_after_episode: int | None = None,
) -> tuple[SeenHistory, SeenHistory]:
    """Return cumulative and since-reset authorized history excluding the evaluated transition.

    Scope is the environmental realization in dataset order: every episode before
    ``episode_index`` contributes all observed positions and within-episode
    movements, and the evaluated episode contributes its prefix through ``step``.
    Independently resampled starts create no movement edge. Cumulative exposure is
    never erased; ``reset_after_episode`` only restricts the since-reset history to
    later episodes.
    """
    episodes = dataset.episodes
    if not 0 <= episode_index < len(episodes):
        raise IndexError(f"episode index {episode_index} outside dataset range")
    episode = episodes[episode_index]
    if not 0 <= step < len(episode.actions):
        raise IndexError(f"prediction step {step} outside episode movement range")
    if reset_after_episode is not None and not -1 <= reset_after_episode < episode_index:
        raise ValueError(
            "reset_after_episode must precede the evaluated episode; "
            f"got {reset_after_episode} for episode {episode_index}"
        )
    _validate_continuity_links(dataset)
    cumulative_positions: set[Hashable] = set()
    cumulative_edges: set[tuple[Hashable, Hashable]] = set()
    since_positions: set[Hashable] = set()
    since_edges: set[tuple[Hashable, Hashable]] = set()
    for index in range(episode_index):
        observed, movements = _history_from(episodes[index], None)
        cumulative_positions |= observed
        cumulative_edges |= movements
        if reset_after_episode is None or index > reset_after_episode:
            since_positions |= observed
            since_edges |= movements
    observed, movements = _history_from(episode, step)
    cumulative_positions |= observed
    cumulative_edges |= movements
    since_positions |= observed
    since_edges |= movements
    return (
        SeenHistory(frozenset(cumulative_positions), frozenset(cumulative_edges)),
        SeenHistory(frozenset(since_positions), frozenset(since_edges)),
    )


def classify_cross_episode(
    dataset: EpisodicExperienceDataset,
    episode_index: int,
    step: int,
    *,
    reset_after_episode: int | None = None,
) -> dict[str, bool]:
    """Classify the evaluated target and transition against dataset-ordered realization history."""
    cumulative, since_reset = cross_episode_history(
        dataset, episode_index, step, reset_after_episode=reset_after_episode
    )
    positions = dataset.episodes[episode_index].positions
    if positions is None:  # pragma: no cover - guaranteed by cross_episode_history
        raise ValueError("cross-episode classification requires retained positions")
    target = positions[step + 1]
    transition = (positions[step], target)
    return {
        "cumulative_target_position_seen": target in cumulative.positions,
        "cumulative_directed_transition_seen": transition in cumulative.edges,
        "since_reset_target_position_seen": target in since_reset.positions,
        "since_reset_directed_transition_seen": transition in since_reset.edges,
    }
