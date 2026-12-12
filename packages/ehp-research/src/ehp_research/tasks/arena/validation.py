from __future__ import annotations

from ehp_sn import (
    ContractRef,
    ContractViolation,
    EpisodeRecord,
    EpisodeValidator,
    ObservationField,
    RasterTopology,
)

from .settings import WALK_PROTOCOLS, ArenaSettings

ARENA_V1 = ContractRef(name="arena", version=1)


class ArenaSettingsValidator:
    def validate(self, settings: ArenaSettings) -> None:
        if settings.episode_count < 1:
            raise ContractViolation(
                "an arena corpus must request at least one episode",
                contract=ARENA_V1,
                rule="arena.parameter.episode_count",
                subject="episode_count",
            )
        if settings.episode_length < 1:
            raise ContractViolation(
                "an arena episode must contain at least one observation",
                contract=ARENA_V1,
                rule="arena.parameter.episode_length",
                subject="episode_length",
            )
        if settings.walk_protocol not in WALK_PROTOCOLS:
            raise ContractViolation(
                "the walk protocol is not registered for arena generation",
                contract=ARENA_V1,
                rule="arena.parameter.walk_protocol",
                subject=settings.walk_protocol,
            )


class ArenaInputCompatibilityValidator:
    def validate(
        self,
        *,
        topology: RasterTopology,
        observation_field: ObservationField,
    ) -> None:
        if topology.domain.shape != observation_field.domain.shape:
            raise ContractViolation(
                "the observation field must share the topology shape",
                contract=ARENA_V1,
                rule="arena.compatibility.shape",
            )
        if topology.domain.coordinates != observation_field.domain.coordinates:
            raise ContractViolation(
                "the observation field must share the topology coordinate system",
                contract=ARENA_V1,
                rule="arena.compatibility.coordinates",
            )


class ArenaEpisodeValidator:
    def validate(
        self,
        *,
        episode: EpisodeRecord,
        topology: RasterTopology,
        observation_field: ObservationField,
    ) -> None:
        EpisodeValidator().validate(episode)
