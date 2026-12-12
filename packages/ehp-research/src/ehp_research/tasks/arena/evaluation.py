from __future__ import annotations

from collections.abc import Sequence

from ehp_sn import EvaluationResult, PredictionRecord

from .dataset import ArenaDataset


class ArenaEvaluator:
    def evaluate(
        self,
        *,
        predictions: Sequence[PredictionRecord],
        references: ArenaDataset,
    ) -> EvaluationResult:
        raise NotImplementedError(
            "arena evaluation semantics require the task's authoritative specification"
        )
