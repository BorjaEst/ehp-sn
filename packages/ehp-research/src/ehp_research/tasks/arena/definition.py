from __future__ import annotations

from dataclasses import dataclass

from ehp_sn import OBSERVATION_FIELD_V1, RASTER_TOPOLOGY_V1, ContractRef


@dataclass(frozen=True, slots=True, kw_only=True)
class ArenaTaskDefinition:
    specification: str = "arena/v1"
    required_contracts: tuple[ContractRef, ...] = (RASTER_TOPOLOGY_V1, OBSERVATION_FIELD_V1)
