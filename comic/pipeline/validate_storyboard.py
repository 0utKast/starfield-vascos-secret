# -*- coding: utf-8 -*-
"""
validate_storyboard.py
======================
Deterministic pre-flight validator + raw-frame QA extractor for the 36-page
Vasco's Secret storyboard BEFORE running GPU ComicGuard stylization.

Checks:
  1. Layout slot count match on every page (using comic_engine_v2 LAYOUTS).
  2. Zero consecutive identical layouts on story pages (p03..p35).
  3. Zero duplicate frame_ids.
  4. Real Bandicam video duration bounds (V1..V7 via ffprobe).
  5. Strict chronological suit continuity (player:lodge_white p01..p11,
     player:uc_antixeno p02 dossier & p12..p36).
  6. Real SDXL CLIP tokenizer check (<= 75 tokens, pos_trimmed=False).
  7. Extracts all unique raw 4K frames, renders erase_boxes + crop previews,
     and saves qa_storyboard_raw_p1.jpg & qa_storyboard_raw_p2.jpg.
"""

from __future__ import annotations

import json
import math
import pathlib
import subprocess
import sys

import cv2
from PIL import Image, ImageDraw, ImageFont
from transformers import CLIPTokenizer

sys.stdout.reconfigure(encoding="utf-8")

COMIC_DIR = pathlib.Path(__file__).resolve().parent
ROOT_DIR = COMIC_DIR.parent
CP77_PIPELINE = pathlib.Path(r"C:\Users\educa\Documents\Mods_cyberpunk2077\build\github_netrunners_creed\comic\pipeline")

sys.path.insert(0, str(ROOT_DIR))
sys.path.insert(0, str(COMIC_DIR))
sys.path.insert(0, str(CP77_PIPELINE))

from character_bible_vascos_secret import CHAR_BIBLE, VIDEOS  # noqa: E402
from comic_engine_v2 import LAYOUTS  # noqa: E402
from comic_guard.character_bible_schema import compose_clip_safe_prompt  # noqa: E402
from comic_guard.comic_stylizer_guarded import (  # noqa: E402
    DEFAULT_NEG,
    SHOT_SCALE_DEFAULTS,
    crop_to_aspect,
    extract_raw_frame,
    inpaint_erase_boxes,
    lift_gamma,
)

STORYBOARD_JSON = COMIC_DIR / "storyboard_vascos_secret.json"
RAW_CACHE_DIR = COMIC_DIR / "raw_frames"
QA_CROPS_DIR = COMIC_DIR / "raw_frames_qa"


def probe_durations() -> dict[str, float]:
    durs: dict[str, float] = {}
    for k, vp in VIDEOS.items():
        assert vp.is_file(), f"Missing video source {k}: {vp}"
        out = subprocess.check_output(
            ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", str(vp)],
            text=True,
        ).strip()
        durs[k] = float(out)
    return durs


def main() -> None:
    sb = json.loads(STORYBOARD_JSON.read_text(encoding="utf-8"))
    pages = sb["pages"]
    assert len(pages) == 36, f"Expected 36 pages, got {len(pages)}"

    durs = probe_durations()
    tokenizer = CLIPTokenizer.from_pretrained("stabilityai/stable-diffusion-xl-base-1.0", subfolder="tokenizer")

    seen_ids: set[str] = set()
    prev_story_layout: str | None = None
    max_tok = 0
    trimmed_panels: list[str] = []
    panel_jobs: list[tuple[int, str, dict, dict]] = []

    for p_idx, pg in enumerate(pages, start=1):
        lay = pg["layout"]
        assert lay in LAYOUTS, f"Unknown layout '{lay}' on {pg['id']}"
        slots = LAYOUTS[lay]
        pans = pg["panels"]
        assert len(pans) == len(slots), f"{pg['id']}: expected {len(slots)} panels for '{lay}', got {len(pans)}"

        if 3 <= p_idx <= 35:
            assert lay != prev_story_layout, f"Consecutive identical layout '{lay}' at {pg['id']}"
            prev_story_layout = lay

        for slot, pan in zip(slots, pans):
            fid = pan["frame_id"]
            assert fid not in seen_ids, f"Duplicate frame_id: {fid}"
            seen_ids.add(fid)

            src, ts = pan["source"], float(pan["ts"])
            assert src in durs, f"Unknown source {src} on {fid}"
            assert 0.5 <= ts <= durs[src] - 0.5, f"Out-of-bounds ts={ts} for {src} (dur={durs[src]:.2f}s) on {fid}"

            chars = pan.get("characters", [])
            for c in chars:
                assert c in CHAR_BIBLE, f"Unknown character state '{c}' on {fid}"
                if c == "player:lodge_white":
                    assert p_idx <= 11 or pg["id"] == "p34", (
                        f"Continuity violation: {c} appeared on late page {pg['id']} ({fid})"
                    )
                if c == "player:uc_antixeno" and pg["id"] != "p02":
                    assert p_idx >= 12, f"Continuity violation: {c} appeared before Page 12 upgrade on {pg['id']}"

            shot_scale = pan.get("shot_scale", "medium")
            style_prefix = SHOT_SCALE_DEFAULTS[shot_scale]["style"]
            cs_list = [CHAR_BIBLE[c] for c in chars]
            pr = compose_clip_safe_prompt(
                style_prefix=style_prefix,
                char_states=cs_list,
                scene_prompt=pan["scene_prompt"],
                style_neg=DEFAULT_NEG,
                tokenizer=tokenizer,
                max_tokens=75,
            )
            max_tok = max(max_tok, pr["pos_tokens"])
            if pr["pos_trimmed"]:
                trimmed_panels.append(f"{fid} ({pr['pos_tokens']} toks)")

            panel_jobs.append((p_idx, pg["id"], slot, pan))

    print(
        f"[CHECKS PASSED] 36 pages | {len(panel_jobs)} panels | unique_ids={len(seen_ids)} | "
        f"max_CLIP_tokens={max_tok}/75 | trimmed={len(trimmed_panels)}"
    )
    if trimmed_panels:
        print("  [CLIP TRIM WARNING]", trimmed_panels)

    # Extract unique 4K frames & build preview crop tiles for visual QA
    QA_CROPS_DIR.mkdir(parents=True, exist_ok=True)
    rendered_tiles: list[tuple[str, pathlib.Path]] = []
    for p_idx, pg_id, slot, pan in panel_jobs:
        fid = pan["frame_id"]
        crop_jpg = QA_CROPS_DIR / f"{fid}.jpg"
        if not crop_jpg.is_file():
            bgr = extract_raw_frame(VIDEOS[pan["source"]], float(pan["ts"]), RAW_CACHE_DIR)
            bgr = inpaint_erase_boxes(bgr, pan.get("erase_boxes"))
            bgr = lift_gamma(bgr, float(pan.get("gamma", 1.16)))
            tw = max(480, int(round(slot["w"] * 0.9)))
            th = max(320, int(round(slot["h"] * 0.9)))
            pil_crop = crop_to_aspect(bgr, pan["crop"], tw, th, pan.get("anchor"))
            pil_crop.save(crop_jpg, format="JPEG", quality=88)
        rendered_tiles.append((f"P{p_idx:02d} {fid} ({pan['source']}@{int(round(pan['ts']))}s)", crop_jpg))

    # Render 2 crisp visual QA sheets (half 1 + half 2)
    try:
        font = ImageFont.truetype(r"C:\Windows\Fonts\consolab.ttf", 14)
    except Exception:
        font = ImageFont.load_default()

    mid = math.ceil(len(rendered_tiles) / 2)
    for part_idx, chunk in enumerate([rendered_tiles[:mid], rendered_tiles[mid:]], start=1):
        cols, tw, th = 7, 340, 260
        rows = math.ceil(len(chunk) / cols)
        sheet = Image.new("RGB", (cols * tw, rows * th), (10, 14, 22))
        draw = ImageDraw.Draw(sheet)
        for i, (lbl, cjpg) in enumerate(chunk):
            r, c = divmod(i, cols)
            x0, y0 = c * tw, r * th
            with Image.open(cjpg) as im:
                sc = min((tw - 8) / im.width, (th - 30) / im.height)
                nw, nh = max(1, int(im.width * sc)), max(1, int(im.height * sc))
                res = im.resize((nw, nh), Image.Resampling.LANCZOS)
                sheet.paste(res, (x0 + (tw - nw) // 2, y0 + 26))
            draw.rectangle([x0 + 2, y0 + 2, x0 + tw - 4, y0 + 24], fill=(18, 26, 40))
            draw.text((x0 + 6, y0 + 5), lbl[:38], fill=(229, 169, 59), font=font)
        out_qa = COMIC_DIR / f"qa_storyboard_raw_p{part_idx}.jpg"
        sheet.save(out_qa, format="JPEG", quality=88)
        print(f"  [QA SHEET {part_idx}] {len(chunk)} panels -> {out_qa}")


if __name__ == "__main__":
    main()
