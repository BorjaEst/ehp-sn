"""TEM-t model composition (``models.tem-t.architecture``).

:class:`TemtModel` realizes the selected EHP operational TEM-t member: a
learned positional prior and empty experiential bank initialize each
environment, action-conditioned recurrence predicts the next position, and
position-key attention over already admitted sensory values supplies the
withheld-target prediction. Once the observation arrives, joint-cue landmark
retrieval corrects the position and supplies a distinct corrected
reconstruction.

Mechanism reuse (no equation is duplicated here):

* MC-06 ``action_conditioned_recurrence`` for ``e_PI = tanh(e W_a)``;
* MC-07 ``PairedBank`` and ``admit`` for storage and duplicate admission;
* MC-08 ``position_key_read`` for position-key sensory attention;
* MC-09 ``joint_cue_correction`` for joint landmark retrieval and the
  elementwise sigmoid gated correction.

The mechanisms apply ``beta(n) = (1 / sqrt(d_k)) * log(n)``, which is the
specified ``log(n) / sqrt(d_k)`` for ``n >= 1``.

EHP operational completions disclosed here (none is attributed to the
published authors):

* Sensory values are identity one-hot values, so ``v(x) = x`` and ``W_x`` is
  not a learned parameter.
* The sensory decoder is the single affine map ``W_d`` and ``b_d`` of shapes
  ``d_x x d_x`` and ``d_x`` mapping the retrieved read value to vocabulary
  logits (``models.tem-t.configuration`` "Sensory representation parameters").
* The correction gate is the single affine map ``W_c`` and ``b_c`` of shapes
  ``2 d_e x d_e`` and ``d_e``; the mechanism applies the elementwise sigmoid.
* Category identity used by duplicate admission is the observation's
  vocabulary index rendered as ``str(index)``.
* ``TemtState`` is frozen so callers cannot rebind its fields; the model owns
  the declared carry advance and performs it through a controlled internal
  rebinding (``_advance_position``). The paired bank is mutated only through
  admission.
* Gradients are truncated by :meth:`TemtModel.truncate`, which detaches the
  state and bank in place; it does not clear experience. Environment reset by
  :meth:`TemtModel.reset` clears the bank and re-establishes the learned prior.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass

import torch
from torch import Tensor, nn
from torch.nn import functional as F

from ehp_sn.mechanisms.memory.experience_bank import (
    PairedBank,
    joint_cue_correction,
    position_key_read,
)
from ehp_sn.mechanisms.memory.experience_bank import (
    admit as admit_pair,
)
from ehp_sn.mechanisms.recurrence import action_conditioned_recurrence

from .configuration import TemtConfig

__all__ = ["TemtAssimilation", "TemtModel", "TemtPrediction", "TemtState"]


@dataclass(frozen=True, slots=True)
class TemtState:
    """Declared TEM-t state categories for one environment.

    ``position`` is the corrected carry ``e_t``. ``bank`` is the paired
    experiential memory. Learned parameters are not held here.
    """

    position: Tensor
    bank: PairedBank

    def __post_init__(self) -> None:
        if not isinstance(self.position, Tensor) or self.position.ndim != 1:
            raise ValueError(
                "position must be a rank-1 tensor (models.tem-t.state-lifecycle 'Positional carry')"
            )


@dataclass(frozen=True, slots=True)
class TemtPrediction:
    """Withheld-target prediction formed before the destination is exposed."""

    logits_pi: Tensor
    positional_pi: Tensor


@dataclass(frozen=True, slots=True)
class TemtAssimilation:
    """Post-observation correction and its per-destination objective terms."""

    logits_correction: Tensor
    corrected_position: Tensor
    admitted: bool
    loss_terms: dict[str, Tensor]


def _advance_position(state: TemtState, position: Tensor) -> None:
    """Perform the model-owned carry advance on a frozen state.

    ``TemtState`` is frozen to prevent uncoordinated rebinding. The model owns
    the declared environmental carry transition, so it rebinds exactly this
    field; the bank remains mutable only through admission.
    """
    object.__setattr__(state, "position", position)


class TemtModel(nn.Module):
    """Selected EHP operational TEM-t member for one :class:`TemtConfig`."""

    def __init__(self, config: TemtConfig) -> None:
        super().__init__()
        if not isinstance(config, TemtConfig):
            raise TypeError("TemtModel requires a validated TemtConfig")
        self.config = config
        positional_dim = config.positional_dim
        vocabulary_size = config.vocabulary_size

        # Construction-time policy: nonconstant Gaussian prior and Xavier
        # movement/key projections (models.tem-t.configuration 'MCFG-02d').
        self.prior = nn.Parameter(torch.empty(positional_dim))
        nn.init.normal_(self.prior, mean=0.0, std=config.prior_init_scale)
        self.transition_matrices = nn.Parameter(
            torch.empty(len(config.actions), positional_dim, positional_dim)
        )
        nn.init.xavier_uniform_(self.transition_matrices)
        self.key_projection = nn.Parameter(torch.empty(positional_dim, config.key_dim))
        nn.init.xavier_uniform_(self.key_projection)
        # Single affine gate (2 d_e -> d_e); the joint-cue mechanism applies the
        # elementwise sigmoid. Single affine decoder (d_x -> d_x).
        self.gate = nn.Linear(2 * positional_dim, positional_dim)
        self.decoder = nn.Linear(vocabulary_size, vocabulary_size)

    # lifecycle

    def initialise(self) -> TemtState:
        """Return a new environment: learned prior and an empty bank."""
        bank = PairedBank(self.config.positional_dim, self.config.vocabulary_size)
        return TemtState(position=self.prior.clone(), bank=bank)

    def reset(self, state: TemtState) -> TemtState:
        """Clear environmental state and re-establish the learned prior.

        Parameters persist; only the positional carry and the bank are reset
        (``models.tem-t.state-lifecycle`` "State retention and reset").
        """
        self._validate_state(state)
        state.bank.clear()
        _advance_position(state, self.prior.clone())
        return state

    def truncate(self, state: TemtState) -> TemtState:
        """Detach state and bank at the truncation boundary without erasing them.

        Forward values and admitted entries are preserved; the preceding
        gradient history ends (``models.tem-t.state-lifecycle`` "Gradient
        history"). The state object is advanced in place, mirroring the
        declared carry and bank lifecycle.
        """
        self._validate_state(state)
        positions = state.bank.positions()
        sensory = state.bank.sensory()
        categories = state.bank.categories
        state.bank.clear()
        for position, value, category in zip(positions, sensory, categories, strict=True):
            state.bank.append(position.detach(), value.detach(), category)
        _advance_position(state, state.position.detach())
        return state

    # observation permissions

    def assimilate_initial(
        self, category_index: Tensor | int, state: TemtState
    ) -> TemtAssimilation:
        """Assimilate ``O_0`` with the prior and admit it before any movement.

        The empty-bank correction is bypassed, so the corrected position is the
        prior and no scored PI prediction or invented transition is produced
        (``models.tem-t.formulation`` "Initial-observation applicability").
        """
        self._validate_state(state)
        index = self._category_index(category_index)
        if len(state.bank) != 0:
            raise RuntimeError(
                "initial assimilation requires an empty bank "
                "(models.tem-t.state-lifecycle 'State initialization')"
            )
        prior = state.position
        # Empty-bank read is the zero vector; the decoder's learned prior
        # carries any unscored reconstruction.
        logits_correction = self._decode(self.read_sensory(prior, state.bank))
        admitted = self.admit(state.bank, prior, index)
        _advance_position(state, prior)
        return TemtAssimilation(
            logits_correction=logits_correction,
            corrected_position=prior,
            admitted=admitted,
            loss_terms={},
        )

    def predict(self, action_index: int, state: TemtState) -> TemtPrediction:
        """Predict arrival ``t+1`` before the destination observation exists.

        The signature exposes no observation and the bank is read-only.
        """
        self._validate_state(state)
        action_name = self._action_name(action_index)
        matrices: dict[object, Tensor] = {
            action: self.transition_matrices[position]
            for position, action in enumerate(self.config.actions)
        }
        previous_count = len(state.bank)
        snapshot = state.bank.positions().clone()
        positional_pi = action_conditioned_recurrence(state.position, action_name, matrices)
        retrieved = self.read_sensory(positional_pi, state.bank)
        logits_pi = self._decode(retrieved)
        if len(state.bank) != previous_count or not torch.equal(state.bank.positions(), snapshot):
            raise RuntimeError(
                "predict must not write the experiential bank "
                "(models.tem-t.architecture 'Information inputs and outputs')"
            )
        return TemtPrediction(logits_pi=logits_pi, positional_pi=positional_pi)

    def assimilate(
        self,
        category_index: Tensor | int,
        prediction: TemtPrediction,
        state: TemtState,
    ) -> TemtAssimilation:
        """Correct the position from the actual observation and admit it.

        The corrected reconstruction reads the bank before admission, so it is
        distinct from the withheld-target prediction and never replaces it
        (``models.tem-t.formulation`` "TEM-t objective configuration").
        """
        self._validate_state(state)
        index = self._category_index(category_index)
        self._validate_prediction(prediction)

        corrected, _landmark = joint_cue_correction(
            prediction.positional_pi,
            self._one_hot(index),
            state.bank,
            self.key_projection,
            self.gate,
            normalization_epsilon=self.config.normalization_epsilon,
        )
        logits_correction = self._decode(self.read_sensory(corrected, state.bank))
        admitted = self.admit(state.bank, corrected, index)
        _advance_position(state, corrected)

        categorical_pi = -F.log_softmax(prediction.logits_pi, dim=-1)[index]
        categorical_correction = -F.log_softmax(logits_correction, dim=-1)[index]
        position_term = (
            self.config.lambda_position * (corrected - prediction.positional_pi).pow(2).sum()
        )
        state_term = self.config.lambda_state * corrected.pow(2).sum()
        loss_terms = {
            "categorical_pi": categorical_pi,
            "categorical_correction": categorical_correction,
            "position": position_term,
            "state": state_term,
        }
        return TemtAssimilation(
            logits_correction=logits_correction,
            corrected_position=corrected,
            admitted=admitted,
            loss_terms=loss_terms,
        )

    def step(
        self, category_index: Tensor | int, action_index: int, state: TemtState
    ) -> tuple[TemtPrediction, TemtAssimilation]:
        """Predict first, then assimilate the now-available observation."""
        prediction = self.predict(action_index, state)
        assimilation = self.assimilate(category_index, prediction, state)
        return prediction, assimilation

    # objective

    def objective(self, step_terms: Sequence[Mapping[str, Tensor]]) -> Tensor:
        """Return the selected batch objective.

        Each element of ``step_terms`` is one actual sequence's terms; its
        tensor entries sum over that sequence's actual transition destinations
        (``models.tem-t.formulation`` "TEM-t objective configuration"). The
        temporal sums are not divided by window length, the batch mean divides
        by the actual ``b = len(step_terms)`` and the parameter regularizer is
        added exactly once per batch.
        """
        penalty = self._parameter_penalty()
        if not step_terms:
            return penalty
        totals: list[Tensor] = []
        for terms in step_terms:
            total: Tensor | None = None
            for value in terms.values():
                contribution = value.sum()
                total = contribution if total is None else total + contribution
            if total is None:
                total = torch.zeros((), dtype=self.prior.dtype, device=self.prior.device)
            totals.append(total)
        return torch.stack(totals).sum() / len(totals) + penalty

    def _parameter_penalty(self) -> Tensor:
        squares = [parameter.pow(2).sum() for parameter in self.parameters()]
        if not squares:
            return torch.zeros((), dtype=self.prior.dtype, device=self.prior.device)
        return self.config.lambda_weight * torch.stack(squares).sum()

    # model-owned admission and retrieval

    def admit(self, bank: PairedBank, position: Tensor, category_index: Tensor | int) -> bool:
        """Apply the configured duplicate predicate and append on a non-duplicate."""
        self._validate_bank(bank)
        self._validate_position(position)
        index = self._category_index(category_index)
        return admit_pair(
            bank,
            position,
            self._one_hot(index),
            str(index),
            threshold=self.config.admission_threshold,
            cosine_epsilon=self.config.cosine_epsilon,
        )

    def read_sensory(self, position: Tensor, bank: PairedBank) -> Tensor:
        """Return the position-key attention read over admitted sensory values.

        An empty bank returns a zero vector without evaluating ``log(0)``; a
        sole entry returns that entry's value (``models.tem-t.formulation``
        "Scientific definition").
        """
        self._validate_position(position)
        self._validate_bank(bank)
        if len(bank) == 0:
            return torch.zeros(
                self.config.vocabulary_size,
                dtype=self.prior.dtype,
                device=self.prior.device,
            )
        retrieved = position_key_read(
            position,
            bank,
            self.key_projection,
            normalization_epsilon=self.config.normalization_epsilon,
        )
        return retrieved.to(dtype=self.prior.dtype, device=self.prior.device)

    # validation internals

    def _category_index(self, category_index: Tensor | int) -> int:
        index = self._as_int(category_index, "category_index")
        if not 0 <= index < self.config.vocabulary_size:
            raise ValueError(
                f"category_index outside the observation vocabulary ({_vocabulary_msg()})"
            )
        return index

    def _action_name(self, action_index: int) -> str:
        index = self._as_int(action_index, "action_index")
        if not 0 <= index < len(self.config.actions):
            raise ValueError(
                "action_index outside the interpreted action domain "
                "(models.tem-t.configuration 'Positional representation parameters')"
            )
        return self.config.actions[index]

    @staticmethod
    def _as_int(value: Tensor | int, name: str) -> int:
        if isinstance(value, Tensor):
            if value.ndim != 0:
                raise ValueError(f"{name} must be a single integer")
            if value.dtype.is_floating_point or value.dtype.is_complex:
                raise ValueError(f"{name} must use an integer dtype, not a floating dtype")
            if value.dtype == torch.bool:
                raise ValueError(f"{name} must be an integer, not a Boolean")
            scalar = value.item()
            if isinstance(scalar, bool) or not isinstance(scalar, int):
                raise ValueError(f"{name} must be an integer")
            return scalar
        if isinstance(value, bool) or not isinstance(value, int):
            raise ValueError(f"{name} must be an integer")
        return value

    def _one_hot(self, index: int) -> Tensor:
        return F.one_hot(torch.tensor(index, dtype=torch.long), self.config.vocabulary_size).to(
            dtype=self.prior.dtype, device=self.prior.device
        )

    def _decode(self, values: Tensor) -> Tensor:
        return self.decoder(values.to(dtype=self.prior.dtype, device=self.prior.device))

    def _validate_position(self, position: Tensor) -> None:
        if not isinstance(position, Tensor) or position.shape != (self.config.positional_dim,):
            raise ValueError(
                "position must match the configured positional dimension "
                "(models.tem-t.configuration 'Positional dimension')"
            )

    def _validate_bank(self, bank: PairedBank) -> None:
        if not isinstance(bank, PairedBank):
            raise TypeError("bank must be a PairedBank")
        if (
            bank.positional_dim != self.config.positional_dim
            or bank.vocabulary_size != self.config.vocabulary_size
        ):
            raise ValueError(
                "bank dimensions are incompatible with the model configuration "
                "(models.tem-t.configuration 'MCFG-02f')"
            )

    def _validate_state(self, state: TemtState) -> None:
        if not isinstance(state, TemtState):
            raise TypeError("state must be a TemtState")
        self._validate_position(state.position)
        self._validate_bank(state.bank)

    def _validate_prediction(self, prediction: TemtPrediction) -> None:
        if not isinstance(prediction, TemtPrediction):
            raise TypeError("prediction must be a TemtPrediction")
        if prediction.positional_pi.shape != (self.config.positional_dim,):
            raise ValueError("prediction positional_pi does not match the positional dimension")
        if prediction.logits_pi.shape != (self.config.vocabulary_size,):
            raise ValueError("prediction logits_pi does not match the vocabulary size")


def _vocabulary_msg() -> str:
    return "models.tem-t.configuration 'Sensory representation parameters'"
