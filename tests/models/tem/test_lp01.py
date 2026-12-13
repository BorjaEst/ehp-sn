"""LP-01 learning-procedure tests for TEM (``models.tem.learning``).

References:
- ``docs/specs/models/tem/learning.md`` "Parameter-update coordination"
- ``docs/specs/models/tem/configuration.md`` "Learning parameters"
- ``docs/specs/learning/execution.md`` "Stateful sequence learning",
  "Truncated backpropagation through time", "Training budgets"
- ``docs/specs/learning/optimization/adam.md`` "Bias correction"
- ``docs/specs/learning/optimization/foundations.md`` "Gradient processing"
"""

from __future__ import annotations

import pytest
import torch

import ehp_research.learning.tem_lp01 as lp01_module
from ehp_research.learning import (
    TemLP01,
    TemLP01Config,
    TemLP01Error,
    builtin_tem_lp01,
    clip_per_variable_l2,
    tem_lp01_rate,
)
from ehp_research.models import TemConfig, TemModel, TemObjective, TemStreamSpec
from ehp_sn.learning import (
    AdamTF1Config,
    EarlyStopping,
    EarlyStoppingConfig,
    HardBudgets,
    TerminationReason,
    adam_tf1_update,
    clip_global_l2,
)


def _tiny_config(**overrides: object) -> TemConfig:
    values: dict[str, object] = {
        "streams": (TemStreamSpec(d_g=2, d_phase=1, retained_history=0.5),),
        "d_c": 4,
        "vocabulary_size": 4,
        "actions": ("a", "b"),
        "transition": "direct",
        "connectivity": ((True,),),
        "decoding_stream": -1,
        "generative_iterations": (1,),
        "inference_iterations": (1,),
        "attractor_retention": 0.8,
        "generative_connectivity": ((True,),),
        "inference_connectivity": ((True,),),
        "generative_uncertainty": "unit",
        "decoder_hidden": 3,
        "consolidation_window": 2,
        "objective_terms": frozenset({"lx_p", "lx_g", "lx_gt", "lp", "lg"}),
        "correction_enabled": False,
        "memory_clip_bounds": None,
    }
    values.update(overrides)
    return TemConfig(**values)


def _model(seed: int = 0, **overrides: object) -> TemModel:
    torch.manual_seed(seed)
    return TemModel(_tiny_config(**overrides))


def _procedure(
    model: TemModel,
    config: TemLP01Config | None = None,
    budgets: HardBudgets | None = None,
    *,
    required_gradients: tuple[str, ...] | None = None,
    early_stopping: EarlyStopping | None = None,
) -> TemLP01:
    return TemLP01(
        model,
        TemLP01Config(window=2) if config is None else config,
        TemObjective(model.config),
        HardBudgets(max_optimizer_updates=10) if budgets is None else budgets,
        required_gradients=required_gradients,
        early_stopping=early_stopping,
    )


def _lane(transitions: int, *, start: int = 0) -> list[tuple[int, int]]:
    """An arrival stream of ``transitions`` moves: pairs of (observation, action)."""
    return [((start + index) % 4, index % 2) for index in range(transitions + 1)]


# ---------------------------------------------------------------------------
# Rate schedule
# ---------------------------------------------------------------------------


def test_tem_lp01_rate_follows_the_reference_schedule_and_saturates() -> None:
    for index in (0, 1, 25, 4000, 12345):
        expected = max((9.4e-4 - 8e-5) * 0.5 ** (index / 4000) + 8e-5, 8e-5)
        assert tem_lp01_rate(index) == pytest.approx(expected, rel=1e-12, abs=0.0)
    assert tem_lp01_rate(0) == pytest.approx(9.4e-4, rel=1e-12)
    assert tem_lp01_rate(4000) == pytest.approx(5.1e-4, rel=1e-9)
    assert tem_lp01_rate(1_000_000) == pytest.approx(8e-5, rel=1e-12, abs=0.0)
    with pytest.raises(TemLP01Error):
        tem_lp01_rate(-1)


# ---------------------------------------------------------------------------
# Window partitioning
# ---------------------------------------------------------------------------


def test_window_25_admits_a_full_window_and_a_shorter_final_window() -> None:
    procedure = _procedure(_model(consolidation_window=25), TemLP01Config(window=25))
    record = procedure.process_window([_lane(30)], training=True)

    assert record["windows"] == ((25, 5),)
    assert [batch["window"] for batch in record["batches"]] == [25, 5]
    assert record["source_windows_processed"] == 2
    assert record["commits"] == 2
    assert procedure.state.source_window == 2
    assert procedure.state.optimizer_updates == 2


def test_zero_transition_window_is_rejected() -> None:
    procedure = _procedure(_model(consolidation_window=25), TemLP01Config(window=25))
    with pytest.raises(TemLP01Error):
        procedure.process_window([[(0, 0)]], training=True)
    with pytest.raises(TemLP01Error):
        procedure.process_window([[]], training=True)
    with pytest.raises(TemLP01Error):
        procedure.process_window([], training=True)
    assert procedure.state.source_window == 0
    assert procedure.state.optimizer_updates == 0


def test_shorter_final_group_is_processed_separately_and_batch_cardinality_is_respected() -> None:
    procedure = _procedure(_model(consolidation_window=3), TemLP01Config(window=3, batch_size=2))
    record = procedure.process_window([_lane(3), _lane(3), _lane(4)], training=True)

    batches = record["batches"]
    assert [(batch["window"], batch["lanes"]) for batch in batches] == [
        (3, 2),
        (3, 1),
        (1, 1),
    ]
    assert record["commits"] == 3


# ---------------------------------------------------------------------------
# Commit mapping and counters
# ---------------------------------------------------------------------------


def test_one_commit_per_complete_window_batch() -> None:
    procedure = _procedure(_model(consolidation_window=25), TemLP01Config(window=25))
    record = procedure.process_window([_lane(25)], training=True)

    assert record["commits"] == 1
    assert record["batches"][0]["committed"] is True
    assert procedure.state.optimizer_updates == 1
    assert procedure.state.optimizer.updates == 1
    assert procedure.state.source_window == 1


def test_non_training_window_advances_only_the_source_window() -> None:
    procedure = _procedure(_model(consolidation_window=25), TemLP01Config(window=25))
    record = procedure.process_window([_lane(25)], training=False)

    # The window still assimilates and writes memory, but commits no update.
    assert record["batches"][0]["transitions"] == 25
    assert record["batches"][0]["committed"] is False
    assert record["commits"] == 0
    assert procedure.state.source_window == 1
    assert procedure.state.optimizer_updates == 0
    assert procedure.state.optimizer.updates == 0


def test_non_training_window_takes_no_gradient_path() -> None:
    model = _model(consolidation_window=3)
    before = {name: parameter.detach().clone() for name, parameter in model.named_parameters()}
    procedure = _procedure(model, TemLP01Config(window=3))
    procedure.process_window([_lane(3)], training=False)

    assert all(parameter.grad is None for parameter in model.parameters())
    for name, parameter in model.named_parameters():
        assert torch.equal(parameter, before[name]), name


def test_budget_exhaustion_prevents_commit_and_records_the_limiting_condition() -> None:
    procedure = _procedure(
        _model(), TemLP01Config(window=2), budgets=HardBudgets(max_optimizer_updates=1)
    )
    record = procedure.process_window([_lane(3)], training=True)

    assert [batch["committed"] for batch in record["batches"]] == [True, False]
    assert record["commits"] == 1
    assert record["stopped"] is True
    assert record["limiting_condition"] == "max_optimizer_updates"
    assert procedure.state.optimizer_updates == 1
    assert procedure.state.source_window == 1


def test_commit_failure_is_recorded_as_failed_and_commits_nothing(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def failing_law(*_args: object, **_kwargs: object) -> None:
        raise TemLP01Error("nonfinite parameter computed")

    monkeypatch.setattr(lp01_module, "adam_tf1_update", failing_law)
    procedure = _procedure(_model(), TemLP01Config(window=2))

    with pytest.raises(TemLP01Error):
        procedure.process_window([_lane(2)], training=True)

    assert procedure.ledger.attempted == 1
    assert procedure.ledger.failed == 1
    assert procedure.ledger.completed == 0
    assert procedure.state.optimizer_updates == 0
    assert procedure.state.source_window == 0


# ---------------------------------------------------------------------------
# Gradient processing
# ---------------------------------------------------------------------------


def test_per_variable_clipping_scales_only_tensors_above_the_threshold() -> None:
    small = torch.tensor([0.3, 0.4], dtype=torch.float64)
    large = torch.tensor([3.0, 4.0], dtype=torch.float64)

    clipped = clip_per_variable_l2({"small": small, "large": large}, 2.0)
    assert torch.equal(clipped["small"], small)
    assert torch.allclose(clipped["large"], torch.tensor([1.2, 1.6], dtype=torch.float64))
    assert torch.isclose(
        torch.linalg.vector_norm(clipped["large"]), torch.tensor(2.0, dtype=torch.float64)
    )

    global_clipped = clip_global_l2({"small": small, "large": large}, 2.0)
    assert not torch.equal(global_clipped["small"], small)
    assert not torch.allclose(global_clipped["large"], clipped["large"])


def test_parameters_change_by_exactly_one_optimizer_application_per_window_batch() -> None:
    config = _tiny_config()
    torch.manual_seed(11)
    model = TemModel(config)
    torch.manual_seed(11)
    reference = TemModel(config)

    history = _lane(2)
    procedure = _procedure(model, TemLP01Config(window=2))
    procedure.process_window([history], training=True)

    # Independent oracle: one window of the same steps, one backward pass, one
    # per-variable-clipped TF1 Adam application at update index 1.
    state = reference.initialise(history[0][0])[0]
    terms = []
    for index in range(2):
        _, assimilation = reference.step(history[index + 1][0], history[index][1], state)
        assert assimilation.terms is not None
        terms.append(assimilation.terms)
    reference.zero_grad(set_to_none=True)
    TemObjective(config).window_loss(terms, reference).backward()
    gradients = clip_per_variable_l2(
        {
            name: parameter.grad
            for name, parameter in reference.named_parameters()
            if parameter.grad is not None
        },
        2.0,
    )
    adam_config = AdamTF1Config(rate=tem_lp01_rate(0))
    with torch.no_grad():
        for name, parameter in reference.named_parameters():
            gradient = gradients.get(name)
            if gradient is None:
                continue
            zero = torch.zeros_like(parameter)
            updated, _, _ = adam_tf1_update(
                parameter.detach().clone(),
                gradient,
                zero,
                zero,
                config=adam_config,
                update_index=1,
            )
            parameter.data.copy_(updated)

    expected = dict(reference.named_parameters())
    for name, parameter in model.named_parameters():
        assert torch.allclose(parameter, expected[name], atol=1e-6, rtol=1e-6), name


# ---------------------------------------------------------------------------
# Truncation boundary
# ---------------------------------------------------------------------------


def test_carry_values_are_preserved_across_the_truncation_boundary(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    real_detach = lp01_module.detach_carry
    boundaries: list[tuple[dict[str, torch.Tensor], dict[str, bool], dict[str, bool]]] = []

    def spy(carry: dict[str, torch.Tensor]) -> dict[str, torch.Tensor]:
        kept = {name: value.detach().clone() for name, value in carry.items()}
        history = {name: value.requires_grad for name, value in carry.items()}
        detached = real_detach(carry)
        boundaries.append((kept, history, {n: v.requires_grad for n, v in detached.items()}))
        for name, value in detached.items():
            assert torch.equal(value, kept[name]), name
        return detached

    monkeypatch.setattr(lp01_module, "detach_carry", spy)

    procedure = _procedure(_model(), TemLP01Config(window=2))
    record = procedure.process_window([_lane(3)], training=True)

    assert record["commits"] == 2
    assert len(boundaries) == 2
    kept, carried_history, detached_history = boundaries[0]
    # Within-window derivatives reach the carry and end exactly at the boundary.
    assert any(carried_history.values())
    assert not any(detached_history.values())
    assert torch.count_nonzero(kept["generative_memory"]) > 0


# ---------------------------------------------------------------------------
# Construction
# ---------------------------------------------------------------------------


def test_builtin_tem_lp01_requires_a_finite_budget() -> None:
    with pytest.raises(TemLP01Error):
        builtin_tem_lp01(_model())

    procedure = builtin_tem_lp01(_model(), budgets=HardBudgets(max_optimizer_updates=2))
    assert isinstance(procedure, TemLP01)
    assert procedure.state.source_window == 0
    assert procedure.state.optimizer_updates == 0


def test_window_must_match_the_objective_consolidation_window() -> None:
    model = _model(consolidation_window=4)
    with pytest.raises(TemLP01Error):
        _procedure(model, TemLP01Config(window=3))


# ---------------------------------------------------------------------------
# Hard budgets: no ineffective pass-only bound
# ---------------------------------------------------------------------------


def test_lp01_rejects_a_dataset_pass_budget_without_a_traversal_boundary() -> None:
    # A pass-only ledger would never fire, leaving the run unbounded.
    with pytest.raises(TemLP01Error, match="traversal boundary"):
        _procedure(_model(), TemLP01Config(window=2), budgets=HardBudgets(max_dataset_passes=2))
    with pytest.raises(TemLP01Error, match="traversal boundary"):
        _procedure(
            _model(),
            TemLP01Config(window=2),
            budgets=HardBudgets(max_dataset_passes=2, max_optimizer_updates=4),
        )


# ---------------------------------------------------------------------------
# Required gradient paths
# ---------------------------------------------------------------------------


def test_required_gradient_paths_default_to_every_signalled_model_parameter() -> None:
    procedure = _procedure(_model())
    required = set(procedure.required_gradients)

    assert {"decoder.output.weight", "decoder.input.weight", "action_projection"} <= required
    assert {"sensory.gamma_logit", "sensory.beta_logit"} <= required
    # Parameters that enter only through the detached initial state, and the
    # deterministic path's unused uncertainty networks, are not required paths.
    assert "prior_mean" not in required
    assert "prior_log_scale" not in required
    assert not any(name.startswith("generative_uncertainty_networks.") for name in required)


def test_a_disconnected_required_gradient_path_is_a_contract_violation() -> None:
    model = _model()
    before = {name: parameter.detach().clone() for name, parameter in model.named_parameters()}
    procedure = _procedure(model, required_gradients=("prior_log_scale",))

    with pytest.raises(TemLP01Error, match="required gradient path"):
        procedure.process_window([_lane(2)], training=True)

    assert procedure.state.optimizer_updates == 0
    assert procedure.state.optimizer.updates == 0
    assert procedure.ledger.failed == 1
    assert procedure.ledger.completed == 0
    for name, parameter in model.named_parameters():
        assert torch.equal(parameter, before[name]), name


def test_required_gradient_paths_must_name_model_parameters() -> None:
    with pytest.raises(TemLP01Error):
        _procedure(_model(), required_gradients=("not_a_parameter",))


def test_a_batch_without_gradients_does_not_advance_the_optimizer_counter(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    model = _model()
    before = {name: parameter.detach().clone() for name, parameter in model.named_parameters()}
    procedure = _procedure(model, required_gradients=())

    def detached_loss(*_args: object, **_kwargs: object) -> torch.Tensor:
        return torch.zeros((), requires_grad=True)

    monkeypatch.setattr(TemObjective, "window_loss", detached_loss)
    record = procedure.process_window([_lane(2)], training=True)

    assert record["batches"][0]["committed"] is False
    assert record["commits"] == 0
    assert procedure.state.optimizer_updates == 0
    assert procedure.state.optimizer.updates == 0
    for name, parameter in model.named_parameters():
        assert torch.equal(parameter, before[name]), name


# ---------------------------------------------------------------------------
# Continuation support
# ---------------------------------------------------------------------------


def test_counters_continue_across_successive_calls_within_one_instance() -> None:
    procedure = _procedure(_model(), TemLP01Config(window=2))

    first = procedure.process_window([_lane(2)], training=True)
    second = procedure.process_window([_lane(2, start=1)], training=True)

    assert first["source_window"] == 1
    assert second["source_window"] == 2
    assert second["optimizer_updates"] == 2
    assert second["batches"][0]["rate"] == tem_lp01_rate(1)


def test_load_state_dict_refuses_an_unsupported_faithful_continuation() -> None:
    procedure = _procedure(_model())
    with pytest.raises(TemLP01Error, match="continuation"):
        procedure.load_state_dict({"source_window": 1})


# ---------------------------------------------------------------------------
# Termination causes
# ---------------------------------------------------------------------------


def _stopper(*, patience: int = 1) -> EarlyStopping:
    return EarlyStopping(
        EarlyStoppingConfig(direction="min", assessment_interval=1, patience=patience)
    )


def test_a_run_within_budget_reports_no_termination() -> None:
    record = _procedure(_model(), TemLP01Config(window=2)).process_window([_lane(2)], training=True)
    assert record["termination"] is None
    assert record["termination_causes"] == {
        "contract_violation": False,
        "numerical_failure": False,
        "interrupted": False,
        "hard_bound_reached": False,
        "early_stopping_met": False,
    }


def test_termination_records_all_simultaneous_causes_and_interruption_wins() -> None:
    procedure = _procedure(
        _model(),
        TemLP01Config(window=2),
        budgets=HardBudgets(max_optimizer_updates=2),
        early_stopping=_stopper(),
    )
    procedure.process_window([_lane(2)], training=True, assessment=1.0)
    record = procedure.process_window(
        [_lane(2, start=1)], training=True, interrupted=True, assessment=2.0
    )

    assert record["termination_causes"] == {
        "contract_violation": False,
        "numerical_failure": False,
        "interrupted": True,
        "hard_bound_reached": True,
        "early_stopping_met": True,
    }
    assert record["termination"] is TerminationReason.INTERRUPTED


def test_termination_prefers_the_reached_hard_bound_over_early_stopping() -> None:
    procedure = _procedure(
        _model(),
        TemLP01Config(window=2),
        budgets=HardBudgets(max_optimizer_updates=2),
        early_stopping=_stopper(),
    )
    procedure.process_window([_lane(2)], training=True, assessment=1.0)
    record = procedure.process_window([_lane(2, start=1)], training=True, assessment=2.0)

    assert record["termination"] is TerminationReason.COMPLETED_WITHIN_BUDGET


def test_termination_reports_completed_by_early_stopping() -> None:
    procedure = _procedure(_model(), TemLP01Config(window=2), early_stopping=_stopper())
    procedure.process_window([_lane(2)], training=True, assessment=1.0)
    record = procedure.process_window([_lane(2, start=1)], training=True, assessment=2.0)

    assert record["termination_causes"]["early_stopping_met"] is True
    assert record["termination"] is TerminationReason.COMPLETED_BY_EARLY_STOPPING


def test_nonfinite_parameter_update_is_recorded_as_a_numerical_failure(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def nonfinite_law(
        parameter: torch.Tensor, *_args: object, **_kwargs: object
    ) -> tuple[torch.Tensor, torch.Tensor, torch.Tensor]:
        return (
            torch.full_like(parameter, float("nan")),
            torch.zeros_like(parameter),
            torch.zeros_like(parameter),
        )

    monkeypatch.setattr(lp01_module, "adam_tf1_update", nonfinite_law)
    procedure = _procedure(_model(), TemLP01Config(window=2))

    with pytest.raises(TemLP01Error):
        procedure.process_window([_lane(2)], training=True)

    assert procedure.state.optimizer_updates == 0
    assert procedure.state.termination is TerminationReason.FAILED
    assert procedure.state.termination_causes["numerical_failure"] is True


def test_inadmissible_next_operation_is_recorded_as_within_budget() -> None:
    """A nonzero but insufficient allowance stops the run with a recorded cause."""
    model = _model()
    procedure = builtin_tem_lp01(
        model,
        TemLP01Config(window=2, batch_size=1),
        budgets=HardBudgets(max_processed_examples=3),
    )
    # Five arrivals yield four transitions, i.e. windows (2, 2). The first window
    # consumes two examples, leaving one; the second needs two and is inadmissible.
    lane = [(0, 0), (1, 0), (2, 1), (3, 1), (0, 0)]
    record = procedure.process_window([lane], training=True)

    assert record["stopped"] is True
    assert record["termination"] is TerminationReason.COMPLETED_WITHIN_BUDGET
    assert record["termination_causes"]["hard_bound_reached"] is True
    assert record["limiting_condition"] == "max_processed_examples"
    # The refused window committed nothing; only the first window committed.
    assert procedure.state.optimizer_updates == 1
