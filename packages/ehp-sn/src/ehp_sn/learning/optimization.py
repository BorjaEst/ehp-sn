"""EHP optimization laws.

This module realizes the selected parameter-update laws of the EHP learning
profiles: ordinary Adam, the authors' Adam-atan2 and sparse SignSGD. The laws
are implemented explicitly instead of wrapping ``torch.optim`` because the
specification fixes the exact recurrence, bias correction, epsilon placement,
decay semantics and counter behaviour; a similarly named third-party optimizer
establishes nothing (``docs/specs/learning/optimization/foundations.md``).

Conventions realized here:

- Ordinary Adam applies coupled weight decay in the gradient term and places
  epsilon after bias correction (``adam.md``).
- The TensorFlow 1.15 reference member applies epsilon to the *uncorrected*
  second-moment denominator with a bias-corrected effective rate. It is a
  separately identified convention, not the ordinary EHP placement
  (``adam.md``, "Bias correction").
- Adam-atan2 applies decoupled multiplicative decay ``(1 - rate * decay)``, has
  no epsilon, bias-corrects the first moment outside the arctangent and the
  second moment inside its square root, and scales the rate by ``u / W`` during
  reference warmup (``adam-atan2.md``).
- Sparse SignSGD has no moments and no epsilon, aggregates supplied gradients
  before taking the sign, and applies both the sign step and decoupled decay to
  addressed rows only (``sparse-signsgd.md``). Addressing is explicit: a
  contribution is either a dense gradient with a Boolean address mask or an
  explicit ``{row_index: gradient}`` mapping, so an addressed row with an
  exactly zero gradient still receives the decay while unaddressed rows stay
  bitwise unchanged. A step with no addressed work commits nothing and does not
  advance the counter.
- A parameter that receives several gradient signals is updated once with the
  sum of those signals; the caller aggregates across the declared update scope
  before invoking ``step`` (``foundations.md``, parameter groups).
- A cycle with more than one optimizer effect is one committed cycle, not one
  per effect: :class:`JointOptimizers` applies every effect at one shared index
  and advances :class:`SharedCommitCounter` once (``foundations.md``,
  "Parameter update semantics").

All computations keep the parameter's dtype and never cast to float32.
"""

from __future__ import annotations

import math
from collections.abc import Callable, Hashable, Iterable, Mapping, Sequence
from dataclasses import dataclass
from numbers import Real
from typing import cast

import torch
from torch import Tensor

__all__ = [
    "Adam",
    "AdamAtan2",
    "AdamAtan2Config",
    "AdamConfig",
    "AdamTF1Config",
    "AddressedGradient",
    "JointOptimizers",
    "OptimizationError",
    "SharedCommitCounter",
    "SparseSignSGD",
    "SparseSignSGDConfig",
    "adam_atan2_update",
    "adam_tf1_update",
    "adam_update",
    "clip_global_l2",
    "validate_parameter_groups",
]


class OptimizationError(ValueError):
    """Raised when an optimization contract is violated."""


# ---------------------------------------------------------------------------
# Configuration validation
# ---------------------------------------------------------------------------


def _require_real(value: object, label: str) -> float:
    if isinstance(value, bool) or not isinstance(value, Real):
        raise OptimizationError(f"{label} must be a real number")
    parsed = float(value)
    if not math.isfinite(parsed):
        raise OptimizationError(f"{label} must be finite")
    return parsed


def _require_rate(value: object) -> float:
    parsed = _require_real(value, "learning rate")
    if parsed <= 0.0:
        raise OptimizationError("learning rate must be positive")
    return parsed


def _require_beta(value: object, label: str) -> float:
    parsed = _require_real(value, label)
    if not 0.0 <= parsed < 1.0:
        raise OptimizationError(f"{label} must lie in [0, 1)")
    return parsed


def _require_epsilon(value: object) -> float:
    parsed = _require_real(value, "epsilon")
    if parsed <= 0.0:
        raise OptimizationError("epsilon must be positive")
    return parsed


def _require_decay(value: object) -> float:
    parsed = _require_real(value, "weight decay")
    if parsed < 0.0:
        raise OptimizationError("weight decay must be nonnegative")
    return parsed


def _require_warmup(value: object) -> int:
    if isinstance(value, bool) or not isinstance(value, int) or value < 0:
        raise OptimizationError("warmup must be a nonnegative integer")
    return value


@dataclass(frozen=True, slots=True)
class AdamConfig:
    """Ordinary EHP Adam configuration (``adam.md``)."""

    rate: float
    beta1: float = 0.9
    beta2: float = 0.999
    epsilon: float = 1e-8
    weight_decay: float = 0.0

    def __post_init__(self) -> None:
        object.__setattr__(self, "rate", _require_rate(self.rate))
        object.__setattr__(self, "beta1", _require_beta(self.beta1, "beta1"))
        object.__setattr__(self, "beta2", _require_beta(self.beta2, "beta2"))
        object.__setattr__(self, "epsilon", _require_epsilon(self.epsilon))
        object.__setattr__(self, "weight_decay", _require_decay(self.weight_decay))


@dataclass(frozen=True, slots=True)
class AdamTF1Config:
    """TensorFlow 1.15 reference Adam configuration (``adam.md``, "Bias correction").

    The reference member is the documented TensorFlow API convention: the
    moments are ordinary Adam EMAs, epsilon is added to the *uncorrected*
    second-moment root, and the effective rate carries the bias correction.
    It is a separately identified member, not the ordinary EHP placement.
    """

    rate: float
    beta1: float = 0.9
    beta2: float = 0.999
    epsilon: float = 1e-8
    weight_decay: float = 0.0

    def __post_init__(self) -> None:
        object.__setattr__(self, "rate", _require_rate(self.rate))
        object.__setattr__(self, "beta1", _require_beta(self.beta1, "beta1"))
        object.__setattr__(self, "beta2", _require_beta(self.beta2, "beta2"))
        object.__setattr__(self, "epsilon", _require_epsilon(self.epsilon))
        object.__setattr__(self, "weight_decay", _require_decay(self.weight_decay))


@dataclass(frozen=True, slots=True)
class AdamAtan2Config:
    """Authors' Adam-atan2 configuration (``adam-atan2.md``).

    There is no epsilon field: the selected law has no ordinary Adam epsilon.
    """

    rate: float
    beta1: float = 0.9
    beta2: float = 0.95
    weight_decay: float = 1.0
    warmup: int = 0

    def __post_init__(self) -> None:
        object.__setattr__(self, "rate", _require_rate(self.rate))
        object.__setattr__(self, "beta1", _require_beta(self.beta1, "beta1"))
        object.__setattr__(self, "beta2", _require_beta(self.beta2, "beta2"))
        object.__setattr__(self, "weight_decay", _require_decay(self.weight_decay))
        object.__setattr__(self, "warmup", _require_warmup(self.warmup))


@dataclass(frozen=True, slots=True)
class SparseSignSGDConfig:
    """Sparse SignSGD configuration (``sparse-signsgd.md``).

    The law has no moments and no epsilon, so those settings are inactive and
    cannot be supplied.
    """

    rate: float
    weight_decay: float = 0.0

    def __post_init__(self) -> None:
        object.__setattr__(self, "rate", _require_rate(self.rate))
        object.__setattr__(self, "weight_decay", _require_decay(self.weight_decay))


@dataclass(frozen=True, slots=True)
class AddressedGradient:
    """A dense sparse-gradient contribution with an explicit addressed set.

    ``gradient`` carries the contribution's values and ``addressed`` marks
    exactly which leading rows it addresses; addressed rows are updated by the
    sign step and the decoupled decay even when their aggregated gradient is
    exactly zero (``sparse-signsgd.md`` "Sparse gradient representation").
    """

    gradient: Tensor
    addressed: Tensor

    def __post_init__(self) -> None:
        gradient = _require_tensor(self.gradient, "addressed gradient")
        if gradient.ndim < 1:
            raise OptimizationError("addressed gradients must have at least one dimension")
        addressed = self.addressed
        if not isinstance(addressed, Tensor) or addressed.dtype != torch.bool:
            raise OptimizationError("the addressed mask must be a boolean torch.Tensor")
        if addressed.shape != gradient.shape[:1]:
            raise OptimizationError(
                "the addressed mask must carry one flag per leading gradient row"
            )


@dataclass(slots=True)
class SharedCommitCounter:
    """Committed-update index shared by the optimizer effects of one cycle.

    A model cycle with several optimizer effects advances this index once
    (``foundations.md`` "Parameter update semantics"; ``execution.md``
    "Training budgets"). Constituent optimizers read the index for their
    schedules and never advance it; :class:`JointOptimizers` does.
    """

    updates: int = 0

    def __post_init__(self) -> None:
        if isinstance(self.updates, bool) or not isinstance(self.updates, int):
            raise OptimizationError("shared counter updates must be a nonnegative integer")
        if self.updates < 0:
            raise OptimizationError("shared counter updates must be a nonnegative integer")


# ---------------------------------------------------------------------------
# Tensor helpers
# ---------------------------------------------------------------------------


def _require_tensor(value: object, label: str) -> Tensor:
    if not isinstance(value, torch.Tensor):
        raise OptimizationError(f"{label} must be a torch.Tensor")
    return value


def _require_update_index(update_index: object) -> int:
    if isinstance(update_index, bool) or not isinstance(update_index, int) or update_index < 1:
        raise OptimizationError("update_index must be a positive integer")
    return update_index


def _require_matching_shapes(
    parameter: Tensor, gradient: Tensor, first: Tensor, second: Tensor
) -> None:
    if gradient.shape != parameter.shape:
        raise OptimizationError("gradient shape does not match the parameter shape")
    if first.shape != parameter.shape or second.shape != parameter.shape:
        raise OptimizationError("moment shapes do not match the parameter shape")


# ---------------------------------------------------------------------------
# Pure per-tensor laws
# ---------------------------------------------------------------------------


def adam_update(
    parameter: Tensor,
    gradient: Tensor,
    first: Tensor,
    second: Tensor,
    *,
    config: AdamConfig,
    update_index: int,
) -> tuple[Tensor, Tensor, Tensor]:
    """Apply one ordinary Adam update.

    Returns ``(parameter_new, first_new, second_new)`` for ``update_index = u``
    (1 on the first commit). Weight decay enters the gradient term (coupled) and
    epsilon is added to the bias-corrected second-moment root.
    """
    parameter = _require_tensor(parameter, "parameter")
    gradient = _require_tensor(gradient, "gradient")
    first = _require_tensor(first, "first moment")
    second = _require_tensor(second, "second moment")
    _require_matching_shapes(parameter, gradient, first, second)
    u = _require_update_index(update_index)

    beta1 = config.beta1
    beta2 = config.beta2
    effective_gradient = gradient + config.weight_decay * parameter

    first_new = beta1 * first + (1.0 - beta1) * effective_gradient
    second_new = beta2 * second + (1.0 - beta2) * effective_gradient * effective_gradient

    first_hat = first_new / (1.0 - beta1**u)
    second_hat = second_new / (1.0 - beta2**u)
    parameter_new = parameter - config.rate * first_hat / (torch.sqrt(second_hat) + config.epsilon)
    return parameter_new, first_new, second_new


def adam_tf1_update(
    parameter: Tensor,
    gradient: Tensor,
    first: Tensor,
    second: Tensor,
    *,
    config: AdamTF1Config,
    update_index: int,
) -> tuple[Tensor, Tensor, Tensor]:
    """Apply one TensorFlow-1.15-convention Adam update.

    Returns ``(parameter_new, first_new, second_new)`` for ``update_index = u``
    (1 on the first commit). With ``m``, ``v`` the ordinary Adam EMAs and any
    coupled decay entering the gradient term, the documented API convention is

    ``rate_u = rate * sqrt(1 - beta2**u) / (1 - beta1**u)`` and
    ``theta = parameter - rate_u * m / (sqrt(v) + epsilon)``:

    epsilon sits on the uncorrected second-moment root and the bias correction
    scales the rate (``adam.md``, "Bias correction"). This is a separately
    identified reference member, not the ordinary EHP placement.
    """
    parameter = _require_tensor(parameter, "parameter")
    gradient = _require_tensor(gradient, "gradient")
    first = _require_tensor(first, "first moment")
    second = _require_tensor(second, "second moment")
    _require_matching_shapes(parameter, gradient, first, second)
    u = _require_update_index(update_index)

    beta1 = config.beta1
    beta2 = config.beta2
    effective_gradient = gradient + config.weight_decay * parameter

    first_new = beta1 * first + (1.0 - beta1) * effective_gradient
    second_new = beta2 * second + (1.0 - beta2) * effective_gradient * effective_gradient

    effective_rate = config.rate * math.sqrt(1.0 - beta2**u) / (1.0 - beta1**u)
    parameter_new = parameter - effective_rate * first_new / (
        torch.sqrt(second_new) + config.epsilon
    )
    return parameter_new, first_new, second_new


def adam_atan2_update(
    parameter: Tensor,
    gradient: Tensor,
    first: Tensor,
    second: Tensor,
    *,
    config: AdamAtan2Config,
    update_index: int,
) -> tuple[Tensor, Tensor, Tensor]:
    """Apply one Adam-atan2 update.

    Returns ``(parameter_new, first_new, second_new)``. The decay is decoupled
    and multiplicative, there is no epsilon, and the effective rate is
    ``rate * u / W`` while ``0 < u <= W`` and ``rate`` afterwards.
    """
    parameter = _require_tensor(parameter, "parameter")
    gradient = _require_tensor(gradient, "gradient")
    first = _require_tensor(first, "first moment")
    second = _require_tensor(second, "second moment")
    _require_matching_shapes(parameter, gradient, first, second)
    u = _require_update_index(update_index)

    beta1 = config.beta1
    beta2 = config.beta2
    first_new = beta1 * first + (1.0 - beta1) * gradient
    second_new = beta2 * second + (1.0 - beta2) * gradient * gradient

    correction1 = 1.0 - beta1**u
    correction2 = 1.0 - beta2**u
    rate = config.rate * u / config.warmup if 0 < u <= config.warmup else config.rate

    root = torch.sqrt(second_new) / math.sqrt(correction2)
    direction = torch.atan2(first_new, root)
    parameter_new = (1.0 - rate * config.weight_decay) * parameter - (
        rate / correction1
    ) * direction
    return parameter_new, first_new, second_new


def clip_global_l2(gradients: Mapping[str, Tensor], threshold: float | None) -> dict[str, Tensor]:
    """Clip gradients by their global L2 norm.

    ``None`` disables scaling but still rejects nonfinite gradients. Otherwise
    the norm is computed over the complete supplied set; values at or below the
    threshold are unchanged and larger sets are scaled by ``threshold / G``.
    """
    if not isinstance(gradients, Mapping):
        raise OptimizationError("gradients must be a mapping")
    if threshold is not None:
        threshold = _require_real(threshold, "clipping threshold")
        if threshold <= 0.0:
            raise OptimizationError("clipping threshold must be positive")

    copies: dict[str, Tensor] = {}
    squared_total = 0.0
    for name, gradient in gradients.items():
        tensor = _require_tensor(gradient, f"gradient {name!r}")
        if not bool(torch.isfinite(tensor).all()):
            raise OptimizationError(f"gradient {name!r} is not finite")
        copies[name] = tensor.clone()
        squared_total += float(torch.sum(tensor.detach().to(torch.float64) ** 2).item())

    if threshold is None:
        return copies

    norm = math.sqrt(squared_total)
    if not math.isfinite(norm):
        raise OptimizationError("global L2 norm is not finite")
    if norm <= threshold:
        return copies
    scale = threshold / norm
    return {name: tensor * scale for name, tensor in copies.items()}


# ---------------------------------------------------------------------------
# Shared dense-optimizer machinery
# ---------------------------------------------------------------------------


def _validate_parameter_mapping(parameters: Mapping[str, Tensor]) -> dict[str, Tensor]:
    if not isinstance(parameters, Mapping):
        raise OptimizationError("parameters must be a mapping")
    validated: dict[str, Tensor] = {}
    for name, parameter in parameters.items():
        if not isinstance(name, str):
            raise OptimizationError("parameter names must be strings")
        validated[name] = _require_tensor(parameter, f"parameter {name!r}")
    return validated


def _validate_dense_gradient_set(
    parameters: Mapping[str, Tensor], gradients: Mapping[str, Tensor]
) -> None:
    if not isinstance(gradients, Mapping):
        raise OptimizationError("gradients must be a mapping")
    provided = set(gradients)
    expected = set(parameters)
    if provided != expected:
        missing = sorted(expected - provided)
        unexpected = sorted(provided - expected)
        details: list[str] = []
        if missing:
            details.append(f"missing {missing}")
        if unexpected:
            details.append(f"unexpected {unexpected}")
        raise OptimizationError(
            "dense optimizer requires exactly the declared gradient set: " + ", ".join(details)
        )
    for name, gradient in gradients.items():
        tensor = _require_tensor(gradient, f"gradient {name!r}")
        if tensor.shape != parameters[name].shape:
            raise OptimizationError(
                f"gradient {name!r} shape {tuple(tensor.shape)} does not match "
                f"parameter shape {tuple(parameters[name].shape)}"
            )


_UpdateRule = Callable[[Tensor, Tensor, Tensor, Tensor, int], tuple[Tensor, Tensor, Tensor]]


def _compute_dense(
    parameters: Mapping[str, Tensor],
    gradients: Mapping[str, Tensor],
    first: Mapping[str, Tensor],
    second: Mapping[str, Tensor],
    update_index: int,
    update: _UpdateRule,
) -> tuple[dict[str, Tensor], dict[str, Tensor], dict[str, Tensor]]:
    new_parameters: dict[str, Tensor] = {}
    new_first: dict[str, Tensor] = {}
    new_second: dict[str, Tensor] = {}
    with torch.no_grad():
        for name, parameter in parameters.items():
            theta, moment1, moment2 = update(
                parameter.detach(), gradients[name], first[name], second[name], update_index
            )
            for label, value in (
                ("parameter", theta),
                ("first moment", moment1),
                ("second moment", moment2),
            ):
                if not bool(torch.isfinite(value).all()):
                    raise OptimizationError(f"nonfinite {label} computed for {name!r}")
            new_parameters[name] = theta
            new_first[name] = moment1
            new_second[name] = moment2
    return new_parameters, new_first, new_second


def _commit_parameters(parameters: Mapping[str, Tensor], values: Mapping[str, Tensor]) -> None:
    with torch.no_grad():
        for name, value in values.items():
            parameters[name].data.copy_(value)


def _require_counter(state: Mapping[str, object]) -> int:
    if "updates" not in state:
        raise OptimizationError("optimizer state is missing 'updates'")
    value = state["updates"]
    if isinstance(value, bool) or not isinstance(value, int) or value < 0:
        raise OptimizationError("optimizer state 'updates' must be a nonnegative integer")
    return value


def _require_moment_map(
    state: Mapping[str, object], key: str, parameters: Mapping[str, Tensor]
) -> dict[str, Tensor]:
    if key not in state:
        raise OptimizationError(f"optimizer state is missing {key!r}")
    raw = state[key]
    if not isinstance(raw, Mapping):
        raise OptimizationError(f"optimizer state {key!r} must be a mapping")
    stored = cast(Mapping[object, object], raw)
    expected = set(parameters)
    if set(stored) != expected:
        raise OptimizationError(f"optimizer state {key!r} keys do not match the parameters")
    restored: dict[str, Tensor] = {}
    for name, parameter in parameters.items():
        value = stored[name]
        if not isinstance(value, torch.Tensor):
            raise OptimizationError(f"optimizer state {key!r}[{name!r}] must be a tensor")
        if value.shape != parameter.shape:
            raise OptimizationError(
                f"optimizer state {key!r}[{name!r}] shape does not match the parameter"
            )
        restored[name] = value.detach().to(device=parameter.device, dtype=parameter.dtype).clone()
    return restored


# ---------------------------------------------------------------------------
# Ordinary Adam
# ---------------------------------------------------------------------------


class Adam:
    """Ordinary EHP Adam over a named parameter mapping."""

    def __init__(
        self,
        parameters: Mapping[str, Tensor],
        config: AdamConfig,
        *,
        counter: SharedCommitCounter | None = None,
    ) -> None:
        if not isinstance(config, AdamConfig):
            raise OptimizationError("config must be an AdamConfig")
        if counter is not None and not isinstance(counter, SharedCommitCounter):
            raise OptimizationError("counter must be a SharedCommitCounter")
        self._parameters = _validate_parameter_mapping(parameters)
        self._config = config
        self._counter = counter
        self._first = {
            name: torch.zeros_like(parameter.detach())
            for name, parameter in self._parameters.items()
        }
        self._second = {
            name: torch.zeros_like(parameter.detach())
            for name, parameter in self._parameters.items()
        }
        self._updates = 0

    @property
    def counter(self) -> SharedCommitCounter | None:
        """Shared committed-update counter this optimizer is bound to, if any."""
        return self._counter

    def bind_counter(self, counter: SharedCommitCounter) -> None:
        """Bind to ``counter``; only the coordinating owner advances it."""
        if not isinstance(counter, SharedCommitCounter):
            raise OptimizationError("counter must be a SharedCommitCounter")
        self._counter = counter

    @property
    def updates(self) -> int:
        return self._updates if self._counter is None else self._counter.updates

    def step(self, gradients: Mapping[str, Tensor], *, clip_threshold: float | None = None) -> None:
        """Apply one commit and advance this optimizer's own counter.

        A counter-bound optimizer applies at the shared index chain and never
        advances the shared counter; :class:`JointOptimizers` does.
        """
        update_index = self.updates + 1
        self.apply(gradients, update_index=update_index, clip_threshold=clip_threshold)
        if self._counter is None:
            self._updates = update_index

    def apply(
        self,
        gradients: Mapping[str, Tensor],
        *,
        update_index: int,
        clip_threshold: float | None = None,
    ) -> bool:
        """Apply exactly one commit at ``update_index`` without advancing a counter."""
        index = _require_update_index(update_index)
        _validate_dense_gradient_set(self._parameters, gradients)
        processed = clip_global_l2(gradients, clip_threshold)

        def rule(
            parameter: Tensor, gradient: Tensor, first: Tensor, second: Tensor, position: int
        ) -> tuple[Tensor, Tensor, Tensor]:
            return adam_update(
                parameter, gradient, first, second, config=self._config, update_index=position
            )

        new_parameters, new_first, new_second = _compute_dense(
            self._parameters, processed, self._first, self._second, index, rule
        )
        if not new_parameters:
            return False
        _commit_parameters(self._parameters, new_parameters)
        self._first = new_first
        self._second = new_second
        return True

    def state_dict(self) -> dict[str, object]:
        return {
            "optimizer": "adam",
            "updates": self.updates,
            "first": {name: value.detach().clone() for name, value in self._first.items()},
            "second": {name: value.detach().clone() for name, value in self._second.items()},
        }

    def load_state_dict(self, state: Mapping[str, object]) -> None:
        if not isinstance(state, Mapping):
            raise OptimizationError("optimizer state must be a mapping")
        if state.get("optimizer") != "adam":
            raise OptimizationError("optimizer state does not belong to Adam")
        updates = _require_counter(state)
        first = _require_moment_map(state, "first", self._parameters)
        second = _require_moment_map(state, "second", self._parameters)
        self._first = first
        self._second = second
        if self._counter is None:
            self._updates = updates
        else:
            self._counter.updates = updates


# ---------------------------------------------------------------------------
# Adam-atan2
# ---------------------------------------------------------------------------


class AdamAtan2:
    """Authors' Adam-atan2 over a named parameter mapping."""

    def __init__(
        self,
        parameters: Mapping[str, Tensor],
        config: AdamAtan2Config,
        *,
        counter: SharedCommitCounter | None = None,
    ) -> None:
        if not isinstance(config, AdamAtan2Config):
            raise OptimizationError("config must be an AdamAtan2Config")
        if counter is not None and not isinstance(counter, SharedCommitCounter):
            raise OptimizationError("counter must be a SharedCommitCounter")
        self._parameters = _validate_parameter_mapping(parameters)
        self._config = config
        self._counter = counter
        self._first = {
            name: torch.zeros_like(parameter.detach())
            for name, parameter in self._parameters.items()
        }
        self._second = {
            name: torch.zeros_like(parameter.detach())
            for name, parameter in self._parameters.items()
        }
        self._updates = 0

    @property
    def counter(self) -> SharedCommitCounter | None:
        """Shared committed-update counter this optimizer is bound to, if any."""
        return self._counter

    def bind_counter(self, counter: SharedCommitCounter) -> None:
        """Bind to ``counter``; only the coordinating owner advances it."""
        if not isinstance(counter, SharedCommitCounter):
            raise OptimizationError("counter must be a SharedCommitCounter")
        self._counter = counter

    @property
    def updates(self) -> int:
        return self._updates if self._counter is None else self._counter.updates

    def step(self, gradients: Mapping[str, Tensor], *, clip_threshold: float | None = None) -> None:
        """Apply one commit and advance this optimizer's own counter.

        A counter-bound optimizer applies at the shared index chain and never
        advances the shared counter; :class:`JointOptimizers` does.
        """
        update_index = self.updates + 1
        self.apply(gradients, update_index=update_index, clip_threshold=clip_threshold)
        if self._counter is None:
            self._updates = update_index

    def apply(
        self,
        gradients: Mapping[str, Tensor],
        *,
        update_index: int,
        clip_threshold: float | None = None,
    ) -> bool:
        """Apply exactly one commit at ``update_index`` without advancing a counter."""
        index = _require_update_index(update_index)
        _validate_dense_gradient_set(self._parameters, gradients)
        processed = clip_global_l2(gradients, clip_threshold)

        def rule(
            parameter: Tensor, gradient: Tensor, first: Tensor, second: Tensor, position: int
        ) -> tuple[Tensor, Tensor, Tensor]:
            return adam_atan2_update(
                parameter, gradient, first, second, config=self._config, update_index=position
            )

        new_parameters, new_first, new_second = _compute_dense(
            self._parameters, processed, self._first, self._second, index, rule
        )
        if not new_parameters:
            return False
        _commit_parameters(self._parameters, new_parameters)
        self._first = new_first
        self._second = new_second
        return True

    def state_dict(self) -> dict[str, object]:
        return {
            "optimizer": "adam_atan2",
            "updates": self.updates,
            "first": {name: value.detach().clone() for name, value in self._first.items()},
            "second": {name: value.detach().clone() for name, value in self._second.items()},
        }

    def load_state_dict(self, state: Mapping[str, object]) -> None:
        if not isinstance(state, Mapping):
            raise OptimizationError("optimizer state must be a mapping")
        if state.get("optimizer") != "adam_atan2":
            raise OptimizationError("optimizer state does not belong to AdamAtan2")
        updates = _require_counter(state)
        first = _require_moment_map(state, "first", self._parameters)
        second = _require_moment_map(state, "second", self._parameters)
        self._first = first
        self._second = second
        if self._counter is None:
            self._updates = updates
        else:
            self._counter.updates = updates


# ---------------------------------------------------------------------------
# Sparse SignSGD
# ---------------------------------------------------------------------------


@dataclass
class _SparseAccumulator:
    """Per-parameter accumulation of explicitly addressed sparse contributions."""

    gradient: Tensor
    addressed: Tensor
    rows: dict[int, Tensor]


class SparseSignSGD:
    """Sparse SignSGD over a shared puzzle-embedding parameter mapping."""

    def __init__(
        self,
        parameters: Mapping[str, Tensor],
        config: SparseSignSGDConfig,
        *,
        counter: SharedCommitCounter | None = None,
    ) -> None:
        if not isinstance(config, SparseSignSGDConfig):
            raise OptimizationError("config must be a SparseSignSGDConfig")
        if counter is not None and not isinstance(counter, SharedCommitCounter):
            raise OptimizationError("counter must be a SharedCommitCounter")
        self._parameters = _validate_parameter_mapping(parameters)
        for name, parameter in self._parameters.items():
            if parameter.ndim < 1:
                raise OptimizationError(
                    f"sparse parameter {name!r} must have at least one dimension"
                )
        self._config = config
        self._counter = counter
        self._updates = 0

    @property
    def counter(self) -> SharedCommitCounter | None:
        """Shared committed-update counter this optimizer is bound to, if any."""
        return self._counter

    def bind_counter(self, counter: SharedCommitCounter) -> None:
        """Bind to ``counter``; only the coordinating owner advances it."""
        if not isinstance(counter, SharedCommitCounter):
            raise OptimizationError("counter must be a SharedCommitCounter")
        self._counter = counter

    @property
    def updates(self) -> int:
        return self._updates if self._counter is None else self._counter.updates

    def step(self, sparse_gradients: Mapping[Hashable, Mapping[str, object]]) -> None:
        """Apply one sparse commit, or none when no row is addressed.

        A step with no addressed work commits nothing and does not advance any
        counter, so a no-op never counts as an optimizer update
        (``sparse-signsgd.md`` "Sparse gradient representation").
        """
        update_index = self.updates + 1
        if self.apply(sparse_gradients, update_index=update_index) and self._counter is None:
            self._updates = update_index

    def apply(
        self,
        sparse_gradients: Mapping[Hashable, Mapping[str, object]],
        *,
        update_index: int,
    ) -> bool:
        """Apply exactly one commit at ``update_index`` without advancing a counter.

        Returns whether any parameter row was actually updated. Each
        contribution is an :class:`AddressedGradient` or a
        ``{row_index: gradient}`` mapping; a bare dense tensor is rejected
        because addressed rows are never inferred from gradient values.
        """
        _require_update_index(update_index)
        if not isinstance(sparse_gradients, Mapping):
            raise OptimizationError("sparse gradients must be a mapping")

        accumulators: dict[str, _SparseAccumulator] = {}
        for identifier, contribution in sparse_gradients.items():
            if not isinstance(contribution, Mapping):
                raise OptimizationError(f"sparse contribution {identifier!r} must be a mapping")
            for name, payload in contribution.items():
                if name not in self._parameters:
                    raise OptimizationError(f"sparse gradient names unknown parameter {name!r}")
                parameter = self._parameters[name]
                accumulator = accumulators.get(name)
                if accumulator is None:
                    accumulator = _SparseAccumulator(
                        gradient=torch.zeros_like(parameter.detach()),
                        addressed=torch.zeros(
                            parameter.shape[:1], dtype=torch.bool, device=parameter.device
                        ),
                        rows={},
                    )
                    accumulators[name] = accumulator
                self._accumulate(identifier, name, parameter, payload, accumulator)

        rate = self._config.rate
        decay = self._config.weight_decay
        new_values: dict[str, Tensor] = {}
        with torch.no_grad():
            for name, accumulator in accumulators.items():
                mask = accumulator.addressed
                if not bool(mask.any()):
                    continue
                gradient = accumulator.gradient.clone()
                for row_index, row_value in accumulator.rows.items():
                    gradient[row_index] = gradient[row_index] + row_value
                parameter = self._parameters[name].detach()
                updated = parameter.clone()
                updated[mask] = (1.0 - rate * decay) * parameter[mask] - rate * torch.sign(
                    gradient[mask]
                )
                if not bool(torch.isfinite(updated).all()):
                    raise OptimizationError(f"nonfinite parameter computed for {name!r}")
                new_values[name] = updated

        if not new_values:
            return False
        _commit_parameters(self._parameters, new_values)
        return True

    def _accumulate(
        self,
        identifier: Hashable,
        name: str,
        parameter: Tensor,
        payload: object,
        accumulator: _SparseAccumulator,
    ) -> None:
        if isinstance(payload, AddressedGradient):
            gradient = _require_tensor(payload.gradient, f"gradient {identifier!r}/{name!r}")
            if gradient.shape != parameter.shape:
                raise OptimizationError(
                    f"gradient {name!r} shape {tuple(gradient.shape)} does not match "
                    f"parameter shape {tuple(parameter.shape)}"
                )
            if not bool(torch.isfinite(gradient).all()):
                raise OptimizationError(f"gradient {identifier!r}/{name!r} is not finite")
            accumulator.gradient += gradient.detach().to(accumulator.gradient.dtype)
            accumulator.addressed |= payload.addressed.detach().to(accumulator.addressed.device)
            return
        if isinstance(payload, Mapping):
            self._accumulate_rows(identifier, name, parameter, payload, accumulator)
            return
        raise OptimizationError(
            f"gradient {identifier!r}/{name!r} needs an explicit addressed set: supply an "
            "AddressedGradient or a {row_index: gradient} mapping; addressed rows are not "
            "inferred from gradient values (learning.optimization.sparse-signsgd "
            "'Sparse gradient representation')"
        )

    @staticmethod
    def _accumulate_rows(
        identifier: Hashable,
        name: str,
        parameter: Tensor,
        payload: Mapping[object, object],
        accumulator: _SparseAccumulator,
    ) -> None:
        row_shape = parameter.shape[1:]
        for row_index, value in payload.items():
            if isinstance(row_index, bool) or not isinstance(row_index, int):
                raise OptimizationError(
                    f"sparse row index for {identifier!r}/{name!r} must be an integer"
                )
            if not 0 <= row_index < parameter.shape[0]:
                raise OptimizationError(
                    f"sparse row index {row_index} for {identifier!r}/{name!r} is out of range"
                )
            row = _require_tensor(value, f"gradient {identifier!r}/{name!r}[{row_index}]")
            if row.shape != row_shape:
                raise OptimizationError(
                    f"gradient {identifier!r}/{name!r}[{row_index}] shape {tuple(row.shape)} "
                    f"does not match the parameter row shape {tuple(row_shape)}"
                )
            if not bool(torch.isfinite(row).all()):
                raise OptimizationError(f"gradient {identifier!r}/{name!r} is not finite")
            detached = row.detach().to(accumulator.gradient.dtype)
            existing = accumulator.rows.get(row_index)
            accumulator.rows[row_index] = detached if existing is None else existing + detached
            accumulator.addressed[row_index] = True

    def state_dict(self) -> dict[str, object]:
        return {"optimizer": "sparse_sign_sgd", "updates": self.updates}

    def load_state_dict(self, state: Mapping[str, object]) -> None:
        if not isinstance(state, Mapping):
            raise OptimizationError("optimizer state must be a mapping")
        if state.get("optimizer") != "sparse_sign_sgd":
            raise OptimizationError("optimizer state does not belong to SparseSignSGD")
        if "first" in state or "second" in state:
            raise OptimizationError("sparse optimizer state has no moments")
        updates = _require_counter(state)
        if self._counter is None:
            self._updates = updates
        else:
            self._counter.updates = updates


# ---------------------------------------------------------------------------
# Coordinated optimizer effects
# ---------------------------------------------------------------------------


class JointOptimizers:
    """Apply several optimizer effects under one committed-update index.

    A model cycle with more than one optimizer effect -- for example an HRM
    segment training batch with its network and embedding effects -- is one
    committed cycle, not two (``foundations.md`` "Parameter update
    semantics"; ``execution.md`` "Training budgets"). Every constituent
    optimizer reads the same index for its schedules (Adam-atan2 warmup, the
    sparse schedule) and never advances the shared counter itself.
    """

    def __init__(
        self,
        effects: Sequence[object],
        counter: SharedCommitCounter | None = None,
    ) -> None:
        if isinstance(effects, (str, bytes)) or not isinstance(effects, Sequence):
            raise OptimizationError("effects must be a sequence of optimizer effects")
        if not effects:
            raise OptimizationError("at least one optimizer effect is required")
        if counter is None:
            counter = SharedCommitCounter()
        elif not isinstance(counter, SharedCommitCounter):
            raise OptimizationError("counter must be a SharedCommitCounter")
        bound: list[Adam | AdamAtan2 | SparseSignSGD] = []
        for effect in effects:
            if not isinstance(effect, (Adam, AdamAtan2, SparseSignSGD)):
                raise OptimizationError(
                    "every effect must be an Adam, Adam-atan2 or sparse SignSGD optimizer"
                )
            if effect.counter is None:
                effect.bind_counter(counter)
            elif effect.counter is not counter:
                raise OptimizationError(
                    "every effect must share the coordinator's committed-update counter"
                )
            bound.append(effect)
        self._effects = tuple(bound)
        self._counter = counter

    @property
    def updates(self) -> int:
        """Committed cycles applied through this coordinator."""
        return self._counter.updates

    def step(self, gradients: Sequence[object]) -> None:
        """Apply every effect at one shared index and advance the counter once.

        ``gradients[i]`` is the payload of ``effects[i]``: the dense gradient
        mapping for Adam or Adam-atan2, and the addressed sparse contributions
        for SparseSignSGD. Clipping is applied by the caller before a joint
        commit. The shared counter advances once, and only when an effect
        actually committed work. Payloads are validated as each effect applies,
        so validate them beforehand: a payload rejected after an earlier effect
        committed leaves that cycle uncommitted rather than incremented.
        """
        if isinstance(gradients, (str, bytes)) or not isinstance(gradients, Sequence):
            raise OptimizationError("one gradient payload is required per optimizer effect")
        if len(gradients) != len(self._effects):
            raise OptimizationError("one gradient payload is required per optimizer effect")
        update_index = self._counter.updates + 1
        committed = False
        for effect, payload in zip(self._effects, gradients, strict=True):
            if isinstance(effect, SparseSignSGD):
                committed |= effect.apply(
                    cast(Mapping[Hashable, Mapping[str, object]], payload),
                    update_index=update_index,
                )
            else:
                committed |= effect.apply(
                    cast(Mapping[str, Tensor], payload), update_index=update_index
                )
        if committed:
            self._counter.updates = update_index


# ---------------------------------------------------------------------------
# Parameter groups
# ---------------------------------------------------------------------------


def validate_parameter_groups(groups: Mapping[str, Iterable[str]]) -> None:
    """Validate that parameter groups are disjoint.

    Groups partition the authorized trainable set by optimizer membership. A
    parameter may appear in only one group; a shared parameter receives the sum
    of its incoming signals once, with the caller aggregating before ``step``.
    """
    if not isinstance(groups, Mapping):
        raise OptimizationError("parameter groups must be a mapping")
    seen: set[str] = set()
    for names in groups.values():
        for name in names:
            if name in seen:
                raise OptimizationError(f"parameter {name!r} appears in more than one group")
            seen.add(name)
