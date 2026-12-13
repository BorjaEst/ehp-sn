"""End-to-end composition of the shipped configuration presets.

Derived from ``foundations.config`` (explicit preset selection and recorded
effective settings), the Arena task contract (canonical ``N`` movements / ``N+1``
observations) and the reproducibility obligation (deterministic replay from a
recorded seed). These checks exercise the real files under ``config/`` rather
than synthetic mappings.
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pytest

from ehp_research.config import load_toml, resolve_with_override
from ehp_research.substrates.flatworld import FlatWorldConfig, build_flatworld
from ehp_research.substrates.obsfield import ObsFieldConfig, build_observation_field
from ehp_research.tasks.arena import ArenaConfig, ArenaRandomness, build_arena_experience

REPO_ROOT = Path(__file__).resolve().parents[2]
FLATWORLD_PRESET = REPO_ROOT / "config/substrates/flatworld/grid4-10x10.toml"
OBSFIELD_PRESET = REPO_ROOT / "config/substrates/obsfield/uniform-k4.toml"
ARENA_PRESET = REPO_ROOT / "config/tasks/arena/random-walk.toml"


def _arena_config(override: dict[str, object] | None = None) -> ArenaConfig:
    values = resolve_with_override(
        {"episodes": 1, "movement_budget": 1},
        load_toml(ARENA_PRESET),
        override or {},
    )
    return ArenaConfig.from_mapping(values)


def _compose(seed_field: int, seed_arena: int, arena_override: dict[str, object] | None = None):
    world = build_flatworld(FlatWorldConfig.from_mapping(load_toml(FLATWORLD_PRESET)))
    field = build_observation_field(
        world.domain,
        ObsFieldConfig.from_mapping(load_toml(OBSFIELD_PRESET)),
        np.random.default_rng(seed_field),
    )
    arena = _arena_config(arena_override)
    return build_arena_experience(
        world.domain,
        field.vocabulary,
        world.topology,
        field.field,
        arena,
        np.random.default_rng(seed_arena),
        randomness=ArenaRandomness(generator="numpy.random.Generator", seed=seed_arena, stream=0),
    )


def test_shipped_presets_compose_and_conform() -> None:
    result = _compose(seed_field=0, seed_arena=1)
    assert len(result.dataset.episodes) == 1
    # The dataset and evaluation specification must independently conform.
    assert result.dataset.validate().ok
    assert result.evaluation.validate().ok
    # Evaluation-only truth stays hidden from the model access pathway.
    assert result.evaluation.access_scope != "model"


def test_episode_preserves_movements_and_observation_counts() -> None:
    result = _compose(seed_field=0, seed_arena=1)
    episode = result.dataset.episodes[0]
    movements = len(episode.actions)
    assert len(episode.observations) == movements + 1
    assert len(episode.positions) == movements + 1
    # The configured budget of six movements is realised under a non-blocked walk.
    assert movements == 6


def test_recorded_seed_reproduces_identical_experience() -> None:
    first = _compose(seed_field=0, seed_arena=1)
    replay = _compose(seed_field=0, seed_arena=1)
    assert first.dataset.episodes[0].positions == replay.dataset.episodes[0].positions
    assert first.dataset.episodes[0].observations == replay.dataset.episodes[0].observations
    assert first.dataset.episodes[0].actions == replay.dataset.episodes[0].actions


def test_investigation_override_governs_the_composed_arena_budget() -> None:
    result = _compose(seed_field=0, seed_arena=1, arena_override={"movement_budget": 3})
    episode = result.dataset.episodes[0]
    assert len(episode.actions) == 3
    assert len(episode.observations) == 4
    assert result.dataset.context.effective_settings["movement_budget"] == 3


@pytest.mark.parametrize("seed_arena", [1, 2, 3])
def test_experience_uses_only_permitted_movements_and_field_observations(
    seed_arena: int,
) -> None:
    result = _compose(seed_field=0, seed_arena=seed_arena)
    world = build_flatworld(FlatWorldConfig.from_mapping(load_toml(FLATWORLD_PRESET)))
    field = build_observation_field(
        world.domain,
        ObsFieldConfig.from_mapping(load_toml(OBSFIELD_PRESET)),
        np.random.default_rng(0),
    )
    episode = result.dataset.episodes[0]
    assert episode.positions is not None
    for source, destination in zip(episode.positions, episode.positions[1:], strict=False):
        assert world.topology.permits(source, destination)
    for position, observation in zip(episode.positions, episode.observations, strict=True):
        assert position in world.domain.positions
        assert field.field.single_value(position) == observation
