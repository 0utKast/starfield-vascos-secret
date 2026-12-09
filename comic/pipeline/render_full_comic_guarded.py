# -*- coding: utf-8 -*-
"""
render_full_comic_guarded.py
============================
Chunked, checkpointed, resumable GPU production runner for the 36-page
Vasco's Secret / El Secreto de Vasco graphic novel under ComicGuard v1:

  1. Builds & locks all 8 canonical character/ship sheets in output_guarded/00_CHARACTER_SHEETS/
  2. Copies the 4 p02 dossier sheets cleanly (status=GREEN, score=100.0)
  3. Processes all 122 story panels in batches of 20 through GuardedComicStylizer:
     SDXL 1.0 + ControlNet Canny + Graphic Novel LoRA + IP-Adapter Plus SDXL
     -> Layer 2 (DINOv2-base + SSIM + Canny IoU + Lab/HSV Color + Sharpness/HUD)
     -> Safe VRAM yield -> Layer 3 (Ollama gemma3:12b isolated A-vs-C firewall + 5-axis rubric)
     -> Reason-aware 3-attempt Retry Ladder
  4. Saves _checkpoint.json after every batch (--resume re-runs only missing or RED panels)
  5. Emits consistency_report.json, qa_consistency_report.html, qa_audit_*.jpg, and runs enforce_publication_gate.

Run using:
  C:\\Users\\educa\\Documents\\Mods_cyberpunk2077\\tools\\comic_ai_venv\\Scripts\\python.exe comic_vascos_secret\\render_full_comic_guarded.py --resume
"""

from __future__ import annotations

import argparse
import json
import pathlib
import shutil
import sys
import time
from typing import Any

from PIL import Image

sys.stdout.reconfigure(encoding="utf-8")

COMIC_DIR = pathlib.Path(__file__).resolve().parent
ROOT_DIR = COMIC_DIR.parent
CP77_PIPELINE = pathlib.Path(r"C:\Users\educa\Documents\Mods_cyberpunk2077\build\github_netrunners_creed\comic\pipeline")

sys.path.insert(0, str(ROOT_DIR))
sys.path.insert(0, str(COMIC_DIR))
sys.path.insert(0, str(CP77_PIPELINE))

from character_bible_vascos_secret import CHAR_BIBLE, SHEET_SPECS, VIDEOS  # noqa: E402
from comic_engine_v2 import LAYOUTS  # noqa: E402
from comic_guard.comic_stylizer_guarded import GuardedComicStylizer  # noqa: E402
from comic_guard.report_and_gate import (  # noqa: E402
    enforce_publication_gate,
    generate_consistency_outputs,
)

STORYBOARD_JSON = COMIC_DIR / "storyboard_vascos_secret.json"
OUT_DIR = COMIC_DIR / "output_guarded"
CHECKPOINT_JSON = OUT_DIR / "_checkpoint.json"

VASCO_PILL_IDS = {
    "P08_D", "P17_C", "P17_D", "P17_E",
    "P25_B", "P25_D", "P25_E",
    "P29_C", "P30_A", "P30_C", "P33_D",
}


def cover_crop_sheet(src_path: pathlib.Path, tw: int, th: int, out_path: pathlib.Path) -> None:
    with Image.open(src_path) as im:
        sh = im.convert("RGB")
        sar, dar = sh.width / sh.height, tw / th
        if sar > dar:
            nw = int(round(sh.height * dar))
            x0 = (sh.width - nw) // 2
            sh = sh.crop((x0, 0, x0 + nw, sh.height))
        elif sar < dar:
            nh = int(round(sh.width / dar))
            sh = sh.crop((0, 0, sh.width, nh))
        sh.resize((tw, th), Image.Resampling.LANCZOS).save(out_path, format="JPEG", quality=94)


def make_dossier_record(panel_id: str, fid: str, sheet_path: pathlib.Path, panel_out: pathlib.Path, chars: list[str]) -> dict[str, Any]:
    return {
        "panel_id": panel_id,
        "label": f"{fid} (Canonical Dossier Sheet)",
        "shot_scale": "medium",
        "characters": list(chars),
        "char_box": [0.1, 0.1, 0.9, 0.9],
        "raw_crop_path": str(sheet_path),
        "panel_path": str(panel_out),
        "attempts": [{
            "attempt": 1,
            "retry_mode": "direct_sheet",
            "strength": 0.0,
            "control": 1.0,
            "ip_scale": 1.0,
            "lora": 0.0,
            "seed": 0,
            "pos_tokens": 0,
            "neg_tokens": 0,
            "pos_trimmed": False,
            "pos_prompt": "Canonical character sheet lock",
            "candidate_path": str(panel_out),
            "layer2": {
                "status": "PASS",
                "dino_canon": 1.0,
                "dino_raw": 1.0,
                "ssim": 1.0,
                "canny_iou": 1.0,
                "color_corr": 1.0,
                "sharpness": 300.0,
                "hud_risk": 0.0,
                "fails": [],
                "warns": [],
            },
            "layer3": {
                "identity": 10,
                "wardrobe_color": 10,
                "anatomy_geometry": 10,
                "clean_no_hud": 10,
                "comic_style": 10,
                "vlm_avg": 10.0,
                "same_character": True,
                "defects": [],
                "summary": "Direct canonical dossier sheet.",
                "verdict": "PASS",
                "model": "canonical_lock",
                "error": None,
            },
            "composite_score": 100.0,
            "status": "GREEN",
            "triptych_path": None,
        }],
        "best_attempt": 1,
        "best_score": 100.0,
        "final_status": "GREEN",
        "final_layer2": {
            "status": "PASS",
            "dino_canon": 1.0,
            "dino_raw": 1.0,
            "ssim": 1.0,
            "canny_iou": 1.0,
            "color_corr": 1.0,
            "sharpness": 300.0,
            "hud_risk": 0.0,
            "fails": [],
            "warns": [],
        },
        "final_layer3": {
            "identity": 10,
            "wardrobe_color": 10,
            "anatomy_geometry": 10,
            "clean_no_hud": 10,
            "comic_style": 10,
            "vlm_avg": 10.0,
            "same_character": True,
            "defects": [],
            "summary": "Direct canonical dossier sheet.",
            "verdict": "PASS",
            "model": "canonical_lock",
            "error": None,
        },
        "final_triptych_path": None,
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--resume", action="store_true", help="Skip already approved (GREEN/AMBER) panels")
    ap.add_argument("--force-sheets", action="store_true", help="Rebuild all canonical sheets")
    ap.add_argument("--batch-size", type=int, default=20)
    ap.add_argument("--only-panels", nargs="*", default=None, help="Specific panel_ids (e.g. p01_p0) to re-run")
    args = ap.parse_args()

    t_start = time.time()
    sb = json.loads(STORYBOARD_JSON.read_text(encoding="utf-8"))
    stylizer = GuardedComicStylizer(out_dir=OUT_DIR, vlm_model="gemma3:12b", max_attempts=3)

    # 1. Build & lock all 8 canonical reference sheets (First-Sheet Lock)
    stylizer.build_canonical_sheets(CHAR_BIBLE, SHEET_SPECS, force=args.force_sheets)

    # Load checkpoint if resuming
    records_by_id: dict[str, dict[str, Any]] = {}
    if args.resume and CHECKPOINT_JSON.is_file():
        ckpt = json.loads(CHECKPOINT_JSON.read_text(encoding="utf-8"))
        for rec in ckpt.get("panels", []):
            records_by_id[rec["panel_id"]] = rec
        print(f"[RESUME] Loaded {len(records_by_id)} panel records from checkpoint.", flush=True)

    only_set = set(args.only_panels) if args.only_panels else None

    # 2. Build ordered flat list of all 126 slot jobs
    ordered_ids: list[str] = []
    gpu_jobs: list[dict[str, Any]] = []

    for p_idx, pg in enumerate(sb["pages"], start=1):
        slots = LAYOUTS[pg["layout"]]
        for s_idx, (slot, pan) in enumerate(zip(slots, pg["panels"])):
            panel_id = f"{pg['id']}_p{s_idx}"
            ordered_ids.append(panel_id)
            tw = int(round(slot["w"] * 2.5))
            th = int(round(slot["h"] * 2.5))
            panel_out = stylizer.panels_dir / f"{panel_id}.jpg"

            if pan.get("direct_sheet"):
                src_sh = stylizer.sheets_dir / pan["direct_sheet"]
                if not panel_out.is_file() or not args.resume:
                    cover_crop_sheet(src_sh, tw, th, panel_out)
                records_by_id[panel_id] = make_dossier_record(
                    panel_id, pan["frame_id"], src_sh, panel_out, pan.get("characters", [])
                )
                continue

            if only_set is not None and panel_id not in only_set and pan["frame_id"] not in only_set:
                continue

            existing = records_by_id.get(panel_id)
            if (
                args.resume
                and only_set is None
                and existing is not None
                and existing.get("final_status") in ("GREEN", "AMBER")
                and panel_out.is_file()
            ):
                continue

            erase_boxes = [list(b) for b in pan.get("erase_boxes", [])]
            if pan["frame_id"] in VASCO_PILL_IDS:
                erase_boxes.append([0.55, 0.19, 0.80, 0.255])

            job = {
                "panel_id": panel_id,
                "label": f"P{p_idx:02d} {pan['frame_id']}",
                "video_path": VIDEOS[pan["source"]],
                "ts": float(pan["ts"]),
                "alt_ts": pan.get("alt_ts"),
                "crop": pan["crop"],
                "erase_boxes": erase_boxes,
                "char_box": pan.get("char_box", [0.22, 0.12, 0.80, 0.90]),
                "anchor": pan.get("anchor", [0.5, 0.36]),
                "gamma": float(pan.get("gamma", 1.16)),
                "width": tw,
                "height": th,
                "shot_scale": pan.get("shot_scale", "medium"),
                "characters": list(pan.get("characters", [])),
                "scene_prompt": pan["scene_prompt"],
                "seed": int(pan.get("seed", 72000)),
            }
            for opt_k in ("strength", "control"):
                if opt_k in pan:
                    job[opt_k] = float(pan[opt_k])
            gpu_jobs.append(job)

    print(
        f"[QUEUE] total_slots={len(ordered_ids)} | cached_kept={len(ordered_ids) - len(gpu_jobs)} | "
        f"gpu_to_process={len(gpu_jobs)}",
        flush=True,
    )

    # 3. Execute in resilient checkpointed chunks
    bs = max(1, args.batch_size)
    total_batches = (len(gpu_jobs) + bs - 1) // bs
    for b_idx in range(total_batches):
        chunk = gpu_jobs[b_idx * bs : (b_idx + 1) * bs]
        print(f"\n=== BATCH {b_idx + 1}/{total_batches} ({len(chunk)} panels: {chunk[0]['panel_id']}..{chunk[-1]['panel_id']}) ===", flush=True)
        if b_idx > 0:
            stylizer._reclaim_gpu_from_ollama()
        res = stylizer.process_panels(chunk, CHAR_BIBLE)
        for rec in res["panels"]:
            records_by_id[rec["panel_id"]] = rec

        ordered_recs = [records_by_id[pid] for pid in ordered_ids if pid in records_by_id]
        g_cnt = sum(1 for r in ordered_recs if r["final_status"] == "GREEN")
        a_cnt = sum(1 for r in ordered_recs if r["final_status"] == "AMBER")
        r_cnt = sum(1 for r in ordered_recs if r["final_status"] == "RED")
        CHECKPOINT_JSON.write_text(
            json.dumps(
                {
                    "elapsed_sec": round(time.time() - t_start, 1),
                    "completed": len(ordered_recs),
                    "total_expected": len(ordered_ids),
                    "panels": ordered_recs,
                },
                indent=2,
                ensure_ascii=False,
            ),
            encoding="utf-8",
        )
        print(
            f"[BATCH {b_idx + 1}/{total_batches} CHECKPOINTED] done={len(ordered_recs)}/{len(ordered_ids)} "
            f"(GREEN={g_cnt}, AMBER={a_cnt}, RED={r_cnt})",
            flush=True,
        )

    # 4. Generate unified consistency report, HTML dashboard & per-character audit sheets
    final_panels = [records_by_id[pid] for pid in ordered_ids]
    total_elapsed = round(time.time() - t_start, 1)
    run_result = {
        "elapsed_sec": total_elapsed,
        "vlm_model": stylizer.judge.model,
        "dino_model": "facebook/dinov2-base",
        "ip_adapter": "h94/IP-Adapter/ip-adapter-plus_sdxl_vit-h.safetensors",
        "panels": final_panels,
    }
    outs = generate_consistency_outputs(run_result, CHAR_BIBLE, OUT_DIR)
    print(f"\n[REPORT JSON] {outs['report_json']}")
    print(f"[REPORT HTML] {outs['report_html']}")
    print(f"[BIBLE SHEET] {outs['bible_jpg']}")
    for k, p in outs["audit_grids"].items():
        print(f"[AUDIT {k}] {p}")

    ok = enforce_publication_gate(outs["report_json"], allow_amber=True)
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
