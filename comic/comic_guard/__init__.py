# -*- coding: utf-8 -*-
"""
comic_guard — Reusable 4-layer Character Consistency & Monitoring System
for local SDXL + ControlNet + IP-Adapter comic production.
"""

from __future__ import annotations

from typing import Any

from .character_bible_schema import (
    CharacterState,
    ConsistencyThresholds,
    compose_clip_safe_prompt,
    count_clip_tokens,
)
from .report_and_gate import (
    enforce_publication_gate,
    generate_consistency_outputs,
)

__all__ = [
    "CharacterState",
    "ConsistencyThresholds",
    "compose_clip_safe_prompt",
    "count_clip_tokens",
    "QuantitativeMonitor",
    "OllamaVLMJudge",
    "evaluate_composite_score",
    "generate_consistency_outputs",
    "enforce_publication_gate",
]


def __getattr__(name: str) -> Any:
    """Lazy-load GPU/torch monitor classes so pure-Python callers can import report_and_gate."""
    if name in ("OllamaVLMJudge", "QuantitativeMonitor", "evaluate_composite_score"):
        from . import consistency_monitor

        return getattr(consistency_monitor, name)
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
