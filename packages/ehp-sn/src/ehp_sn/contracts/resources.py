"""Scientific resource contracts.

Implements the logical information models and executable boundary checks for
``PositionDomain``, ``ObservationVocabulary``, ``SpatialTopology``,
``CategoricalObservationField`` and ``DirectedSemanticGraph``. These classes are
convenience realizations of the contracts, not universal containers; a native
``networkx`` graph or plain mapping may be used directly by consumers.
"""

from __future__ import annotations

from collections.abc import Hashable, Iterable, Mapping
from dataclasses import dataclass, field
from enum import StrEnum
from types import MappingProxyType
from typing import cast

import networkx as nx

from .conformance import Assessment, Outcome, incompatible, invalid, valid
from .identity import ScientificId

DOMAIN_DEFINITION = "contracts.resources.position-domain"
VOCAB_DEFINITION = "contracts.resources.obs-vocab"
TOPOLOGY_DEFINITION = "contracts.resources.topology"
FIELD_DEFINITION = "contracts.resources.obs-field"
SEMANTIC_DEFINITION = "contracts.resources.semantic-graph"


def _frozen_positions(positions: Iterable[Hashable]) -> frozenset[Hashable]:
    frozen = frozenset(positions)
    for position in frozen:
        try:
            hash(position)
        except TypeError as exc:  # pragma: no cover - frozenset already enforces this
            raise ValueError(f"position must be hashable: {position!r}") from exc
    return frozen


@dataclass(frozen=True, slots=True)
class PositionDomain:
    """A declared reference space and the membership of its valid positions."""

    id: ScientificId
    reference_space: str
    positions: frozenset[Hashable]
    dimensions: int | None = None
    units: str | None = None

    def __post_init__(self) -> None:
        if self.id.kind.value != "position-domain":
            raise ValueError("PositionDomain.id must be a position-domain identity")
        if not self.reference_space:
            raise ValueError("PositionDomain.reference_space must be declared")
        if not isinstance(self.positions, frozenset):
            object.__setattr__(self, "positions", _frozen_positions(self.positions))
        if self.dimensions is not None and self.dimensions < 0:
            raise ValueError("PositionDomain.dimensions must be nonnegative")

    def contains(self, position: Hashable) -> bool:
        return position in self.positions

    def validate(self) -> Assessment:
        clauses = ("membership", "reference-space", "domain-qualification")
        if not isinstance(self.positions, frozenset):
            return invalid(
                str(self.id), DOMAIN_DEFINITION, clauses, "positions must be a finite set"
            )
        return valid(str(self.id), DOMAIN_DEFINITION, clauses)


@dataclass(frozen=True, slots=True)
class ObservationVocabulary:
    """A finite categorical vocabulary and the declared meaning of its categories."""

    id: ScientificId
    categories: tuple[str, ...]
    interpretation: Mapping[str, str] = field(default_factory=dict)
    name: str = ""

    def __post_init__(self) -> None:
        if self.id.kind.value != "observation-vocabulary":
            raise ValueError("ObservationVocabulary.id must be an observation-vocabulary identity")
        if len(set(self.categories)) != len(self.categories):
            raise ValueError("ObservationVocabulary categories must be unique")
        if any(not isinstance(category, str) or not category for category in self.categories):
            raise ValueError("ObservationVocabulary categories must be nonempty strings")
        unknown = set(self.interpretation) - set(self.categories)
        if unknown:
            raise ValueError(f"interpretation names unknown categories: {sorted(unknown)}")
        object.__setattr__(self, "interpretation", MappingProxyType(dict(self.interpretation)))

    def contains(self, category: str) -> bool:
        return category in self.categories

    def validate(self) -> Assessment:
        clauses = ("vocabulary-identity", "category-membership", "category-interpretation")
        missing = sorted(
            category for category in self.categories if not self.interpretation.get(category)
        )
        if missing:
            return invalid(
                str(self.id),
                VOCAB_DEFINITION,
                clauses,
                f"categories without declared interpretation: {missing}",
            )
        return valid(str(self.id), VOCAB_DEFINITION, clauses)


class Directionality(StrEnum):
    UNDIRECTED = "undirected"
    DIRECTED = "directed"


@dataclass(frozen=True, slots=True)
class SpatialTopology:
    """Baseline spatial structure: positions, connectivity, direction, costs, boundaries.

    Restriction values declare structural conditions owned by the topology, not
    task conditions; each key must reference a declared graph edge whose endpoints
    belong to the domain.
    """

    id: ScientificId
    domain_id: ScientificId
    graph: nx.Graph
    directionality: Directionality
    interpretation: str
    costs: Mapping[tuple[Hashable, Hashable], float] = field(default_factory=dict)
    boundary: str | None = None
    restrictions: Mapping[tuple[Hashable, Hashable], str] = field(default_factory=dict)

    def __post_init__(self) -> None:
        if self.id.kind.value != "topology":
            raise ValueError("SpatialTopology.id must be a topology identity")
        if self.domain_id.kind.value != "position-domain":
            raise ValueError("SpatialTopology.domain_id must be a position-domain identity")
        if not self.interpretation:
            raise ValueError("SpatialTopology.interpretation must be declared")
        if self.directionality is Directionality.UNDIRECTED and self.graph.is_directed():
            raise ValueError("undirected topology requires an undirected graph")
        if self.directionality is Directionality.DIRECTED and not self.graph.is_directed():
            raise ValueError("directed topology requires a directed graph")
        object.__setattr__(self, "costs", MappingProxyType(dict(self.costs)))
        object.__setattr__(self, "restrictions", MappingProxyType(dict(self.restrictions)))

    @property
    def positions(self) -> frozenset[Hashable]:
        return frozenset(self.graph.nodes)

    def movements(self, position: Hashable) -> frozenset[Hashable]:
        """Permitted destination positions from ``position`` under the baseline topology."""
        if position not in self.graph:
            return frozenset()
        if self.graph.is_directed():
            return frozenset(cast(nx.DiGraph, self.graph).successors(position))
        return frozenset(self.graph.neighbors(position))

    def permits(self, source: Hashable, destination: Hashable) -> bool:
        if source not in self.graph or destination not in self.graph:
            return False
        graph = self.graph
        if graph.is_directed():
            return bool(graph.has_edge(source, destination))
        return bool(graph.has_edge(source, destination))

    def validate(self, domain: PositionDomain) -> Assessment:
        subject = str(self.id)
        clauses = (
            "domain-reference",
            "endpoints",
            "directionality",
            "no-self-loops",
            "costs",
            "restrictions",
            "boundaries",
        )
        reasons: list[str] = []
        if self.domain_id != domain.id:
            return incompatible(
                subject,
                TOPOLOGY_DEFINITION,
                clauses,
                "topology domain reference does not match supplied domain",
            )
        out_of_domain = [node for node in self.graph.nodes if node not in domain.positions]
        if out_of_domain:
            reasons.append(f"positions outside the declared domain: {out_of_domain[:5]}")
        if any(source == destination for source, destination in self.graph.edges):
            reasons.append("topology contains self-loops")
        for source, destination in self.graph.edges:
            if source == destination:
                continue
            if source not in domain.positions or destination not in domain.positions:
                reasons.append(
                    f"edge endpoint outside the declared domain: ({source!r}, {destination!r})"
                )
                break
        for (source, destination), cost in self.costs.items():
            if not self.graph.has_edge(source, destination):
                reasons.append(f"cost declared for a non-edge: ({source!r}, {destination!r})")
                break
            if (
                not isinstance(cost, (int, float))
                or cost < 0
                or cost != cost
                or cost == float("inf")
            ):
                reasons.append(f"invalid movement cost: {cost!r}")
                break
        for (source, destination), restriction in self.restrictions.items():
            if source not in domain.positions or destination not in domain.positions:
                reasons.append(
                    "restriction endpoint outside the declared domain: "
                    f"({source!r}, {destination!r})"
                )
                break
            if not self.graph.has_edge(source, destination):
                reasons.append(
                    f"restriction declared for a non-edge: ({source!r}, {destination!r})"
                )
                break
            if not isinstance(restriction, str) or not restriction.strip():
                reasons.append(f"invalid restriction declaration: {restriction!r}")
                break
        if reasons:
            return invalid(subject, TOPOLOGY_DEFINITION, clauses, *reasons)
        return valid(subject, TOPOLOGY_DEFINITION, clauses)


@dataclass(frozen=True, slots=True)
class CategoricalObservationField:
    """A categorical assignment relation over a declared domain and vocabulary.

    The initial ObsField producer selects a total single-valued profile, but this
    contract admits declared sparse or multivalued profiles when supported.
    """

    id: ScientificId
    domain_id: ScientificId
    vocabulary_id: ScientificId
    assignments: Mapping[Hashable, tuple[str, ...]]
    coverage: str = "explicit"
    coverage_set: frozenset[Hashable] | None = None
    cardinality: str = "single-valued"
    cardinality_count: int | None = None

    def __post_init__(self) -> None:
        if self.id.kind.value != "observation-field":
            raise ValueError("CategoricalObservationField.id must be an observation-field identity")
        if self.domain_id.kind.value != "position-domain":
            raise ValueError("field domain reference must be a position-domain identity")
        if self.vocabulary_id.kind.value != "observation-vocabulary":
            raise ValueError(
                "field vocabulary reference must be an observation-vocabulary identity"
            )
        if self.cardinality not in {"single-valued", "multivalued"}:
            raise ValueError(f"unsupported assignment cardinality: {self.cardinality!r}")
        if self.cardinality_count is not None and (
            not isinstance(self.cardinality_count, int)
            or isinstance(self.cardinality_count, bool)
            or self.cardinality_count < 1
        ):
            raise ValueError("cardinality_count must be a positive integer")
        if self.cardinality == "single-valued" and self.cardinality_count not in (None, 1):
            raise ValueError("single-valued cardinality admits no count other than 1")
        if self.cardinality == "multivalued" and self.cardinality_count is None:
            raise ValueError("multivalued cardinality requires cardinality_count")
        normalized: dict[Hashable, tuple[str, ...]] = {}
        for position, categories in self.assignments.items():
            if isinstance(categories, str):
                normalized[position] = (categories,)
            else:
                normalized[position] = tuple(categories)
        object.__setattr__(self, "assignments", MappingProxyType(normalized))
        if self.coverage_set is not None:
            object.__setattr__(self, "coverage_set", frozenset(self.coverage_set))

    def categories_at(self, position: Hashable) -> tuple[str, ...]:
        return self.assignments.get(position, ())

    def single_value(self, position: Hashable) -> str | None:
        categories = self.categories_at(position)
        return categories[0] if len(categories) == 1 else None

    def validate(self, domain: PositionDomain, vocabulary: ObservationVocabulary) -> Assessment:
        subject = str(self.id)
        clauses = (
            "domain-reference",
            "vocabulary-reference",
            "assignment-membership",
            "coverage",
            "cardinality",
        )
        reasons: list[str] = []
        if self.domain_id != domain.id:
            return incompatible(
                subject,
                FIELD_DEFINITION,
                clauses,
                "field domain reference does not match supplied domain",
            )
        if self.vocabulary_id != vocabulary.id:
            return incompatible(
                subject,
                FIELD_DEFINITION,
                clauses,
                "field vocabulary reference does not match supplied vocabulary",
            )
        for position, categories in self.assignments.items():
            if position not in domain.positions:
                reasons.append(f"assignment for out-of-domain position: {position!r}")
                break
            if not categories:
                reasons.append(f"empty assignment at position: {position!r}")
                break
            unknown = [category for category in categories if category not in vocabulary.categories]
            if unknown:
                reasons.append(f"categories outside the declared vocabulary: {unknown}")
                break
            if len(set(categories)) != len(categories):
                reasons.append(f"duplicate category assignment at position: {position!r}")
                break
            if self.cardinality == "single-valued":
                if len(categories) != 1:
                    reasons.append(
                        "single-valued cardinality declared but position "
                        f"{position!r} has {len(categories)} categories"
                    )
                    break
            elif len(categories) != self.cardinality_count:
                reasons.append(
                    "multivalued cardinality declared "
                    f"{self.cardinality_count} but position {position!r} has "
                    f"{len(categories)} categories"
                )
                break
        if self.coverage == "total":
            missing = domain.positions - set(self.assignments)
            if missing:
                reasons.append(f"total coverage declares unassigned positions: {len(missing)}")
        elif self.coverage == "explicit":
            covered = set(self.coverage_set if self.coverage_set is not None else self.assignments)
            if covered != set(self.assignments):
                reasons.append("declared coverage set does not match the assignment relation")
            if not covered <= domain.positions:
                reasons.append("declared coverage includes out-of-domain positions")
        elif self.coverage != "partial":
            reasons.append(f"unsupported coverage declaration: {self.coverage!r}")
        if reasons:
            return invalid(subject, FIELD_DEFINITION, clauses, *reasons)
        return valid(subject, FIELD_DEFINITION, clauses)


@dataclass(frozen=True, slots=True)
class DirectedSemanticGraph:
    """Semantic states and directed admissible progression with restrictions."""

    id: ScientificId
    states: frozenset[str]
    edges: frozenset[tuple[str, str]]
    interpretation: str
    restrictions: Mapping[tuple[str, str], str] = field(default_factory=dict)

    def __post_init__(self) -> None:
        if self.id.kind.value != "semantic-graph":
            raise ValueError("DirectedSemanticGraph.id must be a semantic-graph identity")
        if not self.interpretation:
            raise ValueError("DirectedSemanticGraph.interpretation must be declared")
        object.__setattr__(self, "states", frozenset(self.states))
        object.__setattr__(self, "edges", frozenset(tuple(edge) for edge in self.edges))
        object.__setattr__(self, "restrictions", MappingProxyType(dict(self.restrictions)))

    def successors(self, state: str) -> frozenset[str]:
        return frozenset(destination for source, destination in self.edges if source == state)

    def validate(self) -> Assessment:
        subject = str(self.id)
        clauses = ("state-identity", "edge-endpoints", "direction", "restrictions")
        reasons: list[str] = []
        for source, destination in self.edges:
            if source not in self.states or destination not in self.states:
                reasons.append(
                    f"edge references undeclared semantic state: ({source!r}, {destination!r})"
                )
                break
        for edge in self.restrictions:
            if edge not in self.edges:
                reasons.append(f"restriction declared for a non-edge: {edge!r}")
                break
        if reasons:
            return invalid(subject, SEMANTIC_DEFINITION, clauses, *reasons)
        return valid(subject, SEMANTIC_DEFINITION, clauses)


def directionality_of(graph: nx.Graph) -> Directionality:
    return Directionality.DIRECTED if graph.is_directed() else Directionality.UNDIRECTED


def assessment_passed(assessment: Assessment) -> bool:
    return assessment.outcome is Outcome.VALID
