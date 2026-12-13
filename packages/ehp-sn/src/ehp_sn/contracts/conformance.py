"""Contract conformance outcomes and assessment exchange (``contracts.core.conformance``).

Conformance concerns the clauses, identities, references and guarantees of an
identified contract definition. Interpretation, conformance, producer validity,
operational compatibility and task applicability are separate judgments.
Missing declarations never count as passes.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import StrEnum


class Outcome(StrEnum):
    """Declared assessment outcomes.

    ``VALID`` demonstrated the applicable requirements; ``INVALID`` violated
    them; ``INCOMPATIBLE`` is independently valid but unsuitable for the
    intended operation; ``UNDETERMINED`` lacks sufficient definition or evidence.
    """

    VALID = "valid"
    INVALID = "invalid"
    INCOMPATIBLE = "incompatible"
    UNDETERMINED = "undetermined"


@dataclass(frozen=True, slots=True)
class Assessment:
    """A scoped assessment of a subject against identified clauses."""

    subject: str
    definition: str
    clauses: tuple[str, ...]
    outcome: Outcome
    reasons: tuple[str, ...] = field(default_factory=tuple)
    checked_scope: str = ""
    missing: tuple[str, ...] = field(default_factory=tuple)

    @property
    def ok(self) -> bool:
        return self.outcome is Outcome.VALID

    def with_reason(self, reason: str) -> Assessment:
        return Assessment(
            subject=self.subject,
            definition=self.definition,
            clauses=self.clauses,
            outcome=self.outcome,
            reasons=(*self.reasons, reason),
            checked_scope=self.checked_scope,
            missing=self.missing,
        )


def valid(subject: str, definition: str, clauses: tuple[str, ...], scope: str = "") -> Assessment:
    return Assessment(subject, definition, clauses, Outcome.VALID, checked_scope=scope)


def invalid(
    subject: str,
    definition: str,
    clauses: tuple[str, ...],
    *reasons: str,
    scope: str = "",
) -> Assessment:
    return Assessment(
        subject, definition, clauses, Outcome.INVALID, reasons=reasons, checked_scope=scope
    )


def incompatible(
    subject: str,
    definition: str,
    clauses: tuple[str, ...],
    *reasons: str,
    scope: str = "",
) -> Assessment:
    return Assessment(
        subject, definition, clauses, Outcome.INCOMPATIBLE, reasons=reasons, checked_scope=scope
    )


def undetermined(
    subject: str,
    definition: str,
    clauses: tuple[str, ...],
    *missing: str,
    scope: str = "",
) -> Assessment:
    return Assessment(
        subject, definition, clauses, Outcome.UNDETERMINED, checked_scope=scope, missing=missing
    )
