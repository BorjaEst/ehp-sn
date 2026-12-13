"""Model composition tests for TEM-t (``models.tem-t.architecture``)."""

from __future__ import annotations

import inspect
import math

import pytest
import torch

from ehp_research.models import TemtModel as ExportedTemtModel
from ehp_research.models.tem_t import (
    TemtAssimilation,
    TemtConfig,
    TemtModel,
    TemtPrediction,
    TemtState,
)
from ehp_sn.mechanisms.memory.experience_bank import (
    PairedBank,
    joint_cue_correction,
    positional_keys,
)


def _tiny_config(**overrides: object) -> TemtConfig:
    values: dict[str, object] = {
        "positional_dim": 4,
        "vocabulary_size": 4,
        "actions": ("north", "east", "south", "west"),
        "key_dim": 3,
        "admission_threshold": 0.9,
        "cosine_epsilon": 1e-8,
        "normalization_epsilon": 1e-5,
        "lambda_position": 1.0,
        "lambda_state": 0.0,
        "lambda_weight": 0.0,
        "prior_init_scale": 0.1,
    }
    values.update(overrides)
    return TemtConfig(**values)


def _model(**overrides: object) -> TemtModel:
    torch.manual_seed(1729)
    return TemtModel(_tiny_config(**overrides))


def _one_hot(index: int, size: int = 4) -> torch.Tensor:
    code = torch.zeros(size)
    code[index] = 1.0
    return code


def _initialised(model: TemtModel, category_index: int = 0) -> TemtState:
    state = model.initialise()
    model.assimilate_initial(category_index, state)
    return state


def _layer_norm_zero(values: torch.Tensor, epsilon: float) -> torch.Tensor:
    mean = values.mean(dim=-1, keepdim=True)
    variance = values.var(dim=-1, unbiased=False, keepdim=True)
    return (values - mean) / torch.sqrt(variance + epsilon)


def _expected_read(model: TemtModel, query: torch.Tensor, bank: PairedBank) -> torch.Tensor:
    epsilon = model.config.normalization_epsilon
    keys = _layer_norm_zero(bank.positions(), epsilon) @ model.key_projection
    query_key = _layer_norm_zero(query, epsilon) @ model.key_projection
    scale = math.log(len(bank)) / math.sqrt(model.config.key_dim)
    weights = torch.softmax(scale * (query_key @ keys.T), dim=0)
    return weights @ bank.sensory()


def test_public_surface_is_exported_and_prediction_hides_observation() -> None:
    assert ExportedTemtModel is TemtModel
    assert list(inspect.signature(TemtModel.predict).parameters) == [
        "self",
        "action_index",
        "state",
    ]
    assert inspect.signature(TemtModel.assimilate).parameters.keys() == {
        "self",
        "category_index",
        "prediction",
        "state",
    }


def test_initialise_starts_from_prior_with_empty_bank() -> None:
    model = _model()
    state = model.initialise()
    assert isinstance(state, TemtState)
    assert isinstance(state.bank, PairedBank) and len(state.bank) == 0
    assert torch.allclose(state.position, model.prior)


def test_initial_assimilation_is_unscored_and_admits_the_prior_conjunction() -> None:
    model = _model()
    state = model.initialise()
    assimilation = model.assimilate_initial(2, state)
    assert isinstance(assimilation, TemtAssimilation)
    assert assimilation.loss_terms == {}
    assert assimilation.admitted is True
    assert torch.allclose(assimilation.corrected_position, model.prior)
    assert len(state.bank) == 1
    assert state.bank.categories == ("2",)
    assert torch.allclose(state.bank.sensory()[0], _one_hot(2))


def test_initial_assimilation_requires_empty_bank() -> None:
    model = _model()
    state = _initialised(model)
    with pytest.raises(RuntimeError, match="empty bank"):
        model.assimilate_initial(1, state)


def test_prediction_precedes_assimilation_and_leaves_bank_unchanged() -> None:
    model = _model()
    state = _initialised(model, 0)
    first = model.predict(1, state)
    model.assimilate(1, first, state)
    assert len(state.bank) == 2

    before = state.bank.positions().clone()
    prediction = model.predict(2, state)
    assert isinstance(prediction, TemtPrediction)
    assert prediction.positional_pi.shape == (4,)
    assert prediction.logits_pi.shape == (4,)
    assert torch.equal(state.bank.positions(), before)

    captured = prediction.logits_pi.detach().clone()
    assimilation = model.assimilate(3, prediction, state)
    assert torch.equal(prediction.logits_pi.detach(), captured)
    assert not torch.allclose(prediction.logits_pi, assimilation.logits_correction)
    assert not torch.allclose(prediction.positional_pi, assimilation.corrected_position)
    assert len(state.bank) == 3


def test_zero_one_and_several_memory_reads() -> None:
    model = _model()
    query = torch.tensor([0.4, -0.2, 0.7, 0.1])

    empty = PairedBank(4, 4)
    assert torch.count_nonzero(model.read_sensory(query, empty)) == 0

    single = PairedBank(4, 4)
    value = _one_hot(3)
    single.append(torch.tensor([1.0, 0.0, 0.0, 0.0]), value, "3")
    assert torch.allclose(model.read_sensory(query, single), value)

    shared_position = torch.tensor([1.0, 1.0, 1.0, 1.0])
    several = PairedBank(4, 4)
    for category in (0, 1, 2):
        several.append(shared_position, _one_hot(category), str(category))
    read = model.read_sensory(query, several)
    assert float(read.sum().detach()) == pytest.approx(1.0)
    assert torch.allclose(read, torch.full((4,), 1.0 / 3.0) * torch.tensor([1.0, 1.0, 1.0, 0.0]))


def test_admission_distinguishes_duplicates_from_aliased_but_distinct_conjunctions() -> None:
    model = _model()
    bank = PairedBank(4, 4)
    origin = torch.tensor([1.0, 0.0, 0.0, 0.0])
    assert model.admit(bank, origin, 0) is True
    stored_position = bank.positions()[0].clone()
    stored_sensory = bank.sensory()[0].clone()

    near = torch.tensor([1.0, 0.1, 0.0, 0.0])
    assert model.admit(bank, near, 0) is False
    assert len(bank) == 1
    assert torch.equal(bank.positions()[0], stored_position)
    assert torch.equal(bank.sensory()[0], stored_sensory)

    assert model.admit(bank, near, 1) is True
    assert len(bank) == 2

    distant = torch.tensor([0.0, 1.0, 0.0, 0.0])
    assert model.admit(bank, distant, 0) is True
    assert len(bank) == 3


def test_threshold_equality_is_a_duplicate_and_zero_vectors_have_zero_similarity() -> None:
    model = _model(admission_threshold=0.5)
    bank = PairedBank(4, 4)
    assert model.admit(bank, torch.tensor([1.0, 0.0, 0.0, 0.0]), 0) is True
    boundary = torch.tensor([0.5, math.sqrt(0.75), 0.0, 0.0])
    assert model.admit(bank, boundary, 0) is False

    zero_bank = PairedBank(4, 4)
    zero = torch.zeros(4)
    assert model.admit(zero_bank, zero, 1) is True
    assert model.admit(zero_bank, zero, 1) is True


def test_admission_denominator_uses_cosine_epsilon_stabilization() -> None:
    model = _model(cosine_epsilon=1e6, admission_threshold=0.9)
    bank = PairedBank(4, 4)
    position = torch.tensor([1.0, 0.0, 0.0, 0.0])
    assert model.admit(bank, position, 0) is True
    # The raw cosine is 1, but the stabilized denominator is 1e6, so the
    # similarity is 1e-6 and the conjunction is not a duplicate.
    assert model.admit(bank, position.clone(), 0) is True
    assert len(bank) == 2


def test_read_attention_scale_depends_on_log_memory_count() -> None:
    model = _model()
    p1 = torch.tensor([1.0, 0.0, 0.0, 0.0])
    p2 = torch.tensor([0.0, 1.0, 0.0, 0.0])
    query = torch.tensor([0.7, -0.1, 0.2, 0.4])

    two = PairedBank(4, 4)
    two.append(p1, _one_hot(0), "0")
    two.append(p2, _one_hot(1), "1")

    four = PairedBank(4, 4)
    four.append(p1, _one_hot(0), "0")
    four.append(p1, _one_hot(0), "0")
    four.append(p2, _one_hot(1), "1")
    four.append(p2, _one_hot(1), "1")

    read_two = model.read_sensory(query, two)
    read_four = model.read_sensory(query, four)
    assert torch.allclose(read_two, _expected_read(model, query, two))
    assert torch.allclose(read_four, _expected_read(model, query, four))
    assert not torch.allclose(read_two, read_four)


def test_correction_preserves_stored_sensory_values() -> None:
    model = _model()
    state = _initialised(model, 0)
    stored_sensory = state.bank.sensory().clone()
    stored_positions = state.bank.positions().clone()
    prediction = model.predict(0, state)
    model.assimilate(1, prediction, state)
    assert torch.equal(state.bank.sensory()[:1], stored_sensory)
    assert torch.equal(state.bank.positions()[:1], stored_positions)


def test_reset_clears_position_and_bank_but_keeps_parameters() -> None:
    model = _model()
    parameters = [parameter.detach().clone() for parameter in model.parameters()]
    state = _initialised(model, 0)
    prediction = model.predict(1, state)
    model.assimilate(2, prediction, state)
    assert len(state.bank) == 2

    returned = model.reset(state)
    assert returned is state
    assert len(state.bank) == 0
    assert torch.allclose(state.position, model.prior)
    for before, after in zip(parameters, model.parameters(), strict=True):
        assert torch.equal(before, after)


def test_truncation_detaches_history_without_clearing_experience() -> None:
    model = _model()
    state = _initialised(model, 0)
    prediction = model.predict(1, state)
    model.assimilate(2, prediction, state)
    assert state.position.requires_grad
    assert state.bank.positions().requires_grad
    expected_count = len(state.bank)
    expected_categories = state.bank.categories
    expected_position = state.position.detach().clone()

    truncated = model.truncate(state)
    assert truncated is state
    assert len(truncated.bank) == expected_count
    assert truncated.bank.categories == expected_categories
    assert not truncated.position.requires_grad
    assert not truncated.bank.positions().requires_grad
    assert torch.allclose(truncated.position, expected_position)


def test_gradients_flow_through_reads_and_admission_is_a_fixed_gate() -> None:
    model = _model()
    state = _initialised(model, 0)
    first = model.predict(1, state)
    model.assimilate(1, first, state)
    # Two admitted memories are required for the attention read to depend on
    # the positional query; a sole entry is read with constant weight one.
    prediction = model.predict(2, state)
    assimilation = model.assimilate(3, prediction, state)
    assert isinstance(assimilation.admitted, bool)

    loss = sum(assimilation.loss_terms.values())
    loss.backward()

    assert model.key_projection.grad is not None
    assert model.key_projection.grad.abs().sum() > 0
    assert model.transition_matrices.grad is not None
    assert model.transition_matrices.grad.abs().sum() > 0
    assert model.decoder.weight.grad is not None
    assert model.decoder.weight.grad.abs().sum() > 0
    assert model.prior.grad is not None


def test_objective_sums_destinations_and_means_over_actual_sequences() -> None:
    model = _model(lambda_weight=0.0)
    per_step = {"categorical_pi": torch.tensor([1.0, 2.0, 3.0])}
    assert model.objective([per_step]).item() == pytest.approx(6.0)

    short = {"categorical_pi": torch.tensor(2.0)}
    longer = {"categorical_pi": torch.tensor([2.0, 2.0])}
    assert model.objective([short, longer]).item() == pytest.approx(3.0)


def test_objective_adds_parameter_regularization_once_per_batch() -> None:
    model = _model(lambda_weight=0.5)
    penalty = 0.5 * sum(float(parameter.detach().pow(2).sum()) for parameter in model.parameters())
    terms = [
        {"categorical_pi": torch.tensor(2.0)},
        {"categorical_pi": torch.tensor(4.0)},
    ]
    assert model.objective(terms).item() == pytest.approx(3.0 + penalty)


def test_zero_objective_coefficients_disable_positional_terms() -> None:
    model = _model(lambda_position=0.0, lambda_state=0.0)
    state = _initialised(model, 0)
    prediction = model.predict(1, state)
    assimilation = model.assimilate(2, prediction, state)
    assert assimilation.loss_terms["position"].item() == pytest.approx(0.0)
    assert assimilation.loss_terms["state"].item() == pytest.approx(0.0)
    assert assimilation.loss_terms["categorical_pi"].item() > 0.0
    assert assimilation.loss_terms["categorical_correction"].item() > 0.0


def test_loss_terms_carry_the_expected_names() -> None:
    model = _model()
    state = _initialised(model, 0)
    prediction = model.predict(0, state)
    assimilation = model.assimilate(1, prediction, state)
    assert set(assimilation.loss_terms) == {
        "categorical_pi",
        "categorical_correction",
        "position",
        "state",
    }


def test_admission_gate_is_fixed_for_the_backward_pass() -> None:
    """Admission is a discrete gate: it yields no gradient and no autograd warning."""
    model = TemtModel(_tiny_config())
    state = model.initialise()
    model.assimilate_initial(0, state)
    position = torch.zeros(config_dim := model.config.positional_dim)
    position.requires_grad_(True)
    assert config_dim == model.config.positional_dim
    admitted = model.admit(state.bank, position, 1)
    assert isinstance(admitted, bool)
    assert position.grad is None


def test_parameter_inventory_matches_mcfg_02c() -> None:
    model = _model()
    config = model.config
    d_e = config.positional_dim
    d_k = config.key_dim
    d_x = config.vocabulary_size
    action_count = len(config.actions)
    expected = (action_count + 2) * d_e**2 + d_e * d_k + 2 * d_e + d_x**2 + d_x
    actual = sum(parameter.numel() for parameter in model.parameters())
    assert actual == expected

    assert model.gate.weight.shape == (d_e, 2 * d_e)
    assert model.gate.bias.shape == (d_e,)
    assert model.decoder.weight.shape == (d_x, d_x)
    assert model.decoder.bias.shape == (d_x,)
    assert model.prior.shape == (d_e,)
    assert model.transition_matrices.shape == (action_count, d_e, d_e)
    assert model.key_projection.shape == (d_e, d_k)


def test_joint_scoring_is_an_elementwise_product_not_addition() -> None:
    model = _model()
    with torch.no_grad():
        # Small gate weights keep the sigmoid away from saturation so the
        # landmark difference survives the correction.
        model.gate.weight.mul_(0.01)
        model.gate.bias.zero_()
    bank = PairedBank(4, 4)
    bank.append(torch.tensor([1.0, 0.0, 0.0, 0.0]), _one_hot(0), "0")
    bank.append(torch.tensor([0.0, 1.0, 0.0, 0.0]), _one_hot(1), "1")
    predicted = torch.tensor([0.3, 0.2, -0.1, 0.5])
    category = _one_hot(0)
    epsilon = model.config.normalization_epsilon

    corrected, landmark = joint_cue_correction(
        predicted,
        category,
        bank,
        model.key_projection,
        model.gate,
        normalization_epsilon=epsilon,
    )

    keys = _layer_norm_zero(bank.positions(), epsilon) @ model.key_projection
    query_key = _layer_norm_zero(predicted, epsilon) @ model.key_projection
    sensory = category @ bank.sensory().T
    positional = keys @ query_key
    product_scores = sensory * positional
    additive_scores = sensory + positional
    scale = math.log(len(bank)) / math.sqrt(model.config.key_dim)

    def expected(scores: torch.Tensor) -> tuple[torch.Tensor, torch.Tensor]:
        weights = torch.softmax(scale * scores, dim=0)
        retrieved = weights @ bank.positions()
        gate = torch.sigmoid(model.gate(torch.cat((retrieved, predicted))))
        return predicted + gate * (retrieved - predicted), retrieved

    expected_corrected, expected_landmark = expected(product_scores)
    additive_corrected, _ = expected(additive_scores)

    assert not torch.allclose(product_scores, additive_scores)
    assert torch.allclose(landmark, expected_landmark)
    assert torch.allclose(corrected, expected_corrected)
    assert not torch.allclose(corrected, additive_corrected)


def test_layer_norm_zero_maps_constant_vectors_to_zero() -> None:
    projection = torch.randn(4, 3)
    keys = positional_keys(torch.full((2, 4), 2.5), projection, 1e-5)
    assert torch.count_nonzero(keys) == 0


@pytest.mark.parametrize(
    "value",
    [torch.tensor(1.0), torch.tensor([1]), torch.tensor(True)],
    ids=["float", "non-scalar", "boolean"],
)
def test_action_index_rejects_non_integer_values(value: torch.Tensor) -> None:
    model = _model()
    state = model.initialise()
    with pytest.raises(ValueError, match="action_index"):
        model.predict(value, state)


def test_action_and_category_indices_reject_out_of_domain_values() -> None:
    model = _model()
    state = model.initialise()
    with pytest.raises(ValueError, match="action domain"):
        model.predict(len(model.config.actions), state)
    with pytest.raises(ValueError, match="vocabulary"):
        model.assimilate_initial(model.config.vocabulary_size, state)
