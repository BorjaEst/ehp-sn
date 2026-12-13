"""MazeHard task: fixed 30x30 shortest-path benchmark interpretation and evaluation.

Implements ``docs/specs/tasks/mazehard.md`` as a source-independent
interpretation and evaluation core for the externally defined benchmark
``sapientinc/maze-30x30-hard-1k`` (spec "Benchmark adoption"). The task owns
acquisition, conversion, preparation, information access and evaluation; solver
computation belongs to the model.

Conversion convention
---------------------
Spec "Information inputs and outputs": the task converts source characters into
spatial positions and reference masks; the numeric source tokens ``1``-``5`` are
**reference-implementation encodings, not universal EHP identities**.
:data:`SOURCE_CHARACTERS` and :data:`REFERENCE_TOKENS` therefore remain explicit
conversion tables, and no other module may treat their values as EHP categories.

Solution semantics
------------------
Spec "Solution semantics", "Definition - Initial unambiguous MazeHard path mask
(Selected)": a submitted mask ``P`` must contain only question-traversable
positions, and its *induced* subgraph must be connected with
``deg(s) = deg(g) = 1`` and ``deg(v) = 2`` for every interior member; such a
graph is a single simple path with ``L = |P| - 1``. A chord or extra adjacency is
never repaired ("Path-mask interpretation": "no branch removal or privileged
path selection").

Evaluation
----------
Spec "Evaluation", "Requirement - MazeHard dual evaluation.a/.b/.c": the
reference-compatible exact-label metric and the EHP scientific assessment are
computed and reported separately, and their disagreement is reported rather than
silently resolved. Repeated alternatives, graded quality and the evaluation
domain follow ``docs/specs/tasks/routing.md`` "Route quality and optimality",
"Definition - Normalized route quality (Selected)" and "Route evaluation
domain".

Authorization
-------------
Spec "Source applicability and authorization": inspected dataset metadata
declares no license, so retention, training use and redistribution remain
blocked. :func:`require_authorization` enforces the gate; synthetic fixtures may
support evaluator checks and shall never be reported as MazeHard results.
"""

from __future__ import annotations

from collections import deque
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass
from enum import StrEnum
from types import MappingProxyType
from typing import cast

import networkx as nx

from ehp_sn.contracts.identity import IdKind, ScientificId
from ehp_sn.contracts.resources import Directionality, PositionDomain, SpatialTopology
from ehp_sn.task.contracts import (
    EvaluationSpecification,
    Measurement,
    Problem,
    ProblemDataset,
    Reference,
    ReferenceRole,
)

from .routing import OptimalRoute, normalized_quality, route_length

Cell = tuple[int, int]

GRID_SIZE = 30

SOURCE_CHARACTERS: dict[str, str] = {
    "#": "wall",
    " ": "traversable",
    "S": "start",
    "G": "goal",
    "o": "path",
}
"""Source character meaning (spec "Benchmark adoption" table)."""

REFERENCE_TOKENS: dict[str, int] = {"#": 1, " ": 2, "S": 3, "G": 4, "o": 5}
"""Reference-implementation token encoding; not a universal EHP identity."""

BENCHMARK_IDENTITY = "sapientinc/maze-30x30-hard-1k"
BENCHMARK_REVISION = "549754de3d67eebe57b6b22c7d226b9412d55b07"

FORMULATION = "tasks.mazehard"

SOURCE_PARTITIONS = frozenset({"train", "test"})
"""Released partition labels of the fixed profile (spec "Configuration contract")."""

_POSITIONS = ("S", "G", "o")
_ORTHOGONAL = ((1, 0), (0, 1))
_REFERENCE_SPACE = f"grid4:{GRID_SIZE}x{GRID_SIZE}"


class MazeHardError(ValueError):
    """Raised for malformed MazeHard sources, records or evaluation inputs."""


class MaskDisposition(StrEnum):
    """Classification of a submitted path mask (spec "Path-mask interpretation").

    ``UNEVALUABLE`` covers an absent or ambiguous mask and carries no route
    quality score; ``INVALID`` covers an interpretable but non-valid mask, which
    the routing quality definition scores ``0``. The distinction follows
    ``docs/specs/tasks/routing.md`` "Route evaluation domain".
    """

    UNEVALUABLE = "unevaluable"
    INVALID = "invalid"
    VALID_SUBOPTIMAL = "valid-suboptimal"
    VALID_OPTIMAL = "valid-optimal"


@dataclass(frozen=True, slots=True)
class MazeProblem:
    """One explicit maze problem with its scientific optimum and reference length.

    ``optimal_length`` is ``L*(q) = d_{G_S}(s, g)`` under unit movement cost
    (spec "Problem formulation"). ``reference_path_length`` is ``|P| - 1`` of the
    released reference answer, which is one less than the stored ``rating``
    (spec "Difficulty interpretation").
    """

    id: ScientificId
    domain: PositionDomain
    topology: SpatialTopology
    start: Cell
    goal: Cell
    optimal_length: int
    reference_path_length: int

    def __post_init__(self) -> None:
        if self.optimal_length < 0 or self.reference_path_length < 0:
            raise MazeHardError("maze lengths must be nonnegative")
        for endpoint in (self.start, self.goal):
            if endpoint not in self.domain.positions:
                raise MazeHardError(
                    f"endpoint {endpoint!r} is not a traversable position of the problem"
                )


@dataclass(frozen=True, slots=True)
class SourceAuthorization:
    """Declared authorization state of an external benchmark source.

    Spec "Source applicability and authorization": the inspected revision has no
    license declaration, so an absent ``evidence`` leaves use blocked. ``synthetic``
    marks a source-independent fixture, which may support evaluator checks but
    shall never be reported as a MazeHard result.
    """

    authorized: bool
    evidence: str = ""
    synthetic: bool = False


def require_authorization(authorization: SourceAuthorization, *, synthetic: bool = False) -> None:
    """Enforce the dataset-use gate of spec "Source applicability and authorization".

    Raises :class:`MazeHardError` for an unauthorized source. ``synthetic=True``
    admits source-independent fixtures for evaluator checks only; such fixtures
    "may support evaluator checks but shall never be reported as MazeHard
    results". A synthetic authorization is refused unless the caller explicitly
    acknowledges the fixture scope.
    """

    if authorization.synthetic and not synthetic:
        raise MazeHardError(
            "the source authorization is marked synthetic; a synthetic fixture requires an "
            "explicit synthetic=True acknowledgement and is never reported as a MazeHard result"
        )
    if authorization.authorized or synthetic:
        return
    raise MazeHardError(
        "MazeHard source authorization is unestablished; "
        f"dependent acquisition or use is blocked (evidence: {authorization.evidence!r})"
    )


def parse_grid(text: str) -> tuple[tuple[str, ...], ...]:
    """Interpret a record as ``GRID_SIZE`` rows of ``GRID_SIZE`` source characters.

    Accepts the released row-major representation (one contiguous 900-character
    field) and an equivalent newline-separated form. Any other shape or an
    unknown character is a conversion failure (spec "Dataset preparation",
    "Validation and failure disposition").
    """

    if not isinstance(text, str) or not text:
        raise MazeHardError("grid text must be a nonempty string")
    body = text[:-1] if text.endswith("\n") else text
    if "\n" in body:
        rows = body.split("\n")
    else:
        if len(body) != GRID_SIZE * GRID_SIZE:
            raise MazeHardError(
                f"row-major grid field must contain {GRID_SIZE * GRID_SIZE} characters, "
                f"got {len(body)}"
            )
        rows = [body[index : index + GRID_SIZE] for index in range(0, len(body), GRID_SIZE)]
    if len(rows) != GRID_SIZE:
        raise MazeHardError(f"grid must contain {GRID_SIZE} rows, got {len(rows)}")
    grid: list[tuple[str, ...]] = []
    for y, row in enumerate(rows):
        if len(row) != GRID_SIZE:
            raise MazeHardError(f"grid row {y} must contain {GRID_SIZE} characters, got {len(row)}")
        for character in row:
            if character not in SOURCE_CHARACTERS:
                raise MazeHardError(f"unknown grid character {character!r} at row {y}")
        grid.append(tuple(row))
    return tuple(grid)


def _cells(grid: tuple[tuple[str, ...], ...], character: str) -> list[Cell]:
    return [
        (x, y) for y, row in enumerate(grid) for x, value in enumerate(row) if value == character
    ]


def _marked(grid: tuple[tuple[str, ...], ...]) -> frozenset[Cell]:
    return frozenset(
        (x, y) for y, row in enumerate(grid) for x, value in enumerate(row) if value in _POSITIONS
    )


def _grid_tokens(grid: tuple[tuple[str, ...], ...]) -> dict[Cell, int]:
    return {
        (x, y): REFERENCE_TOKENS[value] for y, row in enumerate(grid) for x, value in enumerate(row)
    }


def _build_topology(
    traversable: frozenset[Cell],
) -> tuple[PositionDomain, SpatialTopology]:
    domain = PositionDomain(
        id=ScientificId.create(IdKind.POSITION_DOMAIN),
        reference_space=_REFERENCE_SPACE,
        positions=frozenset(traversable),
        dimensions=2,
        units="cell",
    )
    graph = nx.Graph()
    graph.add_nodes_from(traversable)
    for x, y in sorted(traversable):
        for dx, dy in _ORTHOGONAL:
            neighbour = (x + dx, y + dy)
            if neighbour in traversable:
                graph.add_edge((x, y), neighbour)
    topology = SpatialTopology(
        id=ScientificId.create(IdKind.TOPOLOGY),
        domain_id=domain.id,
        graph=graph,
        directionality=Directionality.UNDIRECTED,
        interpretation=(
            "mazehard: four-neighbour orthogonal, unit-cost, non-periodic grid over the "
            "question's traversable positions (spec 'Configuration contract')"
        ),
        boundary="non-periodic",
    )
    return domain, topology


def _optimal_route(topology: SpatialTopology, start: Cell, goal: Cell) -> OptimalRoute:
    """Unit-cost BFS distance and a witness route over the traversable topology."""

    if start == goal:
        return OptimalRoute(length=0, route=(start,), truncated=False)
    parents: dict[Cell, Cell | None] = {start: None}
    queue: deque[Cell] = deque([start])
    while queue:
        position = queue.popleft()
        for raw in sorted(topology.movements(position), key=repr):
            neighbour = cast(Cell, raw)
            if neighbour in parents:
                continue
            parents[neighbour] = position
            if neighbour == goal:
                route: list[Cell] = []
                current: Cell | None = goal
                while current is not None:
                    route.append(current)
                    current = parents[current]
                route.reverse()
                return OptimalRoute(length=len(route) - 1, route=tuple(route), truncated=False)
            queue.append(neighbour)
    raise MazeHardError(
        f"maze question has no route from {start!r} to {goal!r}; "
        "an unsolvable record is an invalid source problem (spec 'Dataset preparation')"
    )


def _check_preservation(
    question: tuple[tuple[str, ...], ...], answer: tuple[tuple[str, ...], ...]
) -> None:
    for y, (question_row, answer_row) in enumerate(zip(question, answer, strict=True)):
        for x, (question_value, answer_value) in enumerate(
            zip(question_row, answer_row, strict=True)
        ):
            if question_value == "#":
                allowed = answer_value == "#"
            elif question_value in ("S", "G"):
                allowed = answer_value == question_value
            else:
                allowed = answer_value in (" ", "o")
            if not allowed:
                raise MazeHardError(
                    f"answer changes the question at {(x, y)}: "
                    f"question {question_value!r}, answer {answer_value!r}"
                )


def make_problem(record_id: ScientificId, question: str, answer: str) -> MazeProblem:
    """Construct one identified problem from a source question and reference answer.

    Spec "Dataset preparation": the question defines the problem and the answer
    "preserves those features and marks interior reference-path cells ``o``";
    walls, start or goal changes create a different problem, so an answer that
    changes any of them is a conversion failure. The reference mask must itself
    encode an unambiguous simple path (spec "Solution semantics").
    """

    if record_id.kind is not IdKind.PROBLEM:
        raise MazeHardError("MazeHard record identity must be a problem identity")
    question_grid = parse_grid(question)
    answer_grid = parse_grid(answer)
    if _cells(question_grid, "o"):
        raise MazeHardError(
            "question contains the answer-only interior marker 'o' "
            "(spec 'Information inputs and outputs')"
        )
    starts = _cells(question_grid, "S")
    goals = _cells(question_grid, "G")
    if len(starts) != 1:
        raise MazeHardError(f"question must contain exactly one start, found {len(starts)}")
    if len(goals) != 1:
        raise MazeHardError(f"question must contain exactly one goal, found {len(goals)}")
    _check_preservation(question_grid, answer_grid)

    traversable = frozenset(
        (x, y) for y, row in enumerate(question_grid) for x, value in enumerate(row) if value != "#"
    )
    domain, topology = _build_topology(traversable)
    start, goal = starts[0], goals[0]
    optimum = _optimal_route(topology, start, goal)
    reference = _marked(answer_grid)
    problem = MazeProblem(
        id=record_id,
        domain=domain,
        topology=topology,
        start=start,
        goal=goal,
        optimal_length=optimum.length,
        reference_path_length=route_length(sorted(reference)),
    )
    reference_disposition = interpret_mask(reference, problem)
    if reference_disposition not in (
        MaskDisposition.VALID_OPTIMAL,
        MaskDisposition.VALID_SUBOPTIMAL,
    ):
        raise MazeHardError(
            "reference answer does not encode an unambiguous simple path "
            f"(spec 'Solution semantics'): {reference_disposition.value}"
        )
    if reference_disposition is MaskDisposition.VALID_SUBOPTIMAL:
        # The initial benchmark profile assumes a valid *shortest* reference: the
        # audited revision reports 1000/1000 optimal reference masks and
        # ``rating = L* + 1`` (``mazehard.md`` "Dataset preparation";
        # "Difficulty interpretation"). A longer reference is a different source
        # condition and must not be silently accepted as the initial profile.
        raise MazeHardError(
            "reference answer is not a shortest route "
            f"(length {route_length(sorted(reference))} > optimum {optimum.length}); the "
            "initial MazeHard profile assumes a valid shortest reference "
            "(spec 'Difficulty interpretation')"
        )
    return problem


def mask_positions(tokens: Mapping[Cell, int]) -> frozenset[Cell]:
    """Return the mask ``P``: positions whose reference token is ``S``, ``G`` or ``o``.

    The convention includes start and goal (spec "Solution semantics", "Definition
    - Initial unambiguous MazeHard path mask (Selected)"), so ``P`` holds the
    endpoint cells together with interior reference-path cells.
    """

    members = (REFERENCE_TOKENS["S"], REFERENCE_TOKENS["G"], REFERENCE_TOKENS["o"])
    return frozenset(position for position, token in tokens.items() if token in members)


def _induced_degrees(positions: frozenset[Cell], topology: SpatialTopology) -> dict[Cell, int]:
    return {
        position: sum(1 for neighbour in topology.movements(position) if neighbour in positions)
        for position in positions
    }


def _connected(positions: frozenset[Cell], topology: SpatialTopology) -> bool:
    origin = min(positions)
    seen = {origin}
    queue: deque[Cell] = deque([origin])
    while queue:
        position = queue.popleft()
        for raw in topology.movements(position):
            neighbour = cast(Cell, raw)
            if neighbour in positions and neighbour not in seen:
                seen.add(neighbour)
                queue.append(neighbour)
    return len(seen) == len(positions)


def interpret_mask(mask: Iterable[Cell], problem: MazeProblem) -> MaskDisposition:
    """Classify a mask in the order fixed by spec "Path-mask interpretation".

    Order matters: an empty mask is unevaluable; a marking outside the question's
    traversable positions, a missing endpoint or a disconnected extraneous marking
    is invalid; a branch, cycle or chord is unevaluable (ambiguous, not invalid);
    a connected induced simple path is valid, optimal or suboptimal by length.
    The separately admitted ``s == g`` case accepts only ``P = {s}``.
    """

    positions = frozenset(mask)
    if not positions:
        return MaskDisposition.UNEVALUABLE
    if any(position not in problem.domain.positions for position in positions):
        return MaskDisposition.INVALID
    if problem.start not in positions or problem.goal not in positions:
        return MaskDisposition.INVALID
    if problem.start == problem.goal:
        # The admitted zero-movement boundary accepts only the singleton mask, but
        # a disconnected or out-of-domain marking stays an *invalid* mask rather
        # than becoming merely ambiguous (``mazehard.md`` "Path-mask
        # interpretation": a disconnected extraneous marking is invalid).
        if positions != frozenset({problem.start}):
            if not _connected(positions, problem.topology):
                return MaskDisposition.INVALID
            return MaskDisposition.UNEVALUABLE
        return MaskDisposition.VALID_OPTIMAL
    if not _connected(positions, problem.topology):
        return MaskDisposition.INVALID
    degrees = _induced_degrees(positions, problem.topology)
    interior = positions - {problem.start, problem.goal}
    if (
        degrees[problem.start] != 1
        or degrees[problem.goal] != 1
        or any(degrees[position] != 2 for position in interior)
    ):
        return MaskDisposition.UNEVALUABLE
    length = route_length(sorted(positions))
    if length == problem.optimal_length:
        return MaskDisposition.VALID_OPTIMAL
    return MaskDisposition.VALID_SUBOPTIMAL


def mask_route_length(mask: Iterable[Cell], problem: MazeProblem) -> int | None:
    """Return ``|P| - 1`` for an evaluable mask and ``None`` otherwise."""

    disposition = interpret_mask(mask, problem)
    if disposition in (MaskDisposition.VALID_OPTIMAL, MaskDisposition.VALID_SUBOPTIMAL):
        return route_length(sorted(frozenset(mask)))
    return None


def reference_exact_accuracy(predicted: Mapping[Cell, int], answer: str) -> bool:
    """Return the released reference-label accuracy against ``answer``.

    Spec "Evaluation": ``C_ref = 1[all j in I: y_hat_j = y_j]`` over evaluated
    non-ignored positions. Equality with the released reference label is required
    at every position, so this metric **can reject a different scientifically
    optimal route**; it is reported alongside, never instead of, the scientific
    assessment ("Requirement - MazeHard dual evaluation.a").
    """

    for position, token in _grid_tokens(parse_grid(answer)).items():
        if token == 0:  # padding is not an evaluated position
            continue
        if predicted.get(position) != token:
            return False
    return True


def dual_evaluate(
    predicted: Mapping[Cell, int], problem: MazeProblem, answer: str
) -> dict[str, object]:
    """Report both evaluations required by spec "Requirement - MazeHard dual evaluation".

    ``scientific_quality`` applies the shared normalized route quality ``J`` of
    ``docs/specs/tasks/routing.md``: ``1`` for an optimum, ``L*/L`` for a valid
    suboptimal route, ``0`` for an interpretable but invalid route, and ``None``
    for an unevaluable mask ("Route evaluation domain.a"). ``metric_disagreement``
    reports that the reference-label outcome differs from the scientific validity
    judgment: a valid suboptimal answer is accepted scientifically while reference
    exact accuracy rejects it, which spec "Requirement - MazeHard dual
    evaluation.c" requires to be reported rather than resolved.
    """

    mask = mask_positions(predicted)
    disposition = interpret_mask(mask, problem)
    scientifically_valid = disposition in (
        MaskDisposition.VALID_OPTIMAL,
        MaskDisposition.VALID_SUBOPTIMAL,
    )
    scientifically_optimal = disposition is MaskDisposition.VALID_OPTIMAL
    quality: float | None
    if disposition is MaskDisposition.UNEVALUABLE:
        quality = None
    elif disposition is MaskDisposition.INVALID:
        quality = 0.0
    else:
        length = mask_route_length(mask, problem)
        if length is None:  # pragma: no cover - unreachable for evaluable masks
            raise MazeHardError("evaluable mask has no route length")
        quality = normalized_quality(
            valid=True, length=length, optimum_length=problem.optimal_length
        )
    exact = reference_exact_accuracy(predicted, answer)
    disagreement = exact != scientifically_optimal
    record: dict[str, object] = {
        "mask_disposition": disposition,
        "scientifically_valid": scientifically_valid,
        "scientifically_optimal": scientifically_optimal,
        "scientific_quality": quality,
        "reference_exact_accuracy": exact,
        # The scientific point is that the reference-label metric can reject a
        # route that is nevertheless scientifically optimal (an alternative
        # shortest route). Comparing against optimality, not mere validity,
        # reports exactly that disagreement; a valid longer route is "not
        # optimal" under both assessments and is not a disagreement
        # (``mazehard.md`` "Requirement - MazeHard dual evaluation").
        "metric_disagreement": disagreement,
    }
    # Mirror every declared Measurement name so a reporting or aggregation layer
    # keyed by ``Measurement.name`` cannot silently drop a measurement
    # (``tasks.mazehard`` "Evaluation"; ``measurement`` names are hyphenated).
    record.update(
        {
            "mask-disposition": disposition,
            "scientifically-valid": scientifically_valid,
            "scientifically-optimal": scientifically_optimal,
            "normalized-quality": quality,
            "reference-exact-accuracy": exact,
            "metric-disagreement": disagreement,
        }
    )
    return record


def rating_correspondence(problem: MazeProblem, answer: str, rating: int) -> bool:
    """Check the released difficulty correspondence ``rating = L* + 1 = |P| + 1``.

    Spec "Difficulty interpretation": the stored rating counts path vertices
    including ``S`` and ``G`` (``#o + 2``), one more than EHP movement length; the
    lower-bound discrepancy in the publication prose is disclosed, not repaired.
    """

    if not isinstance(rating, int) or isinstance(rating, bool):
        raise MazeHardError("a stored rating must be an integer vertex count")
    reference_length = route_length(sorted(_marked(parse_grid(answer))))
    return (
        rating == problem.optimal_length + 1
        and rating == problem.reference_path_length + 1
        and reference_length == problem.reference_path_length
    )


def make_evaluation_specification(
    *, required_references: tuple[ScientificId, ...] = ()
) -> EvaluationSpecification:
    """Declare the dual-evaluation measurements of spec "Evaluation".

    Both measurement families are required: the reference-compatible exact-label
    metric and the scientific validity, optimality and normalized-quality
    assessment ("Requirement - MazeHard dual evaluation.a/.b").
    """

    return EvaluationSpecification(
        id=ScientificId.create(IdKind.EVALUATION),
        task=FORMULATION,
        measurements=(
            Measurement(
                "reference-exact-accuracy",
                "released reference-label agreement over evaluated positions; "
                "a different scientifically optimal route scores 0 here",
                "boolean",
            ),
            Measurement(
                "mask-disposition",
                "mask classification: unevaluable, invalid, valid-suboptimal or valid-optimal",
                "MaskDisposition",
            ),
            Measurement(
                "scientifically-valid",
                "spatial validity of the represented complete route under the question topology",
                "boolean",
            ),
            Measurement(
                "scientifically-optimal",
                "whether a valid route has movement length equal to L*(q)",
                "boolean",
            ),
            Measurement(
                "normalized-quality",
                "shared normalized route quality J = 1 at the optimum, L*/L for a valid "
                "suboptimal route, 0 for an interpretable invalid route, None when unevaluable",
                "value in [0, 1] or null",
            ),
            Measurement(
                "metric-disagreement",
                "reference_exact_accuracy differs from scientific optimality; reported separately "
                "without changing the source metric",
                "boolean",
            ),
        ),
        acceptance={
            "reference": "exact-label accuracy against the released answer",
            "scientific": "validity, optimality and normalized quality of the represented route",
            "alternatives": "every valid shortest mask is scientifically optimal",
            "metric-disagreement": "reference and scientific outcomes are reported separately",
            "authorization": "unestablished dataset use blocks acquisition and reporting; "
            "synthetic fixtures are never reported as MazeHard results",
            "benchmark-profile": f"{BENCHMARK_IDENTITY}@{BENCHMARK_REVISION}",
        },
        required_capabilities=(
            "mask interpretation over an explicit maze topology",
            "unit-cost shortest-path optimum",
        ),
        unavailable_cases=(
            "empty or missing mask",
            "ambiguous branch, cycle or chord",
            "unauthorized source",
        ),
        access_scope="evaluator",
        required_references=required_references,
    )


@dataclass(frozen=True, slots=True)
class MazeSourceRecord:
    """One retained source record of the released benchmark.

    ``partition`` is the original released membership (``train`` or ``test``);
    ``question`` and ``answer`` are the released grid strings and ``rating`` the
    stored difficulty. Spec "Dataset preparation" requires all of them to be
    preserved for reproduction investigations.
    """

    record_id: ScientificId
    question: str
    answer: str
    rating: int
    partition: str


@dataclass(frozen=True, slots=True)
class MazeHardDataset:
    """A prepared MazeHard dataset with evaluator-side truth and provenance.

    ``dataset`` is the model-consumable artifact: its problems expose only the
    domain and topology identities, the start and goal, and the original
    partition. ``problems`` retains the interpreted mazes, ``answers`` the
    released answer strings for evaluation, and ``reference_records`` the
    evaluator-side :class:`Reference` records. ``provenance`` records benchmark
    identity, revision, per-partition counts and the conversion statement without
    any raw source bytes.

    ``reportable_as_benchmark`` is ``False`` for synthetic fixtures: spec "Source
    applicability and authorization" admits them for evaluator checks only, and
    they "shall never be reported as MazeHard results".
    """

    dataset: ProblemDataset
    evaluation: EvaluationSpecification
    problems: Mapping[ScientificId, MazeProblem]
    answers: Mapping[ScientificId, str]
    provenance: Mapping[str, object]
    reportable_as_benchmark: bool = True
    reference_records: tuple[Reference, ...] = ()

    def __post_init__(self) -> None:
        object.__setattr__(self, "problems", MappingProxyType(dict(self.problems)))
        object.__setattr__(self, "answers", MappingProxyType(dict(self.answers)))
        object.__setattr__(self, "provenance", MappingProxyType(dict(self.provenance)))
        object.__setattr__(self, "reference_records", tuple(self.reference_records))
        ids = self.dataset.problem_ids()
        if set(self.problems) != ids:
            raise MazeHardError("every dataset problem must keep its interpreted maze problem")
        if set(self.answers) != ids:
            raise MazeHardError("every dataset problem must retain its reference answer")
        if set(self.dataset.references) != ids:
            raise MazeHardError("every dataset problem must declare its reference correspondence")
        if self.reference_records:
            declared = {rid for refs in self.dataset.references.values() for rid in refs}
            if {reference.id for reference in self.reference_records} != declared:
                raise MazeHardError(
                    "reference records do not match the dataset reference correspondence"
                )
        recorded_membership = self.provenance.get("partition_membership")
        if isinstance(recorded_membership, Mapping):
            expected = {name: frozenset(members) for name, members in recorded_membership.items()}
            actual = {name: frozenset(members) for name, members in self.dataset.partitions.items()}
            if expected != actual:
                raise MazeHardError(
                    "the dataset partition membership was altered relative to the source records"
                )
        if self.provenance.get("synthetic") is True and self.reportable_as_benchmark:
            raise MazeHardError(
                "a synthetic fixture supports evaluator checks only and is never reportable as a "
                "MazeHard result"
            )
        recorded_reporting = self.provenance.get("reportable_as_benchmark")
        if (
            isinstance(recorded_reporting, bool)
            and recorded_reporting != self.reportable_as_benchmark
        ):
            raise MazeHardError("reportable_as_benchmark disagrees with the recorded provenance")


def _reference_route(problem: MazeProblem, answer: str) -> tuple[Cell, ...]:
    """Recover the ordered start-to-goal route encoded by a validated reference answer.

    ``make_problem`` already established that the answer is a valid shortest
    mask; the induced path therefore has one unused neighbour at ``s`` and at
    ``g`` and two at every interior position, which fixes the walk.
    """

    if problem.start == problem.goal:
        return (problem.start,)
    marked = _marked(parse_grid(answer))
    route: list[Cell] = [problem.start]
    previous: Cell | None = None
    current = problem.start
    while current != problem.goal:
        following = [
            cast(Cell, neighbour)
            for neighbour in problem.topology.movements(current)
            if neighbour in marked and neighbour != previous
        ]
        if len(following) != 1:
            raise MazeHardError(
                "reference answer does not encode a unique ordered route from start to goal"
            )
        previous, current = current, following[0]
        route.append(current)
    return tuple(route)


def build_mazehard_dataset(
    records: Sequence[MazeSourceRecord],
    *,
    authorization: SourceAuthorization,
    benchmark_identity: str = BENCHMARK_IDENTITY,
    benchmark_revision: str = BENCHMARK_REVISION,
    synthetic: bool = False,
) -> MazeHardDataset:
    """Assemble the prepared MazeHard dataset of spec "Information inputs and outputs".

    Each problem keeps the original partition membership, its separate reference
    answer and evaluator-side reference route; the model-visible record carries
    only the domain and topology identities, start, goal and partition
    (spec "Information availability"; "Dataset preparation"). Assembly is refused
    while source authorization is unestablished, and a synthetic authorization
    requires ``synthetic=True`` and stamps the result as non-reportable
    (spec "Source applicability and authorization").
    """

    require_authorization(authorization, synthetic=synthetic)
    if synthetic and not authorization.synthetic:
        raise MazeHardError(
            "synthetic=True requires a synthetic source authorization; a non-synthetic source "
            "cannot be reported as a synthetic fixture"
        )
    if not records:
        raise MazeHardError("a MazeHard dataset requires at least one source record")
    if not benchmark_identity or not benchmark_revision:
        raise MazeHardError("a MazeHard dataset requires an identified source revision")

    membership: dict[str, set[ScientificId]] = {}
    seen: set[ScientificId] = set()
    problems: dict[ScientificId, MazeProblem] = {}
    answers: dict[ScientificId, str] = {}
    problem_records: list[Problem] = []
    dataset_references: dict[ScientificId, tuple[ScientificId, ...]] = {}
    reference_records: list[Reference] = []
    for record in records:
        if record.record_id in seen:
            raise MazeHardError(
                f"duplicate source record identity {record.record_id}; every record must be "
                "identified distinctly (spec 'Dataset preparation')"
            )
        seen.add(record.record_id)
        if not isinstance(record.partition, str) or not record.partition.strip():
            raise MazeHardError(
                f"source record {record.record_id} declares no partition membership"
            )
        if record.partition not in SOURCE_PARTITIONS:
            raise MazeHardError(
                f"source record {record.record_id} names unknown partition "
                f"{record.partition!r}; the fixed profile declares {sorted(SOURCE_PARTITIONS)}"
            )
        try:
            problem = make_problem(record.record_id, record.question, record.answer)
            consistent = rating_correspondence(problem, record.answer, record.rating)
        except MazeHardError as error:
            raise MazeHardError(
                f"source record {record.record_id} fails conversion: {error}"
            ) from error
        if not consistent:
            raise MazeHardError(
                f"source record {record.record_id} violates rating = L* + 1: stored rating "
                f"{record.rating!r}, optimal movement count {problem.optimal_length} "
                "(spec 'Difficulty interpretation')"
            )

        membership.setdefault(record.partition, set()).add(record.record_id)
        problems[record.record_id] = problem
        answers[record.record_id] = record.answer
        problem_records.append(
            Problem(
                id=record.record_id,
                formulation=FORMULATION,
                context={
                    "position-domain": problem.domain.id,
                    "topology": problem.topology.id,
                },
                initial_conditions={
                    "start": problem.start,
                    "goal": problem.goal,
                    "partition": record.partition,
                    "movement_cost": 1,
                },
                objective="minimum movement count under spatial validity and optimality",
                constraints=(
                    "four-neighbour orthogonal movement",
                    "unit movement cost",
                    "non-periodic boundaries",
                    "complete-route path-mask answer",
                    "reference route: evaluator-side, not an input",
                ),
            )
        )
        reference = Reference(
            id=ScientificId.create(IdKind.REFERENCE),
            subject_id=record.record_id,
            role=ReferenceRole.BENCHMARK_LABEL,
            payload=_reference_route(problem, record.answer),
            applicability={
                "kind": "complete-route",
                "ordering": "start-to-goal",
                "movement_cost": 1,
                "optimum_length": problem.optimal_length,
                "benchmark_identity": benchmark_identity,
                "benchmark_revision": benchmark_revision,
            },
            provenance=(
                f"{benchmark_identity}@{benchmark_revision} released answer via "
                "character-to-token conversion"
            ),
            permissions=("evaluator",),
        )
        reference_records.append(reference)
        dataset_references[record.record_id] = (reference.id,)

    partitions = {name: frozenset(ids) for name, ids in membership.items()}
    dataset = ProblemDataset(
        id=ScientificId.create(IdKind.DATASET),
        formulation=FORMULATION,
        problems=tuple(problem_records),
        references=dataset_references,
        partitions=partitions,
    )
    if {name: frozenset(ids) for name, ids in dataset.partitions.items()} != partitions:
        raise MazeHardError(
            "dataset partition membership was altered relative to the source records"
        )

    provenance: dict[str, object] = {
        "benchmark_identity": benchmark_identity,
        "benchmark_revision": benchmark_revision,
        "partition_record_counts": {name: len(ids) for name, ids in membership.items()},
        "partition_membership": partitions,
        "conversion": {
            "source_characters": dict(SOURCE_CHARACTERS),
            "reference_tokens": dict(REFERENCE_TOKENS),
            "augmentation": "none",
            "problem_identity": "lossless character-to-token conversion; walls, start and goal "
            "unchanged (spec 'Dataset preparation')",
            "partition_membership": "original released membership preserved",
        },
        "synthetic": synthetic,
        "reportable_as_benchmark": not synthetic,
    }
    return MazeHardDataset(
        dataset=dataset,
        evaluation=make_evaluation_specification(
            required_references=tuple(reference.id for reference in reference_records)
        ),
        problems=problems,
        answers=answers,
        provenance=provenance,
        reportable_as_benchmark=not synthetic,
        reference_records=tuple(reference_records),
    )
