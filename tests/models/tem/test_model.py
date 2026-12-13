"""Model composition tests for TEM (``models.tem.architecture``)."""

from __future__ import annotations

import dataclasses
import math

import pytest
import torch

import ehp_research.models.tem.model as model_module
from ehp_research.models import TemModel as ExportedTemModel
from ehp_research.models.tem import (
    Prediction,
    TemConfig,
    TemConfigurationError,
    TemModel,
    TemObjective,
    TemState,
    TemStepTerms,
    TemStreamSpec,
    effective_memory_coefficients,
)
from ehp_sn.mechanisms.memory.associative import attractor_retrieval as real_attractor_retrieval
from ehp_sn.mechanisms.memory.associative import oriented_update as real_oriented_update

CORRECTION_SETTINGS = (
    "correction_midpoint",
    "correction_scale",
    "correction_uncertainty_inflation",
    "correction_uncertainty_scale",
    "correction_uncertainty_offset",
    "correction_hidden_multiplier",
    "correction_weight_init_scale",
)

UNCERTAINTY_NETWORK_SETTINGS = (
    "uncertainty_hidden_multiplier",
    "uncertainty_log_scale_multiplier",
    "uncertainty_log_scale_offset",
)


def _correction_values() -> dict[str, object]:
    return {
        "correction_enabled": True,
        "correction_midpoint": 400.0,
        "correction_scale": 200.0,
        "correction_uncertainty_inflation": 10_000.0,
        "correction_uncertainty_scale": 6.0,
        "correction_uncertainty_offset": -2.0,
        "correction_hidden_multiplier": 2,
        "correction_weight_init_scale": 0.1,
    }


def _tiny_values() -> dict[str, object]:
    values: dict[str, object] = {
        "streams": (
            TemStreamSpec(d_g=4, d_phase=2, retained_history=0.3),
            TemStreamSpec(d_g=5, d_phase=2, retained_history=0.6),
            TemStreamSpec(d_g=6, d_phase=3, retained_history=0.9),
        ),
        "d_c": 4,
        "vocabulary_size": 6,
        "actions": ("a", "b", "c"),
        "transition": "direct",
        "connectivity": ((True, True, True),) * 3,
        "decoding_stream": -1,
        "generative_iterations": (3, 2, 1),
        "inference_iterations": (2, 2, 2),
        "attractor_retention": 0.8,
        "generative_connectivity": ((True, True, True),) * 3,
        "inference_connectivity": ((True, True, True),) * 3,
        "generative_uncertainty": "network",
        "uncertainty_hidden_multiplier": 2,
        "uncertainty_log_scale_multiplier": 6.0,
        "uncertainty_log_scale_offset": -2.0,
        "decoder_hidden": 5,
        "consolidation_window": 3,
        "objective_terms": frozenset({"lx_p", "lx_g", "lx_gt", "lp", "lg", "lp_x"}),
    }
    values.update(_correction_values())
    return values


def _tiny_config(**overrides: object) -> TemConfig:
    values = _tiny_values()
    values.update(overrides)
    return TemConfig(**values)


def _unit_config(**overrides: object) -> TemConfig:
    values = _tiny_values()
    for name in UNCERTAINTY_NETWORK_SETTINGS:
        values.pop(name)
    values["generative_uncertainty"] = "unit"
    values.update(overrides)
    return TemConfig(**values)


def _uncorrected_config(**overrides: object) -> TemConfig:
    values = _tiny_values()
    for name in CORRECTION_SETTINGS:
        values[name] = None
    values["correction_enabled"] = False
    values["objective_terms"] = frozenset({"lx_p", "lx_g", "lx_gt", "lp", "lg"})
    values.update(overrides)
    return TemConfig(**values)


def _five_stream_config() -> TemConfig:
    values = _tiny_values()
    values.update(
        streams=tuple(
            TemStreamSpec(d_g=4, d_phase=2, retained_history=0.2 + 0.1 * index)
            for index in range(5)
        ),
        connectivity=tuple(
            tuple(source >= receiver for source in range(5)) for receiver in range(5)
        ),
        generative_connectivity=tuple(
            tuple(source >= receiver for source in range(5)) for receiver in range(5)
        ),
        inference_connectivity=((True,) * 5,) * 5,
        generative_iterations=(5, 4, 3, 2, 1),
        inference_iterations=(2, 2, 2, 2, 2),
    )
    return TemConfig(**values)


def _fresh_state(config: TemConfig, value: float = 0.2) -> TemState:
    prior = torch.full((config.total_structural,), value, dtype=torch.float32)
    return TemState.initialise_environment(config, prior)


def _flat(tensors: tuple[torch.Tensor, ...]) -> torch.Tensor:
    return torch.cat(tensors, dim=0)


@dataclasses.dataclass
class _RetrievalCall:
    cues: tuple[torch.Tensor, ...]
    memory: dict[tuple[int, int], torch.Tensor]
    connectivity: tuple[frozenset[int], ...]
    retention: float
    schedule: tuple[int, ...]
    result: tuple[torch.Tensor, ...]


def _record_retrieval(monkeypatch: pytest.MonkeyPatch) -> list[_RetrievalCall]:
    calls: list[_RetrievalCall] = []

    def recording(cues, memory, connectivity, *, retention, schedule):
        result = real_attractor_retrieval(
            cues, memory, connectivity, retention=retention, schedule=schedule
        )
        calls.append(
            _RetrievalCall(
                cues=tuple(cue.detach().clone() for cue in cues),
                memory={key: block.detach().clone() for key, block in memory.items()},
                connectivity=tuple(frozenset(sources) for sources in connectivity),
                retention=retention,
                schedule=tuple(schedule),
                result=tuple(state.detach().clone() for state in result),
            )
        )
        return result

    monkeypatch.setattr(model_module, "attractor_retrieval", recording)
    return calls


def test_public_exports() -> None:
    assert ExportedTemModel is TemModel
    assert model_module.TemModel is TemModel


def test_predict_is_causal_and_does_not_write_memory() -> None:
    config = _tiny_config()
    model = TemModel(config)
    with torch.no_grad():
        model.prior_mean.fill_(0.2)
    state = _fresh_state(config, 0.2)
    memory = state.generative_memory.clone()
    conjunctions = tuple(code.clone() for code in state.conjunctive)
    history = state.filtered_history.clone()

    prediction = model.predict(torch.tensor(1), 0, state)

    assert torch.equal(state.generative_memory, memory)
    assert all(
        torch.equal(left, right)
        for left, right in zip(conjunctions, state.conjunctive, strict=True)
    )
    assert torch.equal(state.filtered_history, history)
    assert prediction.structural_pi.shape == (config.total_structural,)
    assert prediction.std_pi.shape == (config.total_structural,)
    assert torch.isfinite(prediction.logits).all()


def test_prediction_cannot_depend_on_a_future_observation() -> None:
    config = _tiny_config()
    model = TemModel(config)
    state = _fresh_state(config)

    first = model.predict(torch.tensor(1), 0, state)
    second = model.predict(torch.tensor(5), 0, state)

    assert torch.equal(first.logits, second.logits)
    assert torch.equal(first.structural_pi, second.structural_pi)


def test_assimilate_writes_memory_and_distinguishes_the_three_sensory_paths() -> None:
    config = _tiny_config()
    model = TemModel(config)
    state = _fresh_state(config)
    # Beyond the correction ramp the sensory-cued estimate carries weight, so the
    # corrected state and its retrieval are distinguishable from the prediction.
    state.source_window_index = 10_000
    prediction = model.predict(torch.tensor(0), 0, state)

    assimilation = model.assimilate(torch.tensor(2), 0, prediction, state)

    assert torch.count_nonzero(state.generative_memory) > 0
    assert state.inference_memory is not None
    assert torch.count_nonzero(state.inference_memory) > 0
    assert torch.equal(assimilation.logits_gt, prediction.logits)
    assert not torch.allclose(assimilation.logits_p, assimilation.logits_gt)
    assert not torch.allclose(assimilation.logits_g, assimilation.logits_gt)
    assert isinstance(assimilation.terms, TemStepTerms)
    assert assimilation.terms is not None
    assert assimilation.terms.p_x is not None


def test_normalized_fusion_moves_toward_a_precise_sensory_estimate() -> None:
    config = _unit_config()
    model = TemModel(config)
    with torch.no_grad():
        model.prior_mean.fill_(0.2)
        for network in model.correction_uncertainty_networks or ():
            network.output.weight.zero_()
            network.output.bias.fill_(-5.0)
        for mean_network in model.correction_mean_networks or ():
            mean_network.output.weight.zero_()
            mean_network.output.bias.fill_(0.5)

    def run(progress: int) -> tuple[torch.Tensor, torch.Tensor]:
        state = _fresh_state(config, 0.2)
        state.source_window_index = progress
        prediction = model.predict(torch.tensor(2), 0, state)
        assimilation = model.assimilate(torch.tensor(2), 0, prediction, state)
        return prediction.structural_pi, _flat(assimilation.corrected_structural)

    path_integrated, corrected_late = run(10_000)
    _, corrected_early = run(0)

    sensory_mean = torch.full_like(corrected_late, 0.5)
    assert torch.allclose(corrected_late, sensory_mean, atol=0.01)
    assert torch.allclose(corrected_early, path_integrated, atol=1e-6)
    assert not torch.allclose(corrected_late, path_integrated, atol=0.05)


def test_correction_disabled_uses_the_path_integrated_distribution() -> None:
    with pytest.raises(TemConfigurationError):
        _uncorrected_config(correction_midpoint=400.0)

    config = _uncorrected_config()
    model = TemModel(config)
    assert model.correction_mean_networks is None
    assert model.correction_uncertainty_networks is None
    state = _fresh_state(config)
    assert state.inference_memory is None

    prediction = model.predict(torch.tensor(1), 0, state)
    assimilation = model.assimilate(torch.tensor(1), 0, prediction, state)

    assert torch.equal(_flat(assimilation.corrected_structural), prediction.structural_pi)
    assert assimilation.terms is not None
    assert assimilation.terms.p_x is None


def test_unit_generative_uncertainty_is_constant_and_has_no_network() -> None:
    unit_config = _unit_config()
    unit_model = TemModel(unit_config)
    assert unit_model.generative_uncertainty_networks is None
    prediction = unit_model.predict(torch.tensor(0), 0, _fresh_state(unit_config))
    assert torch.equal(prediction.std_pi, torch.ones(unit_config.total_structural))

    network_model = TemModel(_tiny_config())
    assert network_model.generative_uncertainty_networks is not None
    network_prediction = network_model.predict(torch.tensor(0), 0, _fresh_state(_tiny_config()))
    assert (network_prediction.std_pi > 0).all()
    assert not torch.equal(network_prediction.std_pi, torch.ones(_tiny_config().total_structural))


def test_generative_schedule_uses_declared_connectivity_and_stream_stopping(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    config = _five_stream_config()
    calls = _record_retrieval(monkeypatch)
    model = TemModel(config)
    with torch.no_grad():
        model.prior_mean.fill_(0.4)
    state, _ = model.initialise(torch.tensor(0))
    model.step(torch.tensor(1), 0, state)

    schedules = {call.schedule for call in calls}
    assert config.generative_iterations in schedules
    assert config.inference_iterations in schedules
    expected_generative = tuple(
        frozenset(source for source, allowed in enumerate(row) if allowed)
        for row in config.generative_connectivity
    )
    expected_inference = tuple(
        frozenset(source for source, allowed in enumerate(row) if allowed)
        for row in config.inference_connectivity
    )
    generative_calls = [call for call in calls if call.schedule == config.generative_iterations]
    inference_calls = [call for call in calls if call.schedule == config.inference_iterations]
    assert generative_calls and inference_calls
    assert all(call.connectivity == expected_generative for call in generative_calls)
    assert all(call.connectivity == expected_inference for call in inference_calls)
    assert expected_generative != expected_inference

    generative = generative_calls[0]
    uniform = real_attractor_retrieval(
        list(generative.cues),
        generative.memory,
        [set(sources) for sources in generative.connectivity],
        retention=config.attractor_retention,
        schedule=(5, 5, 5, 5, 5),
    )
    assert torch.allclose(generative.result[0], uniform[0])
    assert not torch.allclose(generative.result[4], uniform[4])


def test_unpermitted_sources_are_neither_read_nor_written() -> None:
    mask = (
        (True, True, True),
        (False, True, True),
        (False, False, True),
    )
    config = _unit_config(
        connectivity=mask,
        generative_connectivity=mask,
        inference_connectivity=mask,
    )
    model = TemModel(config)
    widths = config.conjunctive_widths
    offsets = [0, widths[0], widths[0] + widths[1]]
    forbidden = (slice(offsets[2], offsets[2] + widths[2]), slice(0, widths[0]))
    allowed = (slice(offsets[1], offsets[1] + widths[1]), slice(offsets[2], offsets[2] + widths[2]))

    baseline = _fresh_state(config)
    injected = _fresh_state(config)
    with torch.no_grad():
        injected.generative_memory[forbidden] = 0.9

    baseline_prediction = model.predict(torch.tensor(0), 0, baseline)
    injected_prediction = model.predict(torch.tensor(0), 0, injected)
    assert torch.equal(baseline_prediction.logits, injected_prediction.logits)

    state = _fresh_state(config)
    prediction = model.predict(torch.tensor(0), 0, state)
    model.assimilate(torch.tensor(0), 0, prediction, state)

    assert torch.count_nonzero(state.generative_memory[forbidden]) == 0
    assert torch.count_nonzero(state.generative_memory[allowed]) > 0


def test_step_terms_isolate_the_withheld_target_and_backpropagate() -> None:
    config = _tiny_config()
    model = TemModel(config)
    state = _fresh_state(config)

    prediction, assimilation = model.step(torch.tensor(3), 1, state)
    terms = assimilation.terms
    assert terms is not None
    assert terms.target.requires_grad is False
    assert terms.logits_gt is prediction.logits

    loss = TemObjective(config).step_loss(terms)
    assert torch.isfinite(loss)
    loss.backward()
    assert model.decoder.output.weight.grad is not None
    assert torch.count_nonzero(model.decoder.output.weight.grad) > 0


def test_initialise_assimilates_without_propagating_a_fabricated_movement(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    config = _tiny_config()
    model = TemModel(config)

    def forbidden(*args: object, **kwargs: object) -> torch.Tensor:
        raise AssertionError("initialisation must not propagate a fabricated movement")

    monkeypatch.setattr(model_module, "tem_structural_propagation", forbidden)

    state, assimilation = model.initialise(torch.tensor(0))

    assert assimilation.terms is None
    assert torch.isfinite(assimilation.logits_gt).all()
    assert torch.count_nonzero(state.generative_memory) > 0
    assert state.source_window_index == 0
    assert state.optimizer_update == 0


def test_assimilate_is_not_idempotent() -> None:
    config = _tiny_config()
    model = TemModel(config)
    state = _fresh_state(config)
    prediction = model.predict(torch.tensor(0), 0, state)
    model.assimilate(torch.tensor(0), 0, prediction, state)

    with pytest.raises(RuntimeError, match="not idempotent"):
        model.assimilate(torch.tensor(0), 0, prediction, state)

    with pytest.raises(RuntimeError, match="initial-observation"):
        model.assimilate(torch.tensor(0), None, None, state)


def test_full_forward_is_finite_and_trains() -> None:
    config = _tiny_config()
    model = TemModel(config)
    state, _ = model.initialise(torch.tensor(0))
    objective = TemObjective(config)

    steps: list[TemStepTerms] = []
    for category in (1, 2, 3):
        prediction, assimilation = model.step(torch.tensor(category), category % 3, state)
        assert torch.isfinite(prediction.logits).all()
        assert torch.isfinite(assimilation.logits_p).all()
        assert assimilation.terms is not None
        steps.append(assimilation.terms)

    loss = objective.window_loss(steps, model)
    assert torch.isfinite(loss)
    loss.backward()
    gradients = [parameter.grad for parameter in model.parameters() if parameter.grad is not None]
    assert gradients
    assert any(torch.count_nonzero(gradient) > 0 for gradient in gradients)


def test_generative_write_and_consistency_target_use_the_corrected_retrieval() -> None:
    config = _tiny_config()
    model = TemModel(config)
    with torch.no_grad():
        for network in model.correction_mean_networks or ():
            network.output.weight.zero_()
            network.output.bias.fill_(0.5)
        for network in model.correction_uncertainty_networks or ():
            network.output.weight.zero_()
            network.output.bias.fill_(-5.0)
    state, _ = model.initialise(torch.tensor(0))
    state.source_window_index = 10_000
    assert torch.count_nonzero(state.generative_memory) > 0
    memory_before = state.generative_memory.detach().clone()

    prediction = model.predict(torch.tensor(1), 0, state)
    assimilation = model.assimilate(torch.tensor(2), 0, prediction, state)
    terms = assimilation.terms
    assert terms is not None

    pi_streams = model._split(prediction.structural_pi, model._structural_sizes)
    corrected = assimilation.corrected_structural
    corrected_read = model._retrieve(
        model._structural_cues(corrected),
        memory_before,
        config.generative_iterations,
        model._generative_connectivity,
    )
    pi_read = model._retrieve(
        model._structural_cues(pi_streams),
        memory_before,
        config.generative_iterations,
        model._generative_connectivity,
    )
    # Correction moved the structural state, so the two retrievals differ.
    assert not torch.allclose(model._flat(corrected), model._flat(pi_streams))
    assert not torch.allclose(model._flat(corrected_read), model._flat(pi_read))

    # The consistency target is the corrected-state read, not the g_PI read.
    assert torch.allclose(terms.p_hat, model._flat(corrected_read))
    assert not torch.allclose(terms.p_hat, model._flat(pi_read))

    retention, remembering = effective_memory_coefficients(config, 10_000)
    expected_write = real_oriented_update(
        terms.p,
        model._flat(corrected_read),
        memory_before,
        retention=retention,
        remembering=remembering,
        connectivity_mask=model.generative_connectivity_mask,
    )
    wrong_write = real_oriented_update(
        terms.p,
        model._flat(pi_read),
        memory_before,
        retention=retention,
        remembering=remembering,
        connectivity_mask=model.generative_connectivity_mask,
    )
    assert torch.allclose(state.generative_memory, expected_write, atol=1e-6)
    assert not torch.allclose(state.generative_memory, wrong_write, atol=1e-6)


def test_reference_connectivity_is_hierarchical_generative_and_full_inference() -> None:
    config = TemConfig.reference("grid4")
    model = TemModel(config)
    streams = len(config.streams)
    hierarchical = tuple(
        frozenset(source for source in range(streams) if source >= receiver)
        for receiver in range(streams)
    )
    full = tuple(frozenset(range(streams)) for _ in range(streams))
    assert model._generative_connectivity == hierarchical
    assert model._inference_connectivity == full
    assert model._generative_connectivity != model._inference_connectivity


def test_memory_coefficients_follow_the_declared_ramp(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    recorded: list[tuple[float, float]] = []

    def recording(*args: object, **kwargs: object) -> torch.Tensor:
        recorded.append((kwargs["retention"], kwargs["remembering"]))  # type: ignore[arg-type]
        return real_oriented_update(*args, **kwargs)  # type: ignore[arg-type]

    monkeypatch.setattr(model_module, "oriented_update", recording)
    config = _tiny_config(
        memory_coefficient_policy="linear-ramp",
        memory_retention_ramp_length=10,
        memory_remembering_ramp_length=8,
    )
    model = TemModel(config)
    state = _fresh_state(config)
    prediction = model.predict(torch.tensor(0), 0, state)
    model.assimilate(torch.tensor(0), 0, prediction, state)

    expected = (
        config.memory_retention_target * 1 / 10,
        config.memory_remembering_target * 1 / 8,
    )
    assert recorded
    for retention, remembering in recorded:
        assert retention == pytest.approx(expected[0])
        assert remembering == pytest.approx(expected[1])


def _scalar_memory_config() -> TemConfig:
    return TemConfig(
        streams=(TemStreamSpec(d_g=1, d_phase=1, retained_history=0.5),),
        d_c=2,
        vocabulary_size=1,
        actions=("a",),
        transition="direct",
        connectivity=((True,),),
        decoding_stream=-1,
        generative_iterations=(1,),
        inference_iterations=(1,),
        attractor_retention=0.8,
        generative_connectivity=((True,),),
        inference_connectivity=((True,),),
        correction_enabled=False,
        generative_uncertainty="unit",
        decoder_hidden=2,
        memory_coefficient_policy="constant",
        memory_retention_target=1.0,
        memory_remembering_target=1.0,
        memory_clip_bounds=(-1.0, 1.0),
        consolidation_window=1,
        objective_terms=frozenset({"lx_p"}),
    )


def test_window_boundary_clipping_is_not_applied_stepwise() -> None:
    # models.tem.verification counterexample: entry 0.8, retention 1,
    # contributions +0.6 then -0.4, bounds [-1, 1]. Stepwise clipping gives 0.6;
    # window-boundary clipping gives 1.0.
    config = _scalar_memory_config()
    model = TemModel(config)
    state = _fresh_state(config)
    with torch.no_grad():
        state.generative_memory[0, 0] = 0.8

    readings = [math.sqrt(0.4), math.sqrt(1.4)]
    queue = list(readings)

    def fake_conjunction(structural: tuple[torch.Tensor, ...], filtered: object):
        return (torch.tensor([1.0, 0.0]),)

    def fake_retrieve(cues: object, memory: object, schedule: object, connectivity: object):
        return (torch.tensor([queue.pop(0), 0.0]),)

    model._conjunction = fake_conjunction  # type: ignore[method-assign]
    model._retrieve = fake_retrieve  # type: ignore[method-assign]

    def prediction() -> Prediction:
        return Prediction(
            logits=torch.zeros(config.vocabulary_size),
            structural_pi=torch.zeros(config.total_structural),
            std_pi=torch.ones(config.total_structural),
        )

    model.assimilate(0, None, prediction(), state)
    assert state.generative_memory[0, 0].item() == pytest.approx(1.4)
    assert state.generative_memory[0, 0].item() > 1.0  # not clipped on the step

    model.assimilate(0, None, prediction(), state)
    assert state.generative_memory[0, 0].item() == pytest.approx(1.0)

    state.truncate()
    assert state.generative_memory[0, 0].item() == pytest.approx(1.0)

    with torch.no_grad():
        state.generative_memory[0, 0] = 3.0
    assert state.generative_memory[0, 0].item() == 3.0  # still unclipped mid-window
    state.truncate()
    assert state.generative_memory[0, 0].item() == pytest.approx(1.0)


def test_uncertainty_network_settings_are_profile_scoped() -> None:
    unit = _unit_config()
    assert unit.uncertainty_hidden_multiplier is None
    assert unit.uncertainty_log_scale_multiplier is None
    assert unit.uncertainty_log_scale_offset is None
    with pytest.raises(TemConfigurationError, match="inactive uncertainty"):
        _unit_config(uncertainty_hidden_multiplier=2)

    network = _tiny_config()
    assert network.uncertainty_hidden_multiplier == 2
    with pytest.raises(TemConfigurationError):
        _tiny_config(uncertainty_hidden_multiplier=None)


@pytest.mark.parametrize(
    "value",
    [torch.tensor(1.0), torch.tensor([1]), torch.tensor(True)],
    ids=["float", "non-scalar", "boolean"],
)
def test_category_index_rejects_non_integer_values(value: torch.Tensor) -> None:
    config = _tiny_config()
    model = TemModel(config)
    state = _fresh_state(config)
    with pytest.raises((TypeError, ValueError)):
        model.predict(value, 0, state)


def test_category_index_rejects_out_of_vocabulary_values() -> None:
    config = _tiny_config()
    model = TemModel(config)
    state = _fresh_state(config)
    with pytest.raises(ValueError, match="vocabulary"):
        model.predict(config.vocabulary_size, 0, state)


def test_generative_and_inference_writes_use_their_own_masks() -> None:
    """Each memory is written under its own declared connectivity relation."""
    generative_mask = (
        (True, True, True),
        (False, True, True),
        (False, False, True),
    )
    inference_mask = (
        (True, False, False),
        (False, True, False),
        (True, False, True),
    )
    config = _tiny_config(
        connectivity=((True, True, True),) * 3,
        generative_connectivity=generative_mask,
        inference_connectivity=inference_mask,
    )
    assert config.correction_enabled
    model = TemModel(config)
    widths = config.conjunctive_widths
    offsets = [0, widths[0], widths[0] + widths[1]]

    def block(receiver: int, source: int) -> tuple[slice, slice]:
        return (
            slice(offsets[receiver], offsets[receiver] + widths[receiver]),
            slice(offsets[source], offsets[source] + widths[source]),
        )

    # ``block(0, 1)`` is allowed by the generative relation and forbidden by the
    # inference relation; ``block(2, 0)`` is the reverse.
    generative_allowed_inference_forbidden = block(0, 1)
    inference_allowed_generative_forbidden = block(2, 0)

    state = _fresh_state(config)
    prediction = model.predict(torch.tensor(0), 0, state)
    model.assimilate(torch.tensor(0), 0, prediction, state)

    assert torch.count_nonzero(state.generative_memory[inference_allowed_generative_forbidden]) == 0
    assert torch.count_nonzero(state.inference_memory[generative_allowed_inference_forbidden]) == 0
    assert torch.count_nonzero(state.generative_memory[generative_allowed_inference_forbidden]) > 0
    assert torch.count_nonzero(state.inference_memory[inference_allowed_generative_forbidden]) > 0


def test_source_window_index_not_the_optimizer_count_drives_schedules() -> None:
    """Schedules follow the source-window counter, which advances independently."""
    config = _tiny_config()
    model = TemModel(config)
    state = _fresh_state(config)
    for _ in range(2):
        state.truncate()
    assert state.source_window_index == 2
    assert state.optimizer_update == 0

    prediction = model.predict(torch.tensor(0), 0, state)
    assimilation = model.assimilate(torch.tensor(0), 0, prediction, state)
    assert assimilation.terms is not None
    assert assimilation.terms.source_window_index == state.source_window_index
    assert assimilation.terms.source_window_index != state.optimizer_update
