from __future__ import annotations

from ehp_sn.contracts.identity import IdKind, ScientificId
from ehp_sn.task.contracts import (
    AcquisitionQueryCorrespondence,
    AnswerKind,
    EvaluationSpecification,
    Measurement,
    Problem,
    ProblemDataset,
    QueryEntitlement,
    Reference,
    ReferenceRole,
    Solution,
)


def _problem() -> Problem:
    return Problem(
        id=ScientificId.create(IdKind.PROBLEM),
        formulation="tasks.routebind",
        context={"topology": ScientificId.create(IdKind.TOPOLOGY)},
        initial_conditions={"start": (0, 0)},
        objective="complete semantic route",
    )


def test_problem_requires_formulation_context_and_objective() -> None:
    assert _problem().validate().ok
    broken = Problem(
        id=ScientificId.create(IdKind.PROBLEM),
        formulation="",
        context={},
        initial_conditions={"start": (0, 0)},
        objective="",
    )
    assert not broken.validate().ok


def test_problem_dataset_rejects_reference_to_unknown_problem_and_partition_non_members() -> None:
    problem = _problem()
    dataset = ProblemDataset(
        id=ScientificId.create(IdKind.DATASET),
        formulation="tasks.routebind",
        problems=(problem,),
        partitions={"test": frozenset({problem.id})},
    )
    assert dataset.validate().ok
    bad_reference = ProblemDataset(
        id=ScientificId.create(IdKind.DATASET),
        formulation="tasks.routebind",
        problems=(problem,),
        references={ScientificId.create(IdKind.PROBLEM): (ScientificId.create(IdKind.REFERENCE),)},
    )
    assert not bad_reference.validate().ok
    bad_partition = ProblemDataset(
        id=ScientificId.create(IdKind.DATASET),
        formulation="tasks.routebind",
        problems=(problem,),
        partitions={"test": frozenset({ScientificId.create(IdKind.PROBLEM)})},
    )
    assert not bad_partition.validate().ok


def test_marked_cells_are_unevaluable_without_task_path_interpretation() -> None:
    solution = Solution(
        id=ScientificId.create(IdKind.SOLUTION),
        problem_id=ScientificId.create(IdKind.PROBLEM),
        answer={(0, 0), (1, 0)},
        kind=AnswerKind.MARKED_CELLS,
    )
    assert not solution.validate().ok


def test_evaluation_reference_cannot_be_a_model_input() -> None:
    reference = Reference(
        id=ScientificId.create(IdKind.REFERENCE),
        subject_id=ScientificId.create(IdKind.PROBLEM),
        role=ReferenceRole.EVALUATION,
        payload=("route",),
        permissions=("model",),
    )
    assert not reference.validate().ok


def test_evaluation_specification_requires_measurements_and_hides_truth() -> None:
    evaluation = EvaluationSpecification(
        id=ScientificId.create(IdKind.EVALUATION),
        task="tasks.arena",
        measurements=(Measurement("correctness", "categorical equality", "category"),),
        acceptance={"categorical-equality": True},
    )
    assert evaluation.validate().ok
    exposed = EvaluationSpecification(
        id=ScientificId.create(IdKind.EVALUATION),
        task="tasks.arena",
        measurements=(Measurement("correctness", "categorical equality", "category"),),
        acceptance={"categorical-equality": True},
        access_scope="model",
    )
    assert not exposed.validate().ok


def test_acquisition_query_rejects_endpoint_truth_and_environment_access() -> None:
    correspondence = AcquisitionQueryCorrespondence(
        id=ScientificId.create(IdKind.CORRESPONDENCE),
        acquisition_dataset_id=ScientificId.create(IdKind.DATASET),
        acquisition_episode_id=ScientificId.create(IdKind.EPISODE),
        endpoint={"position": (0, 0)},
        query_entitlements=(
            QueryEntitlement(
                problem_id=ScientificId.create(IdKind.PROBLEM),
                permitted_retained_knowledge="read-only bank",
                access_permissions=("endpoint-truth",),
            ),
        ),
        retained_knowledge_condition="preserve acquired bank",
    )
    assert not correspondence.validate().ok
