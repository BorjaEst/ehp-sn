"""Scientific identity semantics (``contracts.core.identity``).

Identities name scientific scope. They establish neither conformance nor
equivalence. This module implements the logical identity forms selected by the
technology policy (UUID/URN) without introducing a registry, universal artifact
class or content-addressed store.
"""

from __future__ import annotations

import uuid
from collections.abc import Hashable
from dataclasses import dataclass
from enum import StrEnum
from typing import Any

_URN_PREFIX = "urn:ehp:"


class IdKind(StrEnum):
    """Scientific id kinds. The value is part of the persisted URN."""

    POSITION_DOMAIN = "position-domain"
    OBSERVATION_VOCABULARY = "observation-vocabulary"
    TOPOLOGY = "topology"
    OBSERVATION_FIELD = "observation-field"
    SEMANTIC_GRAPH = "semantic-graph"
    CORRESPONDENCE = "correspondence"
    DATASET = "dataset"
    EPISODE = "episode"
    PROBLEM = "problem"
    REFERENCE = "reference"
    SOLUTION = "solution"
    EVALUATION = "evaluation"
    CONTRACT = "contract"


@dataclass(frozen=True, slots=True, order=True)
class ScientificId:
    """A scientific identity: a kind plus a UUID, rendered as a URN.

    Equality is by ``(kind, uuid)``. Loading an identified resource recovers its
    identity rather than creating a new one; independently created declarations
    or realizations receive new identities unless they intentionally reference
    existing identified information.
    """

    kind: IdKind
    value: uuid.UUID

    def __str__(self) -> str:  # pragma: no cover - trivial
        return f"{_URN_PREFIX}{self.kind.value}:{self.value}"

    def __repr__(self) -> str:  # pragma: no cover - trivial
        return f"ScientificId({self})"

    @classmethod
    def create(cls, kind: IdKind | str) -> ScientificId:
        """Create a new identity for a freshly established declaration or realization."""
        resolved = kind if isinstance(kind, IdKind) else IdKind(kind)
        return cls(resolved, uuid.uuid4())

    @classmethod
    def parse(cls, urn: str) -> ScientificId:
        """Recover an identity from its persisted URN."""
        if not isinstance(urn, str) or not urn.startswith(_URN_PREFIX):
            raise ValueError(f"not an EHP scientific URN: {urn!r}")
        remainder = urn[len(_URN_PREFIX) :]
        kind_text, separator, raw_uuid = remainder.partition(":")
        if not separator:
            raise ValueError(f"EHP URN lacks a UUID component: {urn!r}")
        try:
            kind = IdKind(kind_text)
        except ValueError as exc:
            raise ValueError(f"unknown scientific id kind in URN: {kind_text!r}") from exc
        try:
            value = uuid.UUID(raw_uuid)
        except ValueError as exc:
            raise ValueError(f"invalid UUID in scientific URN: {raw_uuid!r}") from exc
        return cls(kind, value)


@dataclass(frozen=True, slots=True)
class PositionRef:
    """A domain-qualified position: identity plus a domain-local position."""

    domain: ScientificId
    position: Hashable

    def __post_init__(self) -> None:
        if self.domain.kind is not IdKind.POSITION_DOMAIN:
            raise ValueError("PositionRef requires a position-domain identity")

    def __str__(self) -> str:  # pragma: no cover - trivial
        return f"{self.domain}#{self.position!r}"


@dataclass(frozen=True, slots=True)
class CategoryRef:
    """A vocabulary-qualified category reference."""

    vocabulary: ScientificId
    category: str

    def __post_init__(self) -> None:
        if self.vocabulary.kind is not IdKind.OBSERVATION_VOCABULARY:
            raise ValueError("CategoryRef requires an observation-vocabulary identity")
        if not isinstance(self.category, str) or not self.category:
            raise ValueError("category label must be a nonempty string")


def require_hashable(value: Any, what: str) -> Hashable:
    """Reject unhashable position values with a scientific message."""
    try:
        hash(value)
    except TypeError as exc:  # pragma: no cover - defensive
        raise ValueError(f"{what} must be hashable, got {type(value).__name__}") from exc
    return value
