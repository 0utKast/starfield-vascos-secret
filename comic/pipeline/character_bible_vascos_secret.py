# -*- coding: utf-8 -*-
"""
character_bible_vascos_secret.py
================================
Multi-state, multi-scale Canonical Character Bible for the 36-page
Vasco's Secret / El Secreto de Vasco graphic novel, powered by ComicGuard v1.

States enforce strict chronological suit/helmet continuity across pages:
  - player:lodge_white (Pages 3-13: Lodge -> Jemison -> early Kurtz white Mk I helmet)
  - player:uc_antixeno (Pages 14-35: Kurtz upgrade -> Zamka -> Galileo -> Andraphon)
"""

from __future__ import annotations

import pathlib
import sys

ROOT_DIR = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR))

from comic_guard.character_bible_schema import (  # noqa: E402
    CharacterState,
    ConsistencyThresholds,
)

BANDICAM = pathlib.Path(r"C:\Users\educa\Documents\Bandicam")
VIDEOS = {
    "V1": BANDICAM / "Starfield 2026-12-08 10-19-47-309.mp4",
    "V2": BANDICAM / "Starfield 2026-12-08 10-48-30-622.mp4",
    "V3": BANDICAM / "Starfield 2026-12-08 12-36-30-397.mp4",
    "V4": BANDICAM / "Starfield 2026-12-08 13-17-59-264.mp4",
    "V5": BANDICAM / "Starfield 2026-12-08 13-21-45-510.mp4",
    "V6": BANDICAM / "Starfield 2026-12-08 13-54-45-218.mp4",
    "V7": BANDICAM / "Starfield 2026-12-08 14-15-09-030.mp4",
}

CHAR_BIBLE: dict[str, CharacterState] = {
    "vasco:default": CharacterState(
        character_id="vasco",
        state_id="default",
        display_name="Vasco (Model A)",
        role_desc="Constellation bipedal expedition robot & protocol narrator",
        pos_lock=(
            "Constellation white and crimson bipedal Model A robot Vasco, "
            "rectangular optical sensor head, exposed mechanical joints"
        ),
        neg_lock="human face, anime girl, smooth white dome, purple armor, green robot",
        accent_hex="#e5a93b",
        thresholds=ConsistencyThresholds(
            min_dino_canon=0.40,
            min_dino_raw=0.40,
            min_ssim=0.38,
            min_canny_iou=0.20,
            min_color_corr=0.40,
            min_vlm_score=7.0,
        ),
    ),
    "player:lodge_white": CharacterState(
        character_id="player",
        state_id="lodge_white",
        display_name="Captain Outkast (Early Mk I Suit)",
        role_desc="Constellation Pioneer in early white-helmeted flight suit (Act I)",
        pos_lock=(
            "space explorer wearing white round Mk I helmet and dark red-striped armored spacesuit, "
            "clear glass visor, Constellation backpack"
        ),
        neg_lock="crimson helmet, red helmet, bare face, open hair, golden cape",
        accent_hex="#dfe8f2",
        thresholds=ConsistencyThresholds(
            min_dino_canon=0.40,
            min_dino_raw=0.40,
            min_ssim=0.38,
            min_canny_iou=0.20,
            min_color_corr=0.42,
            min_vlm_score=7.0,
        ),
    ),
    "player:uc_antixeno": CharacterState(
        character_id="player",
        state_id="uc_antixeno",
        display_name="Captain Outkast (UC AntiXeno Suit)",
        role_desc="Constellation Pioneer in upgraded crimson-helmeted tactical armor (Act II-III)",
        pos_lock=(
            "space explorer wearing crimson helmet and dark charcoal red-striped tactical spacesuit, "
            "sealed visor, heavy plated armor"
        ),
        neg_lock="bare face, open hair, white spacesuit, white helmet, golden cape, dress",
        accent_hex="#c8372d",
        thresholds=ConsistencyThresholds(
            min_dino_canon=0.40,
            min_dino_raw=0.40,
            min_ssim=0.38,
            min_canny_iou=0.20,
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
            min_dino_raw=0.40,
            min_ssim=0.38,
            min_canny_iou=0.20,
            min_color_corr=0.42,
            min_vlm_score=7.0,
        ),
    ),
    "galileo3:corvette": CharacterState(
        character_id="galileo3",
        state_id="corvette",
        display_name="Galileo III Corvette",
        role_desc="Upgraded Constellation orbital & inter-system corvette",
        pos_lock=(
            "heavy angular grey white and dark-slate Constellation explorer starship Galileo III, "
            "armored hull thrusters, sci-fi orbital corvette"
        ),
        neg_lock="sailing ship, cartoon rocket, bright pink hull, wooden boat",
        accent_hex="#33b6ff",
        thresholds=ConsistencyThresholds(
            min_dino_canon=0.38,
            min_dino_raw=0.38,
            min_ssim=0.35,
            min_canny_iou=0.20,
            min_color_corr=0.38,
            min_vlm_score=6.8,
        ),
    ),
    "crimson_fleet:raider": CharacterState(
        character_id="crimson_fleet",
        state_id="raider",
        display_name="Crimson Fleet Raider",
        role_desc="Hostile pirate assault squad attacking Andraphon hub",
        pos_lock=(
            "hostile Crimson Fleet space pirate in crimson and black horned tactical helmet, "
            "scavenged armor, laser weapon combat pose"
        ),
        neg_lock="friendly robot Vasco, Starfleet officer, bare civilian suit, cartoon monster",
        accent_hex="#e63946",
        thresholds=ConsistencyThresholds(
            min_dino_canon=0.36,
            min_dino_raw=0.38,
            min_ssim=0.35,
            min_canny_iou=0.20,
            min_color_corr=0.38,
            min_vlm_score=6.8,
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
        "char_key": "player:lodge_white",
        "video_path": VIDEOS["V1"],
        "ts": 1103.0,
        "crop": [0.22, 0.08, 0.64, 0.86],
        "erase_boxes": [[0.0, 0.0, 0.40, 0.22], [0.0, 0.82, 1.0, 1.0]],
        "gamma": 1.14,
        "seed": 420105,
        "scene_prompt": "standing on icy Kurtz moon beside docked Frontier ship, graphic novel sheet",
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
        "char_key": "player:uc_antixeno",
        "scale_tag": "medium",
        "video_path": VIDEOS["V3"],
        "ts": 1765.0,
        "crop": [0.24, 0.12, 0.62, 0.82],
        "erase_boxes": [[0.0, 0.78, 1.0, 1.0]],
        "gamma": 1.22,
        "seed": 420106,
        "scene_prompt": "back three-quarter view overlooking golden Zamka outpost yard",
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
    {
        "char_key": "galileo3:corvette",
        "video_path": VIDEOS["V5"],
        "ts": 741.0,
        "crop": [0.16, 0.14, 0.84, 0.86],
        "erase_boxes": [[0.0, 0.88, 1.0, 1.0]],
        "gamma": 1.18,
        "seed": 420107,
        "scene_prompt": "cruising among asteroid boulders in orbit, dramatic sci-fi starship sheet",
    },
    {
        "char_key": "crimson_fleet:raider",
        "video_path": VIDEOS["V7"],
        "ts": 591.0,
        "crop": [0.44, 0.18, 0.92, 0.84],
        "erase_boxes": [[0.0, 0.80, 1.0, 1.0]],
        "gamma": 1.40,
        "seed": 420108,
        "scene_prompt": "nocturnal laser skirmish on dark rocky Andraphon outpost perimeter",
    },
    {
        "char_key": "player:lodge_white",
        "scale_tag": "medium",
        "video_path": VIDEOS["V1"],
        "ts": 1144.0,
        "crop": [0.24, 0.14, 0.56, 0.84],
        "erase_boxes": [[0.0, 0.82, 1.0, 1.0]],
        "gamma": 1.15,
        "seed": 420109,
        "scene_prompt": "back three-quarter view white helmet explorer on icy Kurtz plains",
    },
    {
        "char_key": "player:uc_antixeno",
        "scale_tag": "wide",
        "video_path": VIDEOS["V1"],
        "ts": 1470.0,
        "crop": [0.22, 0.16, 0.56, 0.80],
        "erase_boxes": [[0.0, 0.76, 1.0, 1.0]],
        "gamma": 1.14,
        "seed": 420110,
        "scene_prompt": "back three-quarter view crimson helmet explorer on Kurtz moon",
    },
]
