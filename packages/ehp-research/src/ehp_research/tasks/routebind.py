"""Bounded RouteBind edge-witness profile (``tasks.routebind``).

Implements the selected bounded RouteBind profile of ``docs/specs/tasks/routebind.md``:
the full family of simple labelled DAGs over ``{A, B, C, D}`` with four edges and
the unique terminal ``D``, one-movement edge-witness training evidence,
``D``-goal evaluation queries that exhibit a semantic-versus-spatial shortcut
contrast, deterministic optimal references and the common-optimum evidence
record. Shared validity, progression, optimality and common-optimum semantics
are imported from :mod:`ehp_research.tasks.routing` and never reimplemented here.

A spatial realization is the pair of a topology and its categorical assignment
and is identified by the pair of its supplied resource identities. Corpora may
declare several realizations, training evidence accumulates across all training
realizations, and evaluation queries are withheld by realization and start-goal
pair (``tasks.routebind`` "Problem and corpus construction"; "Information inputs
and outputs"; "Bounded edge-witness profile").

``RouteBindCorpus.dataset`` is the model-consumable artifact: it contains no
hidden semantic-graph information. The graph identity and its actual edges are
retained only in ``RouteBindCorpus.privileged``, which is evaluator-side and
must never be exposed to a model. ``Problem.permitted_views`` names the
model-visible context fields only. Evidence checks inspect the privileged graph
solely to verify consistency and actual-graph inclusion; they never let hidden
truth eliminate an otherwise admissible hypothesis.
"""

from __future__ import annotations

from collections.abc import Hashable, Iterable, Iterator, Mapping, Sequence
from dataclasses import dataclass, field
from itertools import combinations
from types import MappingProxyType

from numpy.random import Generator

from ehp_research.tasks.routing import (
    OptimalRoute,
    assess_route,
    common_optimum,
    semantic_progression,
    shortest_valid_route,
)
from ehp_sn.contracts.identity import IdKind, ScientificId
from ehp_sn.contracts.resources import (
    CategoricalObservationField,
    DirectedSemanticGraph,
    Directionality,
    SpatialTopology,
)
from ehp_sn.task.contracts import (
    EvaluationSpecification,
    Measurement,
    Problem,
    ProblemDataset,
    Reference,
    ReferenceRole,
)

FORMULATION = "tasks.routebind"

BOUNDED_CATEGORIES: tuple[str, ...] = ("A", "B", "C", "D")
BOUNDED_TERMINAL: str = "D"
BOUNDED_EDGE_COUNT: int = 4

REFERENCE_ORDERING = (
    "deterministic repr-sorted breadth-first traversal; the first optimal route is retained"
)

_HYPOTHESIS_INTERPRETATION = (
    "RouteBind bounded hypothesis: simple DAG over A, B, C, D with four edges and terminal D"
)
_REFERENCE_PROVENANCE = "tasks.routebind shortest_valid_route deterministic optimum"
_REJECTION_LIMIT = 10_000

_POSITION_DOMAIN_VIEW = "position-domain"
_TOPOLOGY_VIEW = "topology"
_FIELD_VIEW = "observation-field"
_VOCABULARY_VIEW = "vocabulary"
_QUERY_VIEW = "query"


class RouteBindError(ValueError):
    """Raised for inapplicable resources, ineligible queries or nonconforming evidence.

    Nonconforming corpora carry the computed :class:`EvidenceRecord` so that a
    missing witness or an unproved common optimum is reported, not merely raised.
    """

    def __init__(self, message: str, *, evidence: EvidenceRecord | None = None) -> None:
        super().__init__(message)
        self.evidence = evidence


# --------------------------------------------------------------------------- family


def _candidate_edges() -> tuple[tuple[str, str], ...]:
    """Every simple directed edge whose source is not the terminal category."""
    return tuple(
        (source, destination)
        for source in BOUNDED_CATEGORIES
        for destination in BOUNDED_CATEGORIES
        if source != destination and source != BOUNDED_TERMINAL
    )


def _successors(edges: Iterable[tuple[str, str]]) -> dict[str, set[str]]:
    successors: dict[str, set[str]] = {state: set() for state in BOUNDED_CATEGORIES}
    for source, destination in edges:
        successors.setdefault(source, set()).add(destination)
    return successors


def _is_acyclic(edges: Iterable[tuple[str, str]]) -> bool:
    indegree = dict.fromkeys(BOUNDED_CATEGORIES, 0)
    successors = _successors(edges)
    for destination_set in successors.values():
        for destination in destination_set:
            indegree[destination] += 1
    ready = [state for state in BOUNDED_CATEGORIES if indegree[state] == 0]
    visited = 0
    while ready:
        state = ready.pop()
        visited += 1
        for destination in successors[state]:
            indegree[destination] -= 1
            if indegree[destination] == 0:
                ready.append(destination)
    return visited == len(BOUNDED_CATEGORIES)


def _reaches_terminal(edges: Iterable[tuple[str, str]]) -> bool:
    successors = _successors(edges)
    for origin in BOUNDED_CATEGORIES:
        if origin == BOUNDED_TERMINAL:
            continue
        seen = {origin}
        stack = [origin]
        reached = False
        while stack:
            for destination in successors[stack.pop()]:
                if destination == BOUNDED_TERMINAL:
                    reached = True
                if destination not in seen:
                    seen.add(destination)
                    stack.append(destination)
        if not reached:
            return False
    return True


def _bounded_edge_problem(edges: frozenset[tuple[str, str]]) -> str | None:
    """Return why ``edges`` is not a bounded family member, or ``None`` when it is."""
    if len(edges) != BOUNDED_EDGE_COUNT:
        return f"semantic graph must declare exactly {BOUNDED_EDGE_COUNT} edges, got {len(edges)}"
    if any(source == destination for source, destination in edges):
        return "semantic graph contains a self-loop"
    states = set(BOUNDED_CATEGORIES)
    if any(source not in states or destination not in states for source, destination in edges):
        return "semantic graph edge references an undeclared state"
    if not _is_acyclic(edges):
        return "semantic graph is not acyclic"
    sinks = states - {source for source, _ in edges}
    if sinks != {BOUNDED_TERMINAL}:
        return f"semantic graph must have the unique sink {BOUNDED_TERMINAL}, found {sorted(sinks)}"
    if not _reaches_terminal(edges):
        return f"some semantic states cannot reach the terminal {BOUNDED_TERMINAL}"
    return None


def _make_graph(edges: frozenset[tuple[str, str]]) -> DirectedSemanticGraph:
    return DirectedSemanticGraph(
        id=ScientificId.create(IdKind.SEMANTIC_GRAPH),
        states=frozenset(BOUNDED_CATEGORIES),
        edges=frozenset(edges),
        interpretation=_HYPOTHESIS_INTERPRETATION,
    )


def bounded_hypothesis_family() -> tuple[DirectedSemanticGraph, ...]:
    """Return the full bounded family of 33 four-edge, unique-terminal-D DAGs.

    Members are ordered by the ``repr`` of their sorted edge tuples so that
    enumeration is reproducible across runs (identities are newly created).
    """
    members = [
        frozenset(chosen)
        for chosen in combinations(_candidate_edges(), BOUNDED_EDGE_COUNT)
        if _bounded_edge_problem(frozenset(chosen)) is None
    ]
    members.sort(key=lambda edges: repr(tuple(sorted(edges, key=repr))))
    return tuple(_make_graph(edges) for edges in members)


def hypotheses_consistent_with(
    family: Sequence[DirectedSemanticGraph], certified: Iterable[tuple[str, str]]
) -> tuple[DirectedSemanticGraph, ...]:
    """Return the family members that admit every certified direct edge.

    A one-movement optimal training answer with start category ``u`` and goal
    ``v`` certifies ``u -> v``; a hypothesis is eliminated only when it lacks a
    certified edge. Input order is preserved.
    """
    required = frozenset(certified)
    return tuple(graph for graph in family if required <= graph.edges)


# --------------------------------------------------------------------------- queries


@dataclass(frozen=True, slots=True)
class RouteBindQuery:
    """An identified start-goal query over one explicit spatial realization.

    Query identity includes its realization and start-goal pair; the realization
    key is supplied alongside the query in a corpus declaration rather than
    inside the query, so equal local labels in different realizations never
    identify duplicate problems.
    """

    id: ScientificId
    start: Hashable
    goal: str


RealizationKey = tuple[ScientificId, ScientificId]
"""A realization identity: the ordered pair of its topology and field identities."""


@dataclass(frozen=True, slots=True)
class SpatialRealization:
    """A spatial realization: a topology together with its categorical assignment.

    "A spatial realization is the pair of a topology and its categorical
    assignment; grouping is by the full realization, not by file row"
    (``tasks.routebind`` "Problem and corpus construction"). Its identity is the
    pair of its supplied resource identities, so equal local labels in different
    realizations never identify the same problem.
    """

    topology: SpatialTopology
    field: CategoricalObservationField

    @property
    def key(self) -> RealizationKey:
        """Return ``(topology.id, field.id)``, the realization's scientific identity."""
        return (self.topology.id, self.field.id)


def _require_length_limit(length_limit: int) -> None:
    if not isinstance(length_limit, int) or isinstance(length_limit, bool) or length_limit < 0:
        raise RouteBindError("length_limit must be a nonnegative integer")


def _spatial_walks(
    topology: SpatialTopology, start: Hashable, max_movements: int
) -> Iterator[tuple[Hashable, ...]]:
    """Yield the start-only walk and every walk of at most ``max_movements`` movements."""
    yield (start,)
    frontier: list[tuple[Hashable, ...]] = [(start,)]
    for _ in range(max_movements):
        following: list[tuple[Hashable, ...]] = []
        for walk in frontier:
            for destination in sorted(topology.movements(walk[-1]), key=repr):
                extension = (*walk, destination)
                yield extension
                following.append(extension)
        frontier = following


def _has_shortcut_contrast(
    *,
    topology: SpatialTopology,
    field: CategoricalObservationField,
    graph: DirectedSemanticGraph,
    start: Hashable,
    goal: str,
    optimum_length: int,
) -> bool:
    """Return whether a shorter spatially valid goal-reaching trajectory is not jointly valid.

    Candidate trajectories are walked over the topology and assessed with the
    shared joint-validity semantics; the contrast is a purely spatial route that
    reaches the goal but violates categorical progression.
    """
    if optimum_length <= 0:
        return False
    for walk in _spatial_walks(topology, start, optimum_length - 1):
        if field.single_value(walk[-1]) != goal:
            continue
        assessment = assess_route(
            walk,
            topology=topology,
            field=field,
            graph=graph,
            start=start,
            goal=goal,
        )
        if not assessment.jointly_valid:
            return True
    return False


def eligibility_reason(
    *,
    topology: SpatialTopology,
    field: CategoricalObservationField,
    graph: DirectedSemanticGraph,
    query: RouteBindQuery,
    intermediates: bool,
    length_limit: int,
) -> str | None:
    """Return the declared ineligibility reason for ``query``, or ``None`` if eligible.

    ``intermediates=True`` selects the training family (every actual edge is a
    candidate goal); ``intermediates=False`` selects the ``D``-goal evaluation
    family and additionally requires a semantic-versus-spatial shortcut
    contrast. Ineligible candidates are excluded with this recorded reason and
    are never resampled until favourable queries appear.
    """
    _require_length_limit(length_limit)
    if query.start not in topology.positions:
        return "start position is not in the supplied topology"
    initial = field.single_value(query.start)
    if initial is None or initial not in graph.states:
        return "start position carries no admissible semantic category"
    if not intermediates and query.goal != BOUNDED_TERMINAL:
        return f"evaluation queries must request the terminal category {BOUNDED_TERMINAL}"
    if query.goal not in graph.states:
        return "goal is not an admissible semantic state"
    optimum = shortest_valid_route(
        topology=topology,
        field=field,
        graph=graph,
        start=query.start,
        goal=query.goal,
    )
    if optimum is None:
        return "no jointly valid route exists for the query"
    if optimum.length > length_limit:
        return "no jointly valid route exists within the length limit"
    if intermediates:
        return None
    if optimum.length == 0:
        return "the start already realises the terminal category; no shorter contrast exists"
    if not _has_shortcut_contrast(
        topology=topology,
        field=field,
        graph=graph,
        start=query.start,
        goal=query.goal,
        optimum_length=optimum.length,
    ):
        return "no semantic-versus-spatial shortcut contrast exists"
    return None


def eligible_queries(
    *,
    topology: SpatialTopology,
    field: CategoricalObservationField,
    graph: DirectedSemanticGraph,
    intermediates: bool,
    length_limit: int,
) -> tuple[RouteBindQuery, ...]:
    """Enumerate the eligible training or evaluation queries in a deterministic order.

    Training candidates are every ``(position carrying u, v)`` pair for every
    actual semantic edge ``u -> v``; evaluation candidates are every
    ``(position, D)`` pair with an admissible start. Both keep only structurally
    solvable problems within ``length_limit`` and are ordered by ``repr`` of
    ``(start, goal)``. An empty tuple discloses empty eligibility.
    """
    _require_length_limit(length_limit)
    candidates: list[RouteBindQuery] = []
    for position in sorted(topology.positions, key=repr):
        category = field.single_value(position)
        if category is None or category not in graph.states:
            continue
        if intermediates:
            goals = tuple(sorted(graph.successors(category), key=repr))
        else:
            goals = (BOUNDED_TERMINAL,)
        for goal in goals:
            query = RouteBindQuery(
                id=ScientificId.create(IdKind.PROBLEM), start=position, goal=goal
            )
            if (
                eligibility_reason(
                    topology=topology,
                    field=field,
                    graph=graph,
                    query=query,
                    intermediates=intermediates,
                    length_limit=length_limit,
                )
                is None
            ):
                candidates.append(query)
    candidates.sort(key=lambda query: repr((query.start, query.goal)))
    return tuple(candidates)


def uniform_query_sample(
    queries: Sequence[RouteBindQuery], count: int, rng: Generator
) -> tuple[RouteBindQuery, ...]:
    """Draw ``count`` queries uniformly without replacement.

    Nonpositive or noninteger counts, and counts exceeding the population, are
    rejected; nothing is clamped or replaced.
    """
    if not isinstance(count, int) or isinstance(count, bool):
        raise RouteBindError("query count must be an integer")
    if count <= 0:
        raise RouteBindError("query count must be positive")
    population = tuple(queries)
    if count > len(population):
        raise RouteBindError(
            f"query count {count} exceeds the eligible population of {len(population)}"
        )
    indices = rng.choice(len(population), size=count, replace=False)
    return tuple(population[int(index)] for index in indices)


# --------------------------------------------------------------------------- assignments


def is_covering(assignment: Mapping[Hashable, tuple[str, ...]]) -> bool:
    """Return whether every bounded category appears in the assignment."""
    observed = {category for categories in assignment.values() for category in categories}
    return set(BOUNDED_CATEGORIES) <= observed


def conditioned_uniform_assignment(
    positions: Iterable[Hashable], rng: Generator
) -> dict[Hashable, tuple[str, ...]]:
    """Draw RB-08's conditioned uniform field over ``positions``.

    Each position independently receives one category uniformly from
    ``{A, B, C, D}``; draws are rejected until every category appears. On a
    four-position domain exactly ``4! / 4**4 = 3 / 32`` of unconditioned draws
    are covering, so conditioning makes each of the 24 covering assignments
    equiprobable. An exhausted rejection budget raises rather than returning a
    non-covering field.
    """
    ordered = sorted(dict.fromkeys(positions), key=repr)
    if not ordered:
        raise RouteBindError("conditioned uniform assignment requires at least one position")
    for _ in range(_REJECTION_LIMIT):
        assignment = {
            position: (BOUNDED_CATEGORIES[int(rng.integers(len(BOUNDED_CATEGORIES)))],)
            for position in ordered
        }
        if is_covering(assignment):
            return assignment
    raise RouteBindError(
        "conditioned uniform assignment exhausted its rejection budget without covering "
        "every bounded category"
    )


# --------------------------------------------------------------------------- corpus


_CANDIDATE_CORRESPONDENCE = (
    "candidate answers are the same supplied position and movement identities under every "
    "consistent hypothesis; route validity, length and normalized quality are interpreted by "
    "position and movement identity, not by hypothesis identity"
)

_WAYPOINT_MEANING = (
    "ordered categorical progression of the reference route: the sequence of semantic states "
    "realized by the reference route, with the trajectory index of each realization"
)


@dataclass(frozen=True, slots=True)
class EvidenceRecord:
    """RouteBind evidence-sufficiency record (evaluator-side).

    Identifies what ``tasks.contract`` "Information inputs and outputs" and
    ``tasks.routebind`` "Evidence protocol" require: the declared and consistent
    hypothesis families by explicit member edge sets (bounded to the profile's 33
    members of at most four edges each), the candidate-answer correspondence
    statement, the declared reference ordering, and either a concrete
    common-optimum witness route for every evaluation query or a recorded
    failure reason per query. Corpus publication is rejected when an element is
    missing (see :class:`RouteBindCorpus`).
    """

    family_size: int
    consistent_hypotheses: int
    actual_graph_included: bool
    common_optimum_proved: bool
    certified_edges: tuple[tuple[str, str], ...]
    missing_edge_witnesses: tuple[tuple[str, str], ...]
    declared_family: tuple[tuple[tuple[str, str], ...], ...] = ()
    consistent_family: tuple[tuple[tuple[str, str], ...], ...] = ()
    candidate_correspondence: str = ""
    common_optimum_witnesses: Mapping[ScientificId, tuple[Hashable, ...]] = field(
        default_factory=dict
    )
    common_optimum_failures: Mapping[ScientificId, str] = field(default_factory=dict)
    reference_ordering: str = ""
    realizations_withheld: bool = False
    training_evidence: tuple[ScientificId, ...] = ()
    optimality_declared: bool = False
    waypoint_meaning: str = ""

    def __post_init__(self) -> None:
        object.__setattr__(self, "certified_edges", tuple(self.certified_edges))
        object.__setattr__(self, "missing_edge_witnesses", tuple(self.missing_edge_witnesses))
        object.__setattr__(
            self,
            "declared_family",
            tuple(tuple(tuple(edge) for edge in member) for member in self.declared_family),
        )
        object.__setattr__(
            self,
            "consistent_family",
            tuple(tuple(tuple(edge) for edge in member) for member in self.consistent_family),
        )
        object.__setattr__(
            self,
            "common_optimum_witnesses",
            MappingProxyType(
                {key: tuple(route) for key, route in self.common_optimum_witnesses.items()}
            ),
        )
        object.__setattr__(
            self, "common_optimum_failures", MappingProxyType(dict(self.common_optimum_failures))
        )


def _evidence_gaps(
    evidence: EvidenceRecord, evaluation_ids: frozenset[ScientificId]
) -> tuple[str, ...]:
    """Return the missing required evidence elements that block publication."""
    gaps: list[str] = []
    if evidence.family_size <= 0:
        gaps.append("the declared hypothesis family is empty")
    if evidence.consistent_hypotheses <= 0:
        gaps.append("the consistent hypothesis family is empty")
    if evidence.missing_edge_witnesses:
        gaps.append(
            "training evidence does not certify actual semantic edges: "
            f"{list(evidence.missing_edge_witnesses)}"
        )
    if not evidence.actual_graph_included:
        gaps.append("the actual semantic graph is not among the consistent hypotheses")
    if evidence.common_optimum_failures:
        gaps.append(
            "a common optimum failed for "
            f"{len(evidence.common_optimum_failures)} evaluation queries"
        )
    if not evidence.training_evidence:
        gaps.append("missing permitted training-evidence identifiers")
    if not evidence.optimality_declared:
        gaps.append("missing optimality declaration for the training evidence")
    if not evidence.waypoint_meaning:
        gaps.append("missing waypoint meaning for the training evidence")
    if evidence.family_size != len(evidence.declared_family):
        gaps.append("declared family size does not match the recorded member edge sets")
    if evidence.consistent_hypotheses != len(evidence.consistent_family):
        gaps.append("consistent family count does not match the recorded member edge sets")
    if not evidence.candidate_correspondence:
        gaps.append("missing candidate-answer correspondence statement")
    if not evidence.reference_ordering:
        gaps.append("missing declared reference ordering")
    undecided = [
        problem_id
        for problem_id in evaluation_ids
        if problem_id not in evidence.common_optimum_witnesses
    ]
    if not evaluation_ids:
        gaps.append("the evaluation query population is empty")
    if undecided:
        gaps.append(f"missing common-optimum witness for {len(undecided)} evaluation queries")
    if not evidence.common_optimum_proved:
        gaps.append("the common optimum is not proved for every evaluation query")
    return tuple(gaps)


@dataclass(frozen=True, slots=True)
class RouteBindCorpus:
    """A prepared RouteBind corpus: dataset, evaluation, evidence and references.

    ``dataset`` is the model-consumable artifact and contains no hidden-DAG
    information. ``privileged`` holds evaluator-side semantic-graph identity and
    edges only and must not be exposed to models. ``grouping`` attributes every
    problem to its full spatial realization.
    """

    dataset: ProblemDataset
    evaluation: EvaluationSpecification
    evidence: EvidenceRecord
    references: Mapping[ScientificId, tuple[Hashable, ...]]
    grouping: Mapping[RealizationKey, frozenset[ScientificId]]
    privileged: Mapping[str, object]
    reference_records: tuple[Reference, ...] = ()

    def __post_init__(self) -> None:
        object.__setattr__(self, "references", MappingProxyType(dict(self.references)))
        object.__setattr__(
            self,
            "grouping",
            MappingProxyType({key: frozenset(value) for key, value in self.grouping.items()}),
        )
        object.__setattr__(self, "privileged", MappingProxyType(dict(self.privileged)))
        object.__setattr__(self, "reference_records", tuple(self.reference_records))
        missing_partitions = {"train", "evaluation"} - set(self.dataset.partitions)
        if missing_partitions:
            raise RouteBindError(
                "the corpus dataset must declare the train and evaluation partitions; missing "
                f"{sorted(missing_partitions)}"
            )
        attributed: dict[ScientificId, RealizationKey] = {}
        for key, problem_ids in self.grouping.items():
            for problem_id in problem_ids:
                if problem_id in attributed:
                    raise RouteBindError(
                        f"problem {problem_id} is attributed to more than one spatial realization"
                    )
                attributed[problem_id] = key
        unattributed = self.dataset.problem_ids() - set(attributed)
        if unattributed:
            raise RouteBindError(
                "corpus grouping does not attribute every problem to its spatial realization"
            )
        gaps = _evidence_gaps(self.evidence, self.dataset.partitions["evaluation"])
        if gaps:
            raise RouteBindError(
                "the evidence record is incomplete; corpus publication is rejected: "
                + "; ".join(gaps),
                evidence=self.evidence,
            )


def _check_bounded_spatial_settings(topology: SpatialTopology) -> None:
    """Enforce the bounded profile's fixed spatial settings (``tasks.routebind``).

    "Bounded fixed settings": rectangular ``grid4`` with 4-9 positions, no
    periodicity or obstacles and unit-cost movement. Movement costs and
    structural restrictions are not part of the bounded profile, and silently
    ignoring them would change every route length.
    """
    count = len(topology.positions)
    if not 4 <= count <= 9:
        raise RouteBindError(
            "the bounded RouteBind profile requires between 4 and 9 positions; "
            f"the topology declares {count} (tasks.routebind 'Bounded fixed settings')"
        )
    if topology.boundary != "finite non-periodic":
        raise RouteBindError(
            "the bounded RouteBind profile requires a finite non-periodic boundary; "
            f"the topology declares {topology.boundary!r}"
        )
    if any(cost != 1.0 for cost in topology.costs.values()):
        raise RouteBindError(
            "the bounded RouteBind profile requires unit-cost movement; declared costs "
            "would change every route length"
        )
    if topology.restrictions:
        raise RouteBindError(
            "the bounded RouteBind profile admits no structural movement restrictions "
            "(no obstacles)"
        )
    if topology.directionality is not Directionality.UNDIRECTED:
        raise RouteBindError("the bounded RouteBind profile requires undirected grid4 movement")


def _check_fields(topology: SpatialTopology, field: CategoricalObservationField) -> None:
    _check_bounded_spatial_settings(topology)
    if field.domain_id != topology.domain_id:
        raise RouteBindError("observation-field domain identity does not match the topology domain")
    if field.coverage != "total" or field.cardinality != "single-valued":
        raise RouteBindError("RouteBind requires a total single-valued observation field")
    if set(field.assignments) != topology.positions:
        raise RouteBindError(
            "observation-field assignments do not cover the topology positions exactly"
        )
    if any(field.single_value(position) is None for position in topology.positions):
        raise RouteBindError(
            "observation field must assign exactly one category to every topology position"
        )
    observed = {category for cats in field.assignments.values() for category in cats}
    missing = set(BOUNDED_CATEGORIES) - observed
    if missing:
        raise RouteBindError(
            "observation vocabulary does not cover the bounded categories: "
            f"missing {sorted(missing)}"
        )
    extra = observed - set(BOUNDED_CATEGORIES)
    if extra:
        raise RouteBindError(
            f"observation field uses categories outside the bounded vocabulary: {sorted(extra)}"
        )


def _check_bounded_graph(graph: DirectedSemanticGraph) -> None:
    if graph.states != frozenset(BOUNDED_CATEGORIES):
        raise RouteBindError("semantic graph states must be the bounded categories A, B, C, D")
    problem = _bounded_edge_problem(graph.edges)
    if problem is not None:
        raise RouteBindError(problem)


def _query_optimum(
    *,
    realization: SpatialRealization,
    key: RealizationKey,
    graph: DirectedSemanticGraph,
    query: RouteBindQuery,
    length_limit: int,
    cache: dict[tuple[RealizationKey, Hashable, str], OptimalRoute],
) -> OptimalRoute:
    cache_key = (key, query.start, query.goal)
    cached = cache.get(cache_key)
    if cached is not None:
        return cached
    optimum = shortest_valid_route(
        topology=realization.topology,
        field=realization.field,
        graph=graph,
        start=query.start,
        goal=query.goal,
    )
    if optimum is None:
        raise RouteBindError(
            f"query {query.start!r} -> {query.goal!r} on spatial realization "
            f"({key[0]}, {key[1]}) has no jointly valid route"
        )
    if optimum.length > length_limit:
        raise RouteBindError(
            f"query {query.start!r} -> {query.goal!r} on spatial realization "
            f"({key[0]}, {key[1]}) has no route within the length limit"
        )
    cache[cache_key] = optimum
    return optimum


def _make_problem(
    query: RouteBindQuery,
    *,
    realization: SpatialRealization,
    intermediates: bool,
    length_limit: int,
) -> Problem:
    """Build one model-consumable problem without hidden-DAG information.

    The ``topology`` and ``observation-field`` context entries are the ordered
    pair forming the problem's spatial-realization key; the semantic graph is
    never placed in problem context, initial conditions or permitted views.
    """
    topology = realization.topology
    observation_field = realization.field
    return Problem(
        id=query.id,
        formulation=FORMULATION,
        context={
            _POSITION_DOMAIN_VIEW: topology.domain_id,
            _TOPOLOGY_VIEW: topology.id,
            _FIELD_VIEW: observation_field.id,
            _VOCABULARY_VIEW: observation_field.vocabulary_id,
            _QUERY_VIEW: query.id,
        },
        initial_conditions={
            "start": query.start,
            "goal": query.goal,
            "intermediate_goal": intermediates,
            "movement_cost": 1,
            "completion": "first-prefix",
            "semantic_vocabulary": BOUNDED_CATEGORIES,
            "semantic_edge_count": BOUNDED_EDGE_COUNT,
            "semantic_terminal": BOUNDED_TERMINAL,
            "length_limit": length_limit,
        },
        objective="minimum jointly valid movement count with normalized route quality",
        constraints=(
            "unit movement cost",
            "categorical ordered-subsequence progression",
            "first-prefix completion; no movement after the goal is realised",
            "complete-route answer; waypoints are auxiliary supervision",
            "hidden semantic graph: no direct graph or edge access",
            f"reference ordering: {REFERENCE_ORDERING}",
        ),
        permitted_views=(
            _POSITION_DOMAIN_VIEW,
            _TOPOLOGY_VIEW,
            _FIELD_VIEW,
            _VOCABULARY_VIEW,
            _QUERY_VIEW,
        ),
    )


def _make_references(
    query: RouteBindQuery,
    *,
    optimum: OptimalRoute,
    field: CategoricalObservationField,
    graph: DirectedSemanticGraph,
    exposed: bool,
) -> tuple[Reference, Reference]:
    route = tuple(optimum.route)
    progression = semantic_progression(route, field, graph, goal=query.goal)
    if progression is None:
        raise RouteBindError(
            f"deterministic reference route for {query.start!r} -> {query.goal!r} "
            "has no accepted progression"
        )
    permissions = ("model",) if exposed else ("evaluator",)
    route_reference = Reference(
        id=ScientificId.create(IdKind.REFERENCE),
        subject_id=query.id,
        role=ReferenceRole.SUPERVISION if exposed else ReferenceRole.OPTIMUM,
        payload=route,
        applicability={
            "kind": "complete-route",
            "ordering": REFERENCE_ORDERING,
            "optimum_length": optimum.length,
            "movement_cost": 1,
        },
        provenance=_REFERENCE_PROVENANCE,
        permissions=permissions,
    )
    waypoint_reference = Reference(
        id=ScientificId.create(IdKind.REFERENCE),
        subject_id=query.id,
        role=ReferenceRole.SUPERVISION,
        payload={
            "states": progression.states,
            "indices": progression.indices,
            "positions": tuple(route[index] for index in progression.indices),
        },
        applicability={
            "kind": "waypoint",
            "meaning": "ordered categorical progression of the reference route",
            "ordering": REFERENCE_ORDERING,
        },
        provenance=_REFERENCE_PROVENANCE,
        permissions=permissions,
    )
    return route_reference, waypoint_reference


def _evaluation_specification(
    *, required_references: tuple[ScientificId, ...]
) -> EvaluationSpecification:
    return EvaluationSpecification(
        id=ScientificId.create(IdKind.EVALUATION),
        task=FORMULATION,
        measurements=(
            Measurement(
                "normalized-quality",
                "J = 1 for every valid optimal route, L*/L for a valid suboptimal route, "
                "and 0 for an invalid route",
                "value in [0, 1]",
            ),
            Measurement(
                "optimality",
                "whether a valid route has length equal to the query optimum L*",
                "boolean",
            ),
            Measurement(
                "validity",
                "joint spatial validity and categorical ordered-subsequence semantic validity",
                "boolean",
            ),
            Measurement(
                "unevaluable-outcome",
                "malformed, incomplete or missing routes remain unevaluable and are not "
                "scored as invalid",
                "outcome classification",
            ),
        ),
        acceptance={
            "correctness": "normalized-quality",
            "alternatives": "every valid route of length L* is accepted as optimal",
            "invalid": "invalid complete routes receive J = 0",
            "unevaluable": "unevaluable answers are not scored as invalid",
            "reference-ordering": REFERENCE_ORDERING,
        },
        required_references=required_references,
        required_capabilities=(
            "joint semantic-spatial route assessment",
            "minimum valid movement count",
        ),
        unavailable_cases=("malformed route", "incomplete route", "missing optimum reference"),
        access_scope="evaluator",
    )


_PlacedQuery = tuple[RealizationKey, SpatialRealization, RouteBindQuery]


def _realization_label(realization: SpatialRealization) -> str:
    return f"({realization.topology.id}, {realization.field.id})"


def _key_label(key: RealizationKey) -> str:
    return f"({key[0]}, {key[1]})"


def _realization_content(realization: SpatialRealization) -> tuple[object, ...]:
    """Return the interpretation-preserving content of a spatial realization.

    Two realizations with equal content are the same environmental realization
    regardless of their assigned identifiers, so a fresh identity cannot
    manufacture a held-out layout (``tasks.routebind`` "Bounded edge-witness
    profile").
    """
    topology = realization.topology
    field = realization.field
    return (
        field.domain_id == topology.domain_id,
        tuple(sorted(topology.positions, key=repr)),
        tuple(
            sorted(
                ((source, destination) for source, destination in topology.graph.edges),
                key=repr,
            )
        ),
        tuple(sorted(topology.costs.items(), key=repr)),
        topology.boundary,
        topology.directionality.value,
        tuple(
            sorted(
                (
                    (position, tuple(categories))
                    for position, categories in field.assignments.items()
                ),
                key=repr,
            )
        ),
    )


def _validate_realization(realization: SpatialRealization) -> None:
    """Validate one realization independently and identify it by its key on failure."""
    try:
        _check_fields(realization.topology, realization.field)
    except RouteBindError as error:
        raise RouteBindError(
            f"spatial realization {_realization_label(realization)} is inapplicable: {error}"
        ) from error


def _index_realizations(
    realizations: Sequence[SpatialRealization],
) -> dict[RealizationKey, SpatialRealization]:
    by_key: dict[RealizationKey, SpatialRealization] = {}
    for realization in realizations:
        key = realization.key
        if key in by_key:
            raise RouteBindError(
                f"spatial realization {_realization_label(realization)} is declared more than once"
            )
        _validate_realization(realization)
        by_key[key] = realization
    return by_key


def _resolve_declared(
    by_key: Mapping[RealizationKey, SpatialRealization],
    keys: Sequence[RealizationKey],
    partition: str,
) -> tuple[RealizationKey, ...]:
    """Resolve a declared partition's realizations, requiring a nonempty declared set."""
    if not keys:
        raise RouteBindError(
            f"at least one declared {partition} spatial realization is required; an empty "
            "declared realization set establishes no partition grouping "
            "(tasks.routebind 'Corpus preparation and selection')"
        )
    resolved: list[RealizationKey] = []
    for declared in keys:
        key: RealizationKey = (declared[0], declared[1])
        if key not in by_key:
            raise RouteBindError(
                f"declared {partition} spatial realization {_key_label(key)} is not among the "
                "supplied realizations"
            )
        if key not in resolved:
            resolved.append(key)
    return tuple(resolved)


def _place_queries(
    queries: Sequence[tuple[RealizationKey, RouteBindQuery]],
    declared: Sequence[RealizationKey],
    by_key: Mapping[RealizationKey, SpatialRealization],
    partition: str,
) -> tuple[_PlacedQuery, ...]:
    allowed = set(declared)
    placed: list[_PlacedQuery] = []
    for realization_key, query in queries:
        key: RealizationKey = (realization_key[0], realization_key[1])
        if key not in allowed:
            raise RouteBindError(
                f"{partition} query {query.start!r} -> {query.goal!r} names spatial realization "
                f"{_key_label(key)}, which is not declared for the {partition} partition"
            )
        placed.append((key, by_key[key], query))
    return tuple(placed)


def _dataset_context(realizations: Sequence[SpatialRealization]) -> dict[str, ScientificId]:
    """Describe the corpus resources without exposing hidden-DAG information.

    A single-realization corpus keeps the direct resource views. A
    multi-realization corpus names each contribution by its own identity so the
    dataset context still resolves every supplied realization.
    """
    if len(realizations) == 1:
        realization = realizations[0]
        return {
            _POSITION_DOMAIN_VIEW: realization.topology.domain_id,
            _TOPOLOGY_VIEW: realization.topology.id,
            _FIELD_VIEW: realization.field.id,
            _VOCABULARY_VIEW: realization.field.vocabulary_id,
        }
    context: dict[str, ScientificId] = {}
    for realization in realizations:
        context[f"topology[{realization.topology.id}]"] = realization.topology.id
        context[f"observation-field[{realization.field.id}]"] = realization.field.id
    return context


def _member_edge_sets(
    graphs: Sequence[DirectedSemanticGraph],
) -> tuple[tuple[tuple[str, str], ...], ...]:
    """Record each member's edges explicitly; the bounded profile bounds this at 33x4."""
    return tuple(tuple(sorted(graph.edges, key=repr)) for graph in graphs)


def _assemble_corpus(
    *,
    realizations: Sequence[SpatialRealization],
    training_realizations: Sequence[RealizationKey],
    evaluation_realizations: Sequence[RealizationKey],
    graph: DirectedSemanticGraph,
    family: Sequence[DirectedSemanticGraph] | None,
    training_queries: Sequence[tuple[RealizationKey, RouteBindQuery]],
    evaluation_queries: Sequence[tuple[RealizationKey, RouteBindQuery]],
    length_limit: int,
    withhold_realizations: bool,
) -> RouteBindCorpus:
    """Shared corpus assembly for the single- and multi-realization entry points."""
    _require_length_limit(length_limit)
    by_key = _index_realizations(realizations)

    declared = tuple(family) if family is not None else bounded_hypothesis_family()
    if not declared:
        raise RouteBindError("declared hypothesis family is empty")
    for member in declared:
        _check_bounded_graph(member)
    _check_bounded_graph(graph)
    actual_key = (graph.states, graph.edges)
    if not any((member.states, member.edges) == actual_key for member in declared):
        raise RouteBindError("actual semantic graph is outside the declared hypothesis family")

    training_keys = _resolve_declared(by_key, training_realizations, "training")
    evaluation_keys = _resolve_declared(by_key, evaluation_realizations, "evaluation")
    if withhold_realizations:
        shared = [key for key in evaluation_keys if key in set(training_keys)]
        if shared:
            # The spatial realization itself is withheld: evaluation queries may
            # not come from a training realization (``tasks.routebind`` "Bounded
            # edge-witness profile"; "Evaluation includes spatial realizations
            # and queries withheld from training").
            raise RouteBindError(
                "evaluation spatial realizations must be withheld from training; declared in "
                f"both partitions: {[_key_label(key) for key in shared]}"
            )
        # A fresh identity does not establish a new spatial realization: a
        # content-identical topology and assignment is the same realization and
        # must not be presented as a held-out layout (``tasks.routebind``
        # "training and evaluation layout overlap invalidates new-environment
        # attribution"; ``tasks.contract``: new identifiers alone establish no
        # new scientific condition).
        training_content = {_realization_content(by_key[key]) for key in training_keys}
        overlap = [
            _key_label(key)
            for key in evaluation_keys
            if _realization_content(by_key[key]) in training_content
        ]
        if overlap:
            raise RouteBindError(
                "evaluation realization content duplicates a training realization; a new "
                "identity alone does not establish a new spatial realization: "
                f"{overlap}"
            )

    training = _place_queries(training_queries, training_keys, by_key, "training")
    evaluation = _place_queries(evaluation_queries, evaluation_keys, by_key, "evaluation")

    identities = [query.id for _, _, query in (*training, *evaluation)]
    if len(set(identities)) != len(identities):
        raise RouteBindError("duplicate query identities across the corpus")

    # Withholding is a scientific condition on the *problem*, not on its
    # identifier: query identity includes its realization and start-goal pair, so
    # equal local labels in different realizations do not identify duplicate
    # problems (``tasks.routebind`` "Bounded edge-witness profile").
    training_problems = {(key, query.start, query.goal) for key, _, query in training}
    leaked = [
        (_key_label(key), query.start, query.goal)
        for key, _, query in evaluation
        if (key, query.start, query.goal) in training_problems
    ]
    if leaked:
        raise RouteBindError(
            "evaluation queries must be withheld from training; repeated "
            f"realization and start-goal pairs: {sorted(set(leaked), key=repr)}"
        )

    cache: dict[tuple[RealizationKey, Hashable, str], OptimalRoute] = {}
    optima: dict[ScientificId, OptimalRoute] = {}
    for key, realization, query in training:
        reason = eligibility_reason(
            topology=realization.topology,
            field=realization.field,
            graph=graph,
            query=query,
            intermediates=True,
            length_limit=length_limit,
        )
        if reason is not None:
            raise RouteBindError(
                f"training query {query.start!r} -> {query.goal!r} on spatial realization "
                f"{_key_label(key)} is ineligible: {reason}"
            )
        optima[query.id] = _query_optimum(
            realization=realization,
            key=key,
            graph=graph,
            query=query,
            length_limit=length_limit,
            cache=cache,
        )
    for key, realization, query in evaluation:
        reason = eligibility_reason(
            topology=realization.topology,
            field=realization.field,
            graph=graph,
            query=query,
            intermediates=False,
            length_limit=length_limit,
        )
        if reason is not None:
            raise RouteBindError(
                f"evaluation query {query.start!r} -> {query.goal!r} on spatial realization "
                f"{_key_label(key)} is ineligible: {reason}"
            )
        optima[query.id] = _query_optimum(
            realization=realization,
            key=key,
            graph=graph,
            query=query,
            length_limit=length_limit,
            cache=cache,
        )

    # Edge certification is accumulated across *all* training realizations, so
    # H(E_train) and the common-optimum check use the combined evidence.
    certified: set[tuple[str, str]] = set()
    for _key, realization, query in training:
        optimum = optima[query.id]
        if optimum.length != 1:
            continue
        initial = realization.field.single_value(query.start)
        if initial is not None:
            certified.add((initial, query.goal))
    consistent = hypotheses_consistent_with(declared, certified)
    actual_included = any((member.states, member.edges) == actual_key for member in consistent)
    missing = tuple(sorted(set(graph.edges) - certified, key=repr))

    witnesses: dict[ScientificId, tuple[Hashable, ...]] = {}
    failures: dict[ScientificId, str] = {}
    common_optimum_proved = bool(evaluation)
    for _key, realization, query in evaluation:
        shared = common_optimum(
            consistent,
            topology=realization.topology,
            field=realization.field,
            start=query.start,
            goal=query.goal,
        )
        if shared is None:
            failures[query.id] = "no hypothesis is consistent with the training evidence"
            common_optimum_proved = False
        elif not shared:
            failures[query.id] = "the consistent hypotheses share no optimal route for this query"
            common_optimum_proved = False
        else:
            witnesses[query.id] = min(shared, key=repr)

    evidence = EvidenceRecord(
        family_size=len(declared),
        consistent_hypotheses=len(consistent),
        actual_graph_included=actual_included,
        common_optimum_proved=common_optimum_proved,
        certified_edges=tuple(sorted(certified, key=repr)),
        missing_edge_witnesses=missing,
        declared_family=_member_edge_sets(declared),
        consistent_family=_member_edge_sets(consistent),
        candidate_correspondence=_CANDIDATE_CORRESPONDENCE,
        common_optimum_witnesses=witnesses,
        common_optimum_failures=failures,
        reference_ordering=REFERENCE_ORDERING,
        realizations_withheld=withhold_realizations,
        training_evidence=tuple(query.id for _, _, query in training),
        optimality_declared=True,
        waypoint_meaning=_WAYPOINT_MEANING,
    )
    if missing:
        raise RouteBindError(
            f"training evidence does not certify actual semantic edges: {list(missing)}",
            evidence=evidence,
        )
    if not actual_included:
        raise RouteBindError(
            "actual semantic graph is not among the hypotheses consistent with the "
            "training evidence",
            evidence=evidence,
        )
    if not evaluation:
        # A common optimum quantified over an empty query family is vacuous, and
        # an unproved condition is not a pass. Empty eligibility is reported, not
        # silently resampled (``tasks.routebind`` "Evaluation includes spatial
        # realizations and queries withheld from training"; "Empty eligible
        # population").
        raise RouteBindError(
            "the bounded RouteBind profile requires at least one eligible held-out "
            "evaluation query; empty eligibility is reported rather than resampled",
            evidence=evidence,
        )
    if not common_optimum_proved:
        raise RouteBindError(
            "no common optimum is established for every evaluation query",
            evidence=evidence,
        )

    problems: list[Problem] = []
    dataset_references: dict[ScientificId, tuple[ScientificId, ...]] = {}
    route_references: dict[ScientificId, tuple[Hashable, ...]] = {}
    reference_records: list[Reference] = []
    required_references: list[ScientificId] = []
    grouping: dict[RealizationKey, set[ScientificId]] = {}
    selections = [(*placement, True, True) for placement in training]
    selections.extend((*placement, False, False) for placement in evaluation)
    for key, realization, query, intermediates, exposed in selections:
        problems.append(
            _make_problem(
                query,
                realization=realization,
                intermediates=intermediates,
                length_limit=length_limit,
            )
        )
        route_reference, waypoint_reference = _make_references(
            query,
            optimum=optima[query.id],
            field=realization.field,
            graph=graph,
            exposed=exposed,
        )
        dataset_references[query.id] = (route_reference.id, waypoint_reference.id)
        route_references[query.id] = tuple(optima[query.id].route)
        reference_records.extend((route_reference, waypoint_reference))
        if not exposed:
            required_references.append(route_reference.id)
        grouping.setdefault(key, set()).add(query.id)

    corpus_realizations: list[SpatialRealization] = []
    for key in (*training_keys, *evaluation_keys):
        if key not in {realization.key for realization in corpus_realizations}:
            corpus_realizations.append(by_key[key])

    dataset = ProblemDataset(
        id=ScientificId.create(IdKind.DATASET),
        formulation=FORMULATION,
        problems=tuple(problems),
        references=dataset_references,
        partitions={
            "train": frozenset(query.id for _, _, query in training),
            "evaluation": frozenset(query.id for _, _, query in evaluation),
        },
        context=_dataset_context(corpus_realizations),
    )
    return RouteBindCorpus(
        dataset=dataset,
        evaluation=_evaluation_specification(required_references=tuple(required_references)),
        evidence=evidence,
        references=route_references,
        grouping={key: frozenset(ids) for key, ids in grouping.items()},
        privileged={
            "semantic-graph": graph.id,
            "semantic-edges": frozenset(graph.edges),
            "semantic-terminal": BOUNDED_TERMINAL,
        },
        reference_records=tuple(reference_records),
    )


def build_routebind_corpus(
    *,
    topology: SpatialTopology,
    field: CategoricalObservationField,
    graph: DirectedSemanticGraph,
    family: Sequence[DirectedSemanticGraph] | None = None,
    training_queries: Sequence[RouteBindQuery],
    evaluation_queries: Sequence[RouteBindQuery],
    length_limit: int,
) -> RouteBindCorpus:
    """Build a conforming single-realization RouteBind corpus or raise.

    This is the bounded single-realization profile. Training and evaluation
    queries share the one supplied realization, so evaluation is withheld by
    start-goal pair: "held-out environments and start-goal problems must be
    declared separately; a new query alone does not establish a new spatial
    realization" (``tasks.routebind`` "Scientific definition"; "Bounded
    edge-witness profile"). It delegates to the multi-realization assembly so
    there is one implementation.
    """
    realization = SpatialRealization(topology=topology, field=field)
    key = realization.key
    return _assemble_corpus(
        realizations=(realization,),
        training_realizations=(key,),
        evaluation_realizations=(key,),
        graph=graph,
        family=family,
        training_queries=tuple((key, query) for query in training_queries),
        evaluation_queries=tuple((key, query) for query in evaluation_queries),
        length_limit=length_limit,
        withhold_realizations=False,
    )


def build_routebind_corpus_multi(
    *,
    realizations: Sequence[SpatialRealization],
    training_realizations: Sequence[RealizationKey],
    evaluation_realizations: Sequence[RealizationKey],
    graph: DirectedSemanticGraph,
    family: Sequence[DirectedSemanticGraph] | None = None,
    training_queries: Sequence[tuple[RealizationKey, RouteBindQuery]],
    evaluation_queries: Sequence[tuple[RealizationKey, RouteBindQuery]],
    length_limit: int,
) -> RouteBindCorpus:
    """Build a conforming multi-realization RouteBind corpus or raise.

    Every declared training/evaluation realization must be supplied and each is
    validated independently; an evaluation realization declared in both
    partitions is rejected because the realization itself is withheld from
    training. Queries carry their realization key and may only name a
    realization declared for their partition. Training evidence accumulates
    across every training realization, and a common optimum is established for
    every evaluation query over all held-out realizations.
    """
    return _assemble_corpus(
        realizations=realizations,
        training_realizations=training_realizations,
        evaluation_realizations=evaluation_realizations,
        graph=graph,
        family=family,
        training_queries=training_queries,
        evaluation_queries=evaluation_queries,
        length_limit=length_limit,
        withhold_realizations=True,
    )


__all__ = [
    "BOUNDED_CATEGORIES",
    "BOUNDED_EDGE_COUNT",
    "BOUNDED_TERMINAL",
    "FORMULATION",
    "REFERENCE_ORDERING",
    "EvidenceRecord",
    "RealizationKey",
    "RouteBindCorpus",
    "RouteBindError",
    "RouteBindQuery",
    "SpatialRealization",
    "bounded_hypothesis_family",
    "build_routebind_corpus",
    "build_routebind_corpus_multi",
    "conditioned_uniform_assignment",
    "eligibility_reason",
    "eligible_queries",
    "hypotheses_consistent_with",
    "is_covering",
    "uniform_query_sample",
]
