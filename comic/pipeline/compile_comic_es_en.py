# -*- coding: utf-8 -*-
"""
compile_comic_es_en.py
======================
Enforces the ComicGuard v1 hard publication gate (RED == 0) and compiles the
36-page bilingual (ES + EN) graphic novel for "El Secreto de Vasco / Vasco's Secret"
into print-grade PDF, CBZ, HTML, and 12-page visual QA contact sheets.

Run with system Python (PyMuPDF + Playwright):
  python comic_vascos_secret\\compile_comic_es_en.py
"""

from __future__ import annotations

import argparse
import base64
import html
import json
import math
import pathlib
import sys
import tempfile
import zipfile
from pathlib import Path
from typing import Any

import pymupdf as fitz
from PIL import Image, ImageDraw, ImageFont
from playwright.sync_api import sync_playwright

sys.stdout.reconfigure(encoding="utf-8")

COMIC_DIR = pathlib.Path(__file__).resolve().parent
ROOT_DIR = COMIC_DIR.parent
CP77_PIPELINE = pathlib.Path(r"C:\Users\educa\Documents\Mods_cyberpunk2077\build\github_netrunners_creed\comic\pipeline")

sys.path.insert(0, str(ROOT_DIR))
sys.path.insert(0, str(CP77_PIPELINE))

from comic_engine_v2 import CHROME_CANDIDATES, FONTS, LAYOUTS  # noqa: E402
from comic_guard.report_and_gate import enforce_publication_gate  # noqa: E402

PAGE_W_PX = 794
PAGE_H_PX = 1191

STORYBOARD_JSON = COMIC_DIR / "storyboard_vascos_secret.json"
GUARDED_DIR = COMIC_DIR / "output_guarded"
PANELS_DIR = GUARDED_DIR / "panels"
REPORT_JSON = GUARDED_DIR / "consistency_report.json"
OUT_FINAL_DIR = COMIC_DIR / "output_final"

SPEAKER_ACCENTS = {
    "VASCO": "#e5a93b",
    "PLAYER": "#c8372d",
    "GIDEON": "#28e3ff",
    "STROUD": "#f5b841",
    "CODEX": "#33b6ff",
    "RAIDER": "#e63946",
    "AMOLI": "#6be3b0",
}

_PIL_FONT_CACHE: dict[tuple[str, int], ImageFont.FreeTypeFont] = {}


def _get_pil_font(size_px: int, mono: bool = False) -> ImageFont.FreeTypeFont:
    key = ("mono" if mono else "sans", size_px)
    f = _PIL_FONT_CACHE.get(key)
    if f is None:
        fpath = FONTS["ConsolasBold"] if (mono and Path(FONTS["ConsolasBold"]).exists()) else FONTS["Bahnschrift"]
        try:
            f = ImageFont.truetype(fpath, size_px)
        except Exception:
            f = ImageFont.load_default()
        _PIL_FONT_CACHE[key] = f
    return f


def _measure_text(text: str, font_px: int, max_text_w: float, mono: bool = False) -> tuple[list[str], float, float]:
    font = _get_pil_font(font_px, mono=mono)
    lines: list[str] = []
    for para in text.split("\n"):
        words = para.split()
        if not words:
            lines.append("")
            continue
        cur = words[0]
        for w in words[1:]:
            test = cur + " " + w
            if font.getlength(test) * 1.08 <= max_text_w:
                cur = test
            else:
                lines.append(cur)
                cur = w
        lines.append(cur)
    lw = max((font.getlength(ln) * 1.08 for ln in lines), default=40.0)
    lh = font_px * 1.24
    return lines, lw, max(lh, len(lines) * lh)


def _super_ellipse_path(cx: float, cy: float, rx: float, ry: float, exp_n: float = 2.8) -> str:
    pts = []
    for i in range(44):
        ang = (i / 44.0) * math.tau
        ca, sa = math.cos(ang), math.sin(ang)
        x = cx + math.copysign(abs(ca) ** (2.0 / exp_n), ca) * rx
        y = cy + math.copysign(abs(sa) ** (2.0 / exp_n), sa) * ry
        pts.append(f"{'M' if i == 0 else 'L'}{x:.1f},{y:.1f}")
    return " ".join(pts) + " Z"


def _serrated_oval_path(cx: float, cy: float, rx: float, ry: float, teeth: int = 24, spike: float = 6.5) -> str:
    pts = []
    n = teeth * 2
    for i in range(n):
        ang = (i / n) * math.tau
        rad_x = rx + (spike if i % 2 == 0 else -1.5)
        rad_y = ry + (spike if i % 2 == 0 else -1.5)
        x = cx + math.cos(ang) * rad_x
        y = cy + math.sin(ang) * rad_y
        pts.append(f"{'M' if i == 0 else 'L'}{x:.1f},{y:.1f}")
    return " ".join(pts) + " Z"


def _curved_tail_path(cx: float, cy: float, rx: float, ry: float, tx: float, ty: float, curve: float = 0.16) -> str:
    dx, dy = tx - cx, ty - cy
    dist = math.hypot(dx, dy)
    if dist < 24.0:
        return ""
    ux, uy = dx / dist, dy / dist
    px, py = -uy, ux
    base_half = min(13.0, max(7.0, rx * 0.16))
    bx0, by0 = cx + ux * (rx * 0.48), cy + uy * (ry * 0.48)
    p1x, p1y = bx0 + px * base_half, by0 + py * base_half
    p2x, p2y = bx0 - px * base_half, by0 - py * base_half
    c1x = (p1x + tx) * 0.5 + px * dist * curve
    c1y = (p1y + ty) * 0.5 + py * dist * curve
    c2x = (p2x + tx) * 0.5 + px * dist * (curve * 0.4)
    c2y = (p2y + ty) * 0.5 + py * dist * (curve * 0.4)
    return f"M{p1x:.1f},{p1y:.1f} Q{c1x:.1f},{c1y:.1f} {tx:.1f},{ty:.1f} Q{c2x:.1f},{c2y:.1f} {p2x:.1f},{p2y:.1f} Z"


def _lightning_tail_path(cx: float, cy: float, rx: float, ry: float, tx: float, ty: float) -> str:
    dx, dy = tx - cx, ty - cy
    dist = math.hypot(dx, dy)
    if dist < 26.0:
        return ""
    ux, uy = dx / dist, dy / dist
    px, py = -uy, ux
    bx, by = cx + ux * (rx * 0.55), cy + uy * (ry * 0.55)
    mx, my = (bx + tx) * 0.5 + px * 9.0, (by + ty) * 0.5 + py * 9.0
    m2x, m2y = (bx + tx) * 0.5 - px * 6.0, (by + ty) * 0.5 - py * 6.0
    return f"M{bx+px*7:.1f},{by+py*7:.1f} L{mx:.1f},{my:.1f} L{tx:.1f},{ty:.1f} L{m2x:.1f},{m2y:.1f} L{bx-px*7:.1f},{by-py*7:.1f} Z"


def _render_panel_overlays(
    pan: dict,
    lang: str,
    sx: float,
    sy: float,
    pw: float,
    ph: float,
) -> str:
    svg_halos: list[str] = []
    svg_outlines: list[str] = []
    svg_fills: list[str] = []
    html_nodes: list[str] = []

    for b in pan.get("balloons", []):
        btype = b.get("type", "speech")
        spk = b.get("speaker", "VASCO").upper()
        accent = SPEAKER_ACCENTS.get(spk, "#e5a93b")
        raw_txt = b.get(lang, "")
        if not raw_txt:
            continue

        if btype in ("caption", "caption_warm"):
            bx = sx + float(b["x"]) * pw
            by = sy + float(b["y"]) * ph
            mw = min(pw - 14.0, float(b.get("w", 0.90)) * pw)
            bx = max(sx + 6.0, min(sx + pw - mw - 6.0, bx))
            if float(b["y"]) >= 0.72:
                # Anchor bottom-aligned captions neatly above bottom panel edge
                fpx = 11.2 if pw > 520 else 10.4
                lines, _, th = _measure_text(raw_txt, int(round(fpx)), mw - 16.0, mono=False)
                est_h = th + 12.0
                by = min(by, sy + ph - est_h - 6.0)
            else:
                fpx = 11.4 if pw > 520 else 10.6
            by = max(sy + 5.0, by)

            is_warm = btype == "caption_warm"
            bg = "rgba(28, 19, 10, 0.93)" if is_warm else "rgba(11, 18, 28, 0.93)"
            border = "#e5a93b" if is_warm else accent
            esc = html.escape(raw_txt).replace("\n", "<br>")
            html_nodes.append(
                f'<div class="caption-box" style="left:{bx:.1f}px;top:{by:.1f}px;max-width:{mw:.1f}px;'
                f'background:{bg};color:#f6f3ec;border:1.8px solid {border};border-left:5px solid {border};'
                f'font-size:{fpx:.1f}px;">{esc}</div>'
            )
            continue

        # Speech / Holo / Radio / Thought SVG bubbles
        mono = btype in ("holo", "radio")
        font_px = 11 if pw >= 350 else 10
        max_tw = min(pw - 36.0, max(125.0, float(b.get("w", 0.84)) * pw - 24.0))
        lines, lw, th = _measure_text(raw_txt, font_px, max_tw, mono=mono)
        has_chip = spk != ""
        chip_h = 11.0 if has_chip else 0.0

        rx = max(58.0, lw * 0.5 + 18.0)
        ry = max(23.0, (th + chip_h) * 0.5 + 12.0)
        rx = min(rx, pw * 0.46)
        ry = min(ry, ph * 0.36)

        cx = sx + float(b["x"]) * pw + rx
        cy = sy + float(b["y"]) * ph + ry
        cx = max(sx + rx + 6.0, min(sx + pw - rx - 6.0, cx))
        cy = max(sy + ry + 6.0, min(sy + ph - ry - 6.0, cy))

        if btype == "holo":
            fill_col, stroke_col, text_col, sw = "rgba(9, 24, 38, 0.94)", "#28e3ff", "#ddf9ff", 1.9
            path_d = _serrated_oval_path(cx, cy, rx, ry, teeth=22, spike=5.5)
        elif btype == "radio":
            fill_col, stroke_col, text_col, sw = "rgba(18, 22, 34, 0.95)", accent, "#f4f6fc", 2.0
            path_d = _serrated_oval_path(cx, cy, rx, ry, teeth=24, spike=4.5)
        elif btype == "thought":
            fill_col, stroke_col, text_col, sw = "#f5f8fc", "#2a3548", "#101622", 1.8
            path_d = _super_ellipse_path(cx, cy, rx, ry, exp_n=2.4)
        else:
            fill_col, stroke_col, text_col, sw = "#fffef9", "#0b0d14", "#0b0d14", 2.0
            path_d = _super_ellipse_path(cx, cy, rx, ry, exp_n=2.8)

        tail_d = ""
        thought_dots = ""
        tail = b.get("tail")
        if tail and len(tail) == 2:
            tx = sx + float(tail[0]) * pw
            ty = sy + float(tail[1]) * ph
            if btype == "thought":
                for frac, rad in [(0.52, 5.0), (0.74, 3.2)]:
                    dx = cx + (tx - cx) * frac
                    dy = cy + (ty - cy) * frac
                    thought_dots += f'<circle cx="{dx:.1f}" cy="{dy:.1f}" r="{rad}" fill="{fill_col}" stroke="{stroke_col}" stroke-width="1.7"/>'
            elif btype in ("holo", "radio"):
                tail_d = _lightning_tail_path(cx, cy, rx, ry, tx, ty)
            else:
                tail_d = _curved_tail_path(cx, cy, rx, ry, tx, ty)

        if btype == "speech":
            svg_halos.append(
                f'<path d="{path_d}" fill="none" stroke="{accent}" stroke-width="{sw*2+3.4:.1f}" stroke-opacity="0.42"/>'
            )
            if tail_d:
                svg_halos.append(
                    f'<path d="{tail_d}" fill="none" stroke="{accent}" stroke-width="{sw*2+3.4:.1f}" stroke-opacity="0.42"/>'
                )

        svg_outlines.append(
            f'<path d="{path_d}" fill="{fill_col}" stroke="{stroke_col}" stroke-width="{sw*2:.1f}" stroke-linejoin="round"/>'
        )
        if tail_d:
            svg_outlines.append(
                f'<path d="{tail_d}" fill="{fill_col}" stroke="{stroke_col}" stroke-width="{sw*2:.1f}" stroke-linejoin="round"/>'
            )
        svg_fills.append(f'<path d="{path_d}" fill="{fill_col}" stroke="none"/>')
        if tail_d:
            svg_fills.append(f'<path d="{tail_d}" fill="{fill_col}" stroke="none"/>')
        if thought_dots:
            svg_fills.append(thought_dots)

        box_w = max(84.0, lw + 10.0)
        box_h = max(20.0, th + chip_h + 2.0)
        t_left = cx - box_w * 0.5
        t_top = cy - box_h * 0.5 - 1.0
        esc_lines = "<br>".join(html.escape(ln) for ln in lines)
        chip_html = ""
        if has_chip:
            label_tag = f"COMMS · {spk}" if btype == "radio" else spk
            chip_col = "#0b2238" if btype == "speech" else accent
            if btype == "thought":
                chip_col = "#3d4e68"
            chip_html = f'<div class="radio-kicker" style="color:{chip_col};">&#9679; {html.escape(label_tag)}</div>'

        fam = "'ConsolasBold', monospace" if mono else "'Bahnschrift', sans-serif"
        wt = "700" if mono else "600"
        it = "font-style:italic;" if btype == "thought" else ""
        html_nodes.append(
            f'<div class="svg-text-box" style="left:{t_left:.1f}px;top:{t_top:.1f}px;width:{box_w:.1f}px;'
            f'color:{text_col};font-family:{fam};font-weight:{wt};font-size:{font_px}px;{it}">'
            f'{chip_html}{esc_lines}</div>'
        )

    # Optional dynamic SFX callout
    sfx = pan.get("sfx")
    if sfx:
        sxx = sx + float(sfx["x"]) * pw
        sxy = sy + float(sfx["y"]) * ph
        col = sfx.get("color", "#fcee0a")
        html_nodes.append(
            f'<div class="sfx-box" style="left:{sxx:.1f}px;top:{sxy:.1f}px;color:{col};'
            f'font-size:27px;transform:rotate(-7deg);">{html.escape(sfx["text"])}</div>'
        )

    svg_block = ""
    if svg_halos or svg_outlines or svg_fills:
        svg_block = (
            f'<svg class="balloons-svg" width="{PAGE_W_PX}" height="{PAGE_H_PX}" '
            f'viewBox="0 0 {PAGE_W_PX} {PAGE_H_PX}">'
            f'<g filter="url(#inkDropShadow)">{"".join(svg_halos)}{"".join(svg_outlines)}</g>'
            f'{"".join(svg_fills)}'
            f'</svg>'
        )
    return svg_block + "".join(html_nodes)


def _render_chrome(page: dict, p_num: int, lang: str) -> str:
    lay = page["layout"]
    if lay == "cover_full_bleed":
        series = "CRÓNICAS DE CONSTELACIÓN  //  EDICIÓN PIONERO" if lang == "es" else "CONSTELLATION CHRONICLES  //  PIONEER EDITION"
        title = html.escape(page[f"title_{lang}"])
        sub = html.escape(page[f"subtitle_{lang}"])
        tag = (
            "«Walter Stroud y Barrett ocultaron una red galáctica en mi núcleo. Esta es nuestra historia.» — VASCO"
            if lang == "es"
            else "\"Walter Stroud and Barrett hid an interstellar supply protocol inside my core. This is our chronicle.\" — VASCO"
        )
        badge = html.escape(page[f"badge_{lang}"])
        return f"""
        <div class="cover-top-grad"></div>
        <div class="cover-header">
          <div class="cover-issue">STARFIELD EXPANSION  ·  36 PAGES</div>
          <div class="cover-series">{series}</div>
          <div class="cover-title">{title}</div>
          <div class="cover-subtitle">{sub}</div>
        </div>
        <div class="cover-bottom-grad"></div>
        <div class="cover-footer">
          <div class="cover-tagline">{tag}</div>
          <div class="cover-badge">{badge}  ·  HTTPS://0UTKAST.GITHUB.IO/</div>
        </div>"""

    if lay == "dossier_cast":
        head = html.escape(page[f"header_{lang}"])
        sub = (
            "Sistema Alfa Centauri → Narion · Personajes y naves bloqueados bajo ComicGuard v1"
            if lang == "es"
            else "Alpha Centauri → Narion System · Canonical cast & starship locked under ComicGuard v1"
        )
        return f"""
        <div class="dossier-banner">
          <div class="db-kicker">CONSTELLATION ARCHIVE // TELEMETRY-01</div>
          <div class="db-title">{head}</div>
          <div class="db-sub">{sub}</div>
        </div>"""

    if lay == "chapter_opener_3":
        kicker = html.escape(page.get(f"chapter_{lang}", "CHAPTER"))
        title = html.escape(page.get(f"chapter_title_{lang}", ""))
        return f"""
        <div class="chapter-header-bar">
          <span class="ch-kicker">{kicker}</span>
          <span class="ch-title">{title}</span>
        </div>"""

    if lay == "back_cover":
        title = html.escape(page[f"title_{lang}"])
        syn = html.escape(page[f"synopsis_{lang}"])
        cred = html.escape(page[f"credits_{lang}"])
        return f"""
        <div class="back-scrim"></div>
        <div class="back-card">
          <div>
            <div class="back-kicker">STARFIELD  ·  CONSTELLATION ARCHIVE</div>
            <div class="back-title">{title}</div>
          </div>
          <div class="back-blurb">{syn}</div>
          <div class="back-credits">{cred}</div>
          <div class="back-barcode">
            <span>100% OPEN PERMISSIONS · FREE ON NEXUS MODS</span>
            <span>36 PAGES · ES / EN</span>
          </div>
        </div>"""

    return ""


def _img_src(path: Path, embed_b64: bool) -> str:
    if not embed_b64:
        return path.resolve().as_uri()
    raw = path.read_bytes()
    return f"data:image/jpeg;base64,{base64.b64encode(raw).decode('ascii')}"


def _adjusted_slots(layout_name: str) -> list[dict]:
    slots = [dict(s) for s in LAYOUTS[layout_name]]
    if layout_name == "chapter_opener_3":
        # Reserve clean 64px top bar for chapter banner so slot 0 captions never collide
        slots[0]["y"] = 96
        slots[0]["h"] = 517
    return slots


def render_page_html(page: dict, p_num: int, lang: str, embed_b64: bool) -> str:
    lay = page["layout"]
    slots = _adjusted_slots(lay)
    is_bleed = any(s.get("bleed") for s in slots)
    is_dark = bool(is_bleed or page.get("dark_paper"))
    bg_cls = "page-dark" if is_dark else "page-paper"

    layers: list[str] = []
    overlays: list[str] = []

    for idx, (slot, pan) in enumerate(zip(slots, page["panels"])):
        img_p = PANELS_DIR / f"{page['id']}_p{idx}.jpg"
        if not img_p.is_file():
            raise FileNotFoundError(f"Missing guarded panel image: {img_p}")
        src = _img_src(img_p, embed_b64)
        sx, sy, sw, sh = slot["x"], slot["y"], slot["w"], slot["h"]

        if "poly" in slot:
            pts_pct = ", ".join(
                f"{((px - sx) / sw) * 100:.2f}% {((py - sy) / sh) * 100:.2f}%"
                for px, py in slot["poly"]
            )
            pts_svg = " ".join(f"{px - sx},{py - sy}" for px, py in slot["poly"])
            layers.append(
                f'<div class="panel-poly-wrap" style="left:{sx}px;top:{sy}px;width:{sw}px;height:{sh}px;">'
                f'<img src="{src}" style="clip-path:polygon({pts_pct});width:100%;height:100%;object-fit:cover;display:block;"/>'
                f'<svg class="poly-border" width="{sw}" height="{sh}" viewBox="0 0 {sw} {sh}">'
                f'<polygon points="{pts_svg}" fill="none" stroke="#090a0f" stroke-width="3.5" stroke-linejoin="miter"/></svg>'
                f'</div>'
            )
        else:
            cls = "panel-bleed" if slot.get("bleed") else "panel-frame"
            layers.append(
                f'<div class="{cls}" style="left:{sx}px;top:{sy}px;width:{sw}px;height:{sh}px;">'
                f'<img src="{src}" style="width:100%;height:100%;object-fit:cover;display:block;"/>'
                f'</div>'
            )

        overlays.append(_render_panel_overlays(pan, lang, sx, sy, sw, sh))

    chrome = _render_chrome(page, p_num, lang)
    footer = ""
    if 2 <= p_num <= 35:
        run_head = (
            "EL SECRETO DE VASCO  ·  EL PROTOCOLO PIONERO"
            if lang == "es"
            else "VASCO'S SECRET  ·  THE PIONEER PROTOCOL"
        )
        footer = f'<div class="page-footer"><span>{run_head}</span><span class="pf-num">{p_num:02d}</span></div>'

    return f'<section class="comic-page {bg_cls}">\n{"".join(layers)}\n{"".join(overlays)}\n{chrome}\n{footer}\n</section>'


def full_css() -> str:
    font_rules = []
    for fam, fpath in FONTS.items():
        if Path(fpath).exists():
            font_rules.append(f"@font-face {{ font-family: '{fam}'; src: url('{Path(fpath).as_uri()}'); }}")
    return f"""
{chr(10).join(font_rules)}
@page {{ size: {PAGE_W_PX}px {PAGE_H_PX}px; margin: 0; }}
* {{ box-sizing: border-box; margin: 0; padding: 0; }}
body {{ background: #f2efe4; font-family: 'Bahnschrift', 'Segoe UI', sans-serif; -webkit-print-color-adjust: exact; print-color-adjust: exact; }}
.comic-page {{ position: relative; width: {PAGE_W_PX}px; height: {PAGE_H_PX}px; overflow: hidden; page-break-after: always; break-after: page; }}
.page-paper {{ background: #f2efe4; }}
.page-dark {{ background: #0b1019; }}
.panel-frame {{ position: absolute; border: 3px solid #090b10; background: #0e121b; overflow: hidden; box-shadow: 2px 2px 0 rgba(0,0,0,0.22); }}
.page-dark .panel-frame {{ border: 3px solid #24344d; box-shadow: 0 0 12px rgba(40,227,255,0.14); }}
.panel-bleed {{ position: absolute; border: none; background: #090a0f; overflow: hidden; }}
.panel-poly-wrap {{ position: absolute; overflow: visible; }}
.poly-border {{ position: absolute; left: 0; top: 0; pointer-events: none; z-index: 4; }}
.balloons-svg {{ position: absolute; left: 0; top: 0; width: {PAGE_W_PX}px; height: {PAGE_H_PX}px; pointer-events: none; z-index: 15; }}
.svg-text-box {{ position: absolute; z-index: 16; text-align: center; line-height: 1.22; pointer-events: none; }}
.radio-kicker {{ font-family: 'ConsolasBold', monospace; font-size: 8.0px; letter-spacing: 0.8px; margin-bottom: 1.5px; }}
.caption-box {{ position: absolute; z-index: 17; padding: 5px 9px; font-family: 'Bahnschrift', sans-serif; font-weight: 700; line-height: 1.22; border-radius: 2px; box-shadow: 2px 2px 0 rgba(0,0,0,0.45); }}
.sfx-box {{ position: absolute; z-index: 18; font-family: 'Bangers', 'BebasNeue', sans-serif; font-weight: 900; letter-spacing: 1.5px; text-shadow: -2px -2px 0 #090a0f, 2px -2px 0 #090a0f, -2px 2px 0 #090a0f, 2px 2px 0 #090a0f, 4px 4px 0 #c8372d; }}
.page-footer {{ position: absolute; left: 28px; right: 28px; bottom: 5px; display: flex; justify-content: space-between; align-items: center; font-family: 'AgencyBold', 'Bahnschrift', sans-serif; font-size: 10px; letter-spacing: 1.2px; color: #3a404f; z-index: 20; }}
.page-dark .page-footer {{ color: #9ea8bd; }}
.pf-num {{ background: #0d0f14; color: #e5a93b; padding: 1px 7px; font-weight: 800; border-radius: 2px; }}
.cover-top-grad {{ position: absolute; left: 0; top: 0; width: 100%; height: 340px; background: linear-gradient(180deg, rgba(6,8,14,0.92) 0%, rgba(6,8,14,0.62) 60%, rgba(6,8,14,0) 100%); z-index: 12; }}
.cover-bottom-grad {{ position: absolute; left: 0; bottom: 0; width: 100%; height: 220px; background: linear-gradient(0deg, rgba(6,8,14,0.94) 0%, rgba(6,8,14,0.60) 58%, rgba(6,8,14,0) 100%); z-index: 12; }}
.cover-header {{ position: absolute; left: 32px; right: 32px; top: 28px; z-index: 18; }}
.cover-issue {{ display: inline-block; background: #e5a93b; color: #080b10; font-family: 'AgencyBold', sans-serif; font-size: 13px; font-weight: 900; letter-spacing: 1.5px; padding: 3px 10px; border: 2px solid #090a0f; margin-bottom: 10px; }}
.cover-series {{ font-family: 'AgencyBold', sans-serif; font-size: 18px; letter-spacing: 4px; color: #28e3ff; text-shadow: 0 2px 6px rgba(0,0,0,0.9); }}
.cover-title {{ font-family: 'Bangers', 'BebasNeue', sans-serif; font-size: 68px; line-height: 0.94; letter-spacing: 2px; color: #fcee0a; text-shadow: 4px 4px 0 #090a0f, -2px -2px 0 #090a0f; margin-top: 2px; }}
.cover-subtitle {{ font-family: 'BebasNeue', 'AgencyBold', sans-serif; font-size: 26px; letter-spacing: 2.5px; color: #ffffff; text-shadow: 2px 2px 0 #090a0f; margin-top: 4px; }}
.cover-footer {{ position: absolute; left: 32px; right: 32px; bottom: 26px; z-index: 18; }}
.cover-tagline {{ font-family: 'Bahnschrift', sans-serif; font-size: 15px; font-weight: 700; color: #f4f6fc; background: rgba(9,11,17,0.86); border-left: 5px solid #e5a93b; padding: 8px 14px; margin-bottom: 10px; }}
.cover-badge {{ font-family: 'ConsolasBold', monospace; font-size: 11px; letter-spacing: 1.4px; color: #b7c4d8; }}
.dossier-banner {{ position: absolute; left: 28px; top: 28px; width: 738px; height: 106px; background: #0d131f; color: #f6f4ec; border: 3px solid #090a0f; border-left: 10px solid #e5a93b; padding: 12px 18px; z-index: 18; }}
.db-kicker {{ font-family: 'ConsolasBold', monospace; font-size: 11px; color: #28e3ff; letter-spacing: 1.8px; }}
.db-title {{ font-family: 'Bangers', 'BebasNeue', sans-serif; font-size: 36px; letter-spacing: 1.5px; color: #e5a93b; line-height: 1.05; }}
.db-sub {{ font-size: 13px; color: #d6deec; font-weight: 600; }}
.chapter-header-bar {{ position: absolute; left: 28px; top: 28px; width: 738px; height: 58px; background: #0d131f; border: 2.5px solid #090a0f; border-left: 10px solid #e5a93b; display: flex; align-items: center; gap: 16px; padding: 0 18px; z-index: 18; box-shadow: 2px 2px 0 rgba(0,0,0,0.22); }}
.ch-kicker {{ background: #e5a93b; color: #0b1019; font-family: 'ConsolasBold', monospace; font-size: 12px; font-weight: 900; padding: 3px 10px; letter-spacing: 1.2px; }}
.ch-title {{ font-family: 'Bangers', 'BebasNeue', sans-serif; font-size: 30px; letter-spacing: 1.5px; color: #f6f3ec; }}
.back-scrim {{ position: absolute; inset: 0; background: linear-gradient(180deg, rgba(8,10,16,0.72) 0%, rgba(8,10,16,0.88) 55%, rgba(8,10,16,0.95) 100%); z-index: 12; }}
.back-card {{ position: absolute; left: 58px; right: 58px; top: 170px; bottom: 84px; z-index: 18; display: flex; flex-direction: column; justify-content: space-between; background: rgba(13, 16, 24, 0.90); border: 3px solid #e5a93b; padding: 36px 34px; box-shadow: 8px 8px 0 rgba(0,0,0,0.7); }}
.back-kicker {{ font-family: 'ConsolasBold', monospace; font-size: 12px; color: #28e3ff; letter-spacing: 2px; margin-bottom: 8px; }}
.back-title {{ font-family: 'Bangers', 'BebasNeue', sans-serif; font-size: 46px; color: #fcee0a; line-height: 1.05; margin-bottom: 18px; }}
.back-blurb {{ font-size: 15.5px; line-height: 1.52; color: #eef2fa; border-left: 4px solid #c8372d; padding-left: 16px; }}
.back-credits {{ font-family: 'ConsolasBold', monospace; font-size: 11.5px; line-height: 1.5; color: #b7c3d8; border-top: 1px solid #303a50; padding-top: 16px; }}
.back-barcode {{ display: flex; justify-content: space-between; background: #e5a93b; color: #090a0f; font-family: 'AgencyBold', sans-serif; font-size: 12px; font-weight: 800; letter-spacing: 1.5px; padding: 6px 12px; }}
"""


SVG_DEFS = """<svg width="0" height="0" style="position:absolute;"><defs>
<filter id="inkDropShadow" x="-10%" y="-10%" width="125%" height="125%">
<feDropShadow dx="1.5" dy="1.8" stdDeviation="0.4" flood-color="#050609" flood-opacity="0.72"/>
</filter></defs></svg>"""


def find_browser() -> str | None:
    for p in CHROME_CANDIDATES:
        if p.exists():
            return str(p)
    return None


def build_qa_sheets(page_pngs: list[Path], out_dir: Path, lang: str, per_sheet: int = 12, cols: int = 4) -> None:
    tw, th, pad, hdr = 420, 630, 14, 26
    try:
        font = ImageFont.truetype(r"C:\Windows\Fonts\consolab.ttf", 14)
    except Exception:
        font = ImageFont.load_default()

    total_pages = len(page_pngs)
    total_sheets = math.ceil(total_pages / per_sheet)
    for s_idx in range(total_sheets):
        start_i = s_idx * per_sheet
        chunk = page_pngs[start_i : start_i + per_sheet]
        end_p = start_i + len(chunk)
        rows = math.ceil(len(chunk) / cols)
        canvas = Image.new("RGB", (pad + cols * (tw + pad), pad + rows * (th + hdr + pad)), (14, 18, 26))
        draw = ImageDraw.Draw(canvas)
        for i, png in enumerate(chunk):
            r, c = divmod(i, cols)
            x = pad + c * (tw + pad)
            y = pad + r * (th + hdr + pad)
            with Image.open(png) as im:
                canvas.paste(im.convert("RGB").resize((tw, th), Image.Resampling.LANCZOS), (x, y + hdr))
            draw.rectangle([x, y, x + tw, y + hdr], fill=(24, 32, 46))
            draw.text((x + 8, y + 5), png.stem, fill=(229, 169, 59), font=font)
        qa_p = out_dir / f"qa_{lang}_p{start_i+1:02d}_{end_p:02d}.jpg"
        canvas.save(qa_p, quality=88)
        print(f"[qa:{lang}] wrote {qa_p.name}")


def compile_language(sb: dict, lang: str, prefix: str) -> dict[str, Any]:
    OUT_FINAL_DIR.mkdir(parents=True, exist_ok=True)
    pages_dir = OUT_FINAL_DIR / f"pages_{lang}"
    pages_dir.mkdir(parents=True, exist_ok=True)

    css = full_css()
    pages = sb["pages"]
    pdf_path = OUT_FINAL_DIR / f"{prefix}.pdf"
    cbz_path = OUT_FINAL_DIR / f"{prefix}.cbz"
    html_path = OUT_FINAL_DIR / f"{prefix}.html"

    all_secs = [render_page_html(pg, idx, lang, embed_b64=False) for idx, pg in enumerate(pages, start=1)]
    html_path.write_text(
        f"<!DOCTYPE html><html lang='{lang}'><head><meta charset='utf-8'><title>{html.escape(sb[f'title_{lang}'])}</title>"
        f"<style>{css}</style></head><body>{SVG_DEFS}{''.join(all_secs)}</body></html>",
        encoding="utf-8",
    )

    exe = find_browser()
    merged = fitz.open()
    page_pngs: list[Path] = []
    with tempfile.TemporaryDirectory() as tmp:
        tmp_dir = Path(tmp)
        with sync_playwright() as pw:
            kw: dict[str, Any] = {"headless": True}
            if exe:
                kw["executable_path"] = exe
            browser = pw.chromium.launch(**kw)
            ctx = browser.new_context(viewport={"width": PAGE_W_PX, "height": PAGE_H_PX}, device_scale_factor=2.0)
            tab = ctx.new_page()
            for idx, pg in enumerate(pages, start=1):
                sec = render_page_html(pg, idx, lang, embed_b64=True)
                doc = (
                    f"<!DOCTYPE html><html lang='{lang}'><head><meta charset='utf-8'>"
                    f"<style>{css}</style></head><body>{SVG_DEFS}{sec}</body></html>"
                )
                tab.set_content(doc, wait_until="load")
                tab.evaluate("document.fonts.ready")
                png_out = pages_dir / f"{lang}_p{idx:02d}_{pg['id']}.png"
                tab.screenshot(path=str(png_out), type="png")
                page_pngs.append(png_out)

                spdf = tmp_dir / f"p{idx:02d}.pdf"
                tab.pdf(
                    path=str(spdf),
                    width=f"{PAGE_W_PX}px",
                    height=f"{PAGE_H_PX}px",
                    margin={"top": "0px", "right": "0px", "bottom": "0px", "left": "0px"},
                    print_background=True,
                )
                with fitz.open(spdf) as d_p:
                    merged.insert_pdf(d_p)
            browser.close()

    merged.save(str(pdf_path), deflate=True, garbage=3)
    page_count = merged.page_count
    merged.close()

    with zipfile.ZipFile(cbz_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for png in page_pngs:
            zf.write(png, arcname=png.name)

    build_qa_sheets(page_pngs, OUT_FINAL_DIR, lang)
    pdf_mb = pdf_path.stat().st_size / (1024 * 1024)
    cbz_mb = cbz_path.stat().st_size / (1024 * 1024)
    print(f"[COMPILED:{lang}] PDF={pdf_path.name} ({pdf_mb:.1f} MB, {page_count} pp) | CBZ={cbz_path.name} ({cbz_mb:.1f} MB)")
    return {"pdf": pdf_path, "cbz": cbz_path, "pages": page_count, "pdf_mb": round(pdf_mb, 1), "cbz_mb": round(cbz_mb, 1)}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--langs", nargs="+", choices=["es", "en"], default=["es", "en"])
    ap.add_argument("--strict", action="store_true", help="Block AMBER panels too")
    args = ap.parse_args()

    if not enforce_publication_gate(REPORT_JSON, allow_amber=not args.strict):
        print("[BLOCKED] Refusing to compile PDF/CBZ because ComicGuard gate failed!", file=sys.stderr)
        sys.exit(2)

    sb = json.loads(STORYBOARD_JSON.read_text(encoding="utf-8"))
    prefixes = {
        "es": "El_Secreto_de_Vasco_Comic_Completo_ES",
        "en": "Vascos_Secret_Full_Comic_EN",
    }
    for lang in args.langs:
        compile_language(sb, lang, prefixes[lang])


if __name__ == "__main__":
    main()
