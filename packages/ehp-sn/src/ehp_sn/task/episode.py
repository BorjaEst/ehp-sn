"""Episodic experience contract (``contracts.task.episode-dataset``).

Preserves scientific order, ``N`` movements / ``N+1`` observations / ``N``
prediction targets, distinct boundary reasons and prediction-instant access.
Task-specific timing (for example Arena canonical time) is owned by the task;
this module supplies the shared normalized contract and executable checks.
"""

from __future__ import annotations

from collections.abc import Hashable, Mapping
from dataclasses import dataclass, field
from enum import StrEnum
from types import MappingProxyType
from typing import Any

from ..contracts.conformance import Assessment, invalid, valid
from ..contracts.identity import ScientificId

EPISODE_DEFINITION = "contracts.task.episode-dataset"
DATASET_DEFINITION = "contracts.task.episode-dataset"


class BoundaryReason(StrEnum):
    """Completion, termination, truncation and end-of-record stay distinct."""

    COMPLETION = "completion"
    TERMINATION = "termination"
    TRUNCATION = "truncation"
    END_OF_RECORD = "end-of-record"
    NO_PERMITTED_MOVEMENT = "no-permitted-movement"


@dataclass(frozen=True, slots=True)
class Episode:
    """An ordered experience unit with task-owned observation/action/target availability."""

    id: ScientificId
    observations: tuple[Any, ...]
    actions: tuple[Hashable, ...]
    positions: tuple[Hashable, ...] | None = None
    boundary_reason: BoundaryReason = BoundaryReason.COMPLETION
    continued_from: ScientificId | None = None
    feedback: tuple[Any, ...] = ()
    feedback_timing: str | None = None

    def __post_init__(self) -> None:
        object.__setattr__(self, "observations", tuple(self.observations))
        object.__setattr__(self, "actions", tuple(self.actions))
        if self.positions is not None:
            object.__setattr__(self, "positions", tuple(self.positions))
        object.__setattr__(self, "feedback", tuple(self.feedback))

    @property
    def movement_count(self) -> int:
        return len(self.actions)

    def targets(self) -> tuple[Any, ...]:
        """Prediction targets: the resulting observation of each executed movement."""
        return self.observations[1:]

    def prediction_inputs(self, step: int) -> tuple[tuple[Any, ...], Hashable]:
        """Return permitted history and the current action for prediction ``step``.

        The withheld target ``observations[step + 1]`` is never part of the
        returned history. This enforces prediction-instant visibility rather than
        relying on callers to slice correctly.
        """
        if not 0 <= step < len(self.actions):
            raise IndexError(f"prediction step {step} outside episode movement range")
        return self.observations[: step + 1], self.actions[step]

    def validate(self) -> Assessment:
        subject = str(self.id)
        clauses = (
            "scientific-order",
            "observation-action-counts",
            "target-alignment",
            "boundary-reason",
            "position-alignment",
        )
        reasons: list[str] = []
        if len(self.observations) != len(self.actions) + 1:
            reasons.append(
                f"incomplete experience: {len(self.observations)} observations for "
                f"{len(self.actions)} movements (expected {len(self.actions) + 1})"
            )
        if self.positions is not None and len(self.positions) != len(self.observations):
            reasons.append(
                f"position sequence length {len(self.positions)} does not match observations "
                f"{len(self.observations)}"
            )
        if self.feedback and len(self.feedback) not in (len(self.actions), len(self.observations)):
            reasons.append("feedback length does not align with movements or observations")
        if self.boundary_reason is BoundaryReason.END_OF_RECORD and len(self.actions) == 0:
            # A stored-record boundary is not environmental termination; it stays visible.
            pass
        if reasons:
            return invalid(subject, EPISODE_DEFINITION, clauses, *reasons)
        return valid(subject, EPISODE_DEFINITION, clauses)

    def revisit_and_transition_history(
        self,
        step: int,
    ) -> tuple[frozenset[Hashable], frozenset[tuple[Hashable, Hashable]]]:
        """Cross-step seen positions and directed transitions excluding the evaluated one.

        The evaluated transition contributes neither its target position nor its
        edge to its own prior-history classification.
        """
        if self.positions is None:
            raise ValueError("revisit classification requires retained positions")
        if not 0 <= step < len(self.actions):
            raise IndexError("step outside episode movement range")
        seen_positions = frozenset(self.positions[: step + 1])
        seen_edges = frozenset(
            (self.positions[index], self.positions[index + 1]) for index in range(step)
        )
        return seen_positions, seen_edges


@dataclass(frozen=True, slots=True)
class GenerationContext:
    """Provenance and interpretation context required to consume the experience."""

    task: str
    domain_id: ScientificId
    vocabulary_id: ScientificId
    topology_id: ScientificId
    field_id: ScientificId
    effective_settings: Mapping[str, Any] = field(default_factory=dict)
    randomness: Mapping[str, Any] = field(default_factory=dict)
    contract_definitions: Mapping[str, str] = field(default_factory=dict)
    source_revision: str | None = None

    def __post_init__(self) -> None:
        object.__setattr__(
            self, "effective_settings", MappingProxyType(dict(self.effective_settings))
        )
        object.__setattr__(self, "randomness", MappingProxyType(dict(self.randomness)))
        object.__setattr__(
            self, "contract_definitions", MappingProxyType(dict(self.contract_definitions))
        )


@dataclass(frozen=True, slots=True)
class EpisodicExperienceDataset:
    """An identified ordered collection of episodes with scientific context."""

    id: ScientificId
    episodes: tuple[Episode, ...]
    context: GenerationContext
    partition: str = "default"

    def __post_init__(self) -> None:
        object.__setattr__(self, "episodes", tuple(self.episodes))

    def validate(self) -> Assessment:
        subject = str(self.id)
        clauses = (
            "dataset-identity",
            "episode-membership",
            "episode-conformance",
            "generation-context",
        )
        reasons: list[str] = []
        identifiers = [episode.id for episode in self.episodes]
        if len(set(identifiers)) != len(identifiers):
            reasons.append("duplicate episode identities within the dataset")
        for episode in self.episodes:
            assessment = episode.validate()
            if not assessment.ok:
                reasons.append(f"episode {episode.id} nonconforming: {assessment.reasons}")
                break
        if self.context.domain_id.kind.value != "position-domain":
            reasons.append("generation context lacks a position-domain identity")
        if self.context.vocabulary_id.kind.value != "observation-vocabulary":
            reasons.append("generation context lacks an observation-vocabulary identity")
        if reasons:
            return invalid(subject, DATASET_DEFINITION, clauses, *reasons)
        return valid(subject, DATASET_DEFINITION, clauses)

    def prediction_records(self):
        """Yield ``(episode, step, history, action, target)`` under task timing."""
        for episode in self.episodes:
            targets = episode.targets()
            for step, target in enumerate(targets):
                history, action = episode.prediction_inputs(step)
                yield episode, step, history, action, target

    def targets(self) -> tuple[Any, ...]:
        return tuple(target for episode in self.episodes for target in episode.targets())
