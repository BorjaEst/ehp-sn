from __future__ import annotations

from ehp_sn import EpisodeRecord, ObservationField, RasterTopology

from .dataset import ArenaDataset
from .settings import ArenaSettings
from .validation import (
    ArenaEpisodeValidator,
    ArenaInputCompatibilityValidator,
    ArenaSettingsValidator,
)


class ArenaEpisodeGenerator:
    def generate(
        self,
        *,
        topology: RasterTopology,
        observation_field: ObservationField,
        settings: ArenaSettings,
    ) -> ArenaDataset:
        ArenaSettingsValidator().validate(settings)
        ArenaInputCompatibilityValidator().validate(
            topology=topology,
            observation_field=observation_field,
        )

        dataset = ArenaDataset(
            records=self._episodes(
                topology=topology,
                observation_field=observation_field,
                settings=settings,
            ),
            metadata={
                "walk_protocol": settings.walk_protocol,
                "seed": settings.seed,
            },
        )

        validator = ArenaEpisodeValidator()
        for episode in dataset:
            validator.validate(
                episode=episode,
                topology=topology,
                observation_field=observation_field,
            )

        return dataset

    def _episodes(
        self,
        *,
        topology: RasterTopology,
        observation_field: ObservationField,
        settings: ArenaSettings,
    ) -> dict[str, EpisodeRecord]:
        raise NotImplementedError(
            "arena walk generation requires RasterTopology movement operations "
            "(movement_valid/next_state) that ehp_sn does not provide yet"
        )
