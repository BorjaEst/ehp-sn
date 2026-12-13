"""Specification-based tests for the MazeHard task profile (``tasks.mazehard``).

Fixtures are synthetic: ``docs/specs/tasks/mazehard.md`` "Source applicability
and authorization" permits source-independent fixtures for evaluator checks and
forbids reporting them as MazeHard results.
"""

from __future__ import annotations

import itertools
from dataclasses import replace

import pytest

from ehp_research.tasks.mazehard import (
    BENCHMARK_IDENTITY,
    BENCHMARK_REVISION,
    GRID_SIZE,
    REFERENCE_TOKENS,
    SOURCE_CHARACTERS,
    MaskDisposition,
    MazeHardDataset,
    MazeHardError,
    MazeProblem,
    MazeSourceRecord,
    SourceAuthorization,
    build_mazehard_dataset,
    dual_evaluate,
    interpret_mask,
    make_evaluation_specification,
    make_problem,
    mask_positions,
    mask_route_length,
    parse_grid,
    rating_correspondence,
    reference_exact_accuracy,
    require_authorization,
)
from ehp_sn.contracts.identity import IdKind, ScientificId
from ehp_sn.task.contracts import ReferenceRole

Cell = tuple[int, int]

# Open 5x5: (0, 0) start, (4, 4) goal, many shortest routes.
OPEN = ("S    ", "     ", "     ", "     ", "    G")
# Reference shortest route: row 0 then column 4.
OPEN_REFERENCE = ("Soooo", "    o", "    o", "    o", "    G")
# Alternative shortest route: column 0 then row 4 (equal length, different cells).
OPEN_ALTERNATIVE = {(0, 1), (0, 2), (0, 3), (0, 4), (1, 4), (2, 4), (3, 4)}
OPEN_REFERENCE_INTERIOR = {(1, 0), (2, 0), (3, 0), (4, 0), (4, 1), (4, 2), (4, 3)}

# Walled 5x5: Manhattan optimum 5 from (0, 0) to (3, 2); a chordless detour of 7.
WALLED = ("S    ", " ### ", "   G ", "     ", "     ")
WALLED_REFERENCE = ("S    ", "o### ", "oooG ", "     ", "     ")
WALLED_REFERENCE_INTERIOR = {(0, 1), (0, 2), (1, 2), (2, 2)}
WALLED_DETOUR = {(0, 1), (0, 2), (0, 3), (1, 3), (2, 3), (3, 3)}


def _pad(rows: tuple[str, ...]) -> str:
    """Pad a small rectangular grid with walls to the required 30x30 shape."""
    width = len(rows[0])
    padded = [row + "#" * (GRID_SIZE - width) for row in rows]
    padded += ["#" * GRID_SIZE] * (GRID_SIZE - len(rows))
    return "\n".join(padded)


def _question(rows: tuple[str, ...]) -> str:
    return _pad(rows)


def _tokens(rows: tuple[str, ...], interior: set[Cell] | None = None) -> dict[Cell, int]:
    grid = parse_grid(_pad(rows))
    tokens = {
        (x, y): REFERENCE_TOKENS[character]
        for y, row in enumerate(grid)
        for x, character in enumerate(row)
    }
    for position in interior or set():
        tokens[position] = REFERENCE_TOKENS["o"]
    return tokens


def _problem() -> MazeProblem:
    return make_problem(
        ScientificId.create(IdKind.PROBLEM),
        _question(OPEN),
        _pad(OPEN_REFERENCE),
    )


def _walled_problem() -> MazeProblem:
    return make_problem(
        ScientificId.create(IdKind.PROBLEM),
        _question(WALLED),
        _pad(WALLED_REFERENCE),
    )


# --- conversion tables and grid parsing -------------------------------------


def test_conversion_tables_are_explicit() -> None:
    assert SOURCE_CHARACTERS == {
        "#": "wall",
        " ": "traversable",
        "S": "start",
        "G": "goal",
        "o": "path",
    }
    assert REFERENCE_TOKENS == {"#": 1, " ": 2, "S": 3, "G": 4, "o": 5}
    assert BENCHMARK_IDENTITY == "sapientinc/maze-30x30-hard-1k"
    assert BENCHMARK_REVISION == "549754de3d67eebe57b6b22c7d226b9412d55b07"


def test_parse_grid_accepts_30x30() -> None:
    grid = parse_grid(_question(OPEN))
    assert len(grid) == GRID_SIZE
    assert all(len(row) == GRID_SIZE for row in grid)
    assert grid[0][:5] == ("S", " ", " ", " ", " ")
    assert grid[0][5] == "#"


def test_parse_grid_accepts_a_contiguous_row_major_record() -> None:
    text = _question(OPEN).replace("\n", "")
    grid = parse_grid(text)
    assert grid[0][0] == "S"
    assert grid[29][29] == "#"


@pytest.mark.parametrize(
    "text",
    [
        "\n".join(["#" * GRID_SIZE] * 29),
        "\n".join(["#" * 29] * GRID_SIZE),
        _question(OPEN).replace("\n", "") + "#",
    ],
    ids=["29-rows", "29-columns", "901-chars-one-row"],
)
def test_parse_grid_rejects_wrong_dimensions(text: str) -> None:
    with pytest.raises(MazeHardError):
        parse_grid(text)


def test_parse_grid_rejects_unknown_character() -> None:
    text = _question(OPEN).replace("S", "X")
    with pytest.raises(MazeHardError, match="unknown grid character"):
        parse_grid(text)


# --- problem construction ---------------------------------------------------


def test_make_problem_extracts_unique_endpoints_and_lengths() -> None:
    problem = _problem()
    assert problem.start == (0, 0)
    assert problem.goal == (4, 4)
    assert problem.optimal_length == 8
    assert problem.reference_path_length == 8
    assert problem.topology.positions == frozenset((x, y) for y in range(5) for x in range(5))
    assert problem.domain.positions == problem.topology.positions


@pytest.mark.parametrize(
    "rows",
    [
        ("     ", "     ", "     ", "     ", "    G"),
        ("S   S", "     ", "     ", "     ", "    G"),
        ("S    ", "     ", "     ", "     ", "G   G"),
    ],
    ids=["no-start", "two-starts", "two-goals"],
)
def test_make_problem_rejects_endpoint_count(rows: tuple[str, ...]) -> None:
    answer = _pad(tuple(row.replace("G", " ") for row in rows))
    with pytest.raises(MazeHardError, match="exactly one"):
        make_problem(ScientificId.create(IdKind.PROBLEM), _pad(rows), answer)


def test_make_problem_rejects_answer_changing_a_wall() -> None:
    answer = _pad(("S    ", "  ## ", "oooG ", "     ", "     "))
    with pytest.raises(MazeHardError, match="answer changes"):
        make_problem(ScientificId.create(IdKind.PROBLEM), _question(WALLED), answer)


@pytest.mark.parametrize(
    "reference",
    [
        ("o    ", "o### ", "oooG ", "     ", "     "),
        ("S    ", "o### ", "ooo  ", "     ", "     "),
    ],
    ids=["start-changed", "goal-changed"],
)
def test_make_problem_rejects_answer_changing_an_endpoint(reference: tuple[str, ...]) -> None:
    with pytest.raises(MazeHardError, match="answer changes"):
        make_problem(
            ScientificId.create(IdKind.PROBLEM),
            _question(WALLED),
            _pad(reference),
        )


def test_make_problem_rejects_answer_only_marker_in_question() -> None:
    question = _pad(("S    ", "o    ", "     ", "     ", "    G"))
    with pytest.raises(MazeHardError, match="answer-only"):
        make_problem(ScientificId.create(IdKind.PROBLEM), question, _pad(OPEN_REFERENCE))


def test_make_problem_requires_a_problem_identity() -> None:
    with pytest.raises(MazeHardError, match="problem identity"):
        make_problem(
            ScientificId.create(IdKind.DATASET),
            _question(OPEN),
            _pad(OPEN_REFERENCE),
        )


# --- mask classification ----------------------------------------------------


def test_mask_positions_includes_endpoints_and_interior() -> None:
    reference = _tokens(OPEN, OPEN_REFERENCE_INTERIOR)
    assert mask_positions(reference) == frozenset({(0, 0), (4, 4), *OPEN_REFERENCE_INTERIOR})
    assert mask_positions({(0, 0): 3, (1, 1): 1, (2, 2): 2, (3, 3): 0}) == frozenset({(0, 0)})


def test_reference_mask_is_valid_optimal() -> None:
    problem = _problem()
    reference = mask_positions(_tokens(OPEN, OPEN_REFERENCE_INTERIOR))
    assert interpret_mask(reference, problem) is MaskDisposition.VALID_OPTIMAL
    assert mask_route_length(reference, problem) == 8


def test_alternative_shortest_mask_is_valid_optimal() -> None:
    problem = _problem()
    alternative = mask_positions(_tokens(OPEN, OPEN_ALTERNATIVE))
    assert interpret_mask(alternative, problem) is MaskDisposition.VALID_OPTIMAL
    assert mask_route_length(alternative, problem) == problem.optimal_length


def test_longer_valid_mask_is_suboptimal() -> None:
    problem = _walled_problem()
    assert problem.optimal_length == 5
    detour = mask_positions(_tokens(WALLED, WALLED_DETOUR))
    assert interpret_mask(detour, problem) is MaskDisposition.VALID_SUBOPTIMAL
    assert mask_route_length(detour, problem) == 7


@pytest.mark.parametrize(
    "interior",
    [
        OPEN_REFERENCE_INTERIOR | {(2, 1)},
        OPEN_REFERENCE_INTERIOR | {(3, 1)},
        {(1, 0), (0, 1), (1, 1), (2, 1), (2, 2), (3, 2), (3, 3), (4, 3)},
    ],
    ids=["branch", "chord", "cycle"],
)
def test_branch_cycle_and_chord_are_unevaluable(interior: set[Cell]) -> None:
    problem = _problem()
    mask = mask_positions(_tokens(OPEN, interior))
    assert interpret_mask(mask, problem) is MaskDisposition.UNEVALUABLE
    assert mask_route_length(mask, problem) is None


def test_marked_wall_is_invalid() -> None:
    problem = _walled_problem()
    reference = mask_positions(_tokens(WALLED, WALLED_REFERENCE_INTERIOR))
    assert interpret_mask(reference | {(1, 1)}, problem) is MaskDisposition.INVALID


@pytest.mark.parametrize(
    "position", [(29, 29), (-1, 0), (0, 30)], ids=["padding", "negative", "beyond"]
)
def test_out_of_domain_marking_is_invalid(position: Cell) -> None:
    problem = _problem()
    reference = mask_positions(_tokens(OPEN, OPEN_REFERENCE_INTERIOR))
    mask = reference | {position}
    assert interpret_mask(mask, problem) is MaskDisposition.INVALID
    assert mask_route_length(mask, problem) is None


def test_disconnected_extraneous_marking_is_invalid() -> None:
    problem = _problem()
    mask = mask_positions(_tokens(OPEN, OPEN_REFERENCE_INTERIOR | {(2, 2)}))
    assert interpret_mask(mask, problem) is MaskDisposition.INVALID


def test_missing_endpoint_is_invalid() -> None:
    problem = _problem()
    mask = frozenset({(0, 0), *OPEN_REFERENCE_INTERIOR})
    assert interpret_mask(mask, problem) is MaskDisposition.INVALID


def test_empty_mask_is_unevaluable() -> None:
    problem = _problem()
    assert interpret_mask(frozenset(), problem) is MaskDisposition.UNEVALUABLE
    assert mask_route_length(frozenset(), problem) is None


def test_zero_movement_problem_accepts_only_the_single_position() -> None:
    collapsed = replace(_problem(), goal=(0, 0), optimal_length=0, reference_path_length=0)
    assert interpret_mask({(0, 0)}, collapsed) is MaskDisposition.VALID_OPTIMAL
    assert mask_route_length({(0, 0)}, collapsed) == 0
    assert interpret_mask({(0, 0), (0, 1)}, collapsed) is MaskDisposition.UNEVALUABLE


# --- reference metric and dual evaluation -----------------------------------


def test_reference_exact_accuracy_requires_every_position() -> None:
    answer = _pad(OPEN_REFERENCE)
    assert reference_exact_accuracy(_tokens(OPEN, OPEN_ALTERNATIVE), answer) is False
    assert reference_exact_accuracy(_tokens(OPEN, OPEN_REFERENCE_INTERIOR), answer) is True
    tokens = _tokens(OPEN, OPEN_REFERENCE_INTERIOR)
    tokens[(30, 30)] = REFERENCE_TOKENS["o"]
    assert reference_exact_accuracy(tokens, answer) is True
    tokens[(5, 5)] = REFERENCE_TOKENS["o"]
    assert reference_exact_accuracy(tokens, answer) is False


def test_dual_evaluate_reference_shortest_route() -> None:
    problem = _problem()
    record = dual_evaluate(_tokens(OPEN, OPEN_REFERENCE_INTERIOR), problem, _pad(OPEN_REFERENCE))
    assert record["mask_disposition"] is MaskDisposition.VALID_OPTIMAL
    assert record["scientifically_valid"] is True
    assert record["scientifically_optimal"] is True
    assert record["scientific_quality"] == 1.0
    assert record["reference_exact_accuracy"] is True
    assert record["metric_disagreement"] is False


def test_dual_evaluate_alternative_shortest_route_reports_disagreement() -> None:
    problem = _problem()
    record = dual_evaluate(_tokens(OPEN, OPEN_ALTERNATIVE), problem, _pad(OPEN_REFERENCE))
    assert record["mask_disposition"] is MaskDisposition.VALID_OPTIMAL
    assert record["scientifically_valid"] is True
    assert record["scientifically_optimal"] is True
    assert record["scientific_quality"] == 1.0
    assert record["reference_exact_accuracy"] is False
    assert record["metric_disagreement"] is True


def test_dual_evaluate_valid_longer_route_uses_normalized_quality() -> None:
    problem = _walled_problem()
    record = dual_evaluate(_tokens(WALLED, WALLED_DETOUR), problem, _pad(WALLED_REFERENCE))
    assert record["mask_disposition"] is MaskDisposition.VALID_SUBOPTIMAL
    assert record["scientifically_valid"] is True
    assert record["scientifically_optimal"] is False
    assert record["scientific_quality"] == pytest.approx(5 / 7)
    assert record["reference_exact_accuracy"] is False
    # ``mazehard.md`` "Evaluation" table: a valid longer route scores 0 on the
    # reference metric and 0 on scientific optimality, so the two assessments
    # agree that it is not optimal — the disagreement class is reserved for an
    # alternative route that is scientifically optimal yet rejected by the
    # reference-label metric.
    assert record["metric_disagreement"] is False


def test_dual_evaluate_invalid_shortcut_scores_zero() -> None:
    problem = _walled_problem()
    tokens = _tokens(WALLED)
    for position in ((1, 1), (2, 1)):
        tokens[position] = REFERENCE_TOKENS["o"]
    record = dual_evaluate(tokens, problem, _pad(WALLED_REFERENCE))
    assert record["mask_disposition"] is MaskDisposition.INVALID
    assert record["scientifically_valid"] is False
    assert record["scientifically_optimal"] is False
    assert record["scientific_quality"] == 0.0
    assert record["reference_exact_accuracy"] is False
    assert record["metric_disagreement"] is False


def test_dual_evaluate_unevaluable_mask_has_no_quality_score() -> None:
    problem = _problem()
    record = dual_evaluate(
        _tokens(OPEN, OPEN_REFERENCE_INTERIOR | {(2, 1)}),
        problem,
        _pad(OPEN_REFERENCE),
    )
    assert record["mask_disposition"] is MaskDisposition.UNEVALUABLE
    assert record["scientifically_valid"] is False
    assert record["scientifically_optimal"] is False
    assert record["scientific_quality"] is None
    assert record["reference_exact_accuracy"] is False
    assert record["metric_disagreement"] is False


# --- difficulty correspondence ----------------------------------------------


def test_rating_correspondence_on_consistent_record() -> None:
    problem = _problem()
    answer = _pad(OPEN_REFERENCE)
    assert rating_correspondence(problem, answer, problem.optimal_length + 1) is True
    assert rating_correspondence(problem, answer, problem.optimal_length) is False
    assert rating_correspondence(problem, answer, problem.optimal_length + 2) is False


def test_rating_correspondence_detects_a_mismatched_answer() -> None:
    problem = _walled_problem()
    detour_answer = _pad(("S    ", "o### ", "   G ", "oooo ", "     "))
    assert problem.reference_path_length == 5
    assert rating_correspondence(problem, detour_answer, 6) is False


# --- authorization gate -----------------------------------------------------


def test_require_authorization_blocks_unauthorized_source() -> None:
    with pytest.raises(MazeHardError, match="authorization"):
        require_authorization(SourceAuthorization(authorized=False, evidence="no license"))
    require_authorization(SourceAuthorization(authorized=False), synthetic=True)
    require_authorization(SourceAuthorization(authorized=True, evidence="grant-1"))


# --- evaluation specification -----------------------------------------------


def test_evaluation_specification_declares_both_measurement_families() -> None:
    specification = make_evaluation_specification()
    names = {measurement.name for measurement in specification.measurements}
    assert {
        "reference-exact-accuracy",
        "scientifically-valid",
        "scientifically-optimal",
        "normalized-quality",
        "mask-disposition",
    } <= names
    assert specification.access_scope == "evaluator"
    assert "reference" in specification.acceptance
    assert specification.acceptance["metric-disagreement"]


def test_start_equals_goal_disconnected_extra_is_invalid_not_unevaluable() -> None:
    """A disconnected extraneous marking stays invalid in the zero-movement case."""
    collapsed = replace(_problem(), goal=(0, 0), optimal_length=0, reference_path_length=0)
    far = max(
        collapsed.topology.positions,
        key=lambda cell: abs(cell[0] - 0) + abs(cell[1] - 0),
    )
    assert interpret_mask({(0, 0), far}, collapsed) is MaskDisposition.INVALID


# --- dataset assembly -------------------------------------------------------

TRAIN_GRANT = SourceAuthorization(authorized=True, evidence="grant-train")
SYNTHETIC_GRANT = SourceAuthorization(authorized=True, evidence="synthetic fixture", synthetic=True)
# Walled detour answer: a valid but longer reference, rejected by the initial profile.
WALLED_DETOUR_ANSWER = ("S    ", "o### ", "o  G ", "oooo ", "     ")


def _record(
    *,
    partition: str = "train",
    rows: tuple[str, ...] = OPEN,
    reference: tuple[str, ...] = OPEN_REFERENCE,
    rating: int = 9,
    record_id: ScientificId | None = None,
) -> MazeSourceRecord:
    return MazeSourceRecord(
        record_id=record_id or ScientificId.create(IdKind.PROBLEM),
        question=_pad(rows),
        answer=_pad(reference),
        rating=rating,
        partition=partition,
    )


def _build(
    records: list[MazeSourceRecord],
    authorization: SourceAuthorization = TRAIN_GRANT,
    **settings: bool,
) -> MazeHardDataset:
    return build_mazehard_dataset(records, authorization=authorization, **settings)


def test_build_dataset_preserves_partition_membership() -> None:
    train_a = _record(partition="train")
    train_b = _record(partition="train", rows=WALLED, reference=WALLED_REFERENCE, rating=6)
    test_c = _record(partition="test")
    corpus = _build([train_a, train_b, test_c])
    assert corpus.dataset.formulation == "tasks.mazehard"
    assert corpus.dataset.partitions == {
        "train": frozenset({train_a.record_id, train_b.record_id}),
        "test": frozenset({test_c.record_id}),
    }
    assert corpus.dataset.problem_ids() == frozenset(
        {train_a.record_id, train_b.record_id, test_c.record_id}
    )


def test_build_dataset_rejects_altered_partition_membership() -> None:
    train = _record(partition="train")
    test_ = _record(partition="test")
    corpus = _build([train, test_])
    altered = replace(
        corpus.dataset,
        partitions={
            "train": frozenset(),
            "test": frozenset({train.record_id, test_.record_id}),
        },
    )
    with pytest.raises(MazeHardError, match="partition"):
        replace(corpus, dataset=altered)


@pytest.mark.parametrize("partition", ["", "validation"], ids=["missing", "unknown"])
def test_build_dataset_rejects_unknown_or_missing_partition(partition: str) -> None:
    with pytest.raises(MazeHardError, match="partition"):
        _build([_record(partition=partition)])


def test_reference_answers_are_evaluator_side_and_absent_from_problems() -> None:
    record = _record()
    corpus = _build([record])
    answer = _pad(OPEN_REFERENCE)
    assert corpus.answers[record.record_id] == answer
    problem = corpus.problems[record.record_id]
    (problem_record,) = [item for item in corpus.dataset.problems if item.id == record.record_id]
    (reference_id,) = corpus.dataset.references[record.record_id]
    (reference,) = [item for item in corpus.reference_records if item.id == reference_id]
    assert reference.role is ReferenceRole.BENCHMARK_LABEL
    assert reference.subject_id == record.record_id
    assert reference.permissions == ("evaluator",)
    assert reference.provenance.startswith(BENCHMARK_IDENTITY)
    assert reference.payload[0] == problem.start
    assert reference.payload[-1] == problem.goal

    conditions = dict(problem_record.initial_conditions)
    values = list(conditions.values())
    assert answer not in repr(conditions)
    assert "o" not in values
    assert 9 not in values
    for position in OPEN_REFERENCE_INTERIOR:
        assert position not in values
    context_values = set(problem_record.context.values())
    assert reference_id not in context_values
    assert answer not in repr(problem_record.context)


def test_provenance_records_identity_revision_counts_and_conversion() -> None:
    train = _record(partition="train")
    test_ = _record(partition="test", rows=WALLED, reference=WALLED_REFERENCE, rating=6)
    corpus = _build([train, test_])
    provenance = corpus.provenance
    assert provenance["benchmark_identity"] == BENCHMARK_IDENTITY
    assert provenance["benchmark_revision"] == BENCHMARK_REVISION
    assert provenance["partition_record_counts"] == {"train": 1, "test": 1}
    conversion = provenance["conversion"]
    assert conversion["source_characters"] == SOURCE_CHARACTERS
    assert conversion["reference_tokens"] == REFERENCE_TOKENS
    assert conversion["augmentation"] == "none"
    assert "original" in conversion["partition_membership"]
    rendered = repr(dict(provenance))
    assert train.question not in rendered
    assert test_.answer not in rendered


def test_unestablished_authorization_blocks_dataset_assembly() -> None:
    blocked = SourceAuthorization(authorized=False, evidence="no license")
    with pytest.raises(MazeHardError, match="authorization"):
        _build([_record()], authorization=blocked)


def test_synthetic_fixtures_require_synthetic_authorization_and_are_never_reportable() -> None:
    with pytest.raises(MazeHardError, match="synthetic"):
        _build([_record()], synthetic=True)
    with pytest.raises(MazeHardError, match="synthetic"):
        _build([_record()], authorization=SYNTHETIC_GRANT)
    corpus = _build([_record()], authorization=SYNTHETIC_GRANT, synthetic=True)
    assert corpus.provenance["synthetic"] is True
    assert corpus.provenance["reportable_as_benchmark"] is False
    assert corpus.reportable_as_benchmark is False
    with pytest.raises(MazeHardError, match="reportable"):
        replace(corpus, reportable_as_benchmark=True)
    authorized = _build([_record()])
    assert authorized.provenance["synthetic"] is False
    assert authorized.reportable_as_benchmark is True


def test_build_dataset_rejects_nonshortest_reference_naming_the_record() -> None:
    record = _record(rows=WALLED, reference=WALLED_DETOUR_ANSWER, rating=6)
    with pytest.raises(MazeHardError) as failure:
        _build([record])
    assert str(record.record_id) in str(failure.value)
    assert "shortest" in str(failure.value)


def test_build_dataset_rejects_unmatched_rating_naming_the_record() -> None:
    record = _record(rating=10)
    with pytest.raises(MazeHardError) as failure:
        _build([record])
    assert str(record.record_id) in str(failure.value)
    assert "rating" in str(failure.value)


def test_build_dataset_rejects_empty_and_duplicate_records() -> None:
    with pytest.raises(MazeHardError, match="at least one"):
        _build([])
    record = _record()
    with pytest.raises(MazeHardError) as failure:
        _build([record, record])
    assert str(record.record_id) in str(failure.value)


def test_every_declared_measurement_name_is_present_in_the_dual_record() -> None:
    problem = _problem()
    record = dual_evaluate(_tokens(OPEN, OPEN_REFERENCE_INTERIOR), problem, _pad(OPEN_REFERENCE))
    declared = {measurement.name for measurement in make_evaluation_specification().measurements}
    assert declared <= set(record), sorted(declared - set(record))


def test_ring_cycle_with_endpoints_of_degree_two_is_unevaluable() -> None:
    """A connected cycle containing both endpoints violates deg(s) = deg(g) = 1.

    Every interior cell has degree two, so only the endpoint degree conditions
    distinguish this mask from a single simple path.
    """
    problem = _problem()
    ring = (
        [(x, 0) for x in range(5)]
        + [(4, y) for y in range(1, 5)]
        + [(x, 4) for x in range(3, -1, -1)]
        + [(0, y) for y in range(3, 0, -1)]
    )
    ring = [ring[0]] + [cell for previous, cell in itertools.pairwise(ring) if cell != previous]
    mask = set(ring)
    assert problem.start in mask and problem.goal in mask
    assert interpret_mask(mask, problem) is MaskDisposition.UNEVALUABLE


def test_omitting_the_start_endpoint_is_invalid() -> None:
    problem = _problem()
    reference = mask_positions(_tokens(OPEN, OPEN_REFERENCE_INTERIOR))
    assert interpret_mask(reference - {problem.start}, problem) is MaskDisposition.INVALID
