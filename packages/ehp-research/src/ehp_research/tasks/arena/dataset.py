from __future__ import annotations

from collections.abc import Iterator, Mapping
from dataclasses import dataclass, field

from ehp_sn import ContractViolation, EpisodeRecord

from .validation import ARENA_V1


@dataclass(frozen=True, slots=True, kw_only=True)
class ArenaDataset:
    records: Mapping[str, EpisodeRecord]
    metadata: Mapping[str, object] = field(default_factory=dict)

    @property
    def record_ids(self) -> tuple[str, ...]:
        return tuple(self.records)

    def open_record(self, record_id: str) -> EpisodeRecord:
        try:
            return self.records[record_id]
        except KeyError:
            raise ContractViolation(
                "the dataset does not declare the requested record",
                contract=ARENA_V1,
                rule="arena.dataset.record.unknown",
                subject=record_id,
            ) from None

    def __len__(self) -> int:
        return len(self.records)

    def __getitem__(self, index: int) -> EpisodeRecord:
        return tuple(self.records.values())[index]

    def __iter__(self) -> Iterator[EpisodeRecord]:
        return iter(self.records.values())
