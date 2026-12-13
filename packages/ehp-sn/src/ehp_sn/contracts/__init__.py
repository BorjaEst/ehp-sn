"""Scientific information contracts: identity, conformance, resources, correspondence."""

from __future__ import annotations

from .conformance import Assessment, Outcome, invalid, undetermined, valid
from .correspondence import (
    CategoryCorrespondence,
    Multiplicity,
    PositionCorrespondence,
    compose,
    shared_domain_correspondence,
)
from .identity import CategoryRef, IdKind, PositionRef, ScientificId
from .interchange import MissingDeclarationError
from .resources import (
    CategoricalObservationField,
    DirectedSemanticGraph,
    Directionality,
    ObservationVocabulary,
    PositionDomain,
    SpatialTopology,
)

__all__ = [
    "Assessment",
    "CategoricalObservationField",
    "CategoryCorrespondence",
    "CategoryRef",
    "DirectedSemanticGraph",
    "Directionality",
    "IdKind",
    "MissingDeclarationError",
    "Multiplicity",
    "ObservationVocabulary",
    "Outcome",
    "PositionCorrespondence",
    "PositionDomain",
    "PositionRef",
    "ScientificId",
    "SpatialTopology",
    "compose",
    "invalid",
    "shared_domain_correspondence",
    "undetermined",
    "valid",
]
