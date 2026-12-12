from __future__ import annotations

from dataclasses import dataclass

WALK_PROTOCOLS = frozenset({"uniform-valid-action/v1"})


@dataclass(frozen=True, slots=True, kw_only=True)
class ArenaSettings:
    episode_count: int
    episode_length: int
    walk_protocol: str
    seed: int
