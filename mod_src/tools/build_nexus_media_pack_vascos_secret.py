# -*- coding: utf-8 -*-
"""
build_nexus_media_pack_vascos_secret.py
=======================================
Generates the official English Nexus Mods Media Pack for Vasco's Secret
in c:\\Users\\educa\\Documents\\Mods_Starfield\\NEXUS_MEDIA_PACK_VASCOS_SECRET\\:
  1. 01_CABECERAS_MOD_NEXUS\\:
     - 00_HEADER_NEXUS_1920x1080_EN.jpg (<= 1.4 MB, 16:9 Main Feature Header)
     - 00_BANNER_PANORAMICO_1400x400_EN.jpg (<= 380 KB, 3.5:1 Panoramic Top Banner)
     Featuring Constellation Pioneer Protocol masthead + angled 3-slice triptych
     (Galileo III Orbit, Jemison Orbital Scan, Vasco & Outpost Power).
  2. 02_20_CAPTURAS_GALERIA_1920x1080\\: 20 curated clean 1920x1080 .jpg screenshots
     (< 1.8 MB each, LANCZOS downscaled from 4K UHD sources):
     - 16 In-game 4K mod captures (Acts I–III, Pioneer Academy I & II, Galileo III,
       Andraphon He-3 Inter-System Link, Crimson Fleet Night Raid, Epilogue)
     - 2 Bilingual 36-page Graphic Novel showcase spreads
     - 2 Companion 4K Animated Short Film showcase stills
  3. VISTA_RAPIDA_20_CAPTURAS.jpg: 4x5 visual QA contact sheet (1920x1350, <= 1.8 MB).
  4. LEEME_SUBIDA_MEDIA_NEXUS.md: Nexus Mods upload guide & copy-paste English captions.
"""

from __future__ import annotations

import asyncio
import base64
import io
import pathlib
import shutil
import subprocess
from concurrent.futures import ThreadPoolExecutor

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont
from playwright.async_api import async_playwright

ROOT_DIR = pathlib.Path(__file__).resolve().parent
CLIPS_DIR = ROOT_DIR / "KIT_CAMTASIA_TRAILER_VASCOS_SECRET_EN" / "02_CLIPS_VIDEO"
COMIC_PAGES_EN = ROOT_DIR / "comic_vascos_secret" / "output_final" / "pages_en"
SHORT_EN_MP4 = ROOT_DIR / "corto_animado_vascos_secret" / "05_RENDER_4K" / "VascosSecret_Short_Complete_EN_4K.mp4"

OUT_DIR = ROOT_DIR / "NEXUS_MEDIA_PACK_VASCOS_SECRET"
HEADERS_DIR = OUT_DIR / "01_CABECERAS_MOD_NEXUS"
SCREENSHOTS_DIR = OUT_DIR / "02_20_CAPTURAS_GALERIA_1920x1080"

FFMPEG_BIN = shutil.which("ffmpeg") or r"C:\ProgramData\chocolatey\bin\ffmpeg.EXE"
CHROME_PATHS = [
    pathlib.Path(r"C:\Program Files\Google\Chrome\Application\chrome.exe"),
    pathlib.Path(r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe"),
    pathlib.Path(r"C:\Program Files\Microsoft\Edge\Application\msedge.exe"),
]

# 16 In-Game 4K Trailer Captures -> 1920x1080 JPG
# Format: (slug, clip_idx, sec_in_clip, brightness, caption_en)
INGAME_SPEC = [
    ("01_Act1_Lodge_Vasco_Encrypted_Directive",   1, 5.0, 1.00, "Act I (The Lodge): After MQ101, Vasco reveals Barrett & Walter Stroud's encrypted Pioneer Protocol — 260 studio EN & ES voice lines."),
    ("02_Act1_Galileo3_Asteroid_Orbit_Flight",    2, 2.8, 1.00, "Taking command of Constellation's upgraded Galileo III corvette across deep-space asteroid lanes."),
    ("03_Act1_Jemison_Orbital_Resource_Scan",     3, 5.5, 1.00, "Act I: Live orbital mineral scanning over Jemison to locate surface Lead veins outside New Atlantis."),
    ("04_Act1_Jemison_Node_Alpha_Extractor_Vasco",4, 4.5, 1.00, "Act I (Node Alpha): Deploying your first autonomous Lead Extractor on Jemison with Vasco's live field telemetry."),
    ("05_Act1_Jemison_Solar_Power_Outpost_Build", 5, 4.2, 1.00, "Powering up solar arrays, storage containers, and industrial workbenches step-by-step in real gameplay."),
    ("06_Act2_Zamka_Cargo_Freighter_Arrival",     6, 2.0, 1.00, "Act II (The Supply Line): Automated intra-system Cargo Link freighter delivering Kurtz Aluminum directly to Zamka."),
    ("07_Act2_Zamka_Simple_Fabricator_Output_Links",7,5.0,1.00, "Act II: Wiring live Output Links from Aluminum & Iron storage into a Simple Fabricator for automated Adaptive Frames."),
    ("08_Academy1_Gagarin_Field_Trial_Vasco",     8, 5.0, 1.00, "Pioneer Academy I (Gagarin): Completing live geological scanning and Astrodynamics field certification with Vasco."),
    ("09_Act3_Galileo3_Corvette_Gagarin_Liftoff", 9, 5.0, 1.00, "Act III: Unlocking Walter Stroud's private Gagarin hangar and launching the upgraded Galileo III corvette."),
    ("10_Act3_Galileo3_Orbital_Combat_Drill",    10, 5.0, 1.00, "Act III: Live orbital combat qualification drill inside the asteroid belt before jumping to the Narion system."),
    ("11_Act3_Andraphon_InterSystem_Helium3_Link",11,4.5, 1.00, "Act III (Narion): Establishing an Inter-System Cargo Link powered by local Helium-3 extraction on Andraphon."),
    ("12_Act3_Viewport_Crew_Gideon_Aker",        12, 4.5, 1.00, "Recruiting weapons specialist Gideon Aker at The Viewport in New Atlantis to staff your frontier garrison."),
    ("13_Academy2_Rank2_Five_Module_Habitat",    13, 7.2, 1.00, "Pioneer Academy II: Building a pressurized 5-module frontier habitat to master Outpost Engineering Rank 2."),
    ("14_Act3_Andraphon_Turrets_MiniBot_Alert",  14, 1.6, 1.12, "Deploying Mark I automated turrets and a Security Mini Bot as Vasco detects an incoming Crimson Fleet strike patrol."),
    ("15_Climax_Andraphon_Crimson_Fleet_Night_Raid",15,5.5,1.12, "Act III Climax: Defending the Andraphon Helium-3 corridor under fire alongside Vasco, turrets, and garrison crew."),
    ("16_Epilogue_Constellation_Legacy_Vasco",   16, 8.0, 1.12, "Epilogue: Final Constellation contingency archive decrypted — Base Game Starfield, Zero SFSE, 100% Open Permissions."),
]


def find_browser_exe() -> str | None:
    for p in CHROME_PATHS:
        if p.exists():
            return str(p)
    return None


def load_clip_paths() -> dict[int, pathlib.Path]:
    assert CLIPS_DIR.is_dir(), f"Missing trailer clips folder: {CLIPS_DIR}"
    mapping: dict[int, pathlib.Path] = {}
    for idx in range(1, 17):
        matches = list(CLIPS_DIR.glob(f"clip_{idx:02d}_*.mp4"))
        assert len(matches) == 1, f"Expected 1 clip for clip_{idx:02d}_*.mp4, got {matches}"
        mapping[idx] = matches[0]
    return mapping


def extract_frame_pil(
    video_path: pathlib.Path,
    sec: float,
    enhance: bool = True,
    brightness: float = 1.0,
) -> Image.Image:
    pre = max(0.0, sec - 1.5)
    post = sec - pre
    raw_png = subprocess.check_output(
        [
            FFMPEG_BIN,
            "-loglevel", "error",
            "-ss", f"{pre:.3f}",
            "-i", str(video_path),
            "-ss", f"{post:.3f}",
            "-frames:v", "1",
            "-vf", "scale=1920:1080:flags=lanczos",
            "-f", "image2pipe",
            "-vcodec", "png",
            "-",
        ]
    )
    im = Image.open(io.BytesIO(raw_png)).convert("RGB")
    if im.size != (1920, 1080):
        im = im.resize((1920, 1080), Image.Resampling.LANCZOS)
    if enhance:
        im = ImageEnhance.Contrast(im).enhance(1.03)
        im = ImageEnhance.Color(im).enhance(1.04)
        im = ImageEnhance.Sharpness(im).enhance(1.08)
    if abs(brightness - 1.0) > 1e-3:
        im = ImageEnhance.Brightness(im).enhance(brightness)
    return im


def save_nexus_jpg(im: Image.Image, out_path: pathlib.Path, max_bytes: int) -> int:
    data = b""
    for subsampling, qualities in ((0, (93, 90, 87, 84, 80)), (2, (88, 84, 80, 75, 70, 65))):
        for q in qualities:
            buf = io.BytesIO()
            im.save(buf, format="JPEG", quality=q, subsampling=subsampling, optimize=True)
            data = buf.getvalue()
            if len(data) <= max_bytes:
                out_path.write_bytes(data)
                return len(data)
    raise AssertionError(f"{out_path.name} exceeds max_bytes={max_bytes} (got {len(data)})")


def pil_crop_slice_uri(
    im: Image.Image,
    aspect: float,
    focus_x: float,
    focus_y: float = 0.45,
    top_frac: float = 0.05,
    bot_frac: float = 0.85,
) -> str:
    w, h = im.size
    clean = im.crop((int(w * 0.08), int(h * top_frac), int(w * 0.88), int(h * bot_frac)))
    cw, ch = clean.size
    target_w = min(cw, int(round(ch * aspect)))
    target_h = min(ch, int(round(target_w / aspect)))
    cx = int(round(cw * focus_x))
    cy = int(round(ch * focus_y))
    x0 = max(0, min(cw - target_w, cx - target_w // 2))
    y0 = max(0, min(ch - target_h, cy - target_h // 2))
    cropped = clean.crop((x0, y0, x0 + target_w, y0 + target_h))
    out_h = 1100
    out_w = max(200, int(round(out_h * aspect)))
    resized = cropped.resize((out_w, out_h), Image.Resampling.LANCZOS)
    buf = io.BytesIO()
    resized.save(buf, format="JPEG", quality=92)
    b64 = base64.b64encode(buf.getvalue()).decode("ascii")
    return f"data:image/jpeg;base64,{b64}"


def _font(name: str, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(pathlib.Path(r"C:\Windows\Fonts") / name), size=size)


def compose_comic_spread(page_files: list[str], top_kicker: str, bottom_label: str) -> Image.Image:
    W, H = 1920, 1080
    canvas = Image.new("RGBA", (W, H), (7, 11, 20, 255))
    draw = ImageDraw.Draw(canvas)

    # Subtle Starfield Constellation blueprint grid & corner accents
    for x in range(0, W, 80):
        draw.line([(x, 0), (x, H)], fill=(56, 217, 255, 14), width=1)
    for y in range(0, H, 80):
        draw.line([(0, y), (W, y)], fill=(56, 217, 255, 14), width=1)

    draw.rectangle([28, 22, W - 28, H - 22], outline=(56, 217, 255, 76), width=2)
    draw.line([(28, 84), (W - 28, 84)], fill=(240, 185, 59, 130), width=2)

    f_kick = _font("consola.ttf", 22)
    f_bot = _font("bahnschrift.ttf", 26)
    draw.rectangle([48, 38, 60, 68], fill=(240, 185, 59, 255))
    draw.text((76, 42), top_kicker, font=f_kick, fill=(56, 217, 255, 255))

    right_tag = "FREE PDF, CBZ & WEB READER · EN & ES"
    bbox = draw.textbbox((0, 0), right_tag, font=f_kick)
    tw = bbox[2] - bbox[0]
    draw.text((W - 48 - tw, 42), right_tag, font=f_kick, fill=(240, 185, 59, 255))

    page_h = 840
    page_w = 560  # exact 2:3 aspect matching 1588x2382
    gap = 56
    start_x = (W - (3 * page_w + 2 * gap)) // 2
    y0 = 112

    for idx, fname in enumerate(page_files):
        fpath = COMIC_PAGES_EN / fname
        assert fpath.is_file(), f"Missing comic page: {fpath}"
        pg = Image.open(fpath).convert("RGBA").resize((page_w, page_h), Image.Resampling.LANCZOS)
        px = start_x + idx * (page_w + gap)

        shadow = Image.new("RGBA", (page_w + 28, page_h + 28), (0, 0, 0, 0))
        sd = ImageDraw.Draw(shadow)
        sd.rectangle([14, 14, page_w + 14, page_h + 14], fill=(0, 0, 0, 175))
        shadow = shadow.filter(ImageFilter.GaussianBlur(10))
        canvas.alpha_composite(shadow, (px - 8, y0 - 4))

        canvas.alpha_composite(pg, (px, y0))
        border_col = (240, 185, 59, 230) if idx == 0 else (56, 217, 255, 200)
        draw.rectangle([px - 2, y0 - 2, px + page_w + 2, y0 + page_h + 2], outline=border_col, width=3)

    draw.rectangle([48, H - 74, W - 48, H - 34], fill=(12, 20, 32, 235), outline=(56, 217, 255, 95), width=1)
    draw.rectangle([48, H - 74, 58, H - 34], fill=(56, 217, 255, 255))
    draw.text((76, H - 67), bottom_label, font=f_bot, fill=(244, 247, 252, 255))
    return canvas.convert("RGB")


def _constellation_emblem_js(canvas_id: str, radius: float) -> str:
    return f"""
    (() => {{
      const c = document.getElementById('{canvas_id}');
      const ctx = c.getContext('2d');
      const cx = c.width / 2, cy = c.height / 2, r = {radius};
      ctx.save();
      ctx.translate(cx, cy);

      // Dashed cyan orbital scan ring
      ctx.strokeStyle = 'rgba(56, 217, 255, 0.78)';
      ctx.lineWidth = 1.6;
      ctx.setLineDash([4, 4]);
      ctx.beginPath();
      ctx.arc(0, 0, r * 0.98, 0, Math.PI * 2);
      ctx.stroke();
      ctx.setLineDash([]);

      // 8 perimeter compass ticks
      for (let i = 0; i < 8; i++) {{
        const ang = (i / 8) * Math.PI * 2 - Math.PI / 2;
        const major = (i % 2 === 0);
        const r0 = major ? r * 0.80 : r * 0.88;
        ctx.strokeStyle = major ? '#f0b93b' : '#c83e37';
        ctx.lineWidth = major ? 2.4 : 1.6;
        ctx.beginPath();
        ctx.moveTo(Math.cos(ang) * r0, Math.sin(ang) * r0);
        ctx.lineTo(Math.cos(ang) * r * 1.07, Math.sin(ang) * r * 1.07);
        ctx.stroke();
      }}

      // Dark aerospace core disc
      ctx.fillStyle = '#070b14';
      ctx.beginPath();
      ctx.arc(0, 0, r * 0.76, 0, Math.PI * 2);
      ctx.fill();

      // Tilted gold orbital ellipse
      ctx.save();
      ctx.rotate(-0.46);
      ctx.strokeStyle = '#f0b93b';
      ctx.lineWidth = 2.0;
      ctx.beginPath();
      ctx.ellipse(0, 0, r * 0.76, r * 0.30, 0, 0, Math.PI * 2);
      ctx.stroke();
      ctx.restore();

      // Crisp 4-point Constellation star in white/gold
      const outer = r * 0.62;
      const inner = r * 0.17;
      ctx.beginPath();
      for (let k = 0; k < 8; k++) {{
        const ang = (k / 8) * Math.PI * 2 - Math.PI / 2;
        const rad = (k % 2 === 0) ? outer : inner;
        const px = Math.cos(ang) * rad;
        const py = Math.sin(ang) * rad;
        if (k === 0) ctx.moveTo(px, py); else ctx.lineTo(px, py);
      }}
      ctx.closePath();
      ctx.fillStyle = '#f4f7fc';
      ctx.shadowColor = 'rgba(240, 185, 59, 0.55)';
      ctx.shadowBlur = 12;
      ctx.fill();
      ctx.shadowBlur = 0;
      ctx.strokeStyle = '#f0b93b';
      ctx.lineWidth = 1.6;
      ctx.stroke();

      // Crimson inner reticle node
      ctx.fillStyle = '#c83e37';
      ctx.beginPath();
      ctx.arc(0, 0, r * 0.11, 0, Math.PI * 2);
      ctx.fill();
      ctx.strokeStyle = '#38d9ff';
      ctx.lineWidth = 1.2;
      ctx.stroke();

      ctx.restore();
    }})();
    """


def build_header_html(triptych_uris: dict, width: int, height: int) -> str:
    is_banner = height <= 500
    specs = ["3 STORY ACTS", "260 EN/ES VOICES", "GALILEO III SHIP", "36P COMIC", "4K ANIME SHORT"]
    specs_html = "".join(f'<span class="spec-item">{s}</span>' for s in specs)

    emblem_size = 64 if is_banner else 120
    emblem_r = 25.0 if is_banner else 46.0

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{
    width: {width}px; height: {height}px; overflow: hidden;
    background: #070b14; position: relative;
    font-family: 'Bahnschrift', 'Oswald', 'Segoe UI', sans-serif;
    color: #f4f7fc;
  }}

  .triptych {{
    position: absolute; top: 0; right: 0;
    width: {'55%' if is_banner else '58%'}; height: 100%;
    overflow: hidden;
  }}
  .slice {{
    position: absolute; top: -2%; height: 104%;
    background-size: cover; background-position: center 45%;
    transform: skewX(-9deg);
    transform-origin: center center;
    border-left: 3px solid rgba(56, 217, 255, 0.90);
    filter: contrast(1.07) saturate(1.08) brightness(0.96);
  }}
  .s1 {{
    left: 2%; width: 36%;
    background-image: url('{triptych_uris["galileo"]}');
    background-position: center 50%;
    border-left: none;
  }}
  .s2 {{
    left: 34%; width: 36%;
    background-image: url('{triptych_uris["jemison"]}');
    background-position: center 45%;
  }}
  .s3 {{
    left: 66%; width: 35%;
    background-image: url('{triptych_uris["vasco"]}');
    background-position: center 50%;
  }}

  .masthead-fade {{
    position: absolute; inset: 0;
    background: linear-gradient(
      90deg,
      #070b14 0%,
      #070b14 {'41%' if is_banner else '40%'},
      rgba(7, 11, 20, 0.92) {'46%' if is_banner else '46%'},
      rgba(7, 11, 20, 0.14) {'53%' if is_banner else '53%'},
      rgba(7, 11, 20, 0.02) 66%,
      rgba(7, 11, 20, 0.30) 100%
    );
  }}

  .scanlines {{
    position: absolute; inset: 0; pointer-events: none;
    background:
      repeating-linear-gradient(to bottom, rgba(244,247,252,0.020) 0px, rgba(244,247,252,0.020) 1px, transparent 1px, transparent 4px),
      radial-gradient(ellipse at 74% 48%, rgba(56, 217, 255, 0.08) 0%, transparent 45%, rgba(7, 11, 20, 0.65) 100%);
  }}

  .outer-hairline {{
    position: absolute;
    inset: {'14px' if is_banner else '24px'};
    border: 1px solid rgba(56, 217, 255, 0.30);
    pointer-events: none;
  }}
  .corner {{
    position: absolute;
    width: {'18px' if is_banner else '32px'};
    height: {'18px' if is_banner else '32px'};
    border-color: #f0b93b; border-style: solid;
  }}
  .c-tl {{ top: {'10px' if is_banner else '18px'}; left: {'10px' if is_banner else '18px'}; border-width: 2px 0 0 2px; }}
  .c-tr {{ top: {'10px' if is_banner else '18px'}; right: {'10px' if is_banner else '18px'}; border-width: 2px 2px 0 0; }}
  .c-bl {{ bottom: {'10px' if is_banner else '18px'}; left: {'10px' if is_banner else '18px'}; border-width: 0 0 2px 2px; }}
  .c-br {{ bottom: {'10px' if is_banner else '18px'}; right: {'10px' if is_banner else '18px'}; border-width: 0 2px 2px 0; }}

  /* Authentic 4-band Constellation ribbon */
  .left-spine {{
    position: absolute;
    left: {'30px' if is_banner else '54px'};
    top: {'26px' if is_banner else '58px'};
    bottom: {'26px' if is_banner else '58px'};
    width: {'4px' if is_banner else '5px'};
    background: linear-gradient(
      to bottom,
      #c83e37 0%, #c83e37 25%,
      #e67e22 25%, #e67e22 50%,
      #f0b93b 50%, #f0b93b 75%,
      #2e86de 75%, #2e86de 100%
    );
  }}

  .content {{
    position: absolute;
    left: {'48px' if is_banner else '88px'};
    top: {'24px' if is_banner else '72px'};
    bottom: {'22px' if is_banner else '62px'};
    width: {'800px' if is_banner else '980px'};
    display: flex;
    flex-direction: column;
    justify-content: space-between;
  }}

  .kicker-row {{
    display: flex; align-items: center; gap: 10px;
    font-family: 'Consolas', monospace;
    font-size: {'12px' if is_banner else '18px'};
    letter-spacing: {'1.5px' if is_banner else '2.4px'};
    color: #9fb0c7;
  }}
  .rec-dot {{
    width: {'9px' if is_banner else '11px'};
    height: {'9px' if is_banner else '11px'};
    background: #38d9ff;
    transform: rotate(45deg);
    display: inline-block;
    box-shadow: 0 0 10px rgba(56, 217, 255, 0.90);
  }}
  .kicker-accent {{ color: #f0b93b; font-weight: 700; }}

  .title-block {{
    display: flex; align-items: center; gap: {'14px' if is_banner else '22px'};
    margin: {'2px 0' if is_banner else '12px 0 6px 0'};
  }}
  canvas#constellationEmblem {{ flex-shrink: 0; }}
  .title-text {{
    font-family: 'Bahnschrift', 'Oswald', sans-serif;
    font-weight: 900;
    font-size: {'46px' if is_banner else '94px'};
    line-height: 0.92;
    letter-spacing: {'1.2px' if is_banner else '2.0px'};
    text-transform: uppercase;
    text-shadow: 0 8px 28px rgba(0,0,0,0.95);
  }}
  .t-top {{ color: #f4f7fc; display: block; }}
  .t-secret {{
    color: #f0b93b;
    display: block;
    font-size: {'54px' if is_banner else '112px'};
    text-shadow: 0 4px 26px rgba(240, 185, 59, 0.35), 0 8px 28px rgba(0,0,0,0.95);
  }}

  .rule-double {{
    width: {'580px' if is_banner else '780px'};
    height: 5px;
    border-top: 2px solid #38d9ff;
    border-bottom: 1px solid rgba(240, 185, 59, 0.80);
    margin: {'4px 0' if is_banner else '14px 0'};
  }}

  .subtitle {{
    font-family: 'Consolas', monospace;
    font-size: {'13.5px' if is_banner else '21px'};
    font-weight: 700;
    letter-spacing: {'1.2px' if is_banner else '2.2px'};
    color: #f4f7fc;
    text-shadow: 0 2px 10px rgba(0,0,0,0.95);
  }}

  .specs-row {{
    display: flex; flex-wrap: nowrap; gap: {'7px' if is_banner else '11px'};
    margin: {'6px 0' if is_banner else '18px 0'};
  }}
  .spec-item {{
    background: rgba(13, 21, 34, 0.92);
    border: 1px solid rgba(56, 217, 255, 0.38);
    border-left: 3px solid #38d9ff;
    color: #f4f7fc;
    font-family: 'Bahnschrift', 'Oswald', sans-serif;
    font-weight: 700;
    font-size: {'13px' if is_banner else '20px'};
    letter-spacing: 0.7px;
    padding: {'3px 8px' if is_banner else '8px 14px'};
    white-space: nowrap;
  }}
  .spec-item:nth-child(2), .spec-item:nth-child(4) {{
    border-left-color: #f0b93b;
  }}
  .spec-item:nth-child(3), .spec-item:nth-child(5) {{
    border-left-color: #c83e37;
  }}

  .bottom-strip {{
    display: inline-flex; align-items: center; gap: 12px;
    width: fit-content;
    background: #f0b93b;
    color: #070b14;
    font-family: 'Bahnschrift', 'Oswald', sans-serif;
    font-weight: 900;
    font-size: {'14px' if is_banner else '23px'};
    letter-spacing: {'1.1px' if is_banner else '1.8px'};
    padding: {'4px 14px' if is_banner else '10px 24px'};
    border-left: {'5px' if is_banner else '9px'} solid #c83e37;
    outline: 1px solid rgba(56, 217, 255, 0.70);
    white-space: nowrap;
  }}

  .tr-tag {{
    position: absolute;
    right: {'26px' if is_banner else '48px'};
    top: {'22px' if is_banner else '44px'};
    background: rgba(7, 11, 20, 0.90);
    border: 1px solid rgba(56, 217, 255, 0.62);
    border-right: 4px solid #f0b93b;
    font-family: 'Consolas', monospace;
    font-size: {'10.5px' if is_banner else '15px'};
    color: #f4f7fc;
    letter-spacing: 1.3px;
    padding: {'4px 9px' if is_banner else '7px 16px'};
  }}
</style>
</head>
<body>
  <div class="triptych">
    <div class="slice s1"></div>
    <div class="slice s2"></div>
    <div class="slice s3"></div>
  </div>
  <div class="masthead-fade"></div>
  <div class="scanlines"></div>
  <div class="outer-hairline"></div>
  <div class="corner c-tl"></div><div class="corner c-tr"></div>
  <div class="corner c-bl"></div><div class="corner c-br"></div>
  <div class="left-spine"></div>

  <div class="tr-tag">3 ACTS · 260 VOICES · COMIC + 4K ANIME</div>

  <div class="content">
    <div class="kicker-row">
      <span class="rec-dot"></span>
      <span class="kicker-accent">PIONEER PROTOCOL // CONSTELLATION</span>
      <span>·  VASCO &amp; BARRETT'S LEGACY</span>
    </div>

    <div>
      <div class="title-block">
        <canvas id="constellationEmblem" width="{emblem_size}" height="{emblem_size}"></canvas>
        <div class="title-text"><span class="t-top">VASCO'S</span><span class="t-secret">SECRET</span></div>
      </div>
      <div class="rule-double"></div>
      <div class="subtitle">3-ACT CAMPAIGN &amp; OUTPOST ACADEMY  ·  BASE GAME (0 SFSE)</div>
      <div class="specs-row">{specs_html}</div>
    </div>

    <div class="bottom-strip">100% OPEN PERMISSIONS  ·  FREE EXPANSION  ·  EN &amp; ES VOICES</div>
  </div>

  <script>{_constellation_emblem_js("constellationEmblem", emblem_r)}</script>
</body>
</html>"""


async def render_headers(triptych_sources: dict) -> list[dict]:
    HEADERS_DIR.mkdir(parents=True, exist_ok=True)
    jobs = [
        ("00_HEADER_NEXUS_1920x1080_EN", 1920, 1080, 1_400_000, 0.42),
        ("00_BANNER_PANORAMICO_1400x400_EN", 1400, 400, 380_000, 0.80),
    ]
    results = []
    exe = find_browser_exe()
    async with async_playwright() as p:
        if exe:
            browser = await p.chromium.launch(executable_path=exe, headless=True)
        else:
            browser = await p.chromium.launch(channel="chrome")
        for stem, w, h, max_b, slice_aspect in jobs:
            triptych_uris = {
                "galileo": pil_crop_slice_uri(triptych_sources["galileo"], slice_aspect, 0.50, 0.50),
                "jemison": pil_crop_slice_uri(triptych_sources["jemison"], slice_aspect, 0.58, 0.46),
                "vasco":   pil_crop_slice_uri(triptych_sources["vasco"],   slice_aspect, 0.64, 0.42, top_frac=0.17, bot_frac=0.84),
            }
            page = await browser.new_page(viewport={"width": w, "height": h})
            html = build_header_html(triptych_uris, w, h)
            await page.set_content(html, wait_until="load")
            png_bytes = await page.screenshot(type="png")
            im = Image.open(io.BytesIO(png_bytes)).convert("RGB")
            assert im.size == (w, h), f"Expected {(w, h)}, got {im.size}"
            jpg_path = HEADERS_DIR / f"{stem}.jpg"
            sz = save_nexus_jpg(im, jpg_path, max_bytes=max_b)
            print(f"  [HEADER OK] {jpg_path.name} ({w}x{h}, {sz / 1024:.1f} KB)")
            results.append({"name": jpg_path.name, "w": w, "h": h, "kb": sz / 1024})
            await page.close()
        await browser.close()
    return results


def _process_ingame_shot(args: tuple) -> dict:
    idx, (slug, clip_idx, sec, bright, cap_en), clip_map = args
    clip_path = clip_map[clip_idx]
    im = extract_frame_pil(clip_path, sec, enhance=True, brightness=bright)
    jpg_path = SCREENSHOTS_DIR / f"{slug}.jpg"
    sz = save_nexus_jpg(im, jpg_path, max_bytes=1_800_000)
    kb = sz / 1024
    print(f"  [{idx:02d}/20] {jpg_path.name} ({kb:.1f} KB) <- clip_{clip_idx:02d} @ {sec:.1f}s")
    return {
        "idx": idx,
        "slug": slug,
        "source": f"clip_{clip_idx:02d} @ {sec:.1f}s",
        "path": jpg_path,
        "im": im,
        "kb": kb,
        "cap_en": cap_en,
    }


def main() -> None:
    clip_map = load_clip_paths()
    assert COMIC_PAGES_EN.is_dir(), f"Missing EN comic folder: {COMIC_PAGES_EN}"
    assert SHORT_EN_MP4.is_file(), f"Missing EN 4K short film: {SHORT_EN_MP4}"

    if SCREENSHOTS_DIR.exists():
        shutil.rmtree(SCREENSHOTS_DIR)
    SCREENSHOTS_DIR.mkdir(parents=True, exist_ok=True)
    HEADERS_DIR.mkdir(parents=True, exist_ok=True)

    print(f"1) Extracting 16 in-game 1920x1080 (< 1.8 MB) captures -> {SCREENSHOTS_DIR}\n")
    tasks = [(i, spec, clip_map) for i, spec in enumerate(INGAME_SPEC, start=1)]
    with ThreadPoolExecutor(max_workers=4) as ex:
        shots = list(ex.map(_process_ingame_shot, tasks))

    print("\n2) Composing 2 Graphic Novel 1920x1080 showcase spreads & extracting 2 Animated Short 4K stills...")
    comic_specs = [
        (
            17,
            "17_Companion_36p_Graphic_Novel_Cover_Spread",
            ["en_p01_p01.png", "en_p02_p02.png", "en_p19_p19.png"],
            "COMPANION 36-PAGE GRAPHIC NOVEL // BILINGUAL EN & ES EDITION",
            "Included Free: Full 36-Page Graphic Novel (Cover, Pioneer Dossier & Galileo III Splash) · 0utkast.github.io",
            "Includes the free 36-Page Bilingual Graphic Novel ('Vasco's Secret') in PDF, CBZ & Online Reader (EN & ES).",
        ),
        (
            18,
            "18_Companion_36p_Graphic_Novel_Climax_Spreads",
            ["en_p16_p16.png", "en_p27_p27.png", "en_p35_p35.png"],
            "36-PAGE GRAPHIC NOVEL // AUTOMATED FORGE, CRIMSON FLEET RAID & EPILOGUE",
            "Inside the Graphic Novel: Zamka Cargo Links, Andraphon Night Raid & Constellation Legacy",
            "36 inked comic pages covering every outpost milestone, the Galileo III launch, the Andraphon raid, and Epilogue.",
        ),
    ]
    for idx, slug, pages, kicker, label, cap_en in comic_specs:
        im = compose_comic_spread(pages, kicker, label)
        jpg_path = SCREENSHOTS_DIR / f"{slug}.jpg"
        sz = save_nexus_jpg(im, jpg_path, max_bytes=1_800_000)
        kb = sz / 1024
        print(f"  [{idx:02d}/20] {jpg_path.name} ({kb:.1f} KB) <- 36p comic pages")
        shots.append({
            "idx": idx,
            "slug": slug,
            "source": "Comic pages (EN)",
            "path": jpg_path,
            "im": im,
            "kb": kb,
            "cap_en": cap_en,
        })

    short_specs = [
        (
            19,
            "19_Companion_4K_Animated_Short_Galileo_GravJump",
            383.3,
            "Includes 12-Minute 4K Animated Short Film (EN & ES): Galileo III grav-jumping from Alpha Centauri to Narion.",
        ),
        (
            20,
            "20_Companion_4K_Animated_Short_Vasco_Legacy",
            615.8,
            "4K Animated Short Film Act IV Finale: Vasco decrypting Barrett & Walter Stroud's Constellation archive on Andraphon.",
        ),
    ]
    for idx, slug, ts_short, cap_en in short_specs:
        im = extract_frame_pil(SHORT_EN_MP4, ts_short, enhance=False)
        jpg_path = SCREENSHOTS_DIR / f"{slug}.jpg"
        sz = save_nexus_jpg(im, jpg_path, max_bytes=1_800_000)
        kb = sz / 1024
        print(f"  [{idx:02d}/20] {jpg_path.name} ({kb:.1f} KB) <- 4K Animated Short @ {ts_short:.1f}s")
        shots.append({
            "idx": idx,
            "slug": slug,
            "source": f"4K Short EN @ {ts_short:.1f}s",
            "path": jpg_path,
            "im": im,
            "kb": kb,
            "cap_en": cap_en,
        })

    shots.sort(key=lambda s: s["idx"])
    assert len(shots) == 20, f"Expected 20 shots, got {len(shots)}"

    by_slug = {s["slug"]: s["im"] for s in shots}
    triptych_sources = {
        "galileo": by_slug["02_Act1_Galileo3_Asteroid_Orbit_Flight"],
        "jemison": by_slug["03_Act1_Jemison_Orbital_Resource_Scan"],
        "vasco":   by_slug["05_Act1_Jemison_Solar_Power_Outpost_Build"],
    }

    print("\n3) Rendering Nexus Mods English Header (1920x1080) & Panoramic Banner (1400x400)...")
    header_stats = asyncio.run(render_headers(triptych_sources))

    sheet = Image.new("RGB", (480 * 4, 270 * 5), (7, 11, 20))
    for i, s in enumerate(shots):
        thumb = s["im"].resize((480, 270), Image.Resampling.LANCZOS)
        sheet.paste(thumb, ((i % 4) * 480, (i // 4) * 270))
    sheet_path = OUT_DIR / "VISTA_RAPIDA_20_CAPTURAS.jpg"
    sheet_sz = save_nexus_jpg(sheet, sheet_path, max_bytes=1_800_000)
    print(f"\n  [QA GRID] {sheet_path.name} ({sheet.size[0]}x{sheet.size[1]}, {sheet_sz / 1024:.1f} KB)")

    md_lines = [
        "# Guía de Subida Media a Nexus Mods — Vasco's Secret (`NEXUS_MEDIA_PACK_VASCOS_SECRET`)",
        "",
        "Todas las imágenes cumplen estrictamente los límites de dimensiones, formato y peso de **Nexus Mods**:",
        "- **Banner panorámico (`1400×400`, ratio `3.5:1`, JPG):** `<= 380 KB` (por debajo del límite de `400 KB`).",
        "- **Cabecera principal (`1920×1080`, ratio `16:9`, JPG):** `<= 1.4 MB`.",
        "- **Galería `Media` (20 capturas `1920×1080`, ratio `16:9`, JPG):** `< 1.8 MB` cada una (mod in-game + cómic 36 pág. + corto animado 4K).",
        "",
        "## 1. Cabeceras (`01_CABECERAS_MOD_NEXUS/`)",
        "",
        "| Archivo | Dimensiones | Uso en Nexus Mods | Peso |",
        "| :--- | :---: | :--- | :---: |",
    ]
    for h in header_stats:
        uso = "Main Feature / Header 16:9 (EN)" if h["h"] == 1080 else "Panoramic Top Banner (3.5:1, <= 380 KB, EN)"
        md_lines.append(f"| `{h['name']}` | `{h['w']}×{h['h']}` | {uso} | `{h['kb']:.1f} KB` |")

    md_lines.extend([
        "",
        "## 2. Vídeos 4K UHD y Enlaces Oficiales -> Pestaña Media y Descripción de Nexus Mods",
        "- **Portal Central (todo centralizado):** https://0utkast.github.io/",
        "- **Tráiler Oficial 4K UHD (EN):** https://youtu.be/xjc0WCQw45U",
        "- **Corto Animado Completo 4K UHD (EN, `12:01`):** https://youtu.be/ILAREshz_t0",
        "- **Corto Animado Completo 4K UHD (ES, `12:01`):** https://youtu.be/xG0sz-8B3Vg",
        "- **Lector Cómic 36 Páginas Online (EN / ES):** https://0utkast.github.io/comics/#read/vascos-secret/en/1 | https://0utkast.github.io/comics/#read/vascos-secret/es/1",
        "- **Release Cómic PDF y CBZ (`comics-v1.1.0`):** https://github.com/0utKast/comics/releases/tag/comics-v1.1.0",
        "",
        "## 3. Las 20 Imágenes de Galería (`02_20_CAPTURAS_GALERIA_1920x1080/`)",
        "",
        "| Nº | Archivo | Pie de foto (English — listo para copiar) | Origen | Peso |",
        "| :---: | :--- | :--- | :---: | :---: |",
    ])
    for s in shots:
        md_lines.append(
            f"| {s['idx']:02d} | `{s['path'].name}` | {s['cap_en']} | `{s['source']}` | `{s['kb']:.1f} KB` |"
        )

    readme_path = OUT_DIR / "LEEME_SUBIDA_MEDIA_NEXUS.md"
    readme_path.write_text("\n".join(md_lines) + "\n", encoding="utf-8")
    print(f"[DOCS OK] {readme_path}")


if __name__ == "__main__":
    main()
