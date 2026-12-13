from __future__ import annotations

import pytest

from ehp_sn.contracts.identity import CategoryRef, IdKind, PositionRef, ScientificId


def test_identity_round_trips_through_urn() -> None:
    identifier = ScientificId.create(IdKind.TOPOLOGY)
    assert ScientificId.parse(str(identifier)) == identifier


def test_equal_raw_identifiers_in_different_kinds_are_distinct() -> None:
    value = ScientificId.create(IdKind.POSITION_DOMAIN)
    same_uuid_other_kind = ScientificId(IdKind.OBSERVATION_VOCABULARY, value.value)
    assert value != same_uuid_other_kind


def test_parse_rejects_foreign_urn_and_unknown_kind() -> None:
    with pytest.raises(ValueError):
        ScientificId.parse("urn:example:topology:123")
    with pytest.raises(ValueError):
        ScientificId.parse("urn:ehp:not-a-kind:00000000-0000-0000-0000-000000000000")


def test_position_and_category_references_require_matching_identity_scope() -> None:
    domain = ScientificId.create(IdKind.POSITION_DOMAIN)
    vocabulary = ScientificId.create(IdKind.OBSERVATION_VOCABULARY)
    reference = PositionRef(domain, (0, 0))
    assert reference.position == (0, 0)
    with pytest.raises(ValueError):
        PositionRef(vocabulary, (0, 0))
    category = CategoryRef(vocabulary, "water")
    assert category.category == "water"
    with pytest.raises(ValueError):
        CategoryRef(domain, "water")
