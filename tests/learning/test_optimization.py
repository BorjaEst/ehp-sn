"""Specification-based checks for the EHP optimization laws.

References:
- ``docs/specs/learning/optimization/foundations.md``
- ``docs/specs/learning/optimization/adam.md``
- ``docs/specs/learning/optimization/adam-atan2.md``
- ``docs/specs/learning/optimization/sparse-signsgd.md``
- ``docs/specs/learning/procedure.md`` (configuration responsibilities)
"""

from __future__ import annotations

import math

import pytest
import torch

from ehp_sn.learning.optimization import (
    Adam,
    AdamAtan2,
    AdamAtan2Config,
    AdamConfig,
    AdamTF1Config,
    AddressedGradient,
    JointOptimizers,
    OptimizationError,
    SharedCommitCounter,
    SparseSignSGD,
    SparseSignSGDConfig,
    adam_atan2_update,
    adam_tf1_update,
    adam_update,
    clip_global_l2,
    validate_parameter_groups,
)


def _f64(values: list[float]) -> torch.Tensor:
    return torch.tensor(values, dtype=torch.float64)


# ---------------------------------------------------------------------------
# Ordinary Adam
# ---------------------------------------------------------------------------


def test_adam_two_step_recurrence_matches_hand_computation() -> None:
    parameter = _f64([1.0, -2.0])
    optimizer = Adam({"w": parameter}, AdamConfig(rate=0.1))

    optimizer.step({"w": _f64([0.5, -0.5])})
    assert torch.allclose(parameter, _f64([0.900000002, -1.900000002]), rtol=1e-9, atol=1e-12)

    optimizer.step({"w": _f64([0.2, 0.1])})
    assert torch.allclose(
        parameter,
        _f64([0.8101424839029282, -1.848897395699324]),
        rtol=1e-9,
        atol=1e-12,
    )


def test_adam_first_commit_uses_update_index_one_and_epsilon_after_bias_correction() -> None:
    p = _f64([1.0, -2.0])
    g = _f64([0.5, -0.5])
    zero = torch.zeros_like(p)
    cfg = AdamConfig(rate=0.1)
    updated, first, second = adam_update(p, g, zero, zero, config=cfg, update_index=1)

    # Hand-computed: m_hat = 0.5, v_hat = 0.25, so theta = p - 0.1 * 0.5 / (0.5 + 1e-8).
    safe_second_hat = second / (1.0 - cfg.beta2**1)
    expected = p - cfg.rate * (first / (1.0 - cfg.beta1**1)) / (
        torch.sqrt(safe_second_hat) + cfg.epsilon
    )
    assert torch.allclose(updated, expected, rtol=0, atol=0)

    # Epsilon before bias correction would use sqrt(v) rather than sqrt(v_hat).
    epsilon_before = p - cfg.rate * (first / (1.0 - cfg.beta1**1)) / (
        torch.sqrt(second) + cfg.epsilon
    )
    assert not torch.allclose(updated, epsilon_before, rtol=0, atol=1e-6)


def test_adam_coupled_weight_decay_enters_the_gradient_term() -> None:
    parameter = _f64([1.0])
    gradient = _f64([0.5])
    cfg = AdamConfig(rate=0.1, weight_decay=0.1)
    zero = torch.zeros_like(parameter)
    updated, _, _ = adam_update(parameter, gradient, zero, zero, config=cfg, update_index=1)
    assert torch.allclose(updated, _f64([0.9000000016666666]), rtol=1e-12, atol=1e-15)

    # A decoupled variant applies decay multiplicatively to the previous parameter instead
    # of adding it to the gradient term.
    raw = AdamConfig(rate=0.1, weight_decay=0.0)
    raw_updated, _, _ = adam_update(parameter, gradient, zero, zero, config=raw, update_index=1)
    decoupled = raw_updated - cfg.rate * cfg.weight_decay * parameter
    assert torch.allclose(decoupled, _f64([0.890000002]), rtol=1e-12, atol=1e-15)
    assert not torch.allclose(updated, decoupled)


def test_adam_counter_starts_at_zero_and_advances_once_per_commit() -> None:
    optimizer = Adam({"w": _f64([1.0])}, AdamConfig(rate=0.1))
    assert optimizer.updates == 0
    optimizer.step({"w": _f64([0.5])})
    assert optimizer.updates == 1


def test_dense_optimizer_requires_the_complete_gradient_set() -> None:
    optimizer = Adam({"w": _f64([0.0, 0.0])}, AdamConfig(rate=0.1))
    with pytest.raises(OptimizationError):
        optimizer.step({})
    with pytest.raises(OptimizationError):
        optimizer.step({"other": _f64([0.0, 0.0])})
    assert optimizer.updates == 0


# ---------------------------------------------------------------------------
# Adam-atan2
# ---------------------------------------------------------------------------


def test_adam_atan2_matches_hand_computed_formula_without_epsilon() -> None:
    p = _f64([1.0, -2.0])
    g = _f64([0.5, -0.5])
    zero = torch.zeros_like(p)
    cfg = AdamAtan2Config(rate=0.1, weight_decay=1.0)
    updated, _, _ = adam_atan2_update(p, g, zero, zero, config=cfg, update_index=1)
    assert torch.allclose(
        updated,
        _f64([0.8003313475088379, -1.700331347508838]),
        rtol=1e-12,
        atol=1e-15,
    )
    assert not hasattr(cfg, "epsilon")


def test_adam_atan2_bias_correction_placement_is_formula_specific() -> None:
    p = _f64([1.0, -2.0])
    g = _f64([0.5, -0.5])
    zero = torch.zeros_like(p)
    cfg = AdamAtan2Config(rate=0.1, weight_decay=1.0)
    updated, first, second = adam_atan2_update(p, g, zero, zero, config=cfg, update_index=1)

    # Wrong variant: both moments bias-corrected inside atan2 and rate not divided by the
    # first-moment correction.
    first_hat = first / (1.0 - cfg.beta1**1)
    second_hat = second / (1.0 - cfg.beta2**1)
    wrong = (1.0 - cfg.rate * cfg.weight_decay) * p - cfg.rate * torch.atan2(
        first_hat, torch.sqrt(second_hat)
    )
    assert not torch.allclose(updated, wrong)


def test_adam_atan2_warmup_scales_the_effective_rate_until_window_completes() -> None:
    cfg = AdamAtan2Config(rate=0.1, beta1=0.0, beta2=0.0, weight_decay=0.0, warmup=10)
    p = _f64([1.0])
    g = _f64([1.0])
    zero = torch.zeros_like(p)

    inside, _, _ = adam_atan2_update(p, g, zero, zero, config=cfg, update_index=5)
    assert torch.allclose(inside, _f64([0.9607300918301276]), rtol=1e-12, atol=1e-15)

    boundary, _, _ = adam_atan2_update(p, g, zero, zero, config=cfg, update_index=10)
    assert torch.allclose(boundary, _f64([0.9214601836602552]), rtol=1e-12, atol=1e-15)

    after, _, _ = adam_atan2_update(p, g, zero, zero, config=cfg, update_index=11)
    assert torch.allclose(after, boundary, rtol=0, atol=0)


def test_adam_atan2_warmup_zero_disables_scaling() -> None:
    cfg = AdamAtan2Config(rate=0.1, beta1=0.0, beta2=0.0, weight_decay=0.0, warmup=0)
    p = _f64([1.0])
    g = _f64([1.0])
    zero = torch.zeros_like(p)
    updated, _, _ = adam_atan2_update(p, g, zero, zero, config=cfg, update_index=1)
    assert torch.allclose(updated, _f64([0.9214601836602552]), rtol=1e-12, atol=1e-15)


def test_adam_atan2_config_rejects_epsilon_field() -> None:
    with pytest.raises(TypeError):
        AdamAtan2Config(rate=0.1, epsilon=1e-8)  # type: ignore[call-arg]


# ---------------------------------------------------------------------------
# Sparse SignSGD
# ---------------------------------------------------------------------------


def test_sparse_sign_sgd_aggregates_before_sign_and_updates_addressed_rows_only() -> None:
    table = _f64([1.0, 2.0, 3.0, 4.0, 5.0, 6.0]).reshape(3, 2)
    before = table.clone()
    optimizer = SparseSignSGD({"emb": table}, SparseSignSGDConfig(rate=0.1, weight_decay=0.5))

    optimizer.step(
        {
            "puzzle_a": {
                "emb": AddressedGradient(
                    gradient=_f64([0.2, -0.2, 0.0, 0.0, 0.0, 0.0]).reshape(3, 2),
                    addressed=torch.tensor([True, False, False]),
                )
            },
            "puzzle_b": {
                "emb": AddressedGradient(
                    gradient=_f64([0.2, 0.2, 0.0, 0.0, 0.0, 0.0]).reshape(3, 2),
                    addressed=torch.tensor([True, False, False]),
                )
            },
        }
    )

    # Row 0 receives sign([0.4, 0.0]) once after aggregation and decoupled decay.
    expected_row0 = (1.0 - 0.1 * 0.5) * _f64([1.0, 2.0]) - 0.1 * torch.sign(_f64([0.4, 0.0]))
    assert torch.equal(table[0], expected_row0)
    # Unaddressed rows are bitwise unchanged, including no decay.
    assert torch.equal(table[1:].view(torch.int64), before[1:].view(torch.int64))
    assert optimizer.updates == 1


def test_sparse_sign_sgd_decays_an_addressed_row_whose_gradient_is_zero() -> None:
    table = _f64([1.0, 2.0, 3.0, 4.0]).reshape(2, 2)
    before = table.clone()
    optimizer = SparseSignSGD({"emb": table}, SparseSignSGDConfig(rate=0.1, weight_decay=0.5))

    optimizer.step(
        {
            "puzzle": {
                "emb": AddressedGradient(
                    gradient=torch.zeros(2, 2, dtype=torch.float64),
                    addressed=torch.tensor([False, True]),
                )
            }
        }
    )

    # Explicitly addressed rows receive the decay even when their sign step adds nothing.
    assert torch.equal(table[1], (1.0 - 0.1 * 0.5) * _f64([3.0, 4.0]))
    assert torch.equal(table[0].view(torch.int64), before[0].view(torch.int64))
    assert optimizer.updates == 1


def test_sparse_sign_sgd_accepts_an_explicit_row_index_mapping() -> None:
    table = _f64([1.0, 2.0, 3.0, 4.0]).reshape(2, 2)
    before = table.clone()
    optimizer = SparseSignSGD({"emb": table}, SparseSignSGDConfig(rate=0.1))

    optimizer.step(
        {
            "puzzle_a": {"emb": {1: _f64([0.5, -0.5])}},
            "puzzle_b": {"emb": {1: _f64([0.5, -0.5])}},
        }
    )

    # The same identifier-addressed row is summed before the sign is taken.
    assert torch.equal(table[1], _f64([3.0, 4.0]) - 0.1 * torch.sign(_f64([1.0, -1.0])))
    assert torch.equal(table[0].view(torch.int64), before[0].view(torch.int64))
    assert optimizer.updates == 1


def test_sparse_sign_sgd_requires_an_explicit_addressed_set() -> None:
    optimizer = SparseSignSGD({"emb": _f64([1.0, 2.0])}, SparseSignSGDConfig(rate=0.1))
    with pytest.raises(OptimizationError, match="addressed"):
        optimizer.step({"puzzle": {"emb": _f64([0.0, 1.0])}})
    assert optimizer.updates == 0


def test_sparse_sign_sgd_rejects_a_malformed_address_specification() -> None:
    with pytest.raises(OptimizationError):
        AddressedGradient(gradient=_f64([[1.0, 2.0]]), addressed=torch.tensor([True, False]))
    with pytest.raises(OptimizationError):
        AddressedGradient(gradient=_f64([[1.0, 2.0]]), addressed=torch.tensor([1, 0]))

    optimizer = SparseSignSGD({"emb": _f64([[1.0, 2.0]])}, SparseSignSGDConfig(rate=0.1))
    with pytest.raises(OptimizationError):
        optimizer.step({"puzzle": {"emb": {3: _f64([0.5, 0.5])}}})
    assert optimizer.updates == 0


def test_sparse_sign_sgd_commits_nothing_when_no_row_is_addressed() -> None:
    table = _f64([1.0, 2.0, 3.0, 4.0]).reshape(2, 2)
    before = table.clone()
    optimizer = SparseSignSGD({"emb": table}, SparseSignSGDConfig(rate=0.1, weight_decay=0.5))

    optimizer.step({})
    assert optimizer.updates == 0

    optimizer.step(
        {
            "puzzle": {
                "emb": AddressedGradient(
                    gradient=torch.ones(2, 2, dtype=torch.float64),
                    addressed=torch.tensor([False, False]),
                )
            }
        }
    )
    assert optimizer.updates == 0
    assert torch.equal(table.view(torch.int64), before.view(torch.int64))


def test_sparse_sign_sgd_leaves_unmentioned_parameters_untouched() -> None:
    addressed = _f64([1.0, 2.0, 3.0, 4.0]).reshape(2, 2)
    untouched = _f64([7.0, 8.0]).reshape(1, 2)
    before = untouched.clone()
    optimizer = SparseSignSGD({"emb": addressed, "other": untouched}, SparseSignSGDConfig(rate=0.1))
    optimizer.step(
        {
            "puzzle": {
                "emb": AddressedGradient(
                    gradient=_f64([0.0, 1.0, 0.0, 0.0]).reshape(2, 2),
                    addressed=torch.tensor([False, True]),
                )
            }
        }
    )
    assert torch.equal(untouched.view(torch.int64), before.view(torch.int64))


def test_sparse_sign_sgd_rejects_unknown_parameter_name() -> None:
    optimizer = SparseSignSGD({"emb": _f64([0.0, 0.0])}, SparseSignSGDConfig(rate=0.1))
    with pytest.raises(OptimizationError):
        optimizer.step({"puzzle": {"unknown": {0: _f64([0.0, 0.0])}}})
    assert optimizer.updates == 0


def test_sparse_sign_sgd_rejects_moment_and_epsilon_settings() -> None:
    with pytest.raises(TypeError):
        SparseSignSGDConfig(rate=0.1, beta1=0.9)  # type: ignore[call-arg]
    with pytest.raises(TypeError):
        SparseSignSGDConfig(rate=0.1, beta2=0.95)  # type: ignore[call-arg]
    with pytest.raises(TypeError):
        SparseSignSGDConfig(rate=0.1, epsilon=1e-8)  # type: ignore[call-arg]


# ---------------------------------------------------------------------------
# Shared committed-update index across optimizer effects
# ---------------------------------------------------------------------------


def _addressed_row(values: list[float], *, addressed: list[bool]) -> AddressedGradient:
    return AddressedGradient(
        gradient=_f64(values).reshape(len(addressed), -1),
        addressed=torch.tensor(addressed),
    )


def test_joint_optimizers_commit_one_shared_index_per_cycle() -> None:
    counter = SharedCommitCounter()
    network = _f64([1.0])
    table = _f64([2.0, 3.0]).reshape(1, 2)
    network_config = AdamAtan2Config(rate=0.1, beta1=0.0, beta2=0.0, weight_decay=0.0, warmup=10)
    network_optimizer = AdamAtan2({"w": network}, network_config, counter=counter)
    embedding_optimizer = SparseSignSGD(
        {"e": table}, SparseSignSGDConfig(rate=0.1), counter=counter
    )
    joint = JointOptimizers([network_optimizer, embedding_optimizer], counter)

    joint.step(
        [
            {"w": _f64([1.0])},
            {"puzzle": {"e": _addressed_row([1.0, 1.0], addressed=[True])}},
        ]
    )

    assert counter.updates == 1
    assert joint.updates == 1
    assert network_optimizer.updates == 1
    assert embedding_optimizer.updates == 1

    # Both effects applied the shared index 1: the warmup rate is rate * 1 / 10.
    zero = torch.zeros_like(network)
    expected_network, _, _ = adam_atan2_update(
        _f64([1.0]), _f64([1.0]), zero, zero, config=network_config, update_index=1
    )
    assert torch.equal(network, expected_network)
    assert torch.equal(
        table, _f64([2.0, 3.0]).reshape(1, 2) - 0.1 * torch.ones(1, 2, dtype=torch.float64)
    )

    first_cycle_network = network.clone()
    joint.step(
        [
            {"w": _f64([1.0])},
            {"puzzle": {"e": _addressed_row([1.0, 1.0], addressed=[True])}},
        ]
    )

    # The second cycle advances the shared counter once and uses index 2.
    assert counter.updates == 2
    direction = torch.atan2(torch.tensor(1.0, dtype=torch.float64), torch.tensor(1.0))
    assert torch.equal(network, first_cycle_network - (0.1 * 2 / 10) * direction)


def test_a_counter_bound_optimizer_does_not_advance_the_shared_counter() -> None:
    counter = SharedCommitCounter(updates=4)
    parameter = _f64([1.0])
    optimizer = Adam({"w": parameter}, AdamConfig(rate=0.1), counter=counter)

    optimizer.step({"w": _f64([0.5])})

    assert counter.updates == 4
    assert optimizer.updates == 4
    zero = torch.zeros_like(parameter)
    expected, _, _ = adam_update(
        _f64([1.0]), _f64([0.5]), zero, zero, config=AdamConfig(rate=0.1), update_index=5
    )
    assert torch.equal(parameter, expected)


def test_joint_optimizers_reject_mismatched_effects_and_payloads() -> None:
    other_counter = SharedCommitCounter()
    bound_elsewhere = Adam({"w": _f64([1.0])}, AdamConfig(rate=0.1), counter=other_counter)
    with pytest.raises(OptimizationError):
        JointOptimizers([bound_elsewhere], SharedCommitCounter())
    with pytest.raises(OptimizationError):
        JointOptimizers([], SharedCommitCounter())

    counter = SharedCommitCounter()
    joint = JointOptimizers(
        [Adam({"w": _f64([1.0])}, AdamConfig(rate=0.1), counter=counter)], counter
    )
    with pytest.raises(OptimizationError):
        joint.step([])
    assert counter.updates == 0


# ---------------------------------------------------------------------------
# Global L2 clipping
# ---------------------------------------------------------------------------


def test_clip_global_l2_disabled_returns_unchanged_copies() -> None:
    gradients = {"a": _f64([0.3, 0.4]), "b": _f64([1.0, 1.0])}
    clipped = clip_global_l2(gradients, None)
    assert torch.equal(clipped["a"], gradients["a"])
    assert torch.equal(clipped["b"], gradients["b"])
    assert clipped["a"] is not gradients["a"]


def test_clip_global_l2_below_threshold_is_unchanged() -> None:
    gradients = {"a": _f64([0.3, 0.4]), "b": _f64([0.0, 0.0])}
    clipped = clip_global_l2(gradients, 1.0)
    assert torch.equal(clipped["a"], gradients["a"])
    assert torch.equal(clipped["b"], gradients["b"])


def test_clip_global_l2_scales_over_the_complete_set() -> None:
    gradients = {"a": _f64([3.0, 4.0]), "b": _f64([0.0, 5.0])}
    threshold = 5.0
    norm = math.sqrt(25.0 + 25.0)
    clipped = clip_global_l2(gradients, threshold)
    expected_scale = threshold / norm
    assert torch.allclose(clipped["a"], gradients["a"] * expected_scale, rtol=1e-12, atol=1e-15)
    assert torch.allclose(clipped["b"], gradients["b"] * expected_scale, rtol=1e-12, atol=1e-15)


def test_clip_global_l2_rejects_nonfinite_gradient() -> None:
    with pytest.raises(OptimizationError):
        clip_global_l2({"a": _f64([float("nan")])}, 1.0)


def test_clip_global_l2_rejects_nonfinite_norm() -> None:
    # Individual values are finite but their squared sum overflows float64.
    with pytest.raises(OptimizationError):
        clip_global_l2({"a": _f64([1e308, 1e308])}, 1.0)


def test_step_with_nonfinite_clip_norm_leaves_parameters_unchanged() -> None:
    parameter = _f64([1.0, 2.0])
    before = parameter.clone()
    optimizer = Adam({"w": parameter}, AdamConfig(rate=0.1))
    with pytest.raises(OptimizationError):
        optimizer.step({"w": _f64([1e308, 1e308])}, clip_threshold=1.0)
    assert torch.equal(parameter, before)
    assert optimizer.updates == 0


# ---------------------------------------------------------------------------
# Optimizer state
# ---------------------------------------------------------------------------


def test_state_dict_round_trip_restores_moments_and_counter() -> None:
    cfg = AdamConfig(rate=0.1)
    first_parameter = _f64([1.0, -2.0])
    second_parameter = _f64([1.0, -2.0])
    first_optimizer = Adam({"w": first_parameter}, cfg)
    second_optimizer = Adam({"w": second_parameter}, cfg)

    first_optimizer.step({"w": _f64([0.5, -0.5])})
    state = first_optimizer.state_dict()
    assert state["updates"] == 1
    second_parameter.copy_(first_parameter)
    second_optimizer.load_state_dict(state)
    assert second_optimizer.updates == 1

    first_optimizer.step({"w": _f64([0.2, 0.1])})
    second_optimizer.step({"w": _f64([0.2, 0.1])})
    assert torch.equal(first_parameter, second_parameter)


def test_adam_atan2_state_dict_round_trip_restores_warmup_progress() -> None:
    cfg = AdamAtan2Config(rate=0.1, warmup=5)
    first_parameter = _f64([1.0, -2.0])
    second_parameter = _f64([1.0, -2.0])
    first_optimizer = AdamAtan2({"w": first_parameter}, cfg)
    second_optimizer = AdamAtan2({"w": second_parameter}, cfg)

    first_optimizer.step({"w": _f64([0.5, -0.5])})
    first_optimizer.step({"w": _f64([0.2, 0.1])})
    second_parameter.copy_(first_parameter)
    second_optimizer.load_state_dict(first_optimizer.state_dict())
    assert second_optimizer.updates == 2

    first_optimizer.step({"w": _f64([0.1, 0.1])})
    second_optimizer.step({"w": _f64([0.1, 0.1])})
    assert torch.equal(first_parameter, second_parameter)


def test_load_state_dict_rejects_incompatible_shapes() -> None:
    optimizer = Adam({"w": _f64([1.0, -2.0])}, AdamConfig(rate=0.1))
    optimizer.step({"w": _f64([0.5, -0.5])})
    state = optimizer.state_dict()
    first = state["first"]
    assert isinstance(first, dict)
    first["w"] = _f64([0.0, 0.0, 0.0])

    fresh = Adam({"w": _f64([1.0, -2.0])}, AdamConfig(rate=0.1))
    with pytest.raises(OptimizationError):
        fresh.load_state_dict(state)


def test_load_state_dict_rejects_incompatible_keys() -> None:
    optimizer = Adam({"w": _f64([1.0, -2.0])}, AdamConfig(rate=0.1))
    optimizer.step({"w": _f64([0.5, -0.5])})

    extra = optimizer.state_dict()
    extra_first = extra["first"]
    assert isinstance(extra_first, dict)
    extra_first["extra"] = _f64([0.0, 0.0])
    with pytest.raises(OptimizationError):
        Adam({"w": _f64([1.0, -2.0])}, AdamConfig(rate=0.1)).load_state_dict(extra)

    missing = optimizer.state_dict()
    missing_first = missing["first"]
    assert isinstance(missing_first, dict)
    del missing_first["w"]
    with pytest.raises(OptimizationError):
        Adam({"w": _f64([1.0, -2.0])}, AdamConfig(rate=0.1)).load_state_dict(missing)


# ---------------------------------------------------------------------------
# Parameter groups and configuration
# ---------------------------------------------------------------------------


def test_validate_parameter_groups_accepts_disjoint_membership() -> None:
    validate_parameter_groups({"network": ["w1", "w2"], "embedding": ["e"]})


def test_validate_parameter_groups_rejects_duplicate_membership() -> None:
    with pytest.raises(OptimizationError):
        validate_parameter_groups({"network": ["w"], "embedding": ["w"]})


def test_missing_rate_is_rejected_by_every_configuration() -> None:
    with pytest.raises(TypeError):
        AdamConfig()  # type: ignore[call-arg]
    with pytest.raises(TypeError):
        AdamAtan2Config()  # type: ignore[call-arg]
    with pytest.raises(TypeError):
        SparseSignSGDConfig()  # type: ignore[call-arg]


@pytest.mark.parametrize(
    "kwargs",
    [
        {"rate": 0.0},
        {"rate": -0.1},
        {"rate": float("inf")},
        {"rate": float("nan")},
        {"rate": 0.1, "beta1": 1.0},
        {"rate": 0.1, "beta1": -0.1},
        {"rate": 0.1, "beta2": 1.0},
        {"rate": 0.1, "beta2": -0.1},
        {"rate": 0.1, "epsilon": 0.0},
        {"rate": 0.1, "epsilon": -1e-8},
        {"rate": 0.1, "epsilon": float("inf")},
        {"rate": 0.1, "weight_decay": -0.1},
        {"rate": 0.1, "weight_decay": float("inf")},
    ],
)
def test_adam_config_rejections(kwargs: dict[str, float]) -> None:
    with pytest.raises(OptimizationError):
        AdamConfig(**kwargs)


@pytest.mark.parametrize(
    "kwargs",
    [
        {"rate": 0.0},
        {"rate": 0.1, "beta1": 1.0},
        {"rate": 0.1, "beta2": 1.0},
        {"rate": 0.1, "weight_decay": -1.0},
        {"rate": 0.1, "warmup": -1},
        {"rate": 0.1, "warmup": 1.5},
        {"rate": 0.1, "warmup": True},
    ],
)
def test_adam_atan2_config_rejections(kwargs: dict[str, object]) -> None:
    with pytest.raises(OptimizationError):
        AdamAtan2Config(**kwargs)  # type: ignore[arg-type]


@pytest.mark.parametrize(
    "kwargs",
    [
        {"rate": 0.0},
        {"rate": float("nan")},
        {"rate": 0.1, "weight_decay": -0.1},
        {"rate": 0.1, "weight_decay": float("inf")},
    ],
)
def test_sparse_sign_sgd_config_rejections(kwargs: dict[str, float]) -> None:
    with pytest.raises(OptimizationError):
        SparseSignSGDConfig(**kwargs)


def test_updates_preserve_input_dtype() -> None:
    parameter = torch.ones(2, dtype=torch.float32)
    optimizer = Adam({"w": parameter}, AdamConfig(rate=0.1))
    optimizer.step({"w": torch.tensor([0.5, 0.5], dtype=torch.float32)})
    assert parameter.dtype == torch.float32


# ---------------------------------------------------------------------------
# TensorFlow 1.15 reference Adam convention
# ---------------------------------------------------------------------------


def test_adam_tf1_matches_hand_computation_at_the_first_two_updates() -> None:
    first_gradient = _f64([0.5])
    second_gradient = _f64([0.2])
    zero = torch.zeros_like(first_gradient)
    cfg = AdamTF1Config(rate=0.1)

    after_one, moment1, moment2 = adam_tf1_update(
        _f64([1.0]), first_gradient, zero, zero, config=cfg, update_index=1
    )
    assert torch.allclose(after_one, _f64([0.9000000632455132]), rtol=0, atol=1e-15)

    after_two, _, _ = adam_tf1_update(
        after_one, second_gradient, moment1, moment2, config=cfg, update_index=2
    )
    assert torch.allclose(after_two, _f64([0.8101425955771205]), rtol=0, atol=1e-15)


def test_adam_tf1_places_epsilon_on_the_uncorrected_second_moment_denominator() -> None:
    parameter = _f64([1.0])
    gradient = _f64([0.5])
    zero = torch.zeros_like(parameter)
    cfg = AdamTF1Config(rate=0.1, epsilon=1e-2)
    updated, first, second = adam_tf1_update(
        parameter, gradient, zero, zero, config=cfg, update_index=1
    )

    # Documented TF1 law: epsilon on the uncorrected root, bias-corrected rate.
    rate = cfg.rate * math.sqrt(1.0 - cfg.beta2) / (1.0 - cfg.beta1)
    expected = parameter - rate * first / (torch.sqrt(second) + cfg.epsilon)
    assert torch.allclose(updated, expected, rtol=0, atol=0)

    # The ordinary placement adds epsilon to the bias-corrected root instead.
    corrected = parameter - cfg.rate * (first / (1.0 - cfg.beta1)) / (
        torch.sqrt(second / (1.0 - cfg.beta2)) + cfg.epsilon
    )
    assert not torch.allclose(updated, corrected, rtol=0, atol=1e-6)


def test_adam_tf1_differs_from_ordinary_adam_for_the_same_inputs() -> None:
    parameter = _f64([1.0, -2.0])
    gradient = _f64([0.5, -0.5])
    zero = torch.zeros_like(parameter)

    tf1, _, _ = adam_tf1_update(
        parameter, gradient, zero, zero, config=AdamTF1Config(rate=0.1), update_index=1
    )
    ordinary, _, _ = adam_update(
        parameter, gradient, zero, zero, config=AdamConfig(rate=0.1), update_index=1
    )
    assert not torch.allclose(tf1, ordinary, rtol=0, atol=1e-12)

    # With an epsilon large enough to matter the divergence is unmistakable.
    tf1_loose, _, _ = adam_tf1_update(
        parameter,
        gradient,
        zero,
        zero,
        config=AdamTF1Config(rate=0.1, epsilon=1e-2),
        update_index=1,
    )
    ordinary_loose, _, _ = adam_update(
        parameter,
        gradient,
        zero,
        zero,
        config=AdamConfig(rate=0.1, epsilon=1e-2),
        update_index=1,
    )
    assert not torch.allclose(tf1_loose, ordinary_loose, rtol=0, atol=1e-6)


def test_adam_tf1_is_exported_by_the_learning_package() -> None:
    import ehp_sn.learning as learning

    assert learning.AdamTF1Config is AdamTF1Config
    assert learning.adam_tf1_update is adam_tf1_update
    assert "AdamTF1Config" in learning.__all__
    assert "adam_tf1_update" in learning.__all__


@pytest.mark.parametrize(
    "kwargs",
    [
        {"rate": 0.0},
        {"rate": -0.1},
        {"rate": float("nan")},
        {"rate": 0.1, "beta1": 1.0},
        {"rate": 0.1, "beta2": -0.1},
        {"rate": 0.1, "epsilon": 0.0},
        {"rate": 0.1, "weight_decay": -0.5},
    ],
)
def test_adam_tf1_config_rejections(kwargs: dict[str, float]) -> None:
    with pytest.raises(OptimizationError):
        AdamTF1Config(**kwargs)
