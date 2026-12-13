"""Scientific task information contracts."""

from __future__ import annotations

from .contracts import (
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
from .episode import (
    BoundaryReason,
    Episode,
    EpisodicExperienceDataset,
    GenerationContext,
)

__all__ = [
    "AcquisitionQueryCorrespondence",
    "AnswerKind",
    "BoundaryReason",
    "Episode",
    "EpisodicExperienceDataset",
    "EvaluationSpecification",
    "GenerationContext",
    "Measurement",
    "Problem",
    "ProblemDataset",
    "QueryEntitlement",
    "Reference",
    "ReferenceRole",
    "Solution",
]
