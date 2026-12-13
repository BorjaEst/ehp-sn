from __future__ import annotations

from ehp_sn.contracts.identity import IdKind, ScientificId
from ehp_sn.task.episode import (
    BoundaryReason,
    Episode,
    EpisodicExperienceDataset,
    GenerationContext,
)


def _episode(observations: tuple, actions: tuple, positions: tuple | None = None) -> Episode:
    return Episode(
        id=ScientificId.create(IdKind.EPISODE),
        observations=observations,
        actions=actions,
        positions=positions,
        boundary_reason=BoundaryReason.COMPLETION,
    )


def test_episode_preserves_counts_targets_and_prediction_visibility() -> None:
    episode = _episode(("o0", "o1", "o2"), ("a0", "a1"), (0, 1, 0))
    assert episode.validate().ok
    assert episode.targets() == ("o1", "o2")
    history, action = episode.prediction_inputs(1)
    assert history == ("o0", "o1")
    assert action == "a1"
    assert "o2" not in history


def test_incomplete_experience_is_rejected() -> None:
    broken = _episode(("o0", "o1"), ("a0", "a1"))
    assert not broken.validate().ok


def test_prediction_step_outside_range_is_rejected() -> None:
    episode = _episode(("o0",), ())
    try:
        episode.prediction_inputs(0)
    except IndexError:
        pass
    else:  # pragma: no cover
        raise AssertionError("out-of-range prediction must be rejected")


def test_revisit_history_excludes_the_evaluated_transition() -> None:
    episode = _episode(("o0", "o1", "o2"), ("a0", "a1"), (0, 1, 0))
    seen_positions, seen_edges = episode.revisit_and_transition_history(1)
    assert seen_positions == frozenset({0, 1})
    assert seen_edges == frozenset({(0, 1)})


def test_dataset_rejects_duplicate_episode_identities() -> None:
    episode = _episode(("o0", "o1"), ("a0",), (0, 1))
    context = GenerationContext(
        task="test",
        domain_id=ScientificId.create(IdKind.POSITION_DOMAIN),
        vocabulary_id=ScientificId.create(IdKind.OBSERVATION_VOCABULARY),
        topology_id=ScientificId.create(IdKind.TOPOLOGY),
        field_id=ScientificId.create(IdKind.OBSERVATION_FIELD),
    )
    dataset = EpisodicExperienceDataset(
        id=ScientificId.create(IdKind.DATASET), episodes=(episode, episode), context=context
    )
    assert not dataset.validate().ok
