from __future__ import annotations

import sys
from dataclasses import dataclass
from pathlib import Path

from ehp_research.tasks.arena import ArenaEpisodeGenerator, ArenaSettings
from ehp_sn import ArtifactRef, ArtifactRepository, load_configuration


@dataclass(frozen=True, slots=True, kw_only=True)
class ParentSelection:
    """Identify one record within a published artifact."""

    artifact: ArtifactRef
    record: str


@dataclass(frozen=True, slots=True, kw_only=True)
class ArenaCorpusConfiguration:
    """Workspace configuration for Arena corpus production."""

    name: str
    topology: ParentSelection
    observation_field: ParentSelection
    arena: ArenaSettings


def run(
    configuration_path: Path,
    *,
    repository: ArtifactRepository | None = None,
) -> ArtifactRef:
    if repository is None:
        repository = ArtifactRepository.from_environment()

    configuration = load_configuration(
        configuration_path,
        schema=ArenaCorpusConfiguration,
    )

    topology_artifact = repository.load(configuration.topology.artifact)
    observation_artifact = repository.load(configuration.observation_field.artifact)

    topology_record = topology_artifact.open_record(configuration.topology.record)
    observation_record = observation_artifact.open_record(configuration.observation_field.record)

    dataset = ArenaEpisodeGenerator().generate(
        topology=topology_record,
        observation_field=observation_record,
        settings=configuration.arena,
    )

    return repository.publish(dataset)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("usage: run.py <configuration.toml>")

    reference = run(Path(sys.argv[1]))

    print(f"corpus_ref={reference.artifact_id}")
