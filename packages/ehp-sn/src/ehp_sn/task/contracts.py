"""Problem, problem-dataset, solution, reference, evaluation and acquisition-query contracts."""

from __future__ import annotations

from collections.abc import Hashable, Mapping
from dataclasses import dataclass, field
from enum import StrEnum
from types import MappingProxyType
from typing import Any

from ..contracts.conformance import Assessment, invalid, valid
from ..contracts.identity import IdKind, ScientificId

PROBLEM_DEFINITION = "contracts.task.problem"
PROBLEM_DATASET_DEFINITION = "contracts.task.problem-dataset"
SOLUTION_DEFINITION = "contracts.task.solution"
REFERENCE_DEFINITION = "contracts.task.reference"
EVALUATION_DEFINITION = "contracts.task.evaluation"
ACQUISITION_QUERY_DEFINITION = "contracts.task.acquisition-query"


class ReferenceRole(StrEnum):
    SUPERVISION = "supervision"
    EVALUATION = "evaluation"
    OPTIMUM = "optimum"
    BENCHMARK_LABEL = "benchmark-label"
    ACQUISITION_CONTEXT = "acquisition-context"


@dataclass(frozen=True, slots=True)
class Problem:
    """An identified scientific problem under an exact task formulation."""

    id: ScientificId
    formulation: str
    context: Mapping[str, ScientificId]
    initial_conditions: Mapping[str, Any]
    objective: str
    constraints: tuple[str, ...] = ()
    permitted_views: tuple[str, ...] = ("model",)

    def __post_init__(self) -> None:
        object.__setattr__(self, "context", MappingProxyType(dict(self.context)))
        object.__setattr__(
            self, "initial_conditions", MappingProxyType(dict(self.initial_conditions))
        )
        object.__setattr__(self, "constraints", tuple(self.constraints))
        object.__setattr__(self, "permitted_views", tuple(self.permitted_views))

    def validate(self) -> Assessment:
        clauses = (
            "formulation",
            "scientific-context",
            "initial-conditions",
            "objective",
            "permitted-views",
        )
        reasons: list[str] = []
        if not self.formulation:
            reasons.append("missing task formulation reference")
        if not self.context:
            reasons.append("missing scientific resource context")
        if not self.objective:
            reasons.append("missing objective")
        if reasons:
            return invalid(str(self.id), PROBLEM_DEFINITION, clauses, *reasons)
        return valid(str(self.id), PROBLEM_DEFINITION, clauses)


@dataclass(frozen=True, slots=True)
class ProblemDataset:
    """An identified collection of problems with references and declared partitions."""

    id: ScientificId
    formulation: str
    problems: tuple[Problem, ...]
    references: Mapping[ScientificId, tuple[ScientificId, ...]] = field(default_factory=dict)
    partitions: Mapping[str, frozenset[ScientificId]] = field(default_factory=dict)
    context: Mapping[str, ScientificId] = field(default_factory=dict)

    def __post_init__(self) -> None:
        object.__setattr__(self, "problems", tuple(self.problems))
        object.__setattr__(
            self,
            "references",
            MappingProxyType({key: tuple(value) for key, value in self.references.items()}),
        )
        object.__setattr__(
            self,
            "partitions",
            MappingProxyType({key: frozenset(value) for key, value in self.partitions.items()}),
        )
        object.__setattr__(self, "context", MappingProxyType(dict(self.context)))

    def problem_ids(self) -> frozenset[ScientificId]:
        return frozenset(problem.id for problem in self.problems)

    def validate(self) -> Assessment:
        clauses = (
            "dataset-identity",
            "problem-membership",
            "reference-correspondence",
            "partition-membership",
        )
        reasons: list[str] = []
        ids = self.problem_ids()
        if len(ids) != len(self.problems):
            reasons.append("duplicate problem identities within the dataset")
        for problem_id in self.references:
            if problem_id not in ids:
                reasons.append(f"reference correspondence names an unknown problem: {problem_id}")
                break
        grouped: set[ScientificId] = set()
        for partition, members in self.partitions.items():
            unknown = members - ids
            if unknown:
                reasons.append(f"partition {partition!r} contains non-members: {len(unknown)}")
                break
            overlap = grouped & members
            if overlap:
                # Overlapping partitions may be declared deliberately; record rather than forbid.
                pass
            grouped |= members
        if reasons:
            return invalid(str(self.id), PROBLEM_DATASET_DEFINITION, clauses, *reasons)
        return valid(str(self.id), PROBLEM_DATASET_DEFINITION, clauses)


class AnswerKind(StrEnum):
    CATEGORICAL = "categorical"
    POSITIONS = "positions"
    MOVEMENTS = "movements"
    MARKED_CELLS = "marked-cells"


@dataclass(frozen=True, slots=True)
class Solution:
    """A submitted answer linked to a problem; representation does not guarantee validity."""

    id: ScientificId
    problem_id: ScientificId
    answer: Any
    kind: AnswerKind
    interpretation: Mapping[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        object.__setattr__(self, "interpretation", MappingProxyType(dict(self.interpretation)))

    def validate(self) -> Assessment:
        clauses = ("problem-reference", "answer-interpretation", "answer-form")
        reasons: list[str] = []
        if self.problem_id.kind is not IdKind.PROBLEM:
            reasons.append("solution problem reference is not a problem identity")
        if self.kind is AnswerKind.CATEGORICAL and not isinstance(self.answer, str):
            reasons.append("categorical solution must carry a category label")
        if self.kind in (AnswerKind.POSITIONS, AnswerKind.MOVEMENTS):
            try:
                sequence = tuple(self.answer)
            except TypeError:
                reasons.append("route solution answer must be an interpretable sequence")
                sequence = ()
            if any(not isinstance(item, Hashable) for item in sequence):
                reasons.append("route solution contains unhashable positions")
        if self.kind is AnswerKind.MARKED_CELLS:
            reasons.append(
                "marked-cell answers require task-owned path interpretation before route assessment"
            )
        if reasons:
            return invalid(str(self.id), SOLUTION_DEFINITION, clauses, *reasons)
        return valid(str(self.id), SOLUTION_DEFINITION, clauses)


@dataclass(frozen=True, slots=True)
class Reference:
    """Identified information linked to a subject with a declared role and permissions."""

    id: ScientificId
    subject_id: ScientificId
    role: ReferenceRole
    payload: Any
    applicability: Mapping[str, Any] = field(default_factory=dict)
    provenance: str = ""
    permissions: tuple[str, ...] = ("evaluator",)

    def __post_init__(self) -> None:
        if self.id.kind is not IdKind.REFERENCE:
            raise ValueError("Reference.id must be a reference identity")
        object.__setattr__(self, "applicability", MappingProxyType(dict(self.applicability)))
        object.__setattr__(self, "permissions", tuple(self.permissions))

    def validate(self) -> Assessment:
        clauses = (
            "reference-identity",
            "subject-correspondence",
            "role",
            "applicability",
            "permissions",
        )
        reasons: list[str] = []
        if not self.provenance and self.role in (
            ReferenceRole.BENCHMARK_LABEL,
            ReferenceRole.OPTIMUM,
        ):
            reasons.append("external or optimal references must retain provenance")
        if "model" in self.permissions and self.role is ReferenceRole.EVALUATION:
            reasons.append("an evaluation reference cannot be a model input")
        if self.role is ReferenceRole.BENCHMARK_LABEL and self.permissions == ("model",):
            reasons.append("benchmark labels are not model inputs")
        if reasons:
            return invalid(str(self.id), REFERENCE_DEFINITION, clauses, *reasons)
        return valid(str(self.id), REFERENCE_DEFINITION, clauses)


@dataclass(frozen=True, slots=True)
class Measurement:
    name: str
    meaning: str
    domain: str


@dataclass(frozen=True, slots=True)
class EvaluationSpecification:
    """Declares interpretation, measurements, acceptance, references and availability."""

    id: ScientificId
    task: str
    measurements: tuple[Measurement, ...]
    acceptance: Mapping[str, Any]
    required_references: tuple[ScientificId, ...] = ()
    required_capabilities: tuple[str, ...] = ()
    unavailable_cases: tuple[str, ...] = ()
    access_scope: str = "evaluator"

    def __post_init__(self) -> None:
        object.__setattr__(self, "measurements", tuple(self.measurements))
        object.__setattr__(self, "acceptance", MappingProxyType(dict(self.acceptance)))
        object.__setattr__(self, "required_references", tuple(self.required_references))
        object.__setattr__(self, "required_capabilities", tuple(self.required_capabilities))
        object.__setattr__(self, "unavailable_cases", tuple(self.unavailable_cases))

    def validate(self) -> Assessment:
        clauses = (
            "answer-interpretation",
            "measurement-definition",
            "acceptance",
            "availability",
            "access-scope",
        )
        reasons: list[str] = []
        if not self.measurements:
            reasons.append("evaluation specification declares no measurements")
        for measurement in self.measurements:
            if not measurement.meaning or not measurement.domain:
                reasons.append(f"measurement {measurement.name!r} lacks declared meaning or domain")
                break
        if not self.acceptance:
            reasons.append("evaluation specification declares no acceptance conditions")
        if self.access_scope == "model":
            reasons.append("evaluation-only truth cannot be exposed through the evaluation pathway")
        if reasons:
            return invalid(str(self.id), EVALUATION_DEFINITION, clauses, *reasons)
        return valid(str(self.id), EVALUATION_DEFINITION, clauses)


@dataclass(frozen=True, slots=True)
class QueryEntitlement:
    problem_id: ScientificId
    permitted_retained_knowledge: str
    access_permissions: tuple[str, ...] = ("model",)


@dataclass(frozen=True, slots=True)
class AcquisitionQueryCorrespondence:
    """Relations existing acquisition records to a prospective query.

    It is not another dataset wrapper and does not grant endpoint truth to a model.
    """

    id: ScientificId
    acquisition_dataset_id: ScientificId
    acquisition_episode_id: ScientificId
    endpoint: Mapping[str, Any]
    query_entitlements: tuple[QueryEntitlement, ...]
    prior_and_exposure: Mapping[str, Any] = field(default_factory=dict)
    retained_knowledge_condition: str = ""
    model_and_binding: Mapping[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        object.__setattr__(self, "endpoint", MappingProxyType(dict(self.endpoint)))
        object.__setattr__(self, "query_entitlements", tuple(self.query_entitlements))
        object.__setattr__(
            self, "prior_and_exposure", MappingProxyType(dict(self.prior_and_exposure))
        )
        object.__setattr__(
            self, "model_and_binding", MappingProxyType(dict(self.model_and_binding))
        )

    def validate(self) -> Assessment:
        clauses = (
            "acquisition-reference",
            "endpoint",
            "query-entitlement",
            "retained-knowledge",
            "visibility",
        )
        reasons: list[str] = []
        if not self.endpoint:
            reasons.append("acquisition endpoint must be declared")
        if not self.query_entitlements:
            reasons.append("no prospective query entitlement is declared")
        if not self.retained_knowledge_condition:
            reasons.append("retained-knowledge condition must be declared")
        for entitlement in self.query_entitlements:
            if "environment" in entitlement.access_permissions:
                reasons.append(
                    "query-phase access cannot include interactive environment capabilities"
                )
                break
            if "endpoint-truth" in entitlement.access_permissions:
                reasons.append("endpoint truth cannot be supplied directly to a model")
                break
        if reasons:
            return invalid(str(self.id), ACQUISITION_QUERY_DEFINITION, clauses, *reasons)
        return valid(str(self.id), ACQUISITION_QUERY_DEFINITION, clauses)
