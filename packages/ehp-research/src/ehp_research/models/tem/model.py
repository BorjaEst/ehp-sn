"""TEM deterministic model composition (``models.tem.architecture``).

:class:`TemModel` composes the reusable mechanisms into the ordinary
deterministic _Cell_/TF1 prediction-assimilation loop. The permission boundary
of ``models.tem.architecture`` is structural, not merely an execution order:

* :meth:`TemModel.predict` is the pre-observation path. It propagates the
  carried structural state under the arriving movement, forms the
  path-integrated ``g_PI`` distribution, reads the generative memory, and
  decodes the next-observation prediction ``x_gt``. It never writes memory and
  never consumes an observation.
* :meth:`TemModel.assimilate` runs only once the observation is available. It
  filters the observation, optionally performs the sensory-cued read and
  normalized precision fusion, forms the corrected conjunction ``p_t``, writes
  the oriented associative memories and returns the corrected reconstruction
  ``x_p`` and retrieval ``x_g``.
* :meth:`TemModel.initialise` assimilates ``O_0`` against the learned prior
  without inventing a movement or scoring a prediction.

Composed mechanisms: MC-02 sensory filtering/conjunction
(:class:`ehp_sn.mechanisms.representation.TEMSensoryFiltering`), MC-01
structural propagation and uncertainty, MC-03 scheduled attractor retrieval,
MC-04 oriented associative update and MC-05 normalized Gaussian fusion.

EHP operational completions disclosed here (none of these is attributed to the
reference implementation):

* The sensory mechanism realizes the reference per-stream scalar sensory scale
  ``w_p^f = sigmoid(beta_f)``; the conjunction is the fixed elementwise
  product of the selected structural coordinates and the scaled normalized
  sensory vector. The conjunction is nonzero at construction.
* Structural and conjunctive carry is stored as a per-stream tuple of vectors
  (:class:`ehp_research.models.tem.state.TemState`), not as one padded vector.
* The corrected-structural conjunction reuses the mechanism's fixed
  repeat/tile alignment applied to the sensory vector returned by the single
  filter forward call, so the retained-history filter is not advanced twice.
* Associative memory coefficients follow the configured policy: ``constant``
  supplies the base targets, and ``linear-ramp`` applies
  :func:`effective_memory_coefficients` at ``state.source_window_index`` with
  the declared per-coefficient ramp lengths.
* The correction schedule progression is ``state.source_window_index`` (the
  selected TF1 convention), not the committed optimizer count.
* ``TemConfig`` declares two independent Boolean connectivity relations:
  ``generative_connectivity`` supplies the generative-memory read and write
  mask, and ``inference_connectivity`` supplies the sensory-cued inference
  read and write mask.
* Within a truncated window, oriented contributions accumulate through the
  unclipped linear recurrence; with constant coefficients this equals the
  explicit ``lambda^B M_0 + sum_i lambda^{B-i} D_i`` accumulation. The
  configured clip bounds are applied once at the window boundary in
  :meth:`ehp_research.models.tem.state.TemState.truncate`, so intermediate
  reads are not clipped. No factorized fast-memory bank is realized and no
  equivalence to one is claimed.
* At the initial-observation boundary the learned prior
  ``N(mu_0, diag(e^{2 l_0}))`` plays the path-integrated role in normalized
  fusion; no movement is propagated.
* Initialisation returns an unscored ``logits_gt`` decoded from the retrieval
  built from the prior structural state against the empty generative memory;
  it carries no movement and is never scored (``terms`` is ``None``).
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass

import torch
from torch import Tensor, nn
from torch.nn import functional as F

from ehp_sn.mechanisms.memory.associative import attractor_retrieval, oriented_update
from ehp_sn.mechanisms.recurrence import (
    direct_action_projection,
    fixed_diagonal_uncertainty,
    mixed_action_projection,
    state_dependent_uncertainty,
    tem_structural_propagation,
)
from ehp_sn.mechanisms.representation import TEMSensoryFiltering
from ehp_sn.mechanisms.state_estimation import gaussian_fusion

from .configuration import TemConfig
from .objective import TemStepTerms
from .state import TemState, effective_memory_coefficients

__all__ = ["Assimilation", "Prediction", "TemModel"]


@dataclass(frozen=True, slots=True)
class Prediction:
    """Pre-observation prediction retained for the destination observation.

    ``structural_pi`` is the path-integrated mean and ``std_pi`` its positive
    diagonal standard deviation, both flattened over the structural streams.
    ``logits`` is the decoded next-observation prediction ``x_gt``.
    """

    logits: Tensor
    structural_pi: Tensor
    std_pi: Tensor


@dataclass(frozen=True, slots=True)
class Assimilation:
    """Post-observation outcome for one arrival position.

    ``terms`` is populated only when a scored prediction was supplied and
    carries every objective input required by
    :class:`ehp_research.models.tem.objective.TemObjective`.
    """

    corrected_structural: tuple[Tensor, ...]
    conjunctions: tuple[Tensor, ...]
    logits_p: Tensor
    logits_g: Tensor
    logits_gt: Tensor
    terms: TemStepTerms | None


class _UncertaintyNetwork(nn.Module):
    """Path-integration uncertainty law ``exp(r tanh(U ELU(B sg(g) + b) + c) + o)``."""

    def __init__(self, width: int, hidden: int, scale: float, offset: float) -> None:
        super().__init__()
        self.scale = scale
        self.offset = offset
        self.weight = nn.Parameter(torch.empty(hidden, width))
        self.bias = nn.Parameter(torch.zeros(hidden))
        self.output_weight = nn.Parameter(torch.empty(width, hidden))
        self.output_bias = nn.Parameter(torch.zeros(width))
        nn.init.xavier_uniform_(self.weight)
        nn.init.xavier_uniform_(self.output_weight)

    def forward(self, previous: Tensor) -> Tensor:
        return state_dependent_uncertainty(
            previous,
            self.weight,
            self.bias,
            self.output_weight,
            self.output_bias,
            self.scale,
            self.offset,
        )


class _CorrectionMeanNetwork(nn.Module):
    """Sensory-cued mean: affine-ELU-affine over averaged conjunctive values."""

    def __init__(self, input_width: int, width: int, hidden: int, init_scale: float) -> None:
        super().__init__()
        self.input = nn.Linear(input_width, hidden)
        self.output = nn.Linear(hidden, width)
        nn.init.trunc_normal_(self.output.weight, std=init_scale)
        nn.init.zeros_(self.output.bias)

    def forward(self, averaged: Tensor) -> tuple[Tensor, Tensor]:
        raw = self.output(F.elu(self.input(averaged)))
        return torch.clamp(raw, -1.0, 1.0), raw


class _CorrectionUncertaintyNetwork(nn.Module):
    """Correction uncertainty with detached diagnostics and ramp inflation."""

    def __init__(
        self,
        width: int,
        hidden: int,
        scale: float,
        offset: float,
        inflation: float,
        init_scale: float,
    ) -> None:
        super().__init__()
        self.scale = scale
        self.offset = offset
        self.inflation = inflation
        self.input = nn.Linear(2, hidden)
        self.output = nn.Linear(hidden, width)
        nn.init.trunc_normal_(self.output.weight, std=init_scale)
        nn.init.zeros_(self.output.bias)

    def forward(self, diagnostics: Tensor, schedule: Tensor) -> Tensor:
        hidden = F.elu(self.input(diagnostics))
        log_scale = self.scale * torch.tanh(self.output(hidden)) + self.offset
        return torch.exp(log_scale) + (1.0 - schedule) * self.inflation


class _SensoryDecoder(nn.Module):
    """Shared decoder ``softmax(W2 ELU(W1 (w_x T^T p + b_x)) + b2)``."""

    def __init__(self, code_dim: int, hidden: int, vocabulary: int, scalar_init: float) -> None:
        super().__init__()
        self.code_dim = code_dim
        self.scalar = nn.Parameter(torch.tensor(float(scalar_init)))
        self.sensory_bias = nn.Parameter(torch.zeros(code_dim))
        self.input = nn.Linear(code_dim, hidden)
        self.output = nn.Linear(hidden, vocabulary)

    def forward(self, conjunction: Tensor, phase_dim: int) -> Tensor:
        aggregated = conjunction.reshape(phase_dim, self.code_dim).sum(dim=0)
        return self.output(F.elu(self.input(self.scalar * aggregated + self.sensory_bias)))


def _required_float(value: float | None, name: str) -> float:
    if value is None:
        raise RuntimeError(
            f"{name} is required when correction is active (models.tem.configuration)"
        )
    return value


def _required_int(value: int | None, name: str) -> int:
    if value is None:
        raise RuntimeError(
            f"{name} is required when correction is active (models.tem.configuration)"
        )
    return value


def _require_finite(value: Tensor, what: str) -> None:
    if not torch.isfinite(value).all():
        raise RuntimeError(
            f"{what} is nonfinite; TEM requires finite tensors "
            "(models.tem.verification 'Reference-profile qualification')"
        )


def _validate_construction(config: TemConfig) -> None:
    """Reject incompatible declarations before any parameter is created."""
    if not isinstance(config, TemConfig):
        raise TypeError("TemModel requires a validated TemConfig (models.tem.configuration)")
    count = len(config.streams)
    if (
        len(config.generative_iterations) != count
        or len(config.inference_iterations) != count
        or len(config.connectivity) != count
        or len(config.generative_connectivity) != count
        or len(config.inference_connectivity) != count
    ):
        raise ValueError(
            "stream counts must agree across streams, schedules and connectivity "
            "(models.tem.verification 'Computational correspondence')"
        )
    if "lp_x" in config.objective_terms and not config.correction_enabled:
        raise ValueError(
            "lp_x requires correction to be enabled (models.tem.configuration 'Learning parameters')"
        )


class TemModel(nn.Module):
    """Deterministic TEM composition over one :class:`TemConfig`."""

    sensory: TEMSensoryFiltering
    decoder: _SensoryDecoder
    action_projection: nn.Parameter
    bias_projection: nn.Parameter | None
    hidden_bias: nn.Parameter | None
    transition_connectivity: Tensor
    generative_connectivity_mask: Tensor
    inference_connectivity_mask: Tensor
    zero_hidden_bias: Tensor
    generative_uncertainty_networks: nn.ModuleList | None
    correction_mean_networks: nn.ModuleList | None
    correction_uncertainty_networks: nn.ModuleList | None

    def __init__(self, config: TemConfig) -> None:
        super().__init__()
        _validate_construction(config)
        self.config = config
        self.streams = len(config.streams)
        self.d_c = config.d_c
        self.decoding_stream = config.resolved_decoding_stream
        self._structural_sizes = tuple(stream.d_g for stream in config.streams)
        self._phase_sizes = tuple(stream.d_phase for stream in config.streams)
        self._conjunctive_sizes = config.conjunctive_widths
        self._structural_offsets = _offsets(self._structural_sizes)
        self._conjunctive_offsets = _offsets(self._conjunctive_sizes)
        self._generative_connectivity = tuple(
            frozenset(source for source, allowed in enumerate(row) if allowed)
            for row in config.generative_connectivity
        )
        self._inference_connectivity = tuple(
            frozenset(source for source, allowed in enumerate(row) if allowed)
            for row in config.inference_connectivity
        )

        self.sensory = TEMSensoryFiltering(
            num_categories=config.vocabulary_size,
            code_dim=config.d_c,
            rho=[stream.retained_history for stream in config.streams],
            phase_dims=self._phase_sizes,
            structural_dims=self._structural_sizes,
            encoder="two-hot",
            update_policy="every-observation",
            sensory_scale_logit=[stream.sensory_scale_logit for stream in config.streams],
        )
        self.prior_mean = nn.Parameter(_truncated_normal(config.total_structural, config))
        self.prior_log_scale = nn.Parameter(_truncated_normal(config.total_structural, config))
        self.register_buffer(
            "transition_connectivity",
            _block_mask(config.connectivity, self._structural_sizes, dtype=torch.float32),
            persistent=True,
        )
        self.register_buffer(
            "generative_connectivity_mask",
            _block_mask(config.generative_connectivity, self._conjunctive_sizes, dtype=torch.bool),
            persistent=True,
        )
        self.register_buffer(
            "inference_connectivity_mask",
            _block_mask(config.inference_connectivity, self._conjunctive_sizes, dtype=torch.bool),
            persistent=True,
        )

        total_structural = config.total_structural
        action_count = len(config.actions)
        if config.transition == "mixed":
            mixing_dim = config.action_mixing_dim
            if mixing_dim is None:  # pragma: no cover - TemConfig invariant
                raise ValueError("mixed transitions require action_mixing_dim")
            self.action_projection = nn.Parameter(torch.zeros(total_structural**2, mixing_dim))
            self.bias_projection = nn.Parameter(torch.empty(mixing_dim, action_count))
            nn.init.xavier_uniform_(self.bias_projection)
            if config.action_mixing_hidden_bias:
                self.hidden_bias = nn.Parameter(torch.zeros(mixing_dim))
            else:
                self.hidden_bias = None
            self.register_buffer("zero_hidden_bias", torch.zeros(mixing_dim), persistent=True)
        else:
            self.action_projection = nn.Parameter(torch.zeros(total_structural**2, action_count))
            self.bias_projection = None
            self.hidden_bias = None
            self.register_buffer("zero_hidden_bias", torch.zeros(1), persistent=True)

        if config.generative_uncertainty == "network":
            self.generative_uncertainty_networks = nn.ModuleList(
                _UncertaintyNetwork(
                    width,
                    _required_int(
                        config.uncertainty_hidden_multiplier, "uncertainty_hidden_multiplier"
                    )
                    * width,
                    _required_float(
                        config.uncertainty_log_scale_multiplier,
                        "uncertainty_log_scale_multiplier",
                    ),
                    _required_float(
                        config.uncertainty_log_scale_offset, "uncertainty_log_scale_offset"
                    ),
                )
                for width in self._structural_sizes
            )
        else:
            self.generative_uncertainty_networks = None

        if config.correction_enabled:
            hidden_multiplier = _required_int(
                config.correction_hidden_multiplier, "correction_hidden_multiplier"
            )
            init_scale = _required_float(
                config.correction_weight_init_scale, "correction_weight_init_scale"
            )
            self.correction_mean_networks = nn.ModuleList(
                _CorrectionMeanNetwork(phase, width, hidden_multiplier * width, init_scale)
                for phase, width in zip(self._phase_sizes, self._structural_sizes, strict=True)
            )
            self.correction_uncertainty_networks = nn.ModuleList(
                _CorrectionUncertaintyNetwork(
                    width,
                    hidden_multiplier * width,
                    _required_float(
                        config.correction_uncertainty_scale, "correction_uncertainty_scale"
                    ),
                    _required_float(
                        config.correction_uncertainty_offset, "correction_uncertainty_offset"
                    ),
                    _required_float(
                        config.correction_uncertainty_inflation, "correction_uncertainty_inflation"
                    ),
                    init_scale,
                )
                for width in self._structural_sizes
            )
        else:
            self.correction_mean_networks = None
            self.correction_uncertainty_networks = None

        self.decoder = _SensoryDecoder(
            config.d_c,
            config.decoder_hidden,
            config.vocabulary_size,
            config.decoder_scalar_init,
        )
        self._consumed_prediction: Prediction | None = None

    # public call surfaces

    def predict(
        self, category_index: Tensor | int, action_index: int, state: TemState
    ) -> Prediction:
        """Return the next-observation prediction from pre-observation state only.

        No incoming observation is read: ``category_index`` is validated for
        well-formedness but can never influence the result. No environmental
        memory is written and the carried state is not advanced.
        """
        _ = self._as_index(category_index)
        self._validate_state(state)
        previous = self._flat(state.structural)
        structural_pi = tem_structural_propagation(previous, self._action_transition(action_index))
        pi_streams = self._split(structural_pi, self._structural_sizes)
        std_streams = self._path_uncertainty(pi_streams)

        memory = state.generative_memory
        snapshot = memory.detach().clone()
        retrieved = self._retrieve(
            self._structural_cues(pi_streams),
            memory,
            self.config.generative_iterations,
            self._generative_connectivity,
        )
        if not torch.equal(memory, snapshot):
            raise RuntimeError(
                "predict must not write environmental memory; retrieval reads M_{t-1} "
                "(models.tem.architecture 'Movement A_t from corrected state')"
            )

        logits = self._decode(retrieved[self.decoding_stream])
        _require_finite(logits, "prediction logits")
        return Prediction(
            logits=logits, structural_pi=structural_pi, std_pi=self._flat(std_streams)
        )

    def assimilate(
        self,
        category_index: Tensor | int,
        action_index: int | None,
        prediction: Prediction | None,
        state: TemState,
    ) -> Assimilation:
        """Assimilate the observed category and return corrected outputs.

        The observation is required; no corrected reconstruction or memory
        write is reachable from :meth:`predict`. A prediction may be assimilated
        at most once: assimilation is not idempotent. A prediction-free call is
        the initial-observation path and requires empty environmental memories.
        """
        del action_index  # the movement was already consumed by predict
        config = self.config
        index = self._as_index(category_index)
        self._validate_state(state)
        if prediction is None:
            if not self._banks_empty(state):
                raise RuntimeError(
                    "assimilation without a scored prediction is the initial-observation "
                    "path and requires empty environmental memories "
                    "(models.tem.state-lifecycle 'State initialization')"
                )
        elif prediction is self._consumed_prediction:
            raise RuntimeError(
                "this prediction has already been assimilated; assimilation is not "
                "idempotent (models.tem.architecture 'Assimilation complete')"
            )
        else:
            self._validate_prediction(prediction)

        self.sensory.history = state.filtered_history
        filtered, _unused = self.sensory(index, self._flat(state.structural))
        state.filtered_history = self.sensory.history

        if prediction is None:
            pi_streams = tuple(state.structural)
            std_streams = self._split(torch.exp(self.prior_log_scale), self._structural_sizes)
        else:
            pi_streams = self._split(prediction.structural_pi, self._structural_sizes)
            std_streams = self._split(prediction.std_pi, self._structural_sizes)

        retrieved_x: tuple[Tensor, ...] | None = None
        if config.correction_enabled:
            inference_memory = state.inference_memory
            if inference_memory is None:  # pragma: no cover - TemState invariant
                raise RuntimeError("correction requires the sensory-inference memory")
            retrieved_x = self._retrieve(
                self._sensory_cues(filtered),
                inference_memory,
                config.inference_iterations,
                self._inference_connectivity,
            )
            corrected = self._correct(pi_streams, std_streams, retrieved_x, index, state)
        else:
            corrected = pi_streams

        conjunctions = self._conjunction(corrected, filtered)
        inferred = self._flat(conjunctions)

        # The consistency target and the generative write both read the memory with
        # the corrected structural state: p_hat = Attr(tilde g_t, M_{t-1}).
        retrieved_g = self._retrieve(
            self._structural_cues(corrected),
            state.generative_memory,
            config.generative_iterations,
            self._generative_connectivity,
        )
        logits_p = self._decode(conjunctions[self.decoding_stream])
        logits_g = self._decode(retrieved_g[self.decoding_stream])
        if prediction is not None:
            logits_gt = prediction.logits
        else:
            retrieved_pi = self._retrieve(
                self._structural_cues(pi_streams),
                state.generative_memory,
                config.generative_iterations,
                self._generative_connectivity,
            )
            logits_gt = self._decode(retrieved_pi[self.decoding_stream])
        for name, logits in (("x_p", logits_p), ("x_g", logits_g), ("x_gt", logits_gt)):
            _require_finite(logits, f"{name} logits")

        retention_ramp, remembering_ramp = config.memory_ramp_lengths
        retention, remembering = effective_memory_coefficients(
            config,
            state.source_window_index,
            retention_ramp_length=retention_ramp,
            remembering_ramp_length=remembering_ramp,
        )
        # Contributions accumulate unclipped within the window; boundary clipping is
        # applied once at truncation (TemState.truncate).
        state.generative_memory = oriented_update(
            inferred,
            self._flat(retrieved_g),
            state.generative_memory,
            retention=retention,
            remembering=remembering,
            connectivity_mask=self.generative_connectivity_mask,
        )
        if config.correction_enabled and retrieved_x is not None:
            inference_memory = state.inference_memory
            if inference_memory is not None:
                state.inference_memory = oriented_update(
                    inferred,
                    self._flat(retrieved_x),
                    inference_memory,
                    retention=retention,
                    remembering=remembering,
                    connectivity_mask=self.inference_connectivity_mask,
                )
        state.structural = corrected
        state.conjunctive = conjunctions

        terms: TemStepTerms | None = None
        if prediction is not None:
            lp_x_active = "lp_x" in config.objective_terms
            terms = TemStepTerms(
                logits_p=logits_p,
                logits_g=logits_g,
                logits_gt=logits_gt,
                target=self._target(index),
                p=inferred,
                p_hat=self._flat(retrieved_g),
                g=self._flat(corrected),
                g_pi=prediction.structural_pi,
                p_x=(self._flat(retrieved_x) if lp_x_active and retrieved_x is not None else None),
                source_window_index=state.source_window_index,
            )
        self._consumed_prediction = prediction
        return Assimilation(
            corrected_structural=corrected,
            conjunctions=conjunctions,
            logits_p=logits_p,
            logits_g=logits_g,
            logits_gt=logits_gt,
            terms=terms,
        )

    def initialise(
        self, category_index: Tensor | int, state: TemState | None = None
    ) -> tuple[TemState, Assimilation]:
        """Initialise a new environment and assimilate ``O_0`` without movement.

        The learned prior supplies the pre-observation distribution, both
        memories and the filtered sensory history are cleared, and no arrival
        movement is propagated. The returned assimilation is unscored.
        """
        self.sensory.reset()
        outcomes: list[Assimilation] = []

        def assimilate_initial_observation(new_state: TemState) -> None:
            outcomes.append(self.assimilate(category_index, None, None, new_state))

        if state is not None:
            state.config = self.config
            state.prior_structural = self._prior_streams()
            state.reset_environment()
            assimilate_initial_observation(state)
            return state, outcomes[0]

        new_state = TemState.initialise_environment(
            self.config, self.prior_mean, assimilate_initial_observation
        )
        return new_state, outcomes[0]

    def step(
        self, category_index: Tensor | int, action_index: int, state: TemState
    ) -> tuple[Prediction, Assimilation]:
        """Orchestrate the two phases for one arrival position.

        ``predict`` runs first so that ``x_gt`` is submitted before the
        destination observation is exposed; ``assimilate`` then consumes that
        observation. ``category_index`` never reaches the predictive path.
        """
        prediction = self.predict(category_index, action_index, state)
        assimilation = self.assimilate(category_index, action_index, prediction, state)
        return prediction, assimilation

    # composition internals

    def _action_transition(self, action_index: int) -> Tensor:
        config = self.config
        action_count = len(config.actions)
        if config.transition == "mixed":
            projection = self.bias_projection
            if projection is None:  # pragma: no cover - construction invariant
                raise RuntimeError("mixed transitions require a bias projection")
            hidden_bias = (
                self.hidden_bias if self.hidden_bias is not None else self.zero_hidden_bias
            )
            return mixed_action_projection(
                self.action_projection,
                projection,
                hidden_bias,
                action_index,
                action_count,
                self.transition_connectivity,
            )
        return direct_action_projection(
            self.action_projection,
            action_index,
            action_count,
            self.transition_connectivity,
        )

    def _path_uncertainty(self, states: Sequence[Tensor]) -> tuple[Tensor, ...]:
        networks = self.generative_uncertainty_networks
        if networks is None:
            return tuple(
                fixed_diagonal_uncertainty(1.0, size).to(
                    dtype=self.prior_mean.dtype, device=self.prior_mean.device
                )
                for size in self._structural_sizes
            )
        return tuple(network(state) for network, state in zip(networks, states, strict=True))

    def _correct(
        self,
        pi_streams: Sequence[Tensor],
        std_streams: Sequence[Tensor],
        retrieved_x: Sequence[Tensor],
        category_index: Tensor,
        state: TemState,
    ) -> tuple[Tensor, ...]:
        config = self.config
        mean_networks = self.correction_mean_networks
        uncertainty_networks = self.correction_uncertainty_networks
        if mean_networks is None or uncertainty_networks is None:  # pragma: no cover
            raise RuntimeError("correction networks are required when correction is enabled")

        error = self._reconstruction_error(retrieved_x, self._target(category_index))
        schedule = torch.sigmoid(
            (
                torch.as_tensor(float(state.source_window_index))
                - _required_float(config.correction_midpoint, "correction_midpoint")
            )
            / _required_float(config.correction_scale, "correction_scale")
        )
        fused: list[Tensor] = []
        for stream in range(self.streams):
            averaged = retrieved_x[stream].reshape(self._phase_sizes[stream], self.d_c).mean(dim=1)
            mean_x, raw = mean_networks[stream](averaged)
            magnitude = raw.detach().pow(2).sum()
            diagnostics = torch.stack((magnitude, error.detach()))
            sigma_x = uncertainty_networks[stream](diagnostics, schedule)
            mean_q, _ = gaussian_fusion(pi_streams[stream], std_streams[stream], mean_x, sigma_x)
            fused.append(mean_q)
        return tuple(fused)

    def _reconstruction_error(self, retrieved_x: Sequence[Tensor], target: Tensor) -> Tensor:
        with torch.no_grad():
            probabilities = torch.softmax(self._decode(retrieved_x[self.decoding_stream]), dim=-1)
        return (target - probabilities).pow(2).sum()

    def _conjunction(
        self, structural: Sequence[Tensor], filtered: Sequence[Tensor]
    ) -> tuple[Tensor, ...]:
        # The mechanism's fixed alignment f_p(clip(R_f D_f g * T_f x)) applied to the
        # sensory vector already advanced by the single filter forward call.
        codes: list[Tensor] = []
        for stream in range(self.streams):
            selected = structural[stream][: self._phase_sizes[stream]]
            repeated = selected.repeat_interleave(self.d_c)
            tiled = filtered[stream].repeat(self._phase_sizes[stream])
            codes.append(
                F.leaky_relu(torch.clamp(repeated * tiled, -1.0, 1.0), negative_slope=0.01)
            )
        return tuple(codes)

    def _structural_cues(self, structural: Sequence[Tensor]) -> list[Tensor]:
        return [
            structural[stream][: self._phase_sizes[stream]].repeat_interleave(self.d_c)
            for stream in range(self.streams)
        ]

    def _sensory_cues(self, filtered: Sequence[Tensor]) -> list[Tensor]:
        return [
            filtered[stream].repeat(self._phase_sizes[stream]) for stream in range(self.streams)
        ]

    def _retrieve(
        self,
        cues: Sequence[Tensor],
        memory: Tensor,
        schedule: Sequence[int],
        connectivity: Sequence[frozenset[int]],
    ) -> tuple[Tensor, ...]:
        retrieved = attractor_retrieval(
            list(cues),
            self._memory_blocks(memory, connectivity),
            connectivity,
            retention=self.config.attractor_retention,
            schedule=schedule,
        )
        return tuple(retrieved)

    def _memory_blocks(
        self, memory: Tensor, connectivity: Sequence[frozenset[int]]
    ) -> dict[tuple[int, int], Tensor]:
        blocks: dict[tuple[int, int], Tensor] = {}
        for destination in range(self.streams):
            destination_slice = slice(
                self._conjunctive_offsets[destination],
                self._conjunctive_offsets[destination] + self._conjunctive_sizes[destination],
            )
            for source in connectivity[destination]:
                source_slice = slice(
                    self._conjunctive_offsets[source],
                    self._conjunctive_offsets[source] + self._conjunctive_sizes[source],
                )
                blocks[(destination, source)] = memory[destination_slice, source_slice]
        return blocks

    def _decode(self, conjunction: Tensor) -> Tensor:
        stream = self.decoding_stream
        return self.decoder(conjunction, self._phase_sizes[stream])

    def _split(self, values: Tensor, sizes: tuple[int, ...]) -> tuple[Tensor, ...]:
        return tuple(torch.split(values, list(sizes)))

    @staticmethod
    def _flat(tensors: Sequence[Tensor]) -> Tensor:
        return torch.cat(tuple(tensors), dim=0)

    def _prior_streams(self) -> tuple[Tensor, ...]:
        return self._split(self.prior_mean, self._structural_sizes)

    def _target(self, index: Tensor) -> Tensor:
        return F.one_hot(index, self.config.vocabulary_size).to(self.prior_mean.dtype)

    def _as_index(self, category_index: Tensor | int) -> Tensor:
        if isinstance(category_index, bool) or not isinstance(category_index, (Tensor, int)):
            raise TypeError("category_index must be an integer or an integer tensor")
        if isinstance(category_index, Tensor):
            if category_index.dtype.is_floating_point or category_index.dtype.is_complex:
                raise TypeError("category_index must use an integer dtype, not a floating dtype")
            if category_index.dtype == torch.bool:
                raise TypeError("category_index must be an integer, not a Boolean")
        index = torch.as_tensor(category_index, dtype=torch.long, device=self.prior_mean.device)
        if index.ndim != 0:
            raise ValueError("category_index must be a scalar observation index")
        if not 0 <= int(index) < self.config.vocabulary_size:
            raise ValueError("category_index is outside the declared observation vocabulary")
        return index

    def _validate_prediction(self, prediction: Prediction) -> None:
        width = self.config.total_structural
        if prediction.structural_pi.shape != (width,) or prediction.std_pi.shape != (width,):
            raise ValueError(
                "Prediction structural and uncertainty widths must equal total_structural "
                "(models.tem.verification 'Computational correspondence')"
            )

    def _validate_state(self, state: TemState) -> None:
        width = self.config.total_conjunctive
        if state.generative_memory.shape != (width, width):
            raise ValueError(
                "state generative memory does not match this model's conjunctive width "
                "(models.tem.verification 'Computational correspondence')"
            )
        if len(state.structural) != self.streams or len(state.conjunctive) != self.streams:
            raise ValueError(
                "state stream count does not match this model's configuration "
                "(models.tem.verification 'Computational correspondence')"
            )

    @staticmethod
    def _banks_empty(state: TemState) -> bool:
        if torch.count_nonzero(state.generative_memory) != 0:
            return False
        return state.inference_memory is None or bool(
            torch.count_nonzero(state.inference_memory) == 0
        )


def _offsets(sizes: Sequence[int]) -> tuple[int, ...]:
    result: list[int] = []
    total = 0
    for size in sizes:
        result.append(total)
        total += size
    return tuple(result)


def _truncated_normal(size: int, config: TemConfig) -> Tensor:
    values = torch.empty(size)
    nn.init.trunc_normal_(values, mean=0.0, std=config.prior_init_scale)
    return values


def _block_mask(
    matrix: Sequence[Sequence[bool]], sizes: Sequence[int], *, dtype: torch.dtype
) -> Tensor:
    offsets = _offsets(sizes)
    total = sum(sizes)
    mask = torch.zeros(total, total, dtype=dtype)
    for destination, row in enumerate(matrix):
        destination_slice = slice(offsets[destination], offsets[destination] + sizes[destination])
        for source, allowed in enumerate(row):
            if allowed:
                mask[
                    destination_slice,
                    offsets[source] : offsets[source] + sizes[source],
                ] = True
    return mask
