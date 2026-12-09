# -*- coding: utf-8 -*-
"""
character_bible_schema.py
=========================
Multi-state Character Bible definitions and strict SDXL CLIP <= 77 token
prompt composition so character identity locks are NEVER truncated.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any


@dataclass(frozen=True)
class ConsistencyThresholds:
    """Per-character quality thresholds for Layer 2 (DINO/OpenCV) & Layer 3 (VLM)."""

    min_dino_canon: float = 0.40
    min_dino_raw: float = 0.40
    min_ssim: float = 0.38
    min_canny_iou: float = 0.20
    min_color_corr: float = 0.42
    min_sharpness: float = 40.0
    min_vlm_score: float = 7.0
    max_hud_risk: float = 0.55

    def to_dict(self) -> dict[str, float]:
        return asdict(self)


@dataclass
class CharacterState:
    """Canonical visual specification for one character in one wardrobe/helmet state."""

    character_id: str
    state_id: str
    display_name: str
    role_desc: str
    pos_lock: str
    neg_lock: str
    sheet_path: Path | None = None
    raw_ref_path: Path | None = None
    extra_sheet_paths: dict[str, Path] = field(default_factory=dict)
    accent_hex: str = "#e5a93b"
    thresholds: ConsistencyThresholds = field(default_factory=ConsistencyThresholds)

    @property
    def full_key(self) -> str:
        return f"{self.character_id}:{self.state_id}"

    @property
    def file_slug(self) -> str:
        return f"{self.character_id}_{self.state_id}".replace(":", "_")

    def all_sheet_paths(self) -> list[Path]:
        seen: list[Path] = []
        for p in [self.sheet_path, *self.extra_sheet_paths.values()]:
            if p is not None and Path(p).is_file() and Path(p) not in seen:
                seen.append(Path(p))
        return seen

    def sheet_for_scale(self, shot_scale: str) -> Path | None:
        cand = self.extra_sheet_paths.get(shot_scale)
        if cand is not None and Path(cand).is_file():
            return Path(cand)
        return self.sheet_path

    def to_summary_dict(self) -> dict[str, Any]:
        return {
            "full_key": self.full_key,
            "character_id": self.character_id,
            "state_id": self.state_id,
            "display_name": self.display_name,
            "role_desc": self.role_desc,
            "pos_lock": self.pos_lock,
            "neg_lock": self.neg_lock,
            "sheet_path": str(self.sheet_path) if self.sheet_path else None,
            "raw_ref_path": str(self.raw_ref_path) if self.raw_ref_path else None,
            "extra_sheet_paths": {k: str(v) for k, v in self.extra_sheet_paths.items()},
            "accent_hex": self.accent_hex,
            "thresholds": self.thresholds.to_dict(),
        }


def count_clip_tokens(text: str, tokenizer: Any = None) -> int:
    """Return exact SDXL CLIP token count (including BOS/EOS) or safe estimate."""
    if tokenizer is not None:
        encoded = tokenizer(
            text,
            truncation=False,
            return_length=True,
        )
        input_ids = encoded["input_ids"]
        return len(input_ids[0]) if isinstance(input_ids[0], list) else len(input_ids)
    # Approximate fallback when running outside diffusers GPU pipeline
    words = [w for w in text.replace(",", " , ").split() if w]
    return int(round(len(words) * 1.18)) + 2


def _trim_scene_to_fit(
    prefix_text: str,
    scene_text: str,
    tokenizer: Any,
    max_tokens: int = 75,
) -> tuple[str, int, bool]:
    """Trim trailing words from scene_text ONLY, preserving prefix_text intact."""
    clean_scene = scene_text.strip(" ,.")
    candidate = f"{prefix_text}, {clean_scene}" if clean_scene else prefix_text
    toks = count_clip_tokens(candidate, tokenizer)
    if toks <= max_tokens:
        return candidate, toks, False

    words = clean_scene.split()
    while len(words) > 0:
        words.pop()
        partial = " ".join(words).rstrip(" ,.")
        candidate = f"{prefix_text}, {partial}" if partial else prefix_text
        toks = count_clip_tokens(candidate, tokenizer)
        if toks <= max_tokens:
            return candidate, toks, True

    return prefix_text, count_clip_tokens(prefix_text, tokenizer), True


def compose_clip_safe_prompt(
    style_prefix: str,
    char_states: list[CharacterState],
    scene_prompt: str,
    style_neg: str,
    tokenizer: Any = None,
    max_tokens: int = 75,
) -> dict[str, Any]:
    """
    Build CLIP-safe positive and negative prompts in strict priority order:
      [style_prefix] + [character identity locks] + [scene_prompt]
    Trims trailing scene words if over max_tokens (default 75 -> fits 77 CLIP cap).
    """
    id_locks = [cs.pos_lock.strip(" ,.") for cs in char_states if cs.pos_lock.strip()]
    neg_locks = [cs.neg_lock.strip(" ,.") for cs in char_states if cs.neg_lock.strip()]

    core_parts = [style_prefix.strip(" ,.")] + id_locks
    core_prefix = ", ".join(p for p in core_parts if p)

    pos_prompt, pos_tokens, pos_trimmed = _trim_scene_to_fit(
        core_prefix, scene_prompt, tokenizer=tokenizer, max_tokens=max_tokens
    )

    neg_core = ", ".join([style_neg.strip(" ,.")] + neg_locks)
    neg_tokens = count_clip_tokens(neg_core, tokenizer)
    neg_trimmed = False
    if neg_tokens > max_tokens:
        # Preserve character negative locks first by shortening trailing style negatives if needed
        neg_id_part = ", ".join(neg_locks)
        if neg_id_part and count_clip_tokens(neg_id_part, tokenizer) <= max_tokens - 10:
            neg_core, neg_tokens, neg_trimmed = _trim_scene_to_fit(
                neg_id_part, style_neg, tokenizer=tokenizer, max_tokens=max_tokens
            )
        else:
            words = neg_core.split()
            while words and count_clip_tokens(" ".join(words), tokenizer) > max_tokens:
                words.pop()
            neg_core = " ".join(words).rstrip(" ,.")
            neg_tokens = count_clip_tokens(neg_core, tokenizer)
            neg_trimmed = True

    return {
        "pos": pos_prompt,
        "neg": neg_core,
        "pos_tokens": pos_tokens,
        "neg_tokens": neg_tokens,
        "pos_trimmed": pos_trimmed,
        "neg_trimmed": neg_trimmed,
    }
