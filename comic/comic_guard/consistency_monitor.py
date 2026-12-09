# -*- coding: utf-8 -*-
"""
consistency_monitor.py
======================
Layer 2 (Quantitative Local GPU/CPU Sensors: DINOv2-base + SSIM + Canny IoU +
Lab/HSV Color Consistency + Sharpness + HUD Risk) and Layer 3 (Local Multimodal
VLM Judge using Ollama gemma3:12b over labeled A|B|C comparison triptychs).
"""

from __future__ import annotations

import base64
import io
import json
import re
from pathlib import Path
from typing import Any

import cv2
import numpy as np
import requests
import torch
from PIL import Image, ImageDraw, ImageFont

from .character_bible_schema import CharacterState, ConsistencyThresholds

DINOV2_MODEL_ID = "facebook/dinov2-base"


def _clamp_box(box: list[float] | None, w: int, h: int) -> tuple[int, int, int, int]:
    if not box or len(box) != 4:
        return 0, 0, w, h
    x0 = max(0, min(w - 4, int(round(float(box[0]) * w))))
    y0 = max(0, min(h - 4, int(round(float(box[1]) * h))))
    x1 = max(x0 + 4, min(w, int(round(float(box[2]) * w))))
    y1 = max(y0 + 4, min(h, int(round(float(box[3]) * h))))
    return x0, y0, x1, y1


def _crop_pil_box(pil_im: Image.Image, box: list[float] | None) -> Image.Image:
    x0, y0, x1, y1 = _clamp_box(box, pil_im.width, pil_im.height)
    return pil_im.crop((x0, y0, x1, y1))


def compute_ssim_gray(im_a: np.ndarray, im_b: np.ndarray) -> float:
    """Fast Gaussian-windowed SSIM in pure OpenCV/NumPy (no scikit-image needed)."""
    a = cv2.cvtColor(im_a, cv2.COLOR_RGB2GRAY).astype(np.float64)
    if im_a.shape[:2] != im_b.shape[:2]:
        im_b = cv2.resize(im_b, (im_a.shape[1], im_a.shape[0]), interpolation=cv2.INTER_AREA)
    b = cv2.cvtColor(im_b, cv2.COLOR_RGB2GRAY).astype(np.float64)

    c1 = (0.01 * 255.0) ** 2
    c2 = (0.03 * 255.0) ** 2
    mu_a = cv2.GaussianBlur(a, (11, 11), 1.5)
    mu_b = cv2.GaussianBlur(b, (11, 11), 1.5)
    mu_a2, mu_b2, mu_ab = mu_a * mu_a, mu_b * mu_b, mu_a * mu_b

    sig_a2 = cv2.GaussianBlur(a * a, (11, 11), 1.5) - mu_a2
    sig_b2 = cv2.GaussianBlur(b * b, (11, 11), 1.5) - mu_b2
    sig_ab = cv2.GaussianBlur(a * b, (11, 11), 1.5) - mu_ab

    num = (2.0 * mu_ab + c1) * (2.0 * sig_ab + c2)
    den = (mu_a2 + mu_b2 + c1) * (sig_a2 + sig_b2 + c2)
    ssim_map = num / np.maximum(den, 1e-8)
    return float(np.clip(np.mean(ssim_map), -1.0, 1.0))


def compute_canny_iou(raw_rgb: np.ndarray, sty_rgb: np.ndarray) -> float:
    """Dilated Canny edge overlap (5px dilation) measuring geometric preservation."""
    if raw_rgb.shape[:2] != sty_rgb.shape[:2]:
        sty_rgb = cv2.resize(sty_rgb, (raw_rgb.shape[1], raw_rgb.shape[0]), interpolation=cv2.INTER_AREA)
    g_raw = cv2.GaussianBlur(cv2.cvtColor(raw_rgb, cv2.COLOR_RGB2GRAY), (3, 3), 0)
    g_sty = cv2.GaussianBlur(cv2.cvtColor(sty_rgb, cv2.COLOR_RGB2GRAY), (3, 3), 0)
    e_raw = cv2.Canny(g_raw, 85, 190) > 0
    e_sty = cv2.Canny(g_sty, 85, 190) > 0

    kernel = np.ones((5, 5), np.uint8)
    d_raw = cv2.dilate(e_raw.astype(np.uint8), kernel) > 0
    d_sty = cv2.dilate(e_sty.astype(np.uint8), kernel) > 0

    # Symmetric containment: how well edges stay aligned inside dilated tolerances
    recall = float(np.logical_and(e_raw, d_sty).sum()) / max(1, int(e_raw.sum()))
    precision = float(np.logical_and(e_sty, d_raw).sum()) / max(1, int(e_sty.sum()))
    return float(2.0 * recall * precision / max(1e-6, recall + precision))


def compute_color_correlation(roi_a_rgb: np.ndarray, roi_b_rgb: np.ndarray) -> float:
    """Chrominance consistency in Lab (a,b) + HSV (H,S) histograms across character ROI."""
    if roi_a_rgb.shape[:2] != roi_b_rgb.shape[:2]:
        roi_b_rgb = cv2.resize(roi_b_rgb, (roi_a_rgb.shape[1], roi_a_rgb.shape[0]), interpolation=cv2.INTER_AREA)

    lab_a = cv2.cvtColor(roi_a_rgb, cv2.COLOR_RGB2LAB)
    lab_b = cv2.cvtColor(roi_b_rgb, cv2.COLOR_RGB2LAB)
    h_la = cv2.calcHist([lab_a], [1, 2], None, [24, 24], [0, 256, 0, 256])
    h_lb = cv2.calcHist([lab_b], [1, 2], None, [24, 24], [0, 256, 0, 256])
    cv2.normalize(h_la, h_la)
    cv2.normalize(h_lb, h_lb)
    corr_lab = float(cv2.compareHist(h_la, h_lb, cv2.HISTCMP_CORREL))

    hsv_a = cv2.cvtColor(roi_a_rgb, cv2.COLOR_RGB2HSV)
    hsv_b = cv2.cvtColor(roi_b_rgb, cv2.COLOR_RGB2HSV)
    h_ha = cv2.calcHist([hsv_a], [0, 1], None, [24, 16], [0, 180, 0, 256])
    h_hb = cv2.calcHist([hsv_b], [0, 1], None, [24, 16], [0, 180, 0, 256])
    cv2.normalize(h_ha, h_ha)
    cv2.normalize(h_hb, h_hb)
    corr_hsv = float(cv2.compareHist(h_ha, h_hb, cv2.HISTCMP_CORREL))

    return float(np.clip(0.60 * corr_lab + 0.40 * corr_hsv, -1.0, 1.0))


def compute_sharpness_and_hud_risk(sty_rgb: np.ndarray) -> tuple[float, float]:
    """Return Laplacian sharpness variance and heuristic border HUD/subtitle clutter risk."""
    gray = cv2.cvtColor(sty_rgb, cv2.COLOR_RGB2GRAY)
    sharp = float(cv2.Laplacian(gray, cv2.CV_64F).var())
    h, w = gray.shape
    bottom_strip = gray[int(h * 0.88) :, int(w * 0.15) : int(w * 0.85)]
    if bottom_strip.size == 0:
        return sharp, 0.0
    # High density of tiny bright binary glyph gradients often signals leaked subtitles
    edges = cv2.Canny(bottom_strip, 110, 220) > 0
    bright = bottom_strip > 205
    coincident = float(np.logical_and(edges, bright).sum()) / float(bottom_strip.size)
    hud_risk = float(np.clip(coincident * 18.0, 0.0, 1.0))
    return sharp, hud_risk


class QuantitativeMonitor:
    """Layer 2 quantitative evaluator powered by DINOv2-base + OpenCV."""

    def __init__(self, model_id: str = DINOV2_MODEL_ID, device: str = "cuda") -> None:
        from transformers import AutoImageProcessor, AutoModel

        self.model_id = model_id
        self.device = device if (device == "cuda" and torch.cuda.is_available()) else "cpu"
        self.dtype = torch.float16 if self.device == "cuda" else torch.float32
        self.processor = AutoImageProcessor.from_pretrained(model_id)
        self.model = AutoModel.from_pretrained(model_id, torch_dtype=self.dtype).to(self.device)
        self.model.eval()
        self._embed_cache: dict[str, torch.Tensor] = {}

    def to(self, device: str) -> None:
        target_dtype = torch.float16 if device == "cuda" else torch.float32
        self.model.to(device=device, dtype=target_dtype)
        self.device = device
        self.dtype = target_dtype

    @torch.inference_mode()
    def embed_pil(self, pil_im: Image.Image, cache_key: str | None = None) -> torch.Tensor:
        if cache_key and cache_key in self._embed_cache:
            return self._embed_cache[cache_key]
        inputs = self.processor(images=pil_im.convert("RGB"), return_tensors="pt")
        pixel_values = inputs["pixel_values"].to(device=self.device, dtype=self.dtype)
        out = self.model(pixel_values=pixel_values)
        seq = out.last_hidden_state[0].float()
        cls_vec = seq[0]
        patch_mean = seq[1:].mean(dim=0)
        combined = 0.60 * cls_vec + 0.40 * patch_mean
        normed = combined / (combined.norm(p=2) + 1e-8)
        vec_cpu = normed.detach().cpu()
        if cache_key:
            self._embed_cache[cache_key] = vec_cpu
        return vec_cpu

    def evaluate_panel(
        self,
        raw_crop_pil: Image.Image,
        stylized_pil: Image.Image,
        char_state: CharacterState | None,
        char_box: list[float] | None = None,
    ) -> dict[str, Any]:
        """Compute full Layer 2 quantitative telemetry and PASS/WARN/FAIL status."""
        raw_np = np.array(raw_crop_pil.convert("RGB"))
        sty_np = np.array(stylized_pil.convert("RGB"))

        sty_roi_pil = _crop_pil_box(stylized_pil, char_box)
        raw_roi_pil = _crop_pil_box(raw_crop_pil, char_box)

        v_sty = self.embed_pil(sty_roi_pil)
        v_raw = self.embed_pil(raw_roi_pil)
        dino_raw = float(torch.dot(v_sty, v_raw).item())

        dino_canon: float | None = None
        if char_state:
            sheet_sims: list[float] = []
            for spath in char_state.all_sheet_paths():
                key = f"canon::{char_state.full_key}::{spath.name}::{spath.stat().st_mtime_ns}"
                if key not in self._embed_cache:
                    with Image.open(spath) as cim:
                        self.embed_pil(cim.convert("RGB"), cache_key=key)
                sheet_sims.append(float(torch.dot(v_sty, self._embed_cache[key]).item()))
            if sheet_sims:
                dino_canon = max(sheet_sims)

        ssim_val = compute_ssim_gray(raw_np, sty_np)
        canny_iou = compute_canny_iou(raw_np, sty_np)
        color_corr = compute_color_correlation(
            np.array(raw_roi_pil), np.array(sty_roi_pil)
        )
        sharpness, hud_risk = compute_sharpness_and_hud_risk(sty_np)

        thr = char_state.thresholds if char_state else ConsistencyThresholds()
        fails: list[str] = []
        warns: list[str] = []

        if dino_raw < thr.min_dino_raw:
            fails.append(f"dino_raw {dino_raw:.3f} < {thr.min_dino_raw:.2f}")
        elif dino_raw < thr.min_dino_raw + 0.07:
            warns.append(f"dino_raw borderline ({dino_raw:.3f})")

        if dino_canon is not None:
            if dino_canon < thr.min_dino_canon:
                fails.append(f"dino_canon {dino_canon:.3f} < {thr.min_dino_canon:.2f}")
            elif dino_canon < thr.min_dino_canon + 0.05:
                warns.append(f"dino_canon borderline ({dino_canon:.3f})")

        if ssim_val < thr.min_ssim:
            fails.append(f"ssim {ssim_val:.3f} < {thr.min_ssim:.2f}")
        if canny_iou < thr.min_canny_iou:
            fails.append(f"canny_iou {canny_iou:.3f} < {thr.min_canny_iou:.2f}")
        if color_corr < thr.min_color_corr:
            warns.append(f"color_corr low ({color_corr:.3f} < {thr.min_color_corr:.2f})")
        if sharpness < thr.min_sharpness:
            warns.append(f"sharpness low ({sharpness:.1f} < {thr.min_sharpness:.0f})")
        if hud_risk > thr.max_hud_risk:
            warns.append(f"hud_risk {hud_risk:.2f} > {thr.max_hud_risk:.2f}")

        status = "FAIL" if fails else ("WARN" if warns else "PASS")
        return {
            "status": status,
            "dino_canon": round(dino_canon, 4) if dino_canon is not None else None,
            "dino_raw": round(dino_raw, 4),
            "ssim": round(ssim_val, 4),
            "canny_iou": round(canny_iou, 4),
            "color_corr": round(color_corr, 4),
            "sharpness": round(sharpness, 1),
            "hud_risk": round(hud_risk, 3),
            "fails": fails,
            "warns": warns,
        }


def make_comparison_triptych(
    canon_pil: Image.Image | None,
    raw_pil: Image.Image,
    stylized_pil: Image.Image,
    title_text: str,
    out_path: Path | None = None,
) -> Image.Image:
    """Compose a crisp labeled A | B | C comparison sheet for VLM + visual QA."""
    tile_h = 512
    hdr_h = 52
    sub_h = 30
    gap = 12

    tiles: list[tuple[str, tuple[int, int, int], Image.Image]] = []
    if canon_pil is not None:
        tiles.append(("A: CANONICAL SHEET", (40, 227, 255), canon_pil.convert("RGB")))
    tiles.append(("B: RAW 4K SOURCE", (229, 169, 59), raw_pil.convert("RGB")))
    tiles.append(("C: GENERATED PANEL", (120, 235, 165), stylized_pil.convert("RGB")))

    resized: list[tuple[str, tuple[int, int, int], Image.Image]] = []
    total_w = gap
    for lbl, col, im in tiles:
        nw = max(160, int(round(im.width * (tile_h / im.height))))
        resized.append((lbl, col, im.resize((nw, tile_h), Image.Resampling.LANCZOS)))
        total_w += nw + gap

    canvas = Image.new("RGB", (total_w, hdr_h + sub_h + tile_h + gap), (11, 16, 24))
    draw = ImageDraw.Draw(canvas)
    try:
        font_lg = ImageFont.truetype(r"C:\Windows\Fonts\bahnschrift.ttf", 22)
        font_sm = ImageFont.truetype(r"C:\Windows\Fonts\consolab.ttf", 16)
    except Exception:
        font_lg = ImageFont.load_default()
        font_sm = ImageFont.load_default()

    draw.rectangle([0, 0, total_w, hdr_h], fill=(17, 25, 38))
    draw.text((16, 14), title_text, fill=(242, 239, 232), font=font_lg)

    x = gap
    for lbl, col, im in resized:
        draw.rectangle([x, hdr_h + 2, x + im.width, hdr_h + sub_h - 2], fill=(20, 29, 44))
        draw.text((x + 8, hdr_h + 6), lbl, fill=col, font=font_sm)
        canvas.paste(im, (x, hdr_h + sub_h))
        x += im.width + gap

    if out_path is not None:
        out_path.parent.mkdir(parents=True, exist_ok=True)
        canvas.save(out_path, format="JPEG", quality=90)
    return canvas


def _pil_to_b64_jpeg(pil_im: Image.Image, quality: int = 88) -> str:
    buf = io.BytesIO()
    pil_im.convert("RGB").save(buf, format="JPEG", quality=quality)
    return base64.b64encode(buf.getvalue()).decode("ascii")


def _extract_json_obj(raw_text: str) -> dict[str, Any]:
    raw_text = raw_text.strip()
    try:
        return json.loads(raw_text)
    except json.JSONDecodeError:
        m = re.search(r"\{.*\}", raw_text, flags=re.DOTALL)
        if m:
            return json.loads(m.group(0))
        raise


class OllamaVLMJudge:
    """Layer 3 Multimodal Consistency Judge backed by local Ollama (gemma3:12b)."""

    def __init__(
        self,
        model: str = "gemma3:12b",
        endpoint: str = "http://127.0.0.1:11434/api/generate",
        keep_alive: str = "2m",
        timeout_sec: int = 120,
    ) -> None:
        self.model = model
        self.endpoint = endpoint
        self.keep_alive = keep_alive
        self.timeout_sec = timeout_sec

    def unload(self) -> None:
        """Explicitly release Ollama model from GPU VRAM before returning to SDXL."""
        try:
            requests.post(
                self.endpoint,
                json={"model": self.model, "prompt": "", "keep_alive": 0, "stream": False},
                timeout=15,
            )
        except Exception:
            pass

    def _make_pair_ac(self, canon_pil: Image.Image, stylized_pil: Image.Image) -> Image.Image:
        """Isolated A vs C image (without B) so VLM cannot rationalize B ~= C."""
        th, gap, sub = 480, 12, 28
        w1 = max(160, int(round(canon_pil.width * (th / canon_pil.height))))
        w2 = max(160, int(round(stylized_pil.width * (th / stylized_pil.height))))
        im1 = canon_pil.convert("RGB").resize((w1, th), Image.Resampling.LANCZOS)
        im2 = stylized_pil.convert("RGB").resize((w2, th), Image.Resampling.LANCZOS)
        canvas = Image.new("RGB", (w1 + w2 + gap * 3, sub + th + gap), (11, 16, 24))
        draw = ImageDraw.Draw(canvas)
        try:
            font = ImageFont.truetype(r"C:\Windows\Fonts\consolab.ttf", 15)
        except Exception:
            font = ImageFont.load_default()
        draw.text((gap, 6), "LEFT A: CANONICAL CHARACTER", fill=(40, 227, 255), font=font)
        draw.text((gap * 2 + w1, 6), "RIGHT C: GENERATED PANEL", fill=(120, 235, 165), font=font)
        canvas.paste(im1, (gap, sub))
        canvas.paste(im2, (gap * 2 + w1, sub))
        return canvas

    def _call_ollama_json(self, prompt: str, img_b64: str, num_predict: int = 380) -> dict[str, Any]:
        resp = requests.post(
            self.endpoint,
            json={
                "model": self.model,
                "prompt": prompt,
                "images": [img_b64],
                "format": "json",
                "stream": False,
                "keep_alive": self.keep_alive,
                "options": {"temperature": 0.0, "num_predict": num_predict},
            },
            timeout=self.timeout_sec,
        )
        resp.raise_for_status()
        payload = resp.json()
        return _extract_json_obj(payload.get("response", "{}"))

    def _check_identity_pair_ac(
        self,
        canon_pil: Image.Image,
        stylized_pil: Image.Image,
        char_desc: str,
    ) -> dict[str, Any]:
        pair_b64 = _pil_to_b64_jpeg(self._make_pair_ac(canon_pil, stylized_pil))
        id_prompt = (
            "Look at this 2-panel side-by-side image: LEFT (A) is the canonical character reference, "
            "and RIGHT (C) is a newly generated comic panel.\n"
            f"Expected canonical character: {char_desc}.\n"
            "First briefly name what kind of entity/character appears in LEFT (A) and what appears in RIGHT (C).\n"
            "Then answer strictly whether ANY main character visible in RIGHT (C) matches LEFT (A) in species/type "
            "(e.g. bipedal robot vs helmeted human vs bare human face), head/helmet, and signature suit/colors.\n"
            "If LEFT (A) is a robot and RIGHT (C) shows only a human, or if RIGHT (C) shows a completely different "
            "character/suit from LEFT (A), you MUST set same_character=false and identity_score <= 2.\n"
            'Return ONLY valid JSON: {"subject_a": string, "subject_c": string, '
            '"same_character": bool, "identity_score": int, "mismatch_reason": string}'
        )
        parsed = self._call_ollama_json(id_prompt, pair_b64, num_predict=220)
        return {
            "subject_a": str(parsed.get("subject_a", "")).strip(),
            "subject_c": str(parsed.get("subject_c", "")).strip(),
            "same_character": bool(parsed.get("same_character", False)),
            "identity_score": int(np.clip(int(parsed.get("identity_score", 0)), 0, 10)),
            "mismatch_reason": str(parsed.get("mismatch_reason", "")).strip(),
        }

    def judge_panel(
        self,
        panel_id: str,
        char_states: list[CharacterState],
        raw_pil: Image.Image,
        stylized_pil: Image.Image,
        triptych_out_path: Path | None = None,
        shot_scale: str = "medium",
    ) -> dict[str, Any]:
        """Evaluate isolated A vs C identity firewall + A | B | C quality rubric."""
        primary = char_states[0] if char_states else None
        canon_pil: Image.Image | None = None
        canon_path = primary.sheet_for_scale(shot_scale) if primary else None
        if canon_path and Path(canon_path).is_file():
            with Image.open(canon_path) as im:
                canon_pil = im.convert("RGB").copy()

        char_desc = (
            "; ".join(f"{cs.display_name} ({cs.pos_lock})" for cs in char_states)
            if char_states
            else "No recurring character focus (environment / ship panel)"
        )
        triptych = make_comparison_triptych(
            canon_pil=canon_pil,
            raw_pil=raw_pil,
            stylized_pil=stylized_pil,
            title_text=f"{panel_id}  //  {primary.full_key if primary else 'ENVIRONMENT'}",
            out_path=triptych_out_path,
        )
        img_b64 = _pil_to_b64_jpeg(triptych)

        if canon_pil is not None:
            compare_clause = (
                "Look carefully at the side-by-side comparison image labeled "
                "'A: CANONICAL SHEET', 'B: RAW 4K SOURCE', and 'C: GENERATED PANEL'. "
                f"Expected character specification: {char_desc}. "
                "Verify that the subject in C preserves the EXACT species/chassis/helmet/face identity "
                "and wardrobe/color palette shown in A and B, without sudden aging, missing helmets, "
                "changed suit color, melted anatomy, or leftover game UI/subtitles."
            )
        else:
            compare_clause = (
                "Look at 'B: RAW 4K SOURCE' and 'C: GENERATED PANEL'. "
                "Verify clean graphic novel ink stylization, accurate composition vs B, and zero HUD/text."
            )

        prompt = (
            f"You are a strict comic book continuity director. {compare_clause}\n"
            "Score each criterion as an integer 0 to 10 (10 = flawless):\n"
            "- identity: character facial/chassis/species fidelity between A and C\n"
            "- wardrobe_color: suit, armor, skin, hair, and accent colors match A and B\n"
            "- anatomy_geometry: clean proportions, eyes/visor/limbs, no AI distortion\n"
            "- clean_no_hud: zero leftover video-game HUD text, crosshairs, or subtitles in C\n"
            "- comic_style: crisp inked graphic novel lineart and cel shading in C\n\n"
            "Return ONLY valid JSON with exact keys:\n"
            '{"identity": int, "wardrobe_color": int, "anatomy_geometry": int, '
            '"clean_no_hud": int, "comic_style": int, "defects": [string], '
            '"summary": string, "verdict": "PASS" | "RETRY" | "REJECT"}'
        )

        last_err: str | None = None
        for _ in range(2):
            try:
                id_check = (
                    self._check_identity_pair_ac(canon_pil, stylized_pil, char_desc)
                    if canon_pil is not None
                    else {"same_character": True, "identity_score": 10, "subject_a": "", "subject_c": "", "mismatch_reason": ""}
                )
                parsed = self._call_ollama_json(prompt, img_b64, num_predict=380)
                scores = {
                    "identity": min(
                        int(np.clip(int(parsed.get("identity", 0)), 0, 10)),
                        id_check["identity_score"],
                    ),
                    "wardrobe_color": int(np.clip(int(parsed.get("wardrobe_color", 0)), 0, 10)),
                    "anatomy_geometry": int(np.clip(int(parsed.get("anatomy_geometry", 0)), 0, 10)),
                    "clean_no_hud": int(np.clip(int(parsed.get("clean_no_hud", 0)), 0, 10)),
                    "comic_style": int(np.clip(int(parsed.get("comic_style", 0)), 0, 10)),
                }
                defects = [str(d) for d in parsed.get("defects", []) if str(d).strip()]
                if not id_check["same_character"]:
                    scores["identity"] = min(scores["identity"], 2)
                    defects.insert(
                        0,
                        f"IDENTITY MISMATCH (A vs C): '{id_check['subject_a']}' != '{id_check['subject_c']}' "
                        f"({id_check['mismatch_reason']})",
                    )

                vlm_avg = round(sum(scores.values()) / 5.0, 2)
                raw_verdict = str(parsed.get("verdict", "RETRY")).upper()
                min_req = primary.thresholds.min_vlm_score if primary else 7.0

                if (
                    not id_check["same_character"]
                    or scores["identity"] < 6
                    or scores["anatomy_geometry"] < 6
                    or scores["wardrobe_color"] < 5
                    or scores["clean_no_hud"] < 5
                ):
                    verdict = "REJECT"
                elif (
                    scores["identity"] >= 7
                    and scores["wardrobe_color"] >= 7
                    and scores["anatomy_geometry"] >= 7
                    and scores["clean_no_hud"] >= 8
                    and scores["comic_style"] >= 6
                    and vlm_avg >= min_req
                ):
                    verdict = "PASS"
                else:
                    verdict = "RETRY"

                return {
                    **scores,
                    "vlm_avg": vlm_avg,
                    "same_character": id_check["same_character"],
                    "subject_a": id_check["subject_a"],
                    "subject_c": id_check["subject_c"],
                    "defects": defects,
                    "summary": str(parsed.get("summary", "")).strip(),
                    "raw_verdict": raw_verdict,
                    "verdict": verdict,
                    "model": self.model,
                    "error": None,
                }
            except Exception as exc:  # noqa: BLE001
                last_err = str(exc)

        return {
            "identity": 0,
            "wardrobe_color": 0,
            "anatomy_geometry": 0,
            "clean_no_hud": 0,
            "comic_style": 0,
            "vlm_avg": 0.0,
            "defects": [f"VLM error: {last_err}"],
            "summary": "VLM judge failed to return valid JSON.",
            "verdict": "RETRY",
            "model": self.model,
            "error": last_err,
        }


def evaluate_composite_score(
    layer2: dict[str, Any],
    layer3: dict[str, Any] | None,
    char_state: CharacterState | None,
) -> tuple[float, str]:
    """Compute a unified 0..100 score and GREEN / AMBER / RED gate status."""
    thr = char_state.thresholds if char_state else ConsistencyThresholds()

    dino_canon = layer2.get("dino_canon")
    dino_raw = float(layer2.get("dino_raw", 0.0))
    ssim_v = float(layer2.get("ssim", 0.0))
    color_v = float(layer2.get("color_corr", 0.0))
    canny_v = float(layer2.get("canny_iou", 0.0))

    id_component = (
        0.55 * float(dino_canon) + 0.45 * dino_raw
        if dino_canon is not None
        else dino_raw
    )
    l2_norm = (
        0.48 * np.clip((id_component - 0.30) / 0.65, 0.0, 1.0)
        + 0.22 * np.clip((ssim_v - 0.20) / 0.65, 0.0, 1.0)
        + 0.16 * np.clip((color_v + 0.20) / 1.15, 0.0, 1.0)
        + 0.14 * np.clip((canny_v - 0.15) / 0.65, 0.0, 1.0)
    ) * 100.0

    if layer3 is None or layer3.get("error"):
        score = float(round(l2_norm, 1))
        if layer2["status"] == "FAIL":
            return score, "RED"
        return score, ("AMBER" if layer2["status"] == "WARN" else "GREEN")

    vlm_avg = float(layer3.get("vlm_avg", 0.0))
    vlm_norm = np.clip(vlm_avg * 10.0, 0.0, 100.0)
    score = float(round(0.45 * l2_norm + 0.55 * vlm_norm, 1))

    if (
        layer2["status"] == "FAIL"
        or layer3.get("verdict") == "REJECT"
        or int(layer3.get("identity", 0)) < 5
        or int(layer3.get("anatomy_geometry", 0)) < 5
    ):
        return score, "RED"

    if (
        layer2["status"] == "WARN"
        or layer3.get("verdict") == "RETRY"
        or vlm_avg < thr.min_vlm_score
    ):
        return score, "AMBER"

    return score, "GREEN"
