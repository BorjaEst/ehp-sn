"""Cross-resource correspondence (``contracts.core.correspondence``).

Independent resources compose only when entity relationships are scientifically
established. Shared domain identity establishes point correspondence, not equal
connectivity, observations or experimental conditions.
"""

from __future__ import annotations

from collections.abc import Hashable, Mapping
from dataclasses import dataclass
from enum import StrEnum
from types import MappingProxyType

from .conformance import Assessment, invalid, valid
from .identity import ScientificId

CORRESPONDENCE_DEFINITION = "contracts.core.correspondence"


class Multiplicity(StrEnum):
    ONE_TO_ONE = "one-to-one"
    ONE_TO_MANY = "one-to-many"
    MANY_TO_ONE = "many-to-one"
    MANY_TO_MANY = "many-to-many"


@dataclass(frozen=True, slots=True)
class PositionCorrespondence:
    """A declared positional relation between two identified domains.

    ``mapping`` is the forward relation. ``coverage`` states which source
    entities the relation actually covers; ``multiplicity`` states whether a
    source entity may correspond to none, one or several targets.
    """

    id: ScientificId
    source_domain: ScientificId
    target_domain: ScientificId
    mapping: Mapping[Hashable, frozenset[Hashable]]
    coverage: frozenset[Hashable]
    multiplicity: Multiplicity = Multiplicity.ONE_TO_ONE
    preserved_meaning: str = ""

    def __post_init__(self) -> None:
        if (
            self.source_domain.kind.value != "position-domain"
            or self.target_domain.kind.value != "position-domain"
        ):
            raise ValueError("PositionCorrespondence requires position-domain identities")
        if not self.preserved_meaning:
            raise ValueError("PositionCorrespondence must declare what meaning is preserved")
        normalized: dict[Hashable, frozenset[Hashable]] = {}
        for source, targets in self.mapping.items():
            if not isinstance(targets, frozenset):
                raise ValueError(
                    "position correspondence targets must be declared as frozensets; "
                    "a bare tuple is a position, not a target collection"
                )
            normalized[source] = targets
        object.__setattr__(self, "mapping", MappingProxyType(normalized))
        object.__setattr__(self, "coverage", frozenset(self.coverage))

    def targets(self, source: Hashable) -> frozenset[Hashable]:
        return self.mapping.get(source, frozenset())

    def covers(self, source: Hashable) -> bool:
        return source in self.coverage

    def validate(self) -> Assessment:
        clauses = ("declared-relation", "coverage", "multiplicity", "preserved-meaning")
        reasons: list[str] = []
        if self.source_domain == self.target_domain and not self.mapping and self.coverage:
            reasons.append("empty relation cannot cover declared members")
        for source in self.coverage:
            if source not in self.mapping:
                reasons.append(f"covered source has no declared counterpart: {source!r}")
                break
        for source, targets in self.mapping.items():
            if not targets:
                reasons.append(f"source maps to an empty counterpart set: {source!r}")
                break
            if self.multiplicity is Multiplicity.ONE_TO_ONE and len(targets) != 1:
                reasons.append(
                    f"one-to-one multiplicity violated for source {source!r}: {len(targets)} targets"
                )
                break
            if self.multiplicity is Multiplicity.MANY_TO_ONE and len(targets) != 1:
                reasons.append(
                    f"many-to-one multiplicity violated for source {source!r}: {len(targets)} targets"
                )
                break
        if reasons:
            return invalid(str(self.id), CORRESPONDENCE_DEFINITION, clauses, *reasons)
        return valid(str(self.id), CORRESPONDENCE_DEFINITION, clauses)


@dataclass(frozen=True, slots=True)
class CategoryCorrespondence:
    """A category meaning correspondence between two identified vocabularies."""

    id: ScientificId
    source_vocabulary: ScientificId
    target_vocabulary: ScientificId
    mapping: Mapping[str, str]
    preserved_meaning: str = ""

    def __post_init__(self) -> None:
        if (
            self.source_vocabulary.kind.value != "observation-vocabulary"
            or self.target_vocabulary.kind.value != "observation-vocabulary"
        ):
            raise ValueError("CategoryCorrespondence requires observation-vocabulary identities")
        if not self.preserved_meaning:
            raise ValueError("CategoryCorrespondence must declare what meaning is preserved")
        object.__setattr__(self, "mapping", MappingProxyType(dict(self.mapping)))

    def translate(self, category: str) -> str | None:
        return self.mapping.get(category)

    def validate(
        self,
        source_categories: frozenset[str],
        target_categories: frozenset[str],
    ) -> Assessment:
        clauses = ("vocabulary-reference", "category-membership", "preserved-meaning")
        reasons: list[str] = []
        for source, target in self.mapping.items():
            if source not in source_categories:
                reasons.append(f"correspondence references unknown source category: {source!r}")
                break
            if target not in target_categories:
                reasons.append(f"correspondence references unknown target category: {target!r}")
                break
        if reasons:
            return invalid(str(self.id), CORRESPONDENCE_DEFINITION, clauses, *reasons)
        return valid(str(self.id), CORRESPONDENCE_DEFINITION, clauses)


def shared_domain_correspondence(
    id: ScientificId,
    domain: ScientificId,
    positions: frozenset[Hashable],
    *,
    preserved_meaning: str = "shared identified position domain",
) -> PositionCorrespondence:
    """Identity correspondence over a shared domain; it establishes no other equality."""
    relation = {position: frozenset((position,)) for position in positions}
    return PositionCorrespondence(
        id=id,
        source_domain=domain,
        target_domain=domain,
        mapping=relation,
        coverage=positions,
        multiplicity=Multiplicity.ONE_TO_ONE,
        preserved_meaning=preserved_meaning,
    )


def compose(
    first: PositionCorrespondence,
    second: PositionCorrespondence,
    *,
    id: ScientificId,
) -> PositionCorrespondence:
    """Compose two point correspondences over their intersecting supported scopes.

    A source crossing an unmapped intermediate member is excluded from coverage;
    the step is never silently dropped to produce a covered sub-route.
    """
    if first.target_domain != second.source_domain:
        raise ValueError("cannot compose: intermediate domain identities disagree")
    mapping: dict[Hashable, frozenset[Hashable]] = {}
    covered: set[Hashable] = set()
    for source in first.coverage:
        intermediates = first.targets(source)
        if not intermediates or not all(second.covers(item) for item in intermediates):
            continue
        targets: set[Hashable] = set()
        for intermediate in intermediates:
            targets.update(second.targets(intermediate))
        if targets:
            mapping[source] = frozenset(targets)
            covered.add(source)
    multiplicity = (
        Multiplicity.ONE_TO_ONE
        if all(len(value) == 1 for value in mapping.values())
        and first.multiplicity is second.multiplicity is Multiplicity.ONE_TO_ONE
        else Multiplicity.MANY_TO_MANY
    )
    return PositionCorrespondence(
        id=id,
        source_domain=first.source_domain,
        target_domain=second.target_domain,
        mapping=mapping,
        coverage=frozenset(covered),
        multiplicity=multiplicity,
        preserved_meaning=first.preserved_meaning,
    )
