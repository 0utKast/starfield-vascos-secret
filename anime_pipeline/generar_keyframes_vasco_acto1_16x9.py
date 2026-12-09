# -*- coding: utf-8 -*-
"""
generar_keyframes_vasco_acto1_16x9.py — Renderizador local RTX 5070 Ti de Fichas Canónicas
(1024x1024) y Keyframes 16:9 (1920x1080) estilo Cowboy Bebop × Planetes × NASA-punk cel-shading
para el Acto I del corto animado «EL SECRETO DE VASCO / VASCO'S SECRET».

Reutiliza los extractores HUD-clean y locks CLIP<=75 de comic_guard junto con SDXL 1.0 +
ControlNet Canny + Graphic Novel LoRA + IP-Adapter Plus SDXL.

Uso (con C:\\Users\\educa\\Documents\\Mods_cyberpunk2077\\tools\\comic_ai_venv\\Scripts\\python.exe):
  python corto_animado_vascos_secret\\generar_keyframes_vasco_acto1_16x9.py
  python corto_animado_vascos_secret\\generar_keyframes_vasco_acto1_16x9.py --only char_vasco S01
"""

from __future__ import annotations

import argparse
import json
import math
import os
import sys
import time
from pathlib import Path
from typing import Any

os.environ.setdefault("HF_HUB_DISABLE_SYMLINKS_WARNING", "1")
sys.stdout.reconfigure(encoding="utf-8")

import cv2
import torch
from diffusers import AutoencoderKL, ControlNetModel, StableDiffusionXLControlNetImg2ImgPipeline
from PIL import Image, ImageDraw, ImageFont
from transformers import CLIPVisionModelWithProjection

PROJECT_DIR = Path(__file__).resolve().parent
WORKSPACE_ROOT = PROJECT_DIR.parent
sys.path.insert(0, str(WORKSPACE_ROOT))

from comic_guard.character_bible_schema import _trim_scene_to_fit, count_clip_tokens  # noqa: E402
from comic_guard.comic_stylizer_guarded import (  # noqa: E402
    BASE_MODEL_ID,
    CONTROLNET_ID,
    IP_ADAPTER_IMAGE_ENCODER_SUBFOLDER,
    IP_ADAPTER_REPO_ID,
    IP_ADAPTER_SUBFOLDER,
    IP_ADAPTER_WEIGHT,
    LORA_REPO_ID,
    LORA_WEIGHT_NAME,
    VAE_MODEL_ID,
    crop_to_aspect,
    extract_raw_frame,
    inpaint_erase_boxes,
    lift_gamma,
    make_canny_pil,
    sdxl_dims,
)

STORYBOARD_PATH = PROJECT_DIR / "storyboard_corto_vasco_acto1.json"
CHARS_DIR = PROJECT_DIR / "00_CHARACTER_INGREDIENTS"
KEYFRAMES_DIR = PROJECT_DIR / "01_KEYFRAMES_16x9"
QA_DIR = PROJECT_DIR / "02_QA_SHEETS"
RAW_CACHE_DIR = PROJECT_DIR / "_raw_cache"

ANIME_STYLE_PREFIX = (
    "theatrical 1990s hard-sci-fi space anime cel-shading key visual, Planetes NASA-punk style, "
    "crisp black ink outlines"
)
ANIME_NEG_PROMPT = (
    "photorealistic photo, 3d videogame screenshot, HUD, minimap, subtitle text, captions, "
    "speech bubble, halftone dots, comic border, watermark, signature, blurry face, deformed limbs, "
    "Cowboy Bebop, Spike Spiegel, anime human face on robot, humanoid robot"
)


def _load_pipeline() -> StableDiffusionXLControlNetImg2ImgPipeline:
    """Load SDXL 1.0 + FP16 VAE + ControlNet Canny + Graphic Novel LoRA + IP-Adapter Plus."""
    t0 = time.time()
    print("=== Loading SDXL + ControlNet Canny + LoRA + IP-Adapter Plus ===", flush=True)
    vae = AutoencoderKL.from_pretrained(VAE_MODEL_ID, torch_dtype=torch.float16)
    controlnet = ControlNetModel.from_pretrained(CONTROLNET_ID, torch_dtype=torch.float16)
    image_encoder = CLIPVisionModelWithProjection.from_pretrained(
        IP_ADAPTER_REPO_ID,
        subfolder=IP_ADAPTER_IMAGE_ENCODER_SUBFOLDER,
        torch_dtype=torch.float16,
    )
    pipe = StableDiffusionXLControlNetImg2ImgPipeline.from_pretrained(
        BASE_MODEL_ID,
        vae=vae,
        controlnet=controlnet,
        image_encoder=image_encoder,
        torch_dtype=torch.float16,
        variant="fp16",
    )
    pipe.load_lora_weights(LORA_REPO_ID, weight_name=LORA_WEIGHT_NAME)
    pipe.load_ip_adapter(
        IP_ADAPTER_REPO_ID,
        subfolder=IP_ADAPTER_SUBFOLDER,
        weight_name=IP_ADAPTER_WEIGHT,
        image_encoder_folder=None,
    )
    pipe.set_ip_adapter_scale(0.0)
    pipe.to("cuda")
    pipe.vae.enable_tiling()
    pipe.set_progress_bar_config(disable=True)
    print(f"  [GPU READY] Loaded in {time.time() - t0:.1f}s", flush=True)
    return pipe


def _prepare_raw(
    video_path: Path,
    ts: float,
    crop: list[float],
    anchor: list[float],
    erase_boxes: list[list[float]],
    gamma: float,
    tw: int,
    th: int,
) -> Image.Image:
    bgr = extract_raw_frame(video_path, ts, RAW_CACHE_DIR)
    bgr = inpaint_erase_boxes(bgr, erase_boxes)
    bgr = lift_gamma(bgr, gamma)
    return crop_to_aspect(bgr, crop, tw, th, anchor)


def _render_sdxl_asset(
    pipe: StableDiffusionXLControlNetImg2ImgPipeline,
    blank_ip: Image.Image,
    *,
    raw_pil: Image.Image,
    out_path: Path,
    char_lock: str,
    scene_hint: str,
    seed: int,
    strength: float,
    control: float,
    steps: int,
    guidance: float,
    lora_scale: float,
    ip_ref_path: Path | None,
    ip_scale: float,
    max_sdxl_side: int = 1344,
) -> None:
    """Stylize a single canonical ingredient or 16:9 keyframe cleanly under CLIP <= 75 tokens."""
    tw, th = raw_pil.size
    sw, sh = sdxl_dims(tw, th, max_side=max_sdxl_side)
    inp_pil = raw_pil.resize((sw, sh), Image.Resampling.LANCZOS)
    canny_pil = make_canny_pil(inp_pil, 85, 195)

    core_prefix = f"{ANIME_STYLE_PREFIX}, {char_lock}".strip(" ,") if char_lock else ANIME_STYLE_PREFIX
    pos_prompt, pos_toks, _ = _trim_scene_to_fit(core_prefix, scene_hint, pipe.tokenizer, max_tokens=75)
    neg_toks = count_clip_tokens(ANIME_NEG_PROMPT, pipe.tokenizer)
    assert pos_toks <= 75 and neg_toks <= 77, f"CLIP token cap exceeded ({pos_toks}/{neg_toks})"

    if ip_ref_path is not None and ip_ref_path.is_file() and ip_scale > 0.0:
        with Image.open(ip_ref_path) as im_ref:
            ip_img = im_ref.convert("RGB").copy()
        eff_ip = float(ip_scale)
    else:
        ip_img = blank_ip
        eff_ip = 0.0

    pipe.set_ip_adapter_scale(eff_ip)
    gen = torch.Generator(device="cuda").manual_seed(int(seed))
    rendered = pipe(
        prompt=pos_prompt,
        negative_prompt=ANIME_NEG_PROMPT,
        image=inp_pil,
        control_image=canny_pil,
        ip_adapter_image=ip_img,
        strength=float(strength),
        controlnet_conditioning_scale=float(control),
        num_inference_steps=int(steps),
        guidance_scale=float(guidance),
        cross_attention_kwargs={"scale": float(lora_scale)},
        generator=gen,
    ).images[0]

    final_im = rendered.resize((tw, th), Image.Resampling.LANCZOS)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    final_im.save(out_path)
    print(f"  [OK] {out_path.name} ({tw}x{th}, sdxl={sw}x{sh}, ip={eff_ip:.2f}, toks={pos_toks}/75)", flush=True)


def build_qa_sheets(sb: dict[str, Any]) -> None:
    """Create QA contact sheets for all 6 canonical ingredients and all 15 16:9 keyframes."""
    QA_DIR.mkdir(parents=True, exist_ok=True)
    try:
        font = ImageFont.truetype(r"C:\Windows\Fonts\bahnschrift.ttf", 20)
        font_sm = ImageFont.truetype(r"C:\Windows\Fonts\consolab.ttf", 14)
    except Exception:
        font = ImageFont.load_default()
        font_sm = ImageFont.load_default()

    # Canonical Ingredients Grid (3 columns)
    chars = sb["characters"]
    cols, cw, ch, hdr = 3, 520, 520, 56
    rows = math.ceil(len(chars) / cols)
    cgrid = Image.new("RGB", (cols * cw, hdr + rows * ch), (10, 14, 22))
    cdraw = ImageDraw.Draw(cgrid)
    cdraw.rectangle([0, 0, cols * cw, hdr], fill=(16, 26, 44))
    cdraw.text(
        (18, 16),
        "VASCO'S SECRET 4K — FICHAS CANONICAS DE PERSONAJES Y NAVES (1024x1024)",
        fill=(245, 184, 65),
        font=font,
    )
    for idx, c in enumerate(chars):
        r, col = divmod(idx, cols)
        x0, y0 = col * cw, hdr + r * ch
        p = CHARS_DIR / c["filename"]
        if p.is_file():
            with Image.open(p) as im:
                cgrid.paste(im.convert("RGB").resize((cw - 14, ch - 48), Image.Resampling.LANCZOS), (x0 + 7, y0 + 7))
        cdraw.rectangle([x0 + 7, y0 + ch - 38, x0 + cw - 7, y0 + ch - 6], fill=(15, 22, 36))
        cdraw.text((x0 + 14, y0 + ch - 30), f"{c['filename']}  |  {c['name']}", fill=(40, 227, 255), font=font_sm)
    qa_ing = QA_DIR / "qa_ingredients_canon.jpg"
    cgrid.save(qa_ing, quality=92)
    print(f"[QA] {qa_ing}", flush=True)

    # 2. Act I 16:9 Keyframes Grid (4 cols)
    kf_paths = sorted(KEYFRAMES_DIR.glob("*.png"))
    kcols, kw, kh = 4, 480, 270
    krows = math.ceil(len(kf_paths) / kcols)
    kgrid = Image.new("RGB", (kcols * kw, hdr + krows * kh), (10, 14, 22))
    kdraw = ImageDraw.Draw(kgrid)
    kdraw.rectangle([0, 0, kcols * kw, hdr], fill=(16, 26, 44))
    kdraw.text(
        (18, 16),
        f"ACTO I — {len(kf_paths)} KEYFRAMES 16:9 (1920x1080 ANIME PLANETES x NASA-PUNK)",
        fill=(40, 227, 255),
        font=font,
    )
    for idx, kp in enumerate(kf_paths):
        r, col = divmod(idx, kcols)
        x0, y0 = col * kw, hdr + r * kh
        with Image.open(kp) as im:
            kgrid.paste(im.convert("RGB").resize((kw - 6, kh - 6), Image.Resampling.LANCZOS), (x0 + 3, y0 + 3))
        kdraw.rectangle([x0 + 6, y0 + 6, x0 + 175, y0 + 28], fill=(8, 12, 20))
        kdraw.text((x0 + 11, y0 + 10), kp.name, fill=(245, 184, 65), font=font_sm)
    qa_kf = QA_DIR / "qa_keyframes_acto1.jpg"
    kgrid.save(qa_kf, quality=90)
    print(f"[QA] {qa_kf}", flush=True)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--only", nargs="*", default=None)
    args = ap.parse_args()

    sb = json.loads(STORYBOARD_PATH.read_text(encoding="utf-8"))
    videos = {k: Path(v) for k, v in sb["videos"].items()}
    chars_by_file = {c["filename"]: c for c in sb["characters"]}
    only_set = set(args.only) if args.only else None

    CHARS_DIR.mkdir(parents=True, exist_ok=True)
    KEYFRAMES_DIR.mkdir(parents=True, exist_ok=True)
    QA_DIR.mkdir(parents=True, exist_ok=True)

    # Queue Pass A (Canonical 1024x1024 ingredients) + Pass B (15 1920x1080 keyframes)
    char_jobs: list[dict[str, Any]] = []
    for ch in sb["characters"]:
        out_p = CHARS_DIR / ch["filename"]
        stem = ch["filename"].replace(".png", "")
        if only_set and ch["id"] not in only_set and stem not in only_set and ch["filename"] not in only_set:
            continue
        if ch.get("source_type") == "extract_flow_canon":
            flow_path = PROJECT_DIR / ch["flow_video"]
            cap = cv2.VideoCapture(str(flow_path))
            cap.set(cv2.CAP_PROP_POS_MSEC, float(ch["ts"]) * 1000.0)
            ok, bgr = cap.read()
            cap.release()
            if not ok or bgr is None:
                raise RuntimeError(f"Could not decode {flow_path} at t={ch['ts']}s")
            crop_pil = crop_to_aspect(bgr, ch["crop"], 1024, 1024, ch["anchor"])
            crop_pil.save(out_p)
            print(f"  [FLOW CANON] {out_p.name} <- {flow_path.name} @ {ch['ts']}s", flush=True)
            continue
        if not args.force and out_p.is_file():
            print(f"  [CACHED] {out_p.name}")
            continue
        char_jobs.append({"cfg": ch, "out_path": out_p})

    kf_jobs: list[dict[str, Any]] = []
    for sh in sb["shots"]:
        sid = sh["shot_id"]
        # Start / primary keyframe
        start_p = KEYFRAMES_DIR / f"{sid}.png"
        if not only_set or sid in only_set or f"{sid}.png" in only_set:
            if args.force or not start_p.is_file():
                ip_file = sh.get("ip_char")
                lock = chars_by_file[ip_file]["char_lock"] if ip_file and ip_file in chars_by_file else ""
                kf_jobs.append({
                    "id": sid,
                    "out_path": start_p,
                    "video": videos[sh["source"]],
                    "ts": float(sh["ts"]),
                    "crop": sh["crop"],
                    "anchor": sh["anchor"],
                    "erase_boxes": sh["erase_boxes"],
                    "gamma": float(sh["gamma"]),
                    "strength": float(sh.get("strength") or 0.37),
                    "control": float(sh.get("control") or 0.77),
                    "seed": int(sh["seed"]),
                    "char_lock": lock,
                    "scene_hint": sh.get("scene_hint", ""),
                    "ip_ref": CHARS_DIR / ip_file if ip_file else None,
                    "ip_scale": (0.30 if "vasco" in ip_file else 0.25) if ip_file else 0.0,
                })
            else:
                print(f"  [CACHED] {start_p.name}")

        # Optional End Frame for Frames-to-Video shots
        if sh.get("end_source"):
            end_name = f"{sid}_end.png"
            end_p = KEYFRAMES_DIR / end_name
            if not only_set or sid in only_set or f"{sid}_end" in only_set or end_name in only_set:
                if args.force or not end_p.is_file():
                    e_ip = sh.get("end_ip_char")
                    e_lock = chars_by_file[e_ip]["char_lock"] if e_ip and e_ip in chars_by_file else ""
                    kf_jobs.append({
                        "id": f"{sid}_end",
                        "out_path": end_p,
                        "video": videos[sh["end_source"]],
                        "ts": float(sh["end_ts"]),
                        "crop": sh["end_crop"],
                        "anchor": sh["end_anchor"],
                        "erase_boxes": sh.get("end_erase_boxes", []),
                        "gamma": float(sh["gamma"]),
                        "strength": float(sh.get("strength") or 0.37),
                        "control": float(sh.get("control") or 0.77),
                        "seed": int(sh["end_seed"]),
                        "char_lock": e_lock,
                        "scene_hint": sh.get("end_scene_hint", ""),
                        "ip_ref": CHARS_DIR / e_ip if e_ip else None,
                        "ip_scale": (0.30 if "vasco" in e_ip else 0.25) if e_ip else 0.0,
                    })
                else:
                    print(f"  [CACHED] {end_p.name}")

    if char_jobs or kf_jobs:
        pipe = _load_pipeline()
        blank_ip = Image.new("RGB", (224, 224), (128, 128, 128))

        if char_jobs:
            print(f"\n=== Pass A: Rendering {len(char_jobs)} Canonical Ingredients (1024x1024) ===", flush=True)
            for job in char_jobs:
                ch = job["cfg"]
                raw_pil = _prepare_raw(
                    videos[ch["source"]],
                    float(ch["ts"]),
                    ch["crop"],
                    ch["anchor"],
                    ch.get("erase_boxes", []),
                    float(ch["gamma"]),
                    1024,
                    1024,
                )
                _render_sdxl_asset(
                    pipe,
                    blank_ip,
                    raw_pil=raw_pil,
                    out_path=job["out_path"],
                    char_lock=ch["char_lock"],
                    scene_hint=ch["scene_hint"],
                    seed=int(ch["seed"]),
                    strength=float(ch.get("strength") or 0.35),
                    control=float(ch.get("control") or 0.80),
                    steps=26,
                    guidance=6.4,
                    lora_scale=0.84,
                    ip_ref_path=None,
                    ip_scale=0.0,
                    max_sdxl_side=1024,
                )

        if kf_jobs:
            print(f"\n=== Pass B: Rendering {len(kf_jobs)} Act I Keyframes (1920x1080 16:9) ===", flush=True)
            for job in kf_jobs:
                raw_pil = _prepare_raw(
                    job["video"],
                    job["ts"],
                    job["crop"],
                    job["anchor"],
                    job["erase_boxes"],
                    job["gamma"],
                    1920,
                    1080,
                )
                _render_sdxl_asset(
                    pipe,
                    blank_ip,
                    raw_pil=raw_pil,
                    out_path=job["out_path"],
                    char_lock=job["char_lock"],
                    scene_hint=job["scene_hint"],
                    seed=job["seed"],
                    strength=job["strength"],
                    control=job["control"],
                    steps=25,
                    guidance=6.4,
                    lora_scale=0.85,
                    ip_ref_path=job["ip_ref"],
                    ip_scale=job["ip_scale"],
                    max_sdxl_side=1344,
                )

        del pipe
        if torch.cuda.is_available():
            torch.cuda.empty_cache()

    build_qa_sheets(sb)
    print("\n[DONE] Fichas canonicas + Keyframes Acto I 16:9 completados.", flush=True)


if __name__ == "__main__":
    main()
