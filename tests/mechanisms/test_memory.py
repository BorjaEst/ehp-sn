from __future__ import annotations

import torch

from ehp_sn.mechanisms.memory.associative import (
    attractor_retrieval,
    oriented_update,
    preservation_check,
)
from ehp_sn.mechanisms.memory.experience_bank import (
    PairedBank,
    admit,
    is_duplicate,
    joint_cue_correction,
    position_key_read,
)


def test_empty_and_single_entry_reads() -> None:
    bank = PairedBank(positional_dim=2, vocabulary_size=3)
    projection = torch.eye(2)
    empty = position_key_read(
        torch.tensor([1.0, 0.0]), bank, projection, normalization_epsilon=1e-5
    )
    assert torch.allclose(empty, torch.zeros(3))
    admit(
        bank,
        torch.tensor([1.0, 0.0]),
        torch.tensor([0.0, 1.0, 0.0]),
        "b",
        threshold=0.9,
        cosine_epsilon=1e-8,
    )
    single = position_key_read(
        torch.tensor([1.0, 0.0]), bank, projection, normalization_epsilon=1e-5
    )
    assert torch.allclose(single, torch.tensor([0.0, 1.0, 0.0]))


def test_admission_suppresses_duplicate_conjunction_not_distinct_category() -> None:
    bank = PairedBank(positional_dim=2, vocabulary_size=3)
    position = torch.tensor([1.0, 0.0])
    sensory = torch.tensor([1.0, 0.0, 0.0])
    assert admit(bank, position, sensory, "a", threshold=1.0, cosine_epsilon=1e-8)
    assert not admit(bank, position, sensory, "a", threshold=1.0, cosine_epsilon=1e-8)
    assert is_duplicate(bank, position, "a", threshold=1.0, cosine_epsilon=1e-8)
    assert not is_duplicate(bank, position, "b", threshold=1.0, cosine_epsilon=1e-8)
    assert len(bank) == 1


def test_zero_vector_similarity_is_zero() -> None:
    bank = PairedBank(positional_dim=2, vocabulary_size=1)
    bank.append(torch.zeros(2), torch.ones(1), "a")
    assert not is_duplicate(bank, torch.zeros(2), "a", threshold=0.1, cosine_epsilon=1e-8)


def test_joint_cue_correction_bypasses_empty_bank_and_retrieves_single_entry() -> None:
    bank = PairedBank(positional_dim=2, vocabulary_size=2)
    projection = torch.eye(2)
    gate = torch.nn.Linear(4, 2)
    predicted = torch.tensor([0.0, 0.0])
    corrected, landmark = joint_cue_correction(
        predicted, torch.tensor([1.0, 0.0]), bank, projection, gate, normalization_epsilon=1e-5
    )
    assert landmark is None and torch.allclose(corrected, predicted)
    bank.append(torch.tensor([1.0, 1.0]), torch.tensor([1.0, 0.0]), "a")
    corrected, landmark = joint_cue_correction(
        predicted, torch.tensor([1.0, 0.0]), bank, projection, gate, normalization_epsilon=1e-5
    )
    assert landmark is not None
    assert torch.allclose(landmark, torch.tensor([1.0, 1.0]))


def test_oriented_update_preservation_and_erasure() -> None:
    previous = torch.ones(2, 2)
    mask = torch.ones(2, 2, dtype=torch.bool)
    preserved = oriented_update(
        torch.tensor([1.0, 0.0]),
        torch.tensor([0.0, 1.0]),
        previous,
        retention=1.0,
        remembering=0.0,
        connectivity_mask=mask,
    )
    assert torch.allclose(preserved, previous)
    erased = oriented_update(
        torch.tensor([1.0, 0.0]),
        torch.tensor([0.0, 1.0]),
        previous,
        retention=0.0,
        remembering=0.0,
        connectivity_mask=mask,
    )
    assert torch.allclose(erased, torch.zeros(2, 2))


def test_oriented_update_mask_and_clipping() -> None:
    previous = torch.zeros(2, 2)
    mask = torch.tensor([[True, False], [False, True]])
    updated = oriented_update(
        torch.tensor([1.0, 1.0]),
        torch.tensor([0.0, 0.0]),
        previous,
        retention=1.0,
        remembering=5.0,
        connectivity_mask=mask,
        clip_bounds=(-1.0, 1.0),
    )
    assert updated[0, 1] == 0
    assert torch.all(updated <= 1.0)


def test_preservation_check_rejects_content_changing_operations() -> None:
    assert preservation_check(1.0, 0.0)
    assert not preservation_check(1.0, 0.0, clip_bounds=(-1.0, 1.0))
    assert not preservation_check(1.0, 0.0, mask_changes_content=True)
    assert not preservation_check(0.5, 0.0)
    assert not preservation_check(1.0, 0.1)


def test_attractor_retrieval_matches_simultaneous_single_stream_arithmetic() -> None:
    cue = torch.tensor([0.5])
    memory = {(0, 0): torch.eye(1)}
    result = attractor_retrieval([cue], memory, [frozenset({0})], retention=0.5, schedule=[2])[0]
    first = torch.nn.functional.leaky_relu(torch.clamp(cue, -1, 1), negative_slope=0.01)
    second = torch.nn.functional.leaky_relu(
        torch.clamp(0.5 * first + first, -1, 1), negative_slope=0.01
    )
    third = torch.nn.functional.leaky_relu(
        torch.clamp(0.5 * second + second, -1, 1), negative_slope=0.01
    )
    assert torch.allclose(result, third)
