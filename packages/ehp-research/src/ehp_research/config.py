"""Explicit configuration resolution for reusable presets.

Experiments select presets explicitly; reads never implicitly acquire or
regenerate resources. ``tomllib`` parses TOML and does not write it.
"""

from __future__ import annotations

import tomllib
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any


class ConfigurationError(ValueError):
    """Raised when a configuration reference is missing, malformed or conflicting."""


def load_toml(path: str | Path) -> dict[str, Any]:
    source = Path(path)
    if not source.is_file():
        raise ConfigurationError(f"configuration preset does not exist: {source}")
    with source.open("rb") as handle:
        try:
            return tomllib.load(handle)
        except tomllib.TOMLDecodeError as exc:  # pragma: no cover - defensive
            raise ConfigurationError(f"invalid TOML in {source}: {exc}") from exc


def resolve_with_override(
    defaults: Mapping[str, Any],
    preset: Mapping[str, Any],
    override: Mapping[str, Any],
    *,
    peers: Sequence[Mapping[str, Any]] = (),
) -> dict[str, Any]:
    """Apply component defaults, then preset, then explicit overrides.

    ``peers`` supply additional selections at the override rank; two peers at the
    same rank must agree, otherwise no silent tie-breaker is applied. Ranks resolve
    in the declared defaults < preset < override precedence order.
    """
    selections = (override, *peers)
    conflicting = {
        key: (first[key], second[key])
        for index, first in enumerate(selections)
        for second in selections[index + 1 :]
        for key in first.keys() & second.keys()
        if first[key] != second[key]
    }
    if conflicting:
        raise ConfigurationError(f"same-rank conflicting values: {sorted(conflicting)}")
    resolved = dict(defaults)
    resolved.update(preset)
    for selection in selections:
        resolved.update(selection)
    return resolved
