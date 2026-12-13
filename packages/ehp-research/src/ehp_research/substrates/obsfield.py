"""ObsField substrate: total single-valued categorical assignment.

Initial independent uniform-assignment regime. Vocabulary preparation and field
assignment are distinct responsibilities. The producer adds no topology or
task-solvability guarantee.
"""

from __future__ import annotations

from collections.abc import Hashable, Mapping
from dataclasses import dataclass
from types import MappingProxyType

from numpy.random import Generator

from ehp_sn.contracts.conformance import Assessment
from ehp_sn.contracts.identity import IdKind, ScientificId
from ehp_sn.contracts.resources import (
    CategoricalObservationField,
    ObservationVocabulary,
    PositionDomain,
)

_ALLOWED_KEYS = {"vocabulary_source", "size"}


class ObsFieldConfigurationError(ValueError):
    """Raised when an ObsField configuration is missing, inactive or invalid."""


@dataclass(frozen=True, slots=True)
class ObsFieldConfig:
    vocabulary_source: str
    size: int | None = None
    vocabulary: ObservationVocabulary | None = None

    @classmethod
    def from_mapping(
        cls,
        values: Mapping[str, object],
        *,
        supplied_vocabulary: ObservationVocabulary | None = None,
    ) -> ObsFieldConfig:
        unknown = set(values) - _ALLOWED_KEYS
        if unknown:
            raise ObsFieldConfigurationError(f"unsupported ObsField settings: {sorted(unknown)}")
        source = values.get("vocabulary_source")
        if source not in {"generated", "supplied"}:
            raise ObsFieldConfigurationError("vocabulary source must be 'generated' or 'supplied'")
        config = cls(
            vocabulary_source=source,  # type: ignore[arg-type]
            size=values.get("size"),  # type: ignore[arg-type]
            vocabulary=supplied_vocabulary,
        )
        config.validate()
        return config

    def validate(self) -> None:
        if self.vocabulary_source == "generated":
            if self.vocabulary is not None:
                raise ObsFieldConfigurationError(
                    "generated source rejects an inactive supplied vocabulary"
                )
            if not isinstance(self.size, int) or isinstance(self.size, bool) or self.size < 1:
                raise ObsFieldConfigurationError(
                    "generated source requires a positive integer size"
                )
        elif self.vocabulary_source == "supplied":
            if self.size is not None:
                raise ObsFieldConfigurationError("supplied source rejects an inactive size setting")
            if self.vocabulary is None:
                raise ObsFieldConfigurationError(
                    "supplied source requires an observation vocabulary"
                )
            if not self.vocabulary.categories:
                raise ObsFieldConfigurationError("supplied vocabulary must be nonempty")
        else:  # pragma: no cover - guarded by from_mapping
            raise ObsFieldConfigurationError("unsupported vocabulary source")

    def as_effective_settings(self) -> dict[str, object]:
        """Return the declared settings actually used by construction."""
        if self.vocabulary_source == "generated":
            return {"vocabulary_source": self.vocabulary_source, "size": self.size}
        return {
            "vocabulary_source": self.vocabulary_source,
            "vocabulary_id": None if self.vocabulary is None else str(self.vocabulary.id),
        }


@dataclass(frozen=True, slots=True)
class ObsFieldResult:
    vocabulary: ObservationVocabulary
    field: CategoricalObservationField
    assessment: Assessment
    effective_settings: Mapping[str, object]


def build_observation_field(
    domain: PositionDomain,
    config: ObsFieldConfig,
    rng: Generator,
) -> ObsFieldResult:
    """Assign exactly one category to every domain position under the uniform law."""
    config.validate()
    if config.vocabulary_source == "generated":
        size = int(config.size)  # type: ignore[arg-type]
        vocabulary = ObservationVocabulary(
            id=ScientificId.create(IdKind.OBSERVATION_VOCABULARY),
            categories=tuple(f"category-{index:03d}" for index in range(size)),
            interpretation={
                f"category-{index:03d}": "opaque categorical observation" for index in range(size)
            },
            name="generated-uniform",
        )
    else:
        vocabulary = config.vocabulary
        assert vocabulary is not None
    domain_assessment = domain.validate()
    reasons = [] if domain_assessment.ok else list(domain_assessment.reasons)
    if config.vocabulary_source == "supplied":
        vocabulary_assessment = vocabulary.validate()
        if not vocabulary_assessment.ok:
            reasons.extend(vocabulary_assessment.reasons)
    if reasons:
        raise ObsFieldConfigurationError(f"supplied resources are nonconforming: {reasons}")
    categories = vocabulary.categories
    assignments: dict[Hashable, tuple[str, ...]] = {}
    for position in sorted(domain.positions, key=repr):
        index = int(rng.integers(0, len(categories)))
        assignments[position] = (categories[index],)
    field = CategoricalObservationField(
        id=ScientificId.create(IdKind.OBSERVATION_FIELD),
        domain_id=domain.id,
        vocabulary_id=vocabulary.id,
        assignments=assignments,
        coverage="total",
    )
    assessment = field.validate(domain, vocabulary)
    if not assessment.ok:
        raise ObsFieldConfigurationError(
            f"generated field fails contract conformance: {assessment.reasons}"
        )
    return ObsFieldResult(
        vocabulary=vocabulary,
        field=field,
        assessment=assessment,
        effective_settings=MappingProxyType(config.as_effective_settings()),
    )
