# -*- coding: utf-8 -*-
"""
pilot_consistency_test.py
=========================
7-panel real calibration pilot for ComicGuard v1 using Starfield 4K Bandicam
recordings of Vasco's Secret (V1, V3, V6, V7).

Run using the local GPU comic venv:
  C:\\Users\\educa\\Documents\\Mods_cyberpunk2077\\tools\\comic_ai_venv\\Scripts\\python.exe comic_vascos_secret\\pilot_consistency_test.py
"""

from __future__ import annotations

import pathlib
import sys

sys.stdout.reconfigure(encoding="utf-8")

ROOT_DIR = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR))

from comic_guard.character_bible_schema import CharacterState, ConsistencyThresholds  # noqa: E402
from comic_guard.comic_stylizer_guarded import GuardedComicStylizer  # noqa: E402
from comic_guard.report_and_gate import enforce_publication_gate, generate_consistency_outputs  # noqa: E402

BANDICAM = pathlib.Path(r"C:\Users\educa\Documents\Bandicam")
VIDEOS = {
    "V1": BANDICAM / "Starfield 2026-12-08 10-19-47-309.mp4",
    "V3": BANDICAM / "Starfield 2026-12-08 12-36-30-397.mp4",
    "V6": BANDICAM / "Starfield 2026-12-08 13-54-45-218.mp4",
    "V7": BANDICAM / "Starfield 2026-12-08 14-15-09-030.mp4",
}

PILOT_OUT = pathlib.Path(__file__).resolve().parent / "pilot_out"

CHAR_BIBLE: dict[str, CharacterState] = {
    "vasco:default": CharacterState(
        character_id="vasco",
        state_id="default",
        display_name="Vasco (Model A)",
        role_desc="Constellation bipedal expedition robot",
        pos_lock=(
            "Constellation white and crimson bipedal Model A robot Vasco, "
            "rectangular optical sensor head, exposed mechanical joints"
        ),
        neg_lock="human face, anime girl, smooth white dome, purple armor, green robot",
        accent_hex="#e5a93b",
        thresholds=ConsistencyThresholds(
            min_dino_canon=0.40,
            min_dino_raw=0.48,
            min_ssim=0.38,
            min_color_corr=0.40,
            min_vlm_score=7.0,
        ),
    ),
    "player:uc_antixeno": CharacterState(
        character_id="player",
        state_id="uc_antixeno",
        display_name="Captain (UC AntiXeno Suit)",
        role_desc="Constellation pioneer in crimson-accented tactical spacesuit",
        pos_lock=(
            "space explorer wearing crimson helmet and dark charcoal red-striped tactical spacesuit, "
            "sealed visor, heavy plated armor"
        ),
        neg_lock="bare face, open hair, white spacesuit, golden cape, dress",
        accent_hex="#c8372d",
        thresholds=ConsistencyThresholds(
            min_dino_canon=0.40,
            min_dino_raw=0.48,
            min_ssim=0.38,
            min_color_corr=0.42,
            min_vlm_score=7.0,
        ),
    ),
    "gideon:viewport": CharacterState(
        character_id="gideon",
        state_id="viewport",
        display_name="Gideon Aker",
        role_desc="Recruited weapons & outpost specialist at The Viewport",
        pos_lock=(
            "clean-shaven young olive-skinned man short dark combed hair, "
            "blue-grey utility jacket over brown collar, determined eyes"
        ),
        neg_lock="beard, mustache, blonde hair, helmet, visor, red jacket",
        accent_hex="#28e3ff",
        thresholds=ConsistencyThresholds(
            min_dino_canon=0.40,
            min_dino_raw=0.48,
            min_ssim=0.38,
            min_color_corr=0.42,
            min_vlm_score=7.0,
        ),
    ),
}

SHEET_SPECS = [
    {
        "char_key": "vasco:default",
        "video_path": VIDEOS["V1"],
        "ts": 645.0,
        "crop": [0.40, 0.16, 0.72, 0.80],
        "erase_boxes": [[0.0, 0.76, 1.0, 1.0], [0.0, 0.0, 0.25, 0.25]],
        "gamma": 1.15,
        "seed": 420101,
        "scene_prompt": "standing on sunlit Jemison plains, clean graphic novel character sheet",
    },
    {
        "char_key": "player:uc_antixeno",
        "video_path": VIDEOS["V1"],
        "ts": 1512.0,
        "crop": [0.32, 0.22, 0.60, 0.88],
        "erase_boxes": [[0.0, 0.78, 1.0, 1.0]],
        "gamma": 1.12,
        "seed": 420102,
        "scene_prompt": "standing heroically on icy Kurtz moon, clean graphic novel character sheet",
    },
    {
        "char_key": "gideon:viewport",
        "video_path": VIDEOS["V6"],
        "ts": 619.0,
        "crop": [0.40, 0.12, 0.62, 0.58],
        "erase_boxes": [[0.0, 0.80, 1.0, 1.0]],
        "gamma": 1.20,
        "seed": 420103,
        "scene_prompt": "standing inside warm illuminated New Atlantis bar, comic portrait sheet",
    },
    {
        "char_key": "gideon:viewport",
        "scale_tag": "medium",
        "video_path": VIDEOS["V6"],
        "ts": 614.0,
        "crop": [0.45, 0.24, 0.60, 0.72],
        "erase_boxes": [[0.59, 0.22, 0.96, 0.30], [0.0, 0.82, 1.0, 1.0]],
        "gamma": 1.22,
        "seed": 420104,
        "scene_prompt": "seated on orange lounge sofa in warm glass New Atlantis Viewport bar",
    },
]

PILOT_PANELS = [
    {
        "panel_id": "P01_vasco_lodge",
        "label": "Act I — Vasco in The Lodge Library",
        "video_path": VIDEOS["V1"],
        "ts": 49.0,
        "crop": [0.34, 0.10, 0.74, 0.80],
        "erase_boxes": [[0.56, 0.18, 0.76, 0.28], [0.0, 0.80, 1.0, 1.0]],
        "char_box": [0.36, 0.18, 0.86, 0.92],
        "width": 1024,
        "height": 680,
        "anchor": [0.5, 0.35],
        "gamma": 1.26,
        "shot_scale": "medium",
        "characters": ["vasco:default"],
        "scene_prompt": "inside warm mahogany Constellation Lodge library, brass telescope background",
        "seed": 51001,
    },
    {
        "panel_id": "P02_vasco_jemison",
        "label": "Act I — Vasco beside Jemison Extractor",
        "video_path": VIDEOS["V1"],
        "ts": 628.0,
        "crop": [0.22, 0.10, 0.78, 0.78],
        "erase_boxes": [[0.0, 0.78, 1.0, 1.0]],
        "char_box": [0.30, 0.16, 0.78, 0.90],
        "width": 1024,
        "height": 680,
        "anchor": [0.5, 0.38],
        "gamma": 1.14,
        "shot_scale": "medium",
        "characters": ["vasco:default"],
        "scene_prompt": "standing beside industrial mineral extractor on sunlit Jemison plains",
        "seed": 51002,
    },
    {
        "panel_id": "P03_vasco_andraphon_night",
        "label": "Epilogue — Vasco under Andraphon Night",
        "video_path": VIDEOS["V7"],
        "ts": 675.0,
        "alt_ts": 678.0,
        "crop": [0.26, 0.10, 0.76, 0.78],
        "erase_boxes": [[0.56, 0.16, 0.96, 0.29], [0.0, 0.78, 1.0, 1.0]],
        "char_box": [0.46, 0.18, 0.88, 0.92],
        "width": 1024,
        "height": 680,
        "anchor": [0.5, 0.35],
        "gamma": 1.38,
        "shot_scale": "medium",
        "characters": ["vasco:default"],
        "scene_prompt": "standing on moonlit rocky Andraphon outpost perimeter at night",
        "seed": 51003,
    },
    {
        "panel_id": "P04_player_kurtz_profile",
        "label": "Act II — Captain at Kurtz Storage",
        "video_path": VIDEOS["V1"],
        "ts": 1506.0,
        "crop": [0.20, 0.22, 0.62, 0.88],
        "erase_boxes": [],
        "char_box": [0.20, 0.10, 0.62, 0.94],
        "width": 768,
        "height": 896,
        "anchor": [0.42, 0.35],
        "gamma": 1.14,
        "shot_scale": "closeup",
        "characters": ["player:uc_antixeno"],
        "scene_prompt": "icy white moon landscape beside industrial storage container",
        "seed": 51004,
    },
    {
        "panel_id": "P05_player_zamka_outpost",
        "label": "Act II — Inspecting Zamka Hub",
        "video_path": VIDEOS["V3"],
        "ts": 1768.0,
        "crop": [0.22, 0.10, 0.76, 0.80],
        "erase_boxes": [[0.0, 0.82, 1.0, 1.0]],
        "char_box": [0.18, 0.16, 0.56, 0.95],
        "width": 1024,
        "height": 680,
        "anchor": [0.35, 0.35],
        "gamma": 1.24,
        "shot_scale": "medium",
        "characters": ["player:uc_antixeno"],
        "scene_prompt": "overlooking dusty golden Zamka industrial mining outpost yard",
        "seed": 51005,
    },
    {
        "panel_id": "P06_gideon_player_duo",
        "label": "Act III — Recruiting Gideon at The Viewport",
        "video_path": VIDEOS["V6"],
        "ts": 614.0,
        "crop": [0.28, 0.12, 0.76, 0.84],
        "erase_boxes": [[0.60, 0.22, 0.96, 0.30], [0.0, 0.82, 1.0, 1.0]],
        "char_box": [0.42, 0.14, 0.76, 0.88],
        "width": 1024,
        "height": 680,
        "anchor": [0.55, 0.30],
        "gamma": 1.22,
        "shot_scale": "medium",
        "characters": ["gideon:viewport", "player:uc_antixeno"],
        "scene_prompt": "conversation inside futuristic glass Viewport lounge at New Atlantis",
        "seed": 51006,
    },
    {
        "panel_id": "P07_gideon_viewport_closeup",
        "label": "Act III — Gideon Portrait Close-Up",
        "video_path": VIDEOS["V6"],
        "ts": 619.0,
        "crop": [0.36, 0.10, 0.68, 0.76],
        "erase_boxes": [[0.0, 0.84, 1.0, 1.0]],
        "char_box": [0.22, 0.12, 0.78, 0.90],
        "width": 768,
        "height": 896,
        "anchor": [0.50, 0.28],
        "gamma": 1.20,
        "shot_scale": "closeup",
        "characters": ["gideon:viewport"],
        "scene_prompt": "close-up portrait in warm glass Viewport lounge bar lighting",
        "seed": 51007,
    },
]


def main() -> None:
    stylizer = GuardedComicStylizer(out_dir=PILOT_OUT, vlm_model="gemma3:12b", max_attempts=3)
    stylizer.build_canonical_sheets(CHAR_BIBLE, SHEET_SPECS, force=False)
    run_res = stylizer.process_panels(PILOT_PANELS, CHAR_BIBLE)
    outs = generate_consistency_outputs(run_res, CHAR_BIBLE, PILOT_OUT)

    print(f"\n[REPORT JSON] {outs['report_json']}")
    print(f"[REPORT HTML] {outs['report_html']}")
    print(f"[BIBLE SHEET] {outs['bible_jpg']}")
    for k, p in outs["audit_grids"].items():
        print(f"[AUDIT {k}] {p}")

    # Negative-control sanity check: mismatched character sheet must fail Layer 2 + Layer 3 VLM gate
    from PIL import Image
    from comic_guard.consistency_monitor import evaluate_composite_score

    with Image.open(PILOT_OUT / "raw_crops" / "P04_player_kurtz_profile.jpg") as rim, Image.open(
        PILOT_OUT / "panels" / "P04_player_kurtz_profile.jpg"
    ) as sim:
        l2_neg = stylizer.monitor.evaluate_panel(
            raw_crop_pil=rim.convert("RGB"),
            stylized_pil=sim.convert("RGB"),
            char_state=CHAR_BIBLE["vasco:default"],
            char_box=[0.20, 0.10, 0.62, 0.94],
        )
        l3_neg = stylizer.judge.judge_panel(
            panel_id="NEG_CTRL_P04_vs_vasco",
            char_states=[CHAR_BIBLE["vasco:default"]],
            raw_pil=rim.convert("RGB"),
            stylized_pil=sim.convert("RGB"),
        )
        stylizer.judge.unload()
        _, neg_status = evaluate_composite_score(l2_neg, l3_neg, CHAR_BIBLE["vasco:default"])
    assert neg_status == "RED" or l3_neg["verdict"] == "REJECT", (
        f"Negative control failed to catch mismatch: L2={l2_neg}, L3={l3_neg}"
    )
    print(
        f"[NEGATIVE CONTROL OK] P04 (Captain) vs vasco:default -> status={neg_status}, "
        f"L2={l2_neg['status']}(D={l2_neg['dino_canon']}), L3={l3_neg['verdict']}(id={l3_neg['identity']})"
    )

    ok = enforce_publication_gate(outs["report_json"], allow_amber=True)
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
