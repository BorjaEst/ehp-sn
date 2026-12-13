from __future__ import annotations

from ehp_sn.contracts.correspondence import (
    Multiplicity,
    PositionCorrespondence,
    compose,
    shared_domain_correspondence,
)
from ehp_sn.contracts.identity import IdKind, ScientificId


def _domain_id() -> ScientificId:
    return ScientificId.create(IdKind.POSITION_DOMAIN)


def test_shared_domain_correspondence_is_one_to_one_over_declared_positions() -> None:
    domain = _domain_id()
    correspondence = shared_domain_correspondence(
        ScientificId.create(IdKind.CORRESPONDENCE), domain, frozenset({(0, 0), (1, 0)})
    )
    assert correspondence.validate().ok
    assert correspondence.targets((0, 0)) == frozenset({(0, 0)})


def test_one_to_one_multiplicity_violation_is_invalid() -> None:
    source, target = _domain_id(), _domain_id()
    broken = PositionCorrespondence(
        id=ScientificId.create(IdKind.CORRESPONDENCE),
        source_domain=source,
        target_domain=target,
        mapping={(0,): frozenset({1, 2})},
        coverage=frozenset({(0,)}),
        multiplicity=Multiplicity.ONE_TO_ONE,
        preserved_meaning="shared position identity",
    )
    assert not broken.validate().ok


def test_composition_excludes_unmapped_intermediate_members() -> None:
    first_domain, middle_domain, final_domain = _domain_id(), _domain_id(), _domain_id()
    first = PositionCorrespondence(
        id=ScientificId.create(IdKind.CORRESPONDENCE),
        source_domain=first_domain,
        target_domain=middle_domain,
        mapping={"a": frozenset({"m"}), "b": frozenset({"n"})},
        coverage=frozenset({"a", "b"}),
        preserved_meaning="position identity",
    )
    second = PositionCorrespondence(
        id=ScientificId.create(IdKind.CORRESPONDENCE),
        source_domain=middle_domain,
        target_domain=final_domain,
        mapping={"m": frozenset({"z"})},
        coverage=frozenset({"m"}),
        preserved_meaning="position identity",
    )
    composed = compose(first, second, id=ScientificId.create(IdKind.CORRESPONDENCE))
    assert composed.coverage == frozenset({"a"})
    assert composed.targets("a") == frozenset({"z"})
    assert composed.targets("b") == frozenset()


def test_composition_rejects_mismatched_intermediate_domain() -> None:
    first = shared_domain_correspondence(
        ScientificId.create(IdKind.CORRESPONDENCE), _domain_id(), frozenset({"a"})
    )
    second = shared_domain_correspondence(
        ScientificId.create(IdKind.CORRESPONDENCE), _domain_id(), frozenset({"a"})
    )
    try:
        compose(first, second, id=ScientificId.create(IdKind.CORRESPONDENCE))
    except ValueError:
        pass
    else:  # pragma: no cover
        raise AssertionError("mismatched intermediate domain must be rejected")
