# -*- coding: utf-8 -*-
"""
comic_stylizer_guarded.py
=========================
Layer 1 + Layer 4 execution engine:
- Extracts 4K frames, inpaints HUD/subtitle erase_boxes, applies shadow lift.
- Renders canonical 1024x1024 character sheets first (First-Sheet Lock).
- Loads SDXL 1.0 + ControlNet Canny + Graphic Novel LoRA + IP-Adapter Plus SDXL.
- Enforces CLIP <= 77 tokens (character locks never truncated).
- Runs shot-scale-calibrated generation + 3-attempt Retry Ladder with safe
  CUDA <-> Ollama gemma3:12b VRAM handoff on 16 GB GPUs.
"""

from __future__ import annotations

import gc
import shutil
import subprocess
import time
from pathlib import Path
from typing import Any

import cv2
import numpy as np
import torch
from PIL import Image

from .character_bible_schema import CharacterState, compose_clip_safe_prompt
from .consistency_monitor import (
    OllamaVLMJudge,
    QuantitativeMonitor,
    evaluate_composite_score,
)

BASE_MODEL_ID = "stabilityai/stable-diffusion-xl-base-1.0"
VAE_MODEL_ID = "madebyollin/sdxl-vae-fp16-fix"
CONTROLNET_ID = "diffusers/controlnet-canny-sdxl-1.0"
LORA_REPO_ID = "blink7630/graphic-novel-illustration"
LORA_WEIGHT_NAME = "Graphic_Novel_Illustration-000007.safetensors"
IP_ADAPTER_REPO_ID = "h94/IP-Adapter"
IP_ADAPTER_IMAGE_ENCODER_SUBFOLDER = "models/image_encoder"
IP_ADAPTER_SUBFOLDER = "sdxl_models"
IP_ADAPTER_WEIGHT = "ip-adapter-plus_sdxl_vit-h.safetensors"

SHOT_SCALE_DEFAULTS: dict[str, dict[str, Any]] = {
    "closeup": {
        "style": "bold ink comic close-up portrait, graphic novel heavy black lineart, vibrant cel shading",
        "strength": 0.37,
        "control": 0.78,
        "ip_scale": 0.28,
        "steps": 24,
        "guidance": 6.4,
        "canny": (85, 195),
        "lora": 0.88,
    },
    "medium": {
        "style": "graphic novel comic book panel, bold black ink outlines, dynamic cel shading",
        "strength": 0.40,
        "control": 0.75,
        "ip_scale": 0.26,
        "steps": 24,
        "guidance": 6.5,
        "canny": (85, 195),
        "lora": 0.88,
    },
    "wide": {
        "style": "epic graphic novel wide comic panel, crisp ink lineart, rich cel shading",
        "strength": 0.43,
        "control": 0.71,
        "ip_scale": 0.20,
        "steps": 22,
        "guidance": 6.5,
        "canny": (80, 190),
        "lora": 0.88,
    },
}

DEFAULT_NEG = (
    "photorealistic photograph, 3d CGI render, videogame HUD, subtitles, "
    "dialogue captions, speech bubble, blurry, deformed face, watermark, extra limbs"
)


def extract_raw_frame(video_path: Path, ts: float, cache_dir: Path) -> np.ndarray:
    cache_dir.mkdir(parents=True, exist_ok=True)
    key = f"{abs(hash(str(video_path.resolve()))) % 10**6}_{int(round(ts * 100)):06d}.jpg"
    out_jpg = cache_dir / key
    if not out_jpg.is_file() or out_jpg.stat().st_size < 10_000:
        subprocess.run(
            [
                "ffmpeg", "-y", "-loglevel", "error",
                "-ss", f"{ts:.3f}", "-i", str(video_path),
                "-frames:v", "1", "-q:v", "2", str(out_jpg),
            ],
            check=True,
        )
    bgr = cv2.imread(str(out_jpg), cv2.IMREAD_COLOR)
    if bgr is None:
        raise RuntimeError(f"Failed reading decoded frame {out_jpg}")
    return bgr


def inpaint_erase_boxes(bgr: np.ndarray, boxes: list[list[float]] | None) -> np.ndarray:
    if not boxes:
        return bgr
    h, w = bgr.shape[:2]
    mask = np.zeros((h, w), dtype=np.uint8)
    for bx0, by0, bx1, by1 in boxes:
        x0 = max(0, int(round(bx0 * w)))
        y0 = max(0, int(round(by0 * h)))
        x1 = min(w, int(round(bx1 * w)))
        y1 = min(h, int(round(by1 * h)))
        mask[y0:y1, x0:x1] = 255
    return cv2.inpaint(bgr, mask, inpaintRadius=8, flags=cv2.INPAINT_TELEA)


def lift_gamma(bgr: np.ndarray, gamma: float) -> np.ndarray:
    if abs(gamma - 1.0) < 0.01:
        return bgr
    inv = 1.0 / gamma
    lut = np.array([((i / 255.0) ** inv) * 255.0 for i in range(256)], dtype=np.uint8)
    return cv2.LUT(bgr, lut)


def crop_to_aspect(
    bgr: np.ndarray,
    crop_norm: list[float],
    target_w: int,
    target_h: int,
    anchor: list[float] | None = None,
) -> Image.Image:
    h, w = bgr.shape[:2]
    x0 = max(0, min(w - 4, int(round(crop_norm[0] * w))))
    y0 = max(0, min(h - 4, int(round(crop_norm[1] * h))))
    x1 = max(x0 + 4, min(w, int(round(crop_norm[2] * w))))
    y1 = max(y0 + 4, min(h, int(round(crop_norm[3] * h))))
    roi = bgr[y0:y1, x0:x1]
    rw, rh = roi.shape[1], roi.shape[0]
    sar, dar = rw / rh, target_w / target_h
    ax, ay = (anchor or [0.5, 0.35])[:2]
    if sar > dar:
        nw = max(4, int(round(rh * dar)))
        sx0 = max(0, min(rw - nw, int(round((rw - nw) * ax))))
        roi = roi[:, sx0 : sx0 + nw]
    elif sar < dar:
        nh = max(4, int(round(rw / dar)))
        sy0 = max(0, min(rh - nh, int(round((rh - nh) * ay))))
        roi = roi[sy0 : sy0 + nh, :]
    interp = cv2.INTER_AREA if (roi.shape[1] > target_w or roi.shape[0] > target_h) else cv2.INTER_LANCZOS4
    resized = cv2.resize(roi, (target_w, target_h), interpolation=interp)
    return Image.fromarray(cv2.cvtColor(resized, cv2.COLOR_BGR2RGB))


def sdxl_dims(w: int, h: int, max_side: int = 1216) -> tuple[int, int]:
    sc = min(max_side / max(w, h), 1.0)
    sw = max(512, int(round((w * sc) / 8.0)) * 8)
    sh = max(512, int(round((h * sc) / 8.0)) * 8)
    while sw * sh > 1_120_000:
        sw = max(512, int(round((sw * 0.94) / 8.0)) * 8)
        sh = max(512, int(round((sh * 0.94) / 8.0)) * 8)
    return sw, sh


def make_canny_pil(rgb_pil: Image.Image, low: int = 85, high: int = 195) -> Image.Image:
    gray = cv2.cvtColor(np.array(rgb_pil.convert("RGB")), cv2.COLOR_RGB2GRAY)
    edges = cv2.Canny(cv2.GaussianBlur(gray, (3, 3), 0), low, high)
    return Image.fromarray(np.stack([edges, edges, edges], axis=-1))


def attempt_params(
    base_cfg: dict[str, Any],
    attempt_num: int,
    base_seed: int,
    retry_mode: str = "anchor",
) -> dict[str, Any]:
    """Reason-aware Retry Ladder parameters (anchor vs stylize boost)."""
    st = float(base_cfg["strength"])
    ct = float(base_cfg["control"])
    ip = float(base_cfg["ip_scale"])
    lora = float(base_cfg["lora"])
    if attempt_num == 1:
        return {"strength": st, "control": ct, "ip_scale": ip, "lora": lora, "seed": base_seed}

    if retry_mode == "stylize":
        delta = 0.04 if attempt_num == 2 else 0.07
        return {
            "strength": round(min(0.49, st + delta), 3),
            "control": round(max(0.66, ct - delta), 3),
            "ip_scale": ip,
            "lora": round(min(0.96, lora + 0.06), 3),
            "seed": base_seed + (101 if attempt_num == 2 else 307),
        }

    if attempt_num == 2:
        return {
            "strength": round(max(0.29, st - 0.04), 3),
            "control": round(min(0.86, ct + 0.05), 3),
            "ip_scale": round(min(0.40, ip + 0.08), 3) if ip > 0 else 0.0,
            "lora": lora,
            "seed": base_seed + 101,
        }
    return {
        "strength": round(max(0.28, st - 0.07), 3),
        "control": round(min(0.89, ct + 0.08), 3),
        "ip_scale": round(min(0.44, ip + 0.13), 3) if ip > 0 else 0.0,
        "lora": lora,
        "seed": base_seed + 307,
    }


class GuardedComicStylizer:
    """Orchestrates anchored SDXL generation + Layer 2 + Layer 3 VLM closed-loop retries."""

    def __init__(
        self,
        out_dir: Path,
        vlm_model: str = "gemma3:12b",
        max_attempts: int = 3,
    ) -> None:
        self.out_dir = out_dir
        self.raw_cache_dir = out_dir / "_raw_frames_cache"
        self.raw_crops_dir = out_dir / "raw_crops"
        self.sheets_dir = out_dir / "00_CHARACTER_SHEETS"
        self.candidates_dir = out_dir / "_candidates"
        self.panels_dir = out_dir / "panels"
        self.triptychs_dir = out_dir / "qa_triptychs"
        for d in (
            self.raw_cache_dir,
            self.raw_crops_dir,
            self.sheets_dir,
            self.candidates_dir,
            self.panels_dir,
            self.triptychs_dir,
        ):
            d.mkdir(parents=True, exist_ok=True)

        self.max_attempts = max_attempts
        self.pipe = None
        self.monitor: QuantitativeMonitor | None = None
        self.judge = OllamaVLMJudge(model=vlm_model)
        self._blank_ip_img = Image.new("RGB", (224, 224), (128, 128, 128))
        self._gpu_ready = False

    def _init_gpu_models(self) -> None:
        if self._gpu_ready:
            return
        from diffusers import (
            AutoencoderKL,
            ControlNetModel,
            StableDiffusionXLControlNetImg2ImgPipeline,
        )
        from transformers import CLIPVisionModelWithProjection

        self.judge.unload()
        t0 = time.time()
        print("=== Loading Guarded SDXL + ControlNet + LoRA + IP-Adapter + DINOv2 ===", flush=True)
        vae = AutoencoderKL.from_pretrained(VAE_MODEL_ID, torch_dtype=torch.float16)
        controlnet = ControlNetModel.from_pretrained(CONTROLNET_ID, torch_dtype=torch.float16)
        image_encoder = CLIPVisionModelWithProjection.from_pretrained(
            IP_ADAPTER_REPO_ID,
            subfolder=IP_ADAPTER_IMAGE_ENCODER_SUBFOLDER,
            torch_dtype=torch.float16,
        )
        self.pipe = StableDiffusionXLControlNetImg2ImgPipeline.from_pretrained(
            BASE_MODEL_ID,
            vae=vae,
            controlnet=controlnet,
            image_encoder=image_encoder,
            torch_dtype=torch.float16,
            variant="fp16",
        )
        self.pipe.load_lora_weights(LORA_REPO_ID, weight_name=LORA_WEIGHT_NAME)
        self.pipe.load_ip_adapter(
            IP_ADAPTER_REPO_ID,
            subfolder=IP_ADAPTER_SUBFOLDER,
            weight_name=IP_ADAPTER_WEIGHT,
            image_encoder_folder=None,
        )
        self.pipe.set_ip_adapter_scale(0.0)
        self.pipe.to("cuda")
        self.pipe.vae.enable_tiling()
        self.pipe.set_progress_bar_config(disable=True)

        self.monitor = QuantitativeMonitor(device="cuda")
        self._gpu_ready = True
        print(f"  [GPU READY] All vision/diffusion weights ready in {time.time() - t0:.1f}s", flush=True)

    def _yield_gpu_to_ollama(self) -> None:
        if self.pipe is not None:
            for attr in ("unet", "controlnet", "vae", "text_encoder", "text_encoder_2", "image_encoder"):
                mod = getattr(self.pipe, attr, None)
                if mod is not None:
                    mod.to("cpu")
        if self.monitor is not None:
            self.monitor.to("cpu")
        gc.collect()
        if torch.cuda.is_available():
            torch.cuda.empty_cache()

    def _reclaim_gpu_from_ollama(self) -> None:
        self.judge.unload()
        time.sleep(0.4)
        if self.pipe is not None:
            for attr in ("unet", "controlnet", "vae", "text_encoder", "text_encoder_2", "image_encoder"):
                mod = getattr(self.pipe, attr, None)
                if mod is not None:
                    mod.to("cuda")
        if self.monitor is not None:
            self.monitor.to("cuda")

    def _prepare_raw_crop(self, spec: dict[str, Any], ts_override: float | None = None) -> Image.Image:
        ts = float(ts_override if ts_override is not None else spec["ts"])
        bgr = extract_raw_frame(Path(spec["video_path"]), ts, self.raw_cache_dir)
        bgr = inpaint_erase_boxes(bgr, spec.get("erase_boxes"))
        bgr = lift_gamma(bgr, float(spec.get("gamma", 1.15)))
        tw = int(spec.get("width", 1024))
        th = int(spec.get("height", 1024))
        return crop_to_aspect(bgr, spec["crop"], tw, th, spec.get("anchor"))

    def build_canonical_sheets(
        self,
        char_bible: dict[str, CharacterState],
        sheet_specs: list[dict[str, Any]],
        force: bool = False,
    ) -> None:
        """Render and lock 1024x1024 canonical character sheets BEFORE any panel."""
        self._init_gpu_models()
        assert self.pipe is not None

        for sp in sheet_specs:
            key = sp["char_key"]
            cs = char_bible[key]
            scale_tag = sp.get("scale_tag")
            suffix = f"_{scale_tag}" if scale_tag else ""
            raw_out = self.sheets_dir / f"raw_{cs.file_slug}{suffix}.png"
            sheet_out = self.sheets_dir / f"char_{cs.file_slug}{suffix}.png"
            if scale_tag:
                cs.extra_sheet_paths[str(scale_tag)] = sheet_out
            else:
                cs.raw_ref_path = raw_out
                cs.sheet_path = sheet_out

            if sheet_out.is_file() and raw_out.is_file() and not force:
                print(f"  [SHEET CACHED] {key}{suffix} -> {sheet_out.name}", flush=True)
                continue

            raw_pil = self._prepare_raw_crop({**sp, "width": 1024, "height": 1024})
            raw_pil.save(raw_out)

            canny_pil = make_canny_pil(raw_pil, 85, 195)
            prompts = compose_clip_safe_prompt(
                style_prefix=sp.get(
                    "style",
                    "crisp sci-fi graphic novel character reference sheet, bold black lineart, cel shading",
                ),
                char_states=[cs],
                scene_prompt=sp.get("scene_prompt", ""),
                style_neg=sp.get("neg", DEFAULT_NEG),
                tokenizer=self.pipe.tokenizer,
            )

            self.pipe.set_ip_adapter_scale(0.0)
            gen = torch.Generator(device="cuda").manual_seed(int(sp.get("seed", 42001)))
            out_im = self.pipe(
                prompt=prompts["pos"],
                negative_prompt=prompts["neg"],
                image=raw_pil,
                control_image=canny_pil,
                ip_adapter_image=self._blank_ip_img,
                strength=float(sp.get("strength", 0.38)),
                controlnet_conditioning_scale=float(sp.get("control", 0.78)),
                num_inference_steps=26,
                guidance_scale=6.4,
                cross_attention_kwargs={"scale": 0.88},
                generator=gen,
            ).images[0]
            out_im.save(sheet_out)
            print(
                f"  [SHEET LOCKED] {key} ({prompts['pos_tokens']}/77 toks) -> {sheet_out.name}",
                flush=True,
            )

    def _render_single_attempt(
        self,
        panel: dict[str, Any],
        char_bible: dict[str, CharacterState],
        raw_pil: Image.Image,
        attempt_num: int,
        retry_mode: str = "anchor",
    ) -> tuple[Image.Image, dict[str, Any], dict[str, Any]]:
        assert self.pipe is not None
        shot_scale = panel.get("shot_scale", "medium")
        base_cfg = dict(SHOT_SCALE_DEFAULTS.get(shot_scale, SHOT_SCALE_DEFAULTS["medium"]))
        for k in ("strength", "control", "ip_scale", "lora", "steps", "guidance", "canny", "style"):
            if k in panel:
                base_cfg[k] = panel[k]

        pars = attempt_params(base_cfg, attempt_num, int(panel.get("seed", 77001)), retry_mode=retry_mode)
        tw, th = raw_pil.size
        sw, sh = sdxl_dims(tw, th)
        inp_pil = raw_pil.resize((sw, sh), Image.Resampling.LANCZOS)
        canny_pil = make_canny_pil(inp_pil, *base_cfg["canny"])

        char_states = [char_bible[k] for k in panel.get("characters", []) if k in char_bible]
        primary = char_states[0] if char_states else None
        prompts = compose_clip_safe_prompt(
            style_prefix=base_cfg["style"],
            char_states=char_states,
            scene_prompt=panel.get("scene_prompt", ""),
            style_neg=panel.get("neg", DEFAULT_NEG),
            tokenizer=self.pipe.tokenizer,
        )

        ip_sheet = primary.sheet_for_scale(shot_scale) if primary else None
        if ip_sheet is not None and Path(ip_sheet).is_file() and pars["ip_scale"] > 0:
            with Image.open(ip_sheet) as sim:
                ip_img = sim.convert("RGB").copy()
            ip_scale = float(pars["ip_scale"])
        else:
            ip_img = self._blank_ip_img
            ip_scale = 0.0

        self.pipe.set_ip_adapter_scale(ip_scale)
        gen = torch.Generator(device="cuda").manual_seed(int(pars["seed"]))
        out_im = self.pipe(
            prompt=prompts["pos"],
            negative_prompt=prompts["neg"],
            image=inp_pil,
            control_image=canny_pil,
            ip_adapter_image=ip_img,
            strength=float(pars["strength"]),
            controlnet_conditioning_scale=float(pars["control"]),
            num_inference_steps=int(base_cfg["steps"]),
            guidance_scale=float(base_cfg["guidance"]),
            cross_attention_kwargs={"scale": float(pars["lora"])},
            generator=gen,
        ).images[0]
        final_im = out_im.resize((tw, th), Image.Resampling.LANCZOS)
        meta = {
            "attempt": attempt_num,
            "retry_mode": retry_mode if attempt_num > 1 else "initial",
            "strength": pars["strength"],
            "control": pars["control"],
            "ip_scale": ip_scale,
            "lora": pars["lora"],
            "seed": pars["seed"],
            "pos_tokens": prompts["pos_tokens"],
            "neg_tokens": prompts["neg_tokens"],
            "pos_trimmed": prompts["pos_trimmed"],
            "pos_prompt": prompts["pos"],
        }
        return final_im, meta, {"primary": primary, "char_states": char_states}

    def process_panels(
        self,
        panels: list[dict[str, Any]],
        char_bible: dict[str, CharacterState],
    ) -> dict[str, Any]:
        """Run full 4-layer guarded generation + closed-loop Retry Ladder."""
        t_all = time.time()
        self._init_gpu_models()
        assert self.monitor is not None

        records: dict[str, dict[str, Any]] = {}
        raw_pils: dict[str, Image.Image] = {}

        # Step A: Prepare all 4K raw panel crops cleanly
        for pan in panels:
            pid = pan["panel_id"]
            raw_pil = self._prepare_raw_crop(pan)
            raw_crop_path = self.raw_crops_dir / f"{pid}.jpg"
            raw_pil.save(raw_crop_path, quality=94)
            raw_pils[pid] = raw_pil
            records[pid] = {
                "panel_id": pid,
                "label": pan.get("label", pid),
                "shot_scale": pan.get("shot_scale", "medium"),
                "characters": list(pan.get("characters", [])),
                "char_box": pan.get("char_box"),
                "raw_crop_path": str(raw_crop_path),
                "panel_path": str(self.panels_dir / f"{pid}.jpg"),
                "attempts": [],
                "best_attempt": None,
                "best_score": -1.0,
                "final_status": "RED",
            }

        pending_pids = [p["panel_id"] for p in panels]
        panel_by_id = {p["panel_id"]: p for p in panels}
        next_attempt = {p["panel_id"]: 1 for p in panels}
        retry_modes = {p["panel_id"]: "anchor" for p in panels}

        while pending_pids:
            # Phase 1: Render on GPU until Layer 2 passes or max_attempts reached
            vlm_queue: list[tuple[str, int, Path, Image.Image]] = []
            for pid in pending_pids:
                pan = panel_by_id[pid]
                char_states = [char_bible[k] for k in pan.get("characters", []) if k in char_bible]
                primary = char_states[0] if char_states else None

                while next_attempt[pid] <= self.max_attempts:
                    att_n = next_attempt[pid]
                    next_attempt[pid] += 1

                    # Switch to alt_ts on Attempt 3 if provided
                    raw_for_att = raw_pils[pid]
                    if att_n == 3 and pan.get("alt_ts") is not None:
                        raw_for_att = self._prepare_raw_crop(pan, ts_override=float(pan["alt_ts"]))
                        raw_pils[pid] = raw_for_att
                        raw_for_att.save(self.raw_crops_dir / f"{pid}.jpg", quality=94)

                    sty_pil, meta, _ = self._render_single_attempt(
                        pan, char_bible, raw_for_att, att_n, retry_mode=retry_modes[pid]
                    )
                    cand_path = self.candidates_dir / f"{pid}_att{att_n}.jpg"
                    sty_pil.save(cand_path, format="JPEG", quality=93)

                    l2 = self.monitor.evaluate_panel(
                        raw_crop_pil=raw_for_att,
                        stylized_pil=sty_pil,
                        char_state=primary,
                        char_box=pan.get("char_box"),
                    )
                    att_entry = {
                        **meta,
                        "candidate_path": str(cand_path),
                        "layer2": l2,
                        "layer3": None,
                        "composite_score": evaluate_composite_score(l2, None, primary)[0],
                        "status": evaluate_composite_score(l2, None, primary)[1],
                        "triptych_path": None,
                    }
                    records[pid]["attempts"].append(att_entry)
                    print(
                        f"  [L2 {l2['status']:4s}] {pid} att={att_n} | dino_c={l2['dino_canon']} "
                        f"dino_r={l2['dino_raw']} ssim={l2['ssim']} col={l2['color_corr']} toks={meta['pos_tokens']}/77",
                        flush=True,
                    )

                    if l2["status"] != "FAIL" or next_attempt[pid] > self.max_attempts:
                        vlm_queue.append((pid, len(records[pid]["attempts"]) - 1, cand_path, sty_pil))
                        break

            if not vlm_queue:
                break

            # Phase 2: Release GPU VRAM cleanly to Ollama gemma3:12b for Layer 3
            print("=== Yielding GPU VRAM to Ollama gemma3:12b VLM Judge ===", flush=True)
            self._yield_gpu_to_ollama()

            retry_pids: list[str] = []
            for pid, att_idx, _, sty_pil in vlm_queue:
                pan = panel_by_id[pid]
                char_states = [char_bible[k] for k in pan.get("characters", []) if k in char_bible]
                primary = char_states[0] if char_states else None
                att_entry = records[pid]["attempts"][att_idx]
                tri_path = self.triptychs_dir / f"{pid}_att{att_entry['attempt']}.jpg"

                l3 = self.judge.judge_panel(
                    panel_id=f"{pid} (Attempt {att_entry['attempt']})",
                    char_states=char_states,
                    raw_pil=raw_pils[pid],
                    stylized_pil=sty_pil,
                    triptych_out_path=tri_path,
                    shot_scale=pan.get("shot_scale", "medium"),
                )
                score, gate_status = evaluate_composite_score(att_entry["layer2"], l3, primary)
                att_entry["layer3"] = l3
                att_entry["composite_score"] = score
                att_entry["status"] = gate_status
                att_entry["triptych_path"] = str(tri_path)

                print(
                    f"  [L3 {gate_status:5s}] {pid} att={att_entry['attempt']} | vlm={l3['vlm_avg']}/10 "
                    f"(id={l3['identity']}, col={l3['wardrobe_color']}, anat={l3['anatomy_geometry']}, "
                    f"hud={l3['clean_no_hud']}, sty={l3['comic_style']}) | total={score} | verdict={l3['verdict']}",
                    flush=True,
                )

                needs_retry = (
                    gate_status != "GREEN"
                    and l3.get("verdict") != "PASS"
                    and next_attempt[pid] <= self.max_attempts
                )
                if needs_retry:
                    if (
                        att_entry["layer2"]["status"] != "FAIL"
                        and l3.get("identity", 0) >= 7
                        and l3.get("anatomy_geometry", 0) >= 7
                        and l3.get("wardrobe_color", 0) >= 7
                        and l3.get("comic_style", 10) < 7
                    ):
                        retry_modes[pid] = "stylize"
                    else:
                        retry_modes[pid] = "anchor"
                    retry_pids.append(pid)

            pending_pids = retry_pids
            if pending_pids:
                print(f"=== Reclaiming GPU for {len(pending_pids)} VLM Retry Panel(s) ===", flush=True)
                self._reclaim_gpu_from_ollama()

        # Always finish cleanly by unloading Ollama
        self.judge.unload()

        # Select highest composite score attempt per panel as final output
        for pid, rec in records.items():
            best = max(rec["attempts"], key=lambda a: (a["status"] == "GREEN", a["status"] == "AMBER", a["composite_score"]))
            rec["best_attempt"] = best["attempt"]
            rec["best_score"] = best["composite_score"]
            rec["final_status"] = best["status"]
            rec["final_layer2"] = best["layer2"]
            rec["final_layer3"] = best["layer3"]
            rec["final_triptych_path"] = best["triptych_path"]
            shutil.copy2(best["candidate_path"], rec["panel_path"])

        elapsed = round(time.time() - t_all, 1)
        print(f"=== Guarded Stylization Finished: {len(records)} panels in {elapsed}s ===", flush=True)
        return {
            "elapsed_sec": elapsed,
            "vlm_model": self.judge.model,
            "dino_model": self.monitor.model_id,
            "ip_adapter": f"{IP_ADAPTER_REPO_ID}/{IP_ADAPTER_WEIGHT}",
            "panels": [records[p["panel_id"]] for p in panels],
        }
