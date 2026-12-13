"""TEM configuration contract (``models.tem.configuration``).

Realizes TEM's complete logical configuration contract: representation,
structural propagation, associative memory, learning and objective-term
activation. Construction validates the whole configuration; missing, unknown,
inactive, nonfinite and incompatible settings raise
:class:`TemConfigurationError` rather than being defaulted or clamped.

Derived quantities (``total_structural``, ``conjunctive_widths``,
``total_conjunctive``, ``d_x``, ``resolved_decoding_stream``) are read-only
properties and are never independently configurable.

The fixed two-hot encoder uses a deterministic, injective category codebook:
categories are enumerated over coordinate pairs in row-major lexicographic
order ``(0, 1), (0, 2), ..., (0, d_c-1), (1, 2), ..., (d_c-2, d_c-1)``, and
category ``k`` takes the ``k``-th pair. The rule depends only on ``d_c``, so a
shared prefix of the vocabulary keeps the same codes across widths.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Final

__all__ = [
    "REFERENCE_FAMILIES",
    "TemConfig",
    "TemConfigurationError",
    "TemStreamSpec",
    "reference_profile",
    "two_hot_codes",
    "two_hot_pairs",
]

REFERENCE_FAMILIES: Final = ("grid4", "grid6")
TRANSITIONS: Final = ("direct", "mixed")
UNCERTAINTY_PROFILES: Final = ("network", "unit")
OBJECTIVE_TERMS: Final = frozenset(
    {"lx_p", "lx_g", "lx_gt", "lp", "lg", "lp_x", "lg_reg", "lp_reg"}
)
MEMORY_COEFFICIENT_POLICIES: Final = ("constant", "linear-ramp")
UNCERTAINTY_SETTINGS: Final = (
    "uncertainty_hidden_multiplier",
    "uncertainty_log_scale_multiplier",
    "uncertainty_log_scale_offset",
)

CORRECTION_SETTINGS: Final = (
    "correction_midpoint",
    "correction_scale",
    "correction_uncertainty_inflation",
    "correction_uncertainty_scale",
    "correction_uncertainty_offset",
    "correction_hidden_multiplier",
    "correction_weight_init_scale",
)

_REFERENCE_STREAMS: Final = (
    (30, 10, 0.01),
    (30, 10, 0.70),
    (24, 8, 0.91),
    (18, 6, 0.97),
    (18, 6, 0.99),
)
_GRID4_ACTIONS: Final = ("north", "east", "south", "west")
_GRID6_ACTIONS: Final = ("north", "east", "south", "west", "north-east", "south-west")
_CORRECTED_OBJECTIVE_TERMS: Final = frozenset(
    {"lx_p", "lx_g", "lx_gt", "lp", "lg", "lg_reg", "lp_reg", "lp_x"}
)


class TemConfigurationError(ValueError):
    """A TEM configuration setting is missing, inactive, inadmissible or incompatible."""


def _checked_int(name: str, value: object, *, minimum: int | None = None) -> int:
    if isinstance(value, bool) or not isinstance(value, int):
        raise TemConfigurationError(f"{name} must be an integer")
    if minimum is not None and value < minimum:
        raise TemConfigurationError(f"{name} must be >= {minimum}")
    return value


def _checked_float(
    name: str,
    value: object,
    *,
    minimum: float | None = None,
    strictly_above: bool = False,
) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise TemConfigurationError(f"{name} must be a finite real number")
    result = float(value)
    if not math.isfinite(result):
        raise TemConfigurationError(f"{name} must be finite")
    if minimum is not None:
        if strictly_above and result <= minimum:
            raise TemConfigurationError(f"{name} must be greater than {minimum}")
        if not strictly_above and result < minimum:
            raise TemConfigurationError(f"{name} must be >= {minimum}")
    return result


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise TemConfigurationError(message)


def _checked_boolean_matrix(name: str, matrix: object, size: int) -> None:
    if not isinstance(matrix, tuple):
        raise TemConfigurationError(f"{name} must be a tuple of rows")
    if len(matrix) != size:
        raise TemConfigurationError(f"{name} must have {size} rows, got {len(matrix)}")
    for row_index, row in enumerate(matrix):
        if not isinstance(row, tuple) or len(row) != size:
            raise TemConfigurationError(f"{name}[{row_index}] must have {size} entries")
        for column_index, entry in enumerate(row):
            if not isinstance(entry, bool):
                raise TemConfigurationError(f"{name}[{row_index}][{column_index}] must be Boolean")


def _checked_schedule(name: str, schedule: object, size: int) -> None:
    if not isinstance(schedule, tuple):
        raise TemConfigurationError(f"{name} must be a tuple of integers")
    if len(schedule) != size:
        raise TemConfigurationError(f"{name} must have {size} entries, got {len(schedule)}")
    for index, value in enumerate(schedule):
        _checked_int(f"{name}[{index}]", value, minimum=1)


def _checked_penalty(
    term: str,
    active: bool,
    coefficient_name: str,
    coefficient: float | None,
    decay_name: str,
    decay: int | None,
) -> None:
    if active:
        _checked_float(coefficient_name, coefficient, minimum=0.0)
        _checked_int(decay_name, decay, minimum=1)
        return
    if coefficient is not None:
        raise TemConfigurationError(f"{coefficient_name} is supplied without active {term}")
    if decay is not None:
        raise TemConfigurationError(f"{decay_name} is supplied without active {term}")


@dataclass(frozen=True, slots=True)
class TemStreamSpec:
    """One structural stream: dimensions and sensory-filter initialization.

    ``retained_history`` is the initial retained-history coefficient
    ``rho_f`` in ``(0, 1)``; ``sensory_scale_logit`` is the initial logit
    ``beta_f`` of the learned sensory-scale scalar. Both specify
    initialization, not subsequently learned values.
    """

    d_g: int
    d_phase: int
    retained_history: float
    sensory_scale_logit: float = 1.0

    def __post_init__(self) -> None:
        d_g = _checked_int("d_g", self.d_g, minimum=1)
        d_phase = _checked_int("d_phase", self.d_phase, minimum=1)
        _require(d_phase <= d_g, "d_phase must not exceed d_g")
        retained_history = _checked_float("retained_history", self.retained_history)
        _require(
            0.0 < retained_history < 1.0,
            "retained_history must satisfy 0 < retained_history < 1",
        )
        _checked_float("sensory_scale_logit", self.sensory_scale_logit)


@dataclass(frozen=True, slots=True)
class TemConfig:
    """Complete logical TEM configuration for one composed invocation.

    The dataclass defaults exist only for keyword ergonomics; conditional and
    required settings without a specified default are rejected by
    ``validate`` when left unset (for example empty ``connectivity`` or an
    inactive correction setting).
    """

    # representation
    streams: tuple[TemStreamSpec, ...]
    d_c: int
    vocabulary_size: int
    actions: tuple[str, ...]
    transition: str
    action_mixing_dim: int | None = None
    action_mixing_hidden_bias: bool | None = None
    connectivity: tuple[tuple[bool, ...], ...] = ()
    decoding_stream: int = -1
    prior_init_scale: float = 0.5
    # attractor
    generative_iterations: tuple[int, ...] = ()
    inference_iterations: tuple[int, ...] = ()
    attractor_retention: float = 0.8
    generative_connectivity: tuple[tuple[bool, ...], ...] = ()
    inference_connectivity: tuple[tuple[bool, ...], ...] = ()
    # correction
    correction_enabled: bool = True
    correction_midpoint: float | None = None
    correction_scale: float | None = None
    correction_uncertainty_inflation: float | None = None
    correction_uncertainty_scale: float | None = None
    correction_uncertainty_offset: float | None = None
    correction_hidden_multiplier: int | None = None
    correction_weight_init_scale: float | None = None
    # uncertainty profile; network-only settings are inactive under "unit"
    generative_uncertainty: str = "network"
    uncertainty_hidden_multiplier: int | None = None
    uncertainty_log_scale_multiplier: float | None = None
    uncertainty_log_scale_offset: float | None = None
    # decoder
    decoder_hidden: int = 200
    decoder_scalar_init: float = 1.0
    # memory
    consolidation_window: int = 25
    memory_coefficient_policy: str = "constant"
    memory_retention_target: float = 0.9999
    memory_remembering_target: float = 0.5
    memory_retention_ramp_length: int | None = None
    memory_remembering_ramp_length: int | None = None
    memory_clip_bounds: tuple[float, float] | None = (-1.0, 1.0)
    # objective term activation
    objective_terms: frozenset[str] = frozenset()
    objective_ramp_length: int | None = None
    structural_l2_coefficient: float | None = None
    structural_l2_decay: int | None = None
    conjunctive_l1_coefficient: float | None = None
    conjunctive_l1_decay: int | None = None
    weight_regularization: bool = False

    def __post_init__(self) -> None:
        self.validate()

    # derived / read-only

    @property
    def total_structural(self) -> int:
        """Total structural dimension ``D_g = sum_f d_g^f``."""
        return sum(stream.d_g for stream in self.streams)

    @property
    def conjunctive_widths(self) -> tuple[int, ...]:
        """Per-stream conjunctive widths ``d_p^f = d_phase^f * d_c``."""
        return tuple(stream.d_phase * self.d_c for stream in self.streams)

    @property
    def total_conjunctive(self) -> int:
        """Combined conjunctive dimension across streams."""
        return sum(self.conjunctive_widths)

    @property
    def d_x(self) -> int:
        """Observation vocabulary size, derived from the identified vocabulary."""
        return self.vocabulary_size

    @property
    def resolved_decoding_stream(self) -> int:
        """Nonnegative index of the stream supplying sensory decoding."""
        return self._resolve_decoding_stream()

    def _resolve_decoding_stream(self) -> int:
        index = self.decoding_stream
        if isinstance(index, bool) or not isinstance(index, int):
            raise TemConfigurationError("decoding_stream must be an integer")
        stream_count = len(self.streams)
        resolved = stream_count - 1 if index == -1 else index
        if not 0 <= resolved < stream_count:
            raise TemConfigurationError(
                f"decoding_stream {index} does not resolve to one of {stream_count} streams"
            )
        return resolved

    # validation

    def validate(self) -> None:
        """Validate the complete configuration; raise on the first violation."""
        stream_count = self._validate_streams()
        d_c = _checked_int("d_c", self.d_c, minimum=2)
        vocabulary_size = _checked_int("vocabulary_size", self.vocabulary_size, minimum=1)
        capacity = d_c * (d_c - 1) // 2
        _require(
            vocabulary_size <= capacity,
            f"insufficient two-hot code capacity: vocabulary_size {vocabulary_size} "
            f"exceeds {capacity} distinct two-hot codes for d_c {d_c}",
        )
        self._validate_actions()
        self._validate_transition()
        _checked_boolean_matrix("connectivity", self.connectivity, stream_count)
        self._resolve_decoding_stream()
        _checked_float("prior_init_scale", self.prior_init_scale, minimum=0.0, strictly_above=True)
        self._validate_attractor(stream_count)
        self._validate_correction()
        self._validate_uncertainty()
        _checked_int("decoder_hidden", self.decoder_hidden, minimum=1)
        _checked_float("decoder_scalar_init", self.decoder_scalar_init)
        self._validate_memory()
        self._validate_objective()

    def _validate_streams(self) -> int:
        streams = self.streams
        if not isinstance(streams, tuple) or not streams:
            raise TemConfigurationError("streams must be a nonempty tuple of TemStreamSpec")
        for index, stream in enumerate(streams):
            if not isinstance(stream, TemStreamSpec):
                raise TemConfigurationError(f"streams[{index}] must be a TemStreamSpec")
        return len(streams)

    def _validate_actions(self) -> None:
        actions = self.actions
        if not isinstance(actions, tuple) or not actions:
            raise TemConfigurationError("actions must be a nonempty tuple of movement identities")
        for index, action in enumerate(actions):
            if not isinstance(action, str) or not action:
                raise TemConfigurationError(f"actions[{index}] must be a nonempty string")
        if len(set(actions)) != len(actions):
            raise TemConfigurationError("actions must be unique")

    def _validate_transition(self) -> None:
        if self.transition not in TRANSITIONS:
            raise TemConfigurationError(f"transition must be one of {TRANSITIONS}")
        if self.transition == "direct":
            if self.action_mixing_dim is not None:
                raise TemConfigurationError("action_mixing_dim is inactive for direct transitions")
            if self.action_mixing_hidden_bias is not None:
                raise TemConfigurationError(
                    "action_mixing_hidden_bias is inactive for direct transitions"
                )
            return
        _checked_int("action_mixing_dim", self.action_mixing_dim, minimum=1)
        if not isinstance(self.action_mixing_hidden_bias, bool):
            raise TemConfigurationError(
                "action_mixing_hidden_bias must be a Boolean for mixed transitions"
            )

    def _validate_attractor(self, stream_count: int) -> None:
        _checked_schedule("generative_iterations", self.generative_iterations, stream_count)
        _checked_schedule("inference_iterations", self.inference_iterations, stream_count)
        retention = _checked_float("attractor_retention", self.attractor_retention)
        _require(
            0.0 <= retention <= 1.0,
            "attractor_retention must satisfy 0 <= attractor_retention <= 1",
        )
        _checked_boolean_matrix(
            "generative_connectivity", self.generative_connectivity, stream_count
        )
        _checked_boolean_matrix("inference_connectivity", self.inference_connectivity, stream_count)

    def _validate_correction(self) -> None:
        if not isinstance(self.correction_enabled, bool):
            raise TemConfigurationError("correction_enabled must be a Boolean")
        if not self.correction_enabled:
            supplied = [name for name in CORRECTION_SETTINGS if getattr(self, name) is not None]
            if supplied:
                raise TemConfigurationError(
                    "inactive correction settings supplied: " + ", ".join(supplied)
                )
            return
        _checked_float("correction_midpoint", self.correction_midpoint, minimum=0.0)
        _checked_float("correction_scale", self.correction_scale, minimum=0.0, strictly_above=True)
        _checked_float(
            "correction_uncertainty_inflation",
            self.correction_uncertainty_inflation,
            minimum=0.0,
        )
        _checked_float(
            "correction_uncertainty_scale",
            self.correction_uncertainty_scale,
            minimum=0.0,
            strictly_above=True,
        )
        _checked_float("correction_uncertainty_offset", self.correction_uncertainty_offset)
        _checked_int("correction_hidden_multiplier", self.correction_hidden_multiplier, minimum=1)
        _checked_float(
            "correction_weight_init_scale",
            self.correction_weight_init_scale,
            minimum=0.0,
            strictly_above=True,
        )

    def _validate_uncertainty(self) -> None:
        if self.generative_uncertainty not in UNCERTAINTY_PROFILES:
            raise TemConfigurationError(
                f"generative_uncertainty must be one of {UNCERTAINTY_PROFILES}"
            )
        if self.generative_uncertainty == "unit":
            supplied = [name for name in UNCERTAINTY_SETTINGS if getattr(self, name) is not None]
            if supplied:
                raise TemConfigurationError(
                    "inactive uncertainty network settings supplied for the unit profile: "
                    + ", ".join(supplied)
                )
            return
        _checked_int("uncertainty_hidden_multiplier", self.uncertainty_hidden_multiplier, minimum=1)
        _checked_float(
            "uncertainty_log_scale_multiplier",
            self.uncertainty_log_scale_multiplier,
            minimum=0.0,
            strictly_above=True,
        )
        _checked_float("uncertainty_log_scale_offset", self.uncertainty_log_scale_offset)

    def _validate_memory(self) -> None:
        _checked_int("consolidation_window", self.consolidation_window, minimum=1)
        retention = _checked_float("memory_retention_target", self.memory_retention_target)
        _require(
            0.0 <= retention <= 1.0,
            "memory_retention_target must satisfy 0 <= memory_retention_target <= 1",
        )
        _checked_float("memory_remembering_target", self.memory_remembering_target, minimum=0.0)
        self._validate_memory_policy()
        bounds = self.memory_clip_bounds
        if bounds is None:
            return
        if not isinstance(bounds, tuple) or len(bounds) != 2:
            raise TemConfigurationError("memory_clip_bounds must be a (lower, upper) pair")
        lower = _checked_float("memory_clip_bounds[0]", bounds[0])
        upper = _checked_float("memory_clip_bounds[1]", bounds[1])
        _require(lower < upper, "memory_clip_bounds requires lower < upper")
        _require(lower <= 0.0 <= upper, "memory_clip_bounds must contain zero to preserve absence")

    def _validate_memory_policy(self) -> None:
        policy = self.memory_coefficient_policy
        if policy not in MEMORY_COEFFICIENT_POLICIES:
            raise TemConfigurationError(
                f"memory_coefficient_policy must be one of {MEMORY_COEFFICIENT_POLICIES}"
            )
        lengths = (self.memory_retention_ramp_length, self.memory_remembering_ramp_length)
        if policy == "constant":
            supplied = [
                name
                for name, value in zip(
                    ("memory_retention_ramp_length", "memory_remembering_ramp_length"),
                    lengths,
                    strict=True,
                )
                if value is not None
            ]
            if supplied:
                raise TemConfigurationError(
                    "ramp lengths are inactive under the constant coefficient policy: "
                    + ", ".join(supplied)
                )
            return
        _checked_int("memory_retention_ramp_length", self.memory_retention_ramp_length, minimum=1)
        _checked_int(
            "memory_remembering_ramp_length", self.memory_remembering_ramp_length, minimum=1
        )

    @property
    def memory_ramp_lengths(self) -> tuple[int | None, int | None]:
        """Per-coefficient ramp lengths for the declared coefficient policy."""
        if self.memory_coefficient_policy == "linear-ramp":
            return (self.memory_retention_ramp_length, self.memory_remembering_ramp_length)
        return (None, None)

    def _validate_objective(self) -> None:
        terms = self.objective_terms
        if not isinstance(terms, frozenset):
            raise TemConfigurationError("objective_terms must be a frozenset of term names")
        unknown = sorted(term for term in terms if term not in OBJECTIVE_TERMS)
        if unknown:
            raise TemConfigurationError(f"unknown objective terms: {unknown}")
        _require(
            "lp_x" not in terms or self.correction_enabled,
            "lp_x requires correction to be enabled",
        )
        _checked_penalty(
            "lg_reg",
            "lg_reg" in terms,
            "structural_l2_coefficient",
            self.structural_l2_coefficient,
            "structural_l2_decay",
            self.structural_l2_decay,
        )
        _checked_penalty(
            "lp_reg",
            "lp_reg" in terms,
            "conjunctive_l1_coefficient",
            self.conjunctive_l1_coefficient,
            "conjunctive_l1_decay",
            self.conjunctive_l1_decay,
        )
        if self.objective_ramp_length is not None:
            _checked_int("objective_ramp_length", self.objective_ramp_length, minimum=1)
        if not isinstance(self.weight_regularization, bool):
            raise TemConfigurationError("weight_regularization must be a Boolean")

    # effective settings

    def as_effective_settings(self) -> dict[str, object]:
        """Return effective settings and their origins as JSON-serialisable data.

        Origins are ``"explicit"`` for settings supplied to this contract and
        ``"derived"`` for read-only derived quantities. A resolver that
        selects a profile or applies overrides records that provenance at its
        own level; this contract does not infer it.
        """
        settings: dict[str, object] = {
            "streams": [
                {
                    "d_g": stream.d_g,
                    "d_phase": stream.d_phase,
                    "retained_history": stream.retained_history,
                    "sensory_scale_logit": stream.sensory_scale_logit,
                }
                for stream in self.streams
            ],
            "d_c": self.d_c,
            "vocabulary_size": self.vocabulary_size,
            "actions": list(self.actions),
            "transition": self.transition,
            "action_mixing_dim": self.action_mixing_dim,
            "action_mixing_hidden_bias": self.action_mixing_hidden_bias,
            "connectivity": [list(row) for row in self.connectivity],
            "decoding_stream": self.resolved_decoding_stream,
            "prior_init_scale": self.prior_init_scale,
            "generative_iterations": list(self.generative_iterations),
            "inference_iterations": list(self.inference_iterations),
            "attractor_retention": self.attractor_retention,
            "generative_connectivity": [list(row) for row in self.generative_connectivity],
            "inference_connectivity": [list(row) for row in self.inference_connectivity],
            "correction_enabled": self.correction_enabled,
            "correction_midpoint": self.correction_midpoint,
            "correction_scale": self.correction_scale,
            "correction_uncertainty_inflation": self.correction_uncertainty_inflation,
            "correction_uncertainty_scale": self.correction_uncertainty_scale,
            "correction_uncertainty_offset": self.correction_uncertainty_offset,
            "correction_hidden_multiplier": self.correction_hidden_multiplier,
            "correction_weight_init_scale": self.correction_weight_init_scale,
            "generative_uncertainty": self.generative_uncertainty,
            "uncertainty_hidden_multiplier": self.uncertainty_hidden_multiplier,
            "uncertainty_log_scale_multiplier": self.uncertainty_log_scale_multiplier,
            "uncertainty_log_scale_offset": self.uncertainty_log_scale_offset,
            "decoder_hidden": self.decoder_hidden,
            "decoder_scalar_init": self.decoder_scalar_init,
            "consolidation_window": self.consolidation_window,
            "memory_coefficient_policy": self.memory_coefficient_policy,
            "memory_retention_target": self.memory_retention_target,
            "memory_remembering_target": self.memory_remembering_target,
            "memory_retention_ramp_length": self.memory_retention_ramp_length,
            "memory_remembering_ramp_length": self.memory_remembering_ramp_length,
            "memory_clip_bounds": (
                None if self.memory_clip_bounds is None else list(self.memory_clip_bounds)
            ),
            "objective_terms": sorted(self.objective_terms),
            "objective_ramp_length": self.objective_ramp_length,
            "structural_l2_coefficient": self.structural_l2_coefficient,
            "structural_l2_decay": self.structural_l2_decay,
            "conjunctive_l1_coefficient": self.conjunctive_l1_coefficient,
            "conjunctive_l1_decay": self.conjunctive_l1_decay,
            "weight_regularization": self.weight_regularization,
        }
        derived: dict[str, object] = {
            "total_structural": self.total_structural,
            "conjunctive_widths": list(self.conjunctive_widths),
            "total_conjunctive": self.total_conjunctive,
            "d_x": self.d_x,
            "resolved_decoding_stream": self.resolved_decoding_stream,
        }
        origins: dict[str, str] = {name: "explicit" for name in settings}
        origins.update({name: "derived" for name in derived})
        return {
            "definition": "models.tem.configuration",
            "settings": settings,
            "derived": derived,
            "origins": origins,
        }

    # reference profiles

    @classmethod
    def reference(cls, family: str) -> TemConfig:
        """Resolve one complete paper/TF1 reference member (``grid4`` or ``grid6``)."""
        if family not in REFERENCE_FAMILIES:
            raise TemConfigurationError(
                f"unsupported TEM reference family {family!r}; "
                f"supported families are {REFERENCE_FAMILIES}"
            )
        stream_count = len(_REFERENCE_STREAMS)
        return cls(
            streams=tuple(
                TemStreamSpec(d_g=d_g, d_phase=d_phase, retained_history=retained_history)
                for d_g, d_phase, retained_history in _REFERENCE_STREAMS
            ),
            d_c=10,
            vocabulary_size=45,
            actions=_GRID4_ACTIONS if family == "grid4" else _GRID6_ACTIONS,
            transition="mixed",
            action_mixing_dim=15 if family == "grid4" else 20,
            action_mixing_hidden_bias=True,
            # Rows receive, columns source: stream f admits sources f' >= f.
            connectivity=tuple(
                tuple(source >= receiver for source in range(stream_count))
                for receiver in range(stream_count)
            ),
            decoding_stream=-1,
            prior_init_scale=0.5,
            generative_iterations=(5, 4, 3, 2, 1),
            inference_iterations=(5, 5, 5, 5, 5),
            attractor_retention=0.8,
            # Generative memory is hierarchical (source f' >= receiver f); the
            # sensory-cued inference memory declares its own full relation.
            generative_connectivity=tuple(
                tuple(source >= receiver for source in range(stream_count))
                for receiver in range(stream_count)
            ),
            inference_connectivity=tuple(
                tuple(True for _ in range(stream_count)) for _ in range(stream_count)
            ),
            correction_enabled=True,
            correction_midpoint=400,
            correction_scale=200,
            correction_uncertainty_inflation=10_000,
            correction_uncertainty_scale=6,
            correction_uncertainty_offset=-2,
            correction_hidden_multiplier=2,
            correction_weight_init_scale=0.1,
            generative_uncertainty="network",
            uncertainty_hidden_multiplier=2,
            uncertainty_log_scale_multiplier=6.0,
            uncertainty_log_scale_offset=-2.0,
            decoder_hidden=200,
            decoder_scalar_init=1.0,
            consolidation_window=25,
            memory_coefficient_policy="linear-ramp",
            memory_retention_target=0.9999,
            memory_remembering_target=0.5,
            memory_retention_ramp_length=200,
            memory_remembering_ramp_length=16_000,
            memory_clip_bounds=(-1.0, 1.0),
            objective_terms=_CORRECTED_OBJECTIVE_TERMS,
            objective_ramp_length=2000,
            structural_l2_coefficient=0.01,
            structural_l2_decay=40_000_000,
            conjunctive_l1_coefficient=0.02,
            conjunctive_l1_decay=4_000,
            weight_regularization=False,
        )


def two_hot_pairs(config: TemConfig) -> tuple[tuple[int, int], ...]:
    """Category-to-code pairs for the fixed injective two-hot encoder.

    Pairs are enumerated row-major lexicographically as ``(i, j)`` with
    ``i < j``; category index ``k`` takes the ``k``-th pair. The first
    ``vocabulary_size`` pairs are returned, so the mapping is injective within
    the capacity ``d_c * (d_c - 1) // 2`` enforced by ``TemConfig``.
    """
    d_c = config.d_c
    pairs = tuple((i, j) for i in range(d_c) for j in range(i + 1, d_c))
    _require(
        config.vocabulary_size <= len(pairs),
        f"insufficient two-hot code capacity: vocabulary_size {config.vocabulary_size} "
        f"exceeds {len(pairs)} distinct two-hot codes for d_c {d_c}",
    )
    return pairs[: config.vocabulary_size]


def two_hot_codes(config: TemConfig) -> tuple[tuple[int, ...], ...]:
    """Length-``d_c`` 0/1 two-hot code vectors, one per vocabulary category."""
    codes = []
    for first, second in two_hot_pairs(config):
        code = [0] * config.d_c
        code[first] = 1
        code[second] = 1
        codes.append(tuple(code))
    return tuple(codes)


def reference_profile(family: str) -> TemConfig:
    """Resolve a complete TEM reference profile; see :meth:`TemConfig.reference`."""
    return TemConfig.reference(family)
