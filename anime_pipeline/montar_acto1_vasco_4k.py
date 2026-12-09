# -*- coding: utf-8 -*-
"""
montar_acto1_vasco_4k.py — Ensamblador maestro 4K UHD (3840x2160 @ 24 fps, ES & EN)
del Acto I del corto animado híbrido "El Secreto de Vasco / Vasco's Secret".

Combina:
  - 10 tomas ganadoras de Google Flow reescaladas a 4K IA (`03_CLIPS_FLOW_4K/S01_4k.mp4 .. S10_4k.mp4`)
  - 4 insertos breves de gameplay real 4K Starfield (`GP1..GP4`, con insignia discreta NASA-punk)
  - 10 bloques de narración inédita en 1.ª persona de VASCO (`ElevenLabs eleven_v4`, `prnkruyBuKVEUfhCPf7y`)
  - Banda sonora ElevenLabs a 3 temas + acentos SFX + ducking suave + subtítulos `.ass` 4K
  - Cartelas 4K RGBA estilo Constellation NASA-punk + hoja de contacto QA 4x4

Uso:
  python corto_animado_vascos_secret/montar_acto1_vasco_4k.py --lang both
"""

from __future__ import annotations

import argparse
import json
import math
import subprocess
import sys
import wave
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.signal import butter, sosfiltfilt

sys.stdout.reconfigure(encoding="utf-8")

PROJ_DIR = Path(__file__).resolve().parent
WORKSPACE_DIR = PROJ_DIR.parent
CLIPS_4K_DIR = PROJ_DIR / "03_CLIPS_FLOW_4K"
AUDIO_DIR = PROJ_DIR / "04_AUDIO_MASTER"
RENDER_DIR = PROJ_DIR / "05_RENDER_4K"
QA_DIR = PROJ_DIR / "02_QA_SHEETS"

TRAILER_AUDIO_DIR = WORKSPACE_DIR / "KIT_CAMTASIA_TRAILER_VASCOS_SECRET_EN" / "01_AUDIO" / "stems_individuales"
MUSIC_DIR = TRAILER_AUDIO_DIR / "music_elevenlabs"
SFX_DIR = TRAILER_AUDIO_DIR / "sfx_elevenlabs"
TRAILER_CLIPS_DIR = WORKSPACE_DIR / "KIT_CAMTASIA_TRAILER_VASCOS_SECRET_EN" / "02_CLIPS_VIDEO"
V1_GAMEPLAY = Path(r"C:\Users\educa\Documents\Bandicam\Starfield 2026-12-08 10-19-47-309.mp4")

W_4K = 3840
H_4K = 2160
FPS = 24
SAMPLE_RATE = 48000

# Paleta Constellation NASA-Punk
COL_BG = (8, 12, 20, 255)
COL_GOLD = (232, 184, 75, 255)
COL_CRIMSON = (200, 62, 55, 255)
COL_CYAN = (79, 209, 255, 255)
COL_WHITE = (236, 243, 252, 255)
COL_MUTED = (176, 194, 218, 230)


def run_cmd(cmd: list[str], cwd: Path | None = None) -> None:
    res = subprocess.run(cmd, cwd=str(cwd) if cwd else None, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if res.returncode != 0:
        raise RuntimeError(f"Command failed ({res.returncode}): {' '.join(cmd)}\nSTDERR:\n{res.stderr}")


def ffprobe_duration(path: Path) -> float:
    out = subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", str(path)],
        text=True,
    ).strip()
    return float(out)


def decode_audio_stereo_f32(path: Path, t0: float | None = None, t1: float | None = None, speed_stretch: float = 1.0) -> np.ndarray:
    cmd = ["ffmpeg", "-y", "-loglevel", "error"]
    if t0 is not None:
        cmd.extend(["-ss", f"{t0:.4f}"])
    if t1 is not None:
        cmd.extend(["-to", f"{t1:.4f}"])
    cmd.extend(["-i", str(path), "-vn"])
    if abs(speed_stretch - 1.0) > 1e-4:
        atempo = 1.0 / speed_stretch
        cmd.extend(["-af", f"atempo={atempo:.6f}"])
    cmd.extend(["-ar", str(SAMPLE_RATE), "-ac", "2", "-f", "f32le", "-"])
    raw = subprocess.check_output(cmd)
    arr = np.frombuffer(raw, dtype=np.float32)
    if arr.size == 0:
        dur = (t1 - t0) * speed_stretch if (t0 is not None and t1 is not None) else 0.5
        return np.zeros((max(1, int(round(dur * SAMPLE_RATE))), 2), dtype=np.float32)
    return arr.reshape(-1, 2).copy()


def trim_audio_silence(samples: np.ndarray, thresh_db: float = -46.0, pad_ms: float = 40.0) -> np.ndarray:
    if samples.shape[0] == 0:
        return samples
    mono = np.max(np.abs(samples), axis=1)
    win = int(SAMPLE_RATE * 0.015)
    thresh = 10.0 ** (thresh_db / 20.0)
    idx = np.where(mono > thresh)[0]
    if idx.size == 0:
        return samples
    pad = int(SAMPLE_RATE * pad_ms / 1000.0)
    s0 = max(0, int(idx[0]) - pad)
    s1 = min(samples.shape[0], int(idx[-1]) + pad + win)
    out = samples[s0:s1].copy()
    fade = min(int(SAMPLE_RATE * 0.015), out.shape[0] // 4)
    if fade > 1:
        ramp = np.linspace(0.0, 1.0, fade, dtype=np.float32)[:, None]
        out[:fade] *= ramp
        out[-fade:] *= ramp[::-1]
    return out


def normalize_rms(samples: np.ndarray, target_dbfs: float = -16.5) -> np.ndarray:
    if samples.shape[0] == 0:
        return samples
    mono = np.sqrt(np.mean(samples ** 2, axis=1))
    active = mono[mono > (10.0 ** (-42.0 / 20.0))]
    cur_rms = float(np.sqrt(np.mean(active ** 2))) if active.size > 100 else float(np.sqrt(np.mean(samples ** 2)))
    if cur_rms < 1e-7:
        return samples
    target_amp = 10.0 ** (target_dbfs / 20.0)
    gain = min(target_amp / cur_rms, 4.5)
    return (samples * gain).astype(np.float32)


def apply_fades(samples: np.ndarray, fade_in_s: float = 0.02, fade_out_s: float = 0.02) -> np.ndarray:
    out = samples.copy()
    n_in = min(int(fade_in_s * SAMPLE_RATE), out.shape[0] // 2)
    n_out = min(int(fade_out_s * SAMPLE_RATE), out.shape[0] // 2)
    if n_in > 1:
        r = np.linspace(0.0, 1.0, n_in, dtype=np.float32)[:, None]
        out[:n_in] *= r
    if n_out > 1:
        r = np.linspace(1.0, 0.0, n_out, dtype=np.float32)[:, None]
        out[-n_out:] *= r
    return out


def apply_vasco_presence(samples: np.ndarray) -> np.ndarray:
    """Subtle clean clarity + mild upper-mid definition without garbling speech."""
    if samples.shape[0] < 128:
        return samples
    sos = butter(2, [95.0, 7800.0], btype="bandpass", fs=SAMPLE_RATE, output="sos")
    filt = np.zeros_like(samples)
    for ch in range(2):
        filt[:, ch] = sosfiltfilt(sos, samples[:, ch]).astype(np.float32)
    out = 0.72 * samples + 0.28 * filt
    return out.astype(np.float32)


# ---------------------------------------------------------------------------
# 4K Slates & Overlays (Constellation NASA-Punk Aesthetic)
# ---------------------------------------------------------------------------

def _font(name: str, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(Path(r"C:\Windows\Fonts") / name), size=size)


def _draw_tracked_center(
    draw: ImageDraw.ImageDraw,
    y: int,
    text: str,
    font: ImageFont.FreeTypeFont,
    fill: tuple[int, int, int, int],
    tracking: int = 10,
    center_x: int = W_4K // 2,
) -> None:
    widths = [draw.textlength(ch, font=font) for ch in text]
    total_w = sum(widths) + tracking * max(0, len(text) - 1)
    x = center_x - total_w / 2.0
    for ch, w in zip(text, widths):
        draw.text((x, y), ch, font=font, fill=fill)
        x += w + tracking


def generate_4k_slates_and_overlays(asset_dir: Path, lang: str) -> dict[str, Path]:
    asset_dir.mkdir(parents=True, exist_ok=True)
    paths: dict[str, Path] = {}
    is_es = lang == "es"

    def make_nasa_canvas(accent: tuple[int, int, int, int] = COL_GOLD) -> Image.Image:
        img = Image.new("RGBA", (W_4K, H_4K), COL_BG)
        d = ImageDraw.Draw(img)
        # Subtle outer telemetry frame
        d.rectangle([240, 170, W_4K - 240, H_4K - 170], outline=(79, 209, 255, 42), width=3)
        d.rectangle([264, 194, W_4K - 264, H_4K - 194], outline=(232, 184, 75, 24), width=2)
        # Corner accent bars (Constellation stripes: crimson, gold, cyan)
        d.line([(240, 170), (620, 170)], fill=accent, width=8)
        d.line([(240, 170), (240, 420)], fill=accent, width=8)
        d.line([(W_4K - 620, H_4K - 170), (W_4K - 240, H_4K - 170)], fill=COL_CRIMSON, width=8)
        d.line([(W_4K - 240, H_4K - 420), (W_4K - 240, H_4K - 170)], fill=COL_CRIMSON, width=8)
        # Subtle star dots in corners
        for sx, sy in [(420, 340), (3360, 420), (540, 1760), (3420, 1720), (1920, 310), (1920, 1840)]:
            d.ellipse([sx - 3, sy - 3, sx + 3, sy + 3], fill=(220, 238, 255, 95))
        return img

    # 1. Opening Slate
    p_open = asset_dir / f"slate_open_{lang}.png"
    im = make_nasa_canvas(COL_CYAN)
    d = ImageDraw.Draw(im)
    _draw_tracked_center(
        d, 900,
        "ARCHIVOS DE CONSTELACIÓN  ·  2330" if is_es else "CONSTELLATION ARCHIVES  ·  2330",
        _font("bahnschrift.ttf", 82), COL_WHITE, tracking=18,
    )
    d.line([(1220, 1020), (W_4K - 1220, 1020)], fill=COL_GOLD, width=4)
    _draw_tracked_center(
        d, 1065,
        "DIRECTIVA ENCRIPTADA // PROTOCOLO PIONERO" if is_es else "ENCRYPTED DIRECTIVE // PIONEER PROTOCOL",
        _font("consolab.ttf", 40), COL_CYAN, tracking=9,
    )
    im.save(p_open)
    paths["slate_open"] = p_open

    # 2. Title Overlay (burned over S01 Lodge push-in)
    p_title = asset_dir / f"overlay_title_{lang}.png"
    im = Image.new("RGBA", (W_4K, H_4K), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    # Soft top/center-upper scrim band leaving Vasco & Captain crisp below
    d.rectangle([0, 160, W_4K, 540], fill=(8, 12, 20, 148))
    d.line([(720, 162), (W_4K - 720, 162)], fill=(232, 184, 75, 210), width=4)
    d.line([(720, 538), (W_4K - 720, 538)], fill=(79, 209, 255, 190), width=3)
    _draw_tracked_center(
        d, 215,
        "EL SECRETO DE VASCO" if is_es else "VASCO'S SECRET",
        _font("bahnschrift.ttf", 128), COL_WHITE, tracking=20,
    )
    _draw_tracked_center(
        d, 385,
        "ACTO I  ·  PROTOCOLO PIONERO" if is_es else "ACT I  ·  THE PIONEER PROTOCOL",
        _font("consolab.ttf", 44), COL_GOLD, tracking=12,
    )
    im.save(p_title)
    paths["overlay_title"] = p_title

    # 3. Act I Divider Slate (between Lodge briefing S03 and Basement S04)
    p_act1 = asset_dir / f"slate_act1_{lang}.png"
    im = make_nasa_canvas(COL_GOLD)
    d = ImageDraw.Draw(im)
    _draw_tracked_center(
        d, 875,
        "ACTO I  ·  LA PRIMERA PIEDRA" if is_es else "ACT I  ·  THE FIRST STONE",
        _font("bahnschrift.ttf", 112), COL_GOLD, tracking=18,
    )
    d.line([(1260, 1030), (W_4K - 1260, 1030)], fill=COL_CYAN, width=4)
    _draw_tracked_center(
        d, 1085,
        "SISTEMA ALFA CENTAURI  ·  JEMISON" if is_es else "ALPHA CENTAURI SYSTEM  ·  JEMISON",
        _font("consolab.ttf", 44), COL_WHITE, tracking=10,
    )
    im.save(p_act1)
    paths["slate_act1"] = p_act1

    # 4. Field Telemetry Badge (compact top-center pill for real Starfield gameplay inserts GP1..GP4)
    p_badge = asset_dir / f"overlay_field_badge_{lang}.png"
    im = Image.new("RGBA", (W_4K, H_4K), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    bx0, by0, bx1, by1 = 1480, 32, 2360, 96
    d.rounded_rectangle([bx0, by0, bx1, by1], radius=8, fill=(8, 14, 24, 192), outline=(79, 209, 255, 195), width=2)
    d.rectangle([bx0 + 14, by0 + 14, bx0 + 24, by1 - 14], fill=COL_GOLD)
    lbl = "REGISTRO DE CAMPO  //  STARFIELD" if is_es else "FIELD TELEMETRY  //  STARFIELD"
    _draw_tracked_center(d, by0 + 16, lbl, _font("consolab.ttf", 30), COL_WHITE, tracking=2, center_x=(bx0 + bx1) // 2 + 10)
    im.save(p_badge)
    paths["overlay_field_badge"] = p_badge

    # 5. Closing Cliffhanger Slate
    p_end = asset_dir / f"slate_cliffhanger_{lang}.png"
    im = make_nasa_canvas(COL_CRIMSON)
    d = ImageDraw.Draw(im)
    _draw_tracked_center(
        d, 740,
        "FIN DEL ACTO I" if is_es else "END OF ACT I",
        _font("bahnschrift.ttf", 140), COL_GOLD, tracking=24,
    )
    d.line([(1060, 925), (W_4K - 1060, 925)], fill=COL_CYAN, width=5)
    _draw_tracked_center(
        d, 995,
        "CONTINUARÁ EN EL ACTO II: LA FORJA DE KURTZ Y ZAMKA"
        if is_es else "TO BE CONTINUED IN ACT II: THE FORGE OF KURTZ & ZAMKA",
        _font("bahnschrift.ttf", 58), COL_WHITE, tracking=10,
    )
    _draw_tracked_center(
        d, 1175,
        "VOZ VASCO ELEVENLABS  ·  BANDA SONORA ORIGINAL  ·  MASTERIZACIÓN 4K UHD"
        if is_es else "ORIGINAL ELEVENLABS VASCO VOICE  ·  ORIGINAL SCORE  ·  4K UHD MASTER",
        _font("consolab.ttf", 36), COL_MUTED, tracking=6,
    )
    _draw_tracked_center(
        d, 1285,
        "https://0utkast.github.io/",
        _font("consolab.ttf", 40), COL_CYAN, tracking=6,
    )
    im.save(p_end)
    paths["slate_cliffhanger"] = p_end

    return paths


# ---------------------------------------------------------------------------
# Subtitles ASS 4K (3840x2160)
# ---------------------------------------------------------------------------

def _split_subtitle_chunks(text: str, max_line_len: int = 58, max_chunk_lines: int = 2) -> list[str]:
    words = text.strip().split()
    if not words:
        return []
    max_chunk_chars = max_line_len * max_chunk_lines
    total_len = len(" ".join(words))
    n_blocks = max(1, math.ceil(total_len / (max_chunk_chars * 0.88)))
    blocks_words: list[list[str]] = []
    start = 0
    for b in range(n_blocks):
        rem_blocks = n_blocks - b
        if rem_blocks == 1:
            blocks_words.append(words[start:])
            break
        rem_text_len = sum(len(w) + 1 for w in words[start:])
        target_chars = rem_text_len / rem_blocks
        acc = 0
        best_idx = start + 1
        best_score = 1e9
        for i in range(start + 1, len(words) - (rem_blocks - 1) + 1):
            acc += len(words[i - 1]) + 1
            if acc > max_chunk_chars + 6 and i > start + 1:
                break
            score = abs(acc - target_chars)
            last_ch = words[i - 1][-1]
            if last_ch in ".?!…":
                score -= 22.0
            elif last_ch in ",;:":
                score -= 10.0
            if score < best_score:
                best_score = score
                best_idx = i
        blocks_words.append(words[start:best_idx])
        start = best_idx

    chunks: list[str] = []
    for bw in blocks_words:
        s = " ".join(bw)
        if len(s) <= max_line_len:
            chunks.append(s)
        else:
            mid = len(s) / 2.0
            cur = 0
            cut = 1
            best_d = 1e9
            for k in range(1, len(bw)):
                cur += len(bw[k - 1]) + 1
                d = abs(cur - mid)
                if d < best_d:
                    best_d = d
                    cut = k
            l1 = " ".join(bw[:cut])
            l2 = " ".join(bw[cut:])
            chunks.append(f"{l1}\\N{l2}" if l2 else l1)
    return chunks


def _fmt_ass_time(sec: float) -> str:
    sec = max(0.0, sec)
    h = int(sec // 3600)
    m = int((sec % 3600) // 60)
    s = int(sec % 60)
    cs = int(round((sec - math.floor(sec)) * 100))
    if cs >= 100:
        cs = 99
    return f"{h}:{m:02d}:{s:02d}.{cs:02d}"


def write_ass_subtitles(events: list[dict[str, Any]], out_ass: Path, lang: str) -> None:
    header = f"""[Script Info]
Title: El Secreto de Vasco - Acto I ({lang.upper()} 4K)
ScriptType: v4.00+
PlayResX: 3840
PlayResY: 2160
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Vasco,Segoe UI,74,&H00FFEAF4,&H00FFFFFF,&H00080C14,&HA0000000,-1,0,0,0,100,100,0.6,0,1,4.8,2.5,2,260,260,115,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    rows: list[str] = []
    for ev in events:
        t0 = float(ev["start"])
        dur = float(ev["end"] - ev["start"])
        chunks = _split_subtitle_chunks(ev["text"], max_line_len=58, max_chunk_lines=2)
        if not chunks:
            continue
        weights = [max(8, len(c.replace(r"\N", " "))) for c in chunks]
        tot_w = float(sum(weights))
        cur_t = t0
        for idx, (chunk, w) in enumerate(zip(chunks, weights)):
            c_dur = dur * (w / tot_w)
            c_end = t0 + dur if idx == len(chunks) - 1 else cur_t + c_dur
            rows.append(f"Dialogue: 0,{_fmt_ass_time(cur_t)},{_fmt_ass_time(c_end)},Vasco,VASCO,0,0,0,,{chunk}")
            cur_t = c_end
    out_ass.write_text(header + "\n".join(rows) + "\n", encoding="utf-8-sig")


# ---------------------------------------------------------------------------
# 4K Video Segment Renderer + Seamless xfade
# ---------------------------------------------------------------------------

def render_video_segment_4k(
    out_mp4: Path,
    clip_path: Path,
    t0: float,
    t1: float,
    speed_stretch: float = 1.0,
    overlay_png: Path | None = None,
    overlay_window: tuple[float, float] | None = None,
    overlay_fade_in: bool = True,
    overlay_fade_out: bool = True,
    is_anime: bool = True,
) -> float:
    raw_dur = t1 - t0
    expected_dur = raw_dur * speed_stretch
    vf_parts = [
        f"trim=start={t0:.4f}:end={t1:.4f}",
        "setpts=PTS-STARTPTS",
    ]
    if abs(speed_stretch - 1.0) > 1e-4:
        vf_parts.append(f"setpts={speed_stretch:.6f}*PTS")
    vf_parts.extend([
        f"fps={FPS}",
        "scale=3840:2160:flags=lanczos+accurate_rnd+full_chroma_int",
    ])
    if is_anime:
        vf_parts.extend([
            "unsharp=5:5:0.35:5:5:0.0",
            "eq=contrast=1.02:saturation=1.04",
        ])
    vf_parts.append("format=yuv420p")
    base_chain = ",".join(vf_parts)

    if overlay_png is not None:
        cmd = ["ffmpeg", "-y", "-loglevel", "error", "-i", str(clip_path), "-loop", "1", "-i", str(overlay_png)]
        o0, o1 = overlay_window if overlay_window is not None else (0.0, expected_dur)
        ov_filters = ["format=rgba"]
        if overlay_fade_in:
            ov_filters.append(f"fade=t=in:st={o0:.2f}:d=0.45:alpha=1")
        if overlay_fade_out:
            ov_filters.append(f"fade=t=out:st={max(o0 + 0.1, o1 - 0.45):.2f}:d=0.45:alpha=1")
        fc = (
            f"[0:v]{base_chain}[base];"
            f"[1:v]{','.join(ov_filters)}[ov];"
            f"[base][ov]overlay=0:0:shortest=1:format=auto,format=yuv420p[v]"
        )
        cmd.extend(["-filter_complex", fc, "-map", "[v]"])
    else:
        cmd = ["ffmpeg", "-y", "-loglevel", "error", "-i", str(clip_path), "-vf", base_chain]

    cmd.extend([
        "-t", f"{expected_dur:.4f}",
        "-an",
        "-c:v", "h264_nvenc", "-preset", "p5", "-rc", "vbr", "-cq", "16", "-b:v", "42M", "-maxrate", "60M",
        "-pix_fmt", "yuv420p", "-r", str(FPS),
        str(out_mp4),
    ])
    run_cmd(cmd)
    return ffprobe_duration(out_mp4)


def render_slate_4k(out_mp4: Path, slate_png: Path, dur: float, fade_in: float = 0.40, fade_out: float = 0.55) -> float:
    vf = (
        f"scale=3840:2160,fps={FPS},format=yuv420p,"
        f"fade=t=in:st=0:d={fade_in:.2f},fade=t=out:st={max(0.1, dur - fade_out):.2f}:d={fade_out:.2f}"
    )
    cmd = [
        "ffmpeg", "-y", "-loglevel", "error",
        "-loop", "1", "-t", f"{dur:.4f}", "-i", str(slate_png),
        "-vf", vf,
        "-an",
        "-c:v", "h264_nvenc", "-preset", "p5", "-rc", "vbr", "-cq", "15", "-b:v", "24M",
        "-pix_fmt", "yuv420p", "-r", str(FPS),
        str(out_mp4),
    ]
    run_cmd(cmd)
    return ffprobe_duration(out_mp4)


def join_two_with_xfade(seg_a: Path, dur_a: float, seg_b: Path, xdur: float, out_mp4: Path) -> tuple[float, float]:
    offset = max(0.10, dur_a - xdur)
    fc = (
        f"[0:v]settb=1/24000,fps={FPS},format=yuv420p[a];"
        f"[1:v]settb=1/24000,fps={FPS},format=yuv420p[b];"
        f"[a][b]xfade=transition=fade:duration={xdur:.3f}:offset={offset:.4f}[v]"
    )
    cmd = [
        "ffmpeg", "-y", "-loglevel", "error",
        "-i", str(seg_a), "-i", str(seg_b),
        "-filter_complex", fc, "-map", "[v]", "-an",
        "-c:v", "h264_nvenc", "-preset", "p5", "-rc", "vbr", "-cq", "16", "-b:v", "42M", "-maxrate", "60M",
        "-pix_fmt", "yuv420p", "-r", str(FPS),
        str(out_mp4),
    ]
    run_cmd(cmd)
    return ffprobe_duration(out_mp4), offset


# ---------------------------------------------------------------------------
# Audio Mixing & Ducking
# ---------------------------------------------------------------------------

def mix_at(buf: np.ndarray, clip: np.ndarray, start_s: float, gain_db: float = 0.0) -> None:
    if clip.shape[0] == 0:
        return
    idx = int(round(start_s * SAMPLE_RATE))
    if idx >= buf.shape[0] or idx + clip.shape[0] <= 0:
        return
    src_start = max(0, -idx)
    dst_start = max(0, idx)
    n = min(clip.shape[0] - src_start, buf.shape[0] - dst_start)
    if n <= 0:
        return
    g = float(10.0 ** (gain_db / 20.0))
    buf[dst_start : dst_start + n] += clip[src_start : src_start + n] * g


def build_music_bed(total_samples: int, t_jemison_start: float, t_climax_start: float) -> np.ndarray:
    bed = np.zeros((total_samples, 2), dtype=np.float32)

    m1 = normalize_rms(decode_audio_stereo_f32(MUSIC_DIR / "01_VS_Lodge_And_Frontier.mp3"), -17.0)
    m2 = normalize_rms(decode_audio_stereo_f32(MUSIC_DIR / "02_VS_Cargo_And_Galileo.mp3"), -16.5)
    m3 = normalize_rms(decode_audio_stereo_f32(MUSIC_DIR / "03_VS_Raid_And_Constellation_Finale.mp3"), -17.0)

    xfade = int(2.2 * SAMPLE_RATE)

    def fill_region(track: np.ndarray, s_start: int, s_end: int, final_tail: bool = False) -> None:
        pos = s_start
        first = True
        while pos < s_end - SAMPLE_RATE // 2:
            chunk = track.copy()
            if first:
                fi = min(int(1.2 * SAMPLE_RATE), chunk.shape[0] // 2)
                chunk[:fi] *= np.linspace(0.0, 1.0, fi, dtype=np.float32)[:, None]
                first = False
            else:
                fi = min(xfade, chunk.shape[0] // 2)
                chunk[:fi] *= np.linspace(0.0, 1.0, fi, dtype=np.float32)[:, None]
            take = min(chunk.shape[0], s_end - pos)
            seg = chunk[:take].copy()
            if pos + take >= s_end and final_tail:
                seg = apply_fades(seg, fade_in_s=0.05, fade_out_s=2.0)
            else:
                fo = min(xfade, seg.shape[0] // 2)
                seg[-fo:] *= np.linspace(1.0, 0.0, fo, dtype=np.float32)[:, None]
            bed[pos : pos + take] += seg
            pos += max(SAMPLE_RATE, chunk.shape[0] - xfade)

    s_m1_end = min(total_samples, int((t_jemison_start + 1.5) * SAMPLE_RATE))
    s_m2_start = max(0, int((t_jemison_start - 1.0) * SAMPLE_RATE))
    s_m2_end = min(total_samples, int((t_climax_start + 1.5) * SAMPLE_RATE))
    s_m3_start = max(0, int((t_climax_start - 1.0) * SAMPLE_RATE))

    fill_region(m1, int(0.25 * SAMPLE_RATE), s_m1_end, final_tail=False)
    fill_region(m2, s_m2_start, s_m2_end, final_tail=False)
    fill_region(m3, s_m3_start, total_samples, final_tail=True)
    return bed


def compute_speech_duck_curve(voice_bus: np.ndarray, base_gain_db: float = -10.0, duck_gain_db: float = -20.5) -> np.ndarray:
    mono = np.max(np.abs(voice_bus), axis=1)
    hop = SAMPLE_RATE // 100
    n_blocks = (mono.shape[0] + hop - 1) // hop
    padded = np.zeros(n_blocks * hop, dtype=np.float32)
    padded[: mono.shape[0]] = mono
    blocks = padded.reshape(n_blocks, hop).max(axis=1)
    active = (blocks > 0.015).astype(np.float32)

    env = np.zeros_like(active)
    cur = 0.0
    att = 1.0 - math.exp(-0.01 / 0.12)
    rel = 1.0 - math.exp(-0.01 / 0.60)
    for i, a in enumerate(active):
        cur += (a - cur) * (att if a > cur else rel)
        env[i] = cur

    gain_db = base_gain_db + env * (duck_gain_db - base_gain_db)
    gain_lin = (10.0 ** (gain_db / 20.0)).astype(np.float32)
    gain_samples = np.interp(
        np.arange(voice_bus.shape[0], dtype=np.float32),
        np.arange(n_blocks, dtype=np.float32) * hop,
        gain_lin,
    ).astype(np.float32)
    return gain_samples[:, None]


# ---------------------------------------------------------------------------
# Hybrid Act I Assembly
# ---------------------------------------------------------------------------

def build_act1_for_lang(lang: str) -> None:
    is_es = lang == "es"
    work_tmp = PROJ_DIR / f"_build_act1_{lang}"
    for d in (RENDER_DIR, QA_DIR, work_tmp, work_tmp / "segments_4k"):
        d.mkdir(parents=True, exist_ok=True)

    manifest_path = AUDIO_DIR / f"vasco_narration_{lang}" / f"narration_manifest_{lang}.json"
    if not manifest_path.is_file():
        raise FileNotFoundError(f"Missing narration manifest: {manifest_path}. Run generar_audio_vasco_acto1.py first.")
    narr_items = {it["id"]: it for it in json.loads(manifest_path.read_text(encoding="utf-8"))}

    out_master_wav = AUDIO_DIR / f"acto1_vasco_{lang}_master_4k.wav"
    out_ass = AUDIO_DIR / f"acto1_vasco_{lang}_4k.ass"
    out_mp4 = RENDER_DIR / (
        "ElSecretoDeVasco_Corto_Acto1_ES_4K.mp4" if is_es else "VascosSecret_Short_Act1_EN_4K.mp4"
    )
    out_qa_jpg = QA_DIR / f"qa_acto1_vasco_{lang}_4k.jpg"

    print(f"\n==================== BUILDING VASCO'S SECRET ACT I ({lang.upper()} 4K) ====================")
    visuals = generate_4k_slates_and_overlays(work_tmp / "assets_4k", lang)

    voices: dict[str, tuple[np.ndarray, float, str]] = {}
    for nid, it in narr_items.items():
        arr = trim_audio_silence(decode_audio_stereo_f32(Path(it["wav"])), thresh_db=-46.0, pad_ms=40.0)
        arr = normalize_rms(apply_vasco_presence(arr), target_dbfs=-15.5)
        voices[nid] = (arr, arr.shape[0] / SAMPLE_RATE, it["text"])

    def fit_single(clip_id: str, t0: float, t1: float, nid: str, lead: float = 0.45, tail: float = 0.65) -> tuple[float, float, float]:
        raw = t1 - t0
        vdur = voices[nid][1]
        needed = lead + vdur + tail
        stretch = max(1.0, needed / raw)
        assert stretch <= 1.35, f"Excessive stretch {stretch:.2f} needed for {clip_id}/{nid}"
        return t0, t1, stretch

    def fit_hybrid(
        anime_t0: float,
        anime_t1: float,
        gp_t0: float,
        gp_t1_base: float,
        gp_t1_max: float,
        nid: str,
        xdur: float = 0.60,
        lead: float = 0.45,
        tail: float = 0.65,
    ) -> tuple[float, float, float, float, float]:
        vdur = voices[nid][1]
        needed = lead + vdur + tail
        anime_raw = anime_t1 - anime_t0
        gp_base_dur = gp_t1_base - gp_t0
        cur_tot = anime_raw + gp_base_dur - xdur
        gp_t1 = gp_t1_base
        if cur_tot < needed:
            extra_avail = max(0.0, gp_t1_max - gp_t1_base)
            add = min(extra_avail, needed - cur_tot)
            gp_t1 += add
            cur_tot = anime_raw + (gp_t1 - gp_t0) - xdur
        stretch = max(1.0, needed / cur_tot)
        assert stretch <= 1.25, f"Excessive hybrid stretch {stretch:.2f} for {nid}"
        return anime_t0, anime_t1, gp_t0, gp_t1, stretch

    # Compute exact synced windows per block
    s01_t0, s01_t1, s01_st = fit_single("S01", 0.80, 14.80, "N01", lead=0.60, tail=0.70)
    s02_t0, s02_t1, s02_st = fit_single("S02", 4.20, 14.80, "N02", lead=0.45, tail=0.60)
    s03_t0, s03_t1, s03_st = fit_single("S03", 0.30, 14.60, "N03", lead=0.45, tail=0.70)
    s04_t0, s04_t1, s04_st = fit_single("S04", 3.60, 14.80, "N04", lead=0.45, tail=0.60)
    s05_t0, s05_t1, s05_st = fit_single("S05", 0.80, 14.80, "N05", lead=0.45, tail=0.70)

    s06_t0, s06_t1, gp1_t0, gp1_t1, h6_st = fit_hybrid(1.20, 14.50, 0.40, 8.80, 10.60, "N06")
    s07_t0, s07_t1, gp2_t0, gp2_t1, h7_st = fit_hybrid(0.20, 14.80, 394.00, 402.20, 405.00, "N07")
    s08_t0, s08_t1, gp3_t0, gp3_t1, h8_st = fit_hybrid(0.20, 14.80, 0.30, 8.10, 8.40, "N08")
    s09_t0, s09_t1, gp4_t0, gp4_t1, h9_st = fit_hybrid(0.20, 11.40, 823.20, 831.20, 832.50, "N09")

    s10_t0, s10_t1, s10_st = fit_single("S10", 0.00, 14.80, "N10", lead=0.45, tail=0.90)

    gp1_clip = TRAILER_CLIPS_DIR / "clip_03_[016s-026s]_(0m16s)_act1_jemison_orbital_scan.mp4"
    gp2_clip = V1_GAMEPLAY
    gp3_clip = TRAILER_CLIPS_DIR / "clip_05_[036s-044s]_(0m36s)_act1_jemison_power_frontier.mp4"
    gp4_clip = V1_GAMEPLAY

    # Timeline blocks (render each atomic piece to work_tmp/segments_4k, joining hybrids via 0.60s xfade)
    blocks: list[dict[str, Any]] = [
        {"id": "01_slate_open", "kind": "slate", "png": visuals["slate_open"], "dur": 3.00},
        {
            "id": "02_S01_lodge", "kind": "clip", "clip": CLIPS_4K_DIR / "S01_4k.mp4",
            "t0": s01_t0, "t1": s01_t1, "stretch": s01_st, "is_anime": True, "amb_db": -14.0,
            "overlay": visuals["overlay_title"], "ov_win": (1.60, 8.20),
            "voice": ("N01", 0.60),
        },
        {
            "id": "03_S02_awaken", "kind": "clip", "clip": CLIPS_4K_DIR / "S02_4k.mp4",
            "t0": s02_t0, "t1": s02_t1, "stretch": s02_st, "is_anime": True, "amb_db": -13.5,
            "voice": ("N02", 0.45),
        },
        {
            "id": "04_S03_briefing", "kind": "clip", "clip": CLIPS_4K_DIR / "S03_4k.mp4",
            "t0": s03_t0, "t1": s03_t1, "stretch": s03_st, "is_anime": True, "amb_db": -13.5,
            "voice": ("N03", 0.45),
        },
        {"id": "05_slate_act1", "kind": "slate", "png": visuals["slate_act1"], "dur": 3.00},
        {
            "id": "06_S04_basement", "kind": "clip", "clip": CLIPS_4K_DIR / "S04_4k.mp4",
            "t0": s04_t0, "t1": s04_t1, "stretch": s04_st, "is_anime": True, "amb_db": -13.5,
            "voice": ("N04", 0.45),
        },
        {
            "id": "07_S05_liftoff", "kind": "clip", "clip": CLIPS_4K_DIR / "S05_4k.mp4",
            "t0": s05_t0, "t1": s05_t1, "stretch": s05_st, "is_anime": True, "amb_db": -13.0,
            "voice": ("N05", 0.45),
        },
        {
            "id": "08_S06_GP1_scan", "kind": "hybrid", "xdur": 0.60, "stretch": h6_st,
            "anime_clip": CLIPS_4K_DIR / "S06_4k.mp4", "a_t0": s06_t0, "a_t1": s06_t1, "amb_db": -13.5,
            "gp_clip": gp1_clip, "g_t0": gp1_t0, "g_t1": gp1_t1, "gp_badge": visuals["overlay_field_badge"],
            "voice": ("N06", 0.45),
        },
        {
            "id": "09_S07_GP2_extractor", "kind": "hybrid", "xdur": 0.60, "stretch": h7_st,
            "anime_clip": CLIPS_4K_DIR / "S07_4k.mp4", "a_t0": s07_t0, "a_t1": s07_t1, "amb_db": -13.5,
            "gp_clip": gp2_clip, "g_t0": gp2_t0, "g_t1": gp2_t1, "gp_badge": visuals["overlay_field_badge"],
            "voice": ("N07", 0.45),
        },
        {
            "id": "10_S08_GP3_solar", "kind": "hybrid", "xdur": 0.60, "stretch": h8_st,
            "anime_clip": CLIPS_4K_DIR / "S08_4k.mp4", "a_t0": s08_t0, "a_t1": s08_t1, "amb_db": -13.5,
            "gp_clip": gp3_clip, "g_t0": gp3_t0, "g_t1": gp3_t1, "gp_badge": visuals["overlay_field_badge"],
            "voice": ("N08", 0.45),
        },
        {
            "id": "11_S09_GP4_airlock", "kind": "hybrid", "xdur": 0.60, "stretch": h9_st,
            "anime_clip": CLIPS_4K_DIR / "S09_4k.mp4", "a_t0": s09_t0, "a_t1": s09_t1, "amb_db": -13.5,
            "gp_clip": gp4_clip, "g_t0": gp4_t0, "g_t1": gp4_t1, "gp_badge": visuals["overlay_field_badge"],
            "voice": ("N09", 0.45),
        },
        {
            "id": "12_S10_kurtz", "kind": "clip", "clip": CLIPS_4K_DIR / "S10_4k.mp4",
            "t0": s10_t0, "t1": s10_t1, "stretch": s10_st, "is_anime": True, "amb_db": -13.5,
            "voice": ("N10", 0.45),
        },
        {"id": "13_slate_cliff", "kind": "slate", "png": visuals["slate_cliffhanger"], "dur": 6.50},
    ]

    seg_dir = work_tmp / "segments_4k"
    concat_parts: list[Path] = []
    timeline: dict[str, dict[str, Any]] = {}
    cur_t = 0.0

    print(f"=== [1/5] Rendering {len(blocks)} 4K UHD blocks ({lang.upper()}) ===")
    for blk in blocks:
        bid = blk["id"]
        kind = blk["kind"]
        if kind == "slate":
            out_p = seg_dir / f"{bid}.mp4"
            dur = render_slate_4k(out_p, blk["png"], blk["dur"], fade_in=0.40, fade_out=1.20 if bid == "13_slate_cliff" else 0.55)
            concat_parts.append(out_p)
            timeline[bid] = {"start": cur_t, "end": cur_t + dur, "dur": dur}
            print(f"  [{bid}] {cur_t:6.2f}s -> {cur_t + dur:6.2f}s ({dur:5.2f}s slate)")
            cur_t += dur
        elif kind == "clip":
            out_p = seg_dir / f"{bid}.mp4"
            dur = render_video_segment_4k(
                out_p, blk["clip"], blk["t0"], blk["t1"],
                speed_stretch=blk["stretch"],
                overlay_png=blk.get("overlay"),
                overlay_window=blk.get("ov_win"),
                is_anime=blk["is_anime"],
            )
            concat_parts.append(out_p)
            timeline[bid] = {"start": cur_t, "end": cur_t + dur, "dur": dur}
            print(f"  [{bid}] {cur_t:6.2f}s -> {cur_t + dur:6.2f}s ({dur:5.2f}s | stretch={blk['stretch']:.3f})")
            cur_t += dur
        elif kind == "hybrid":
            part_a = seg_dir / f"{bid}_a.mp4"
            part_b = seg_dir / f"{bid}_b.mp4"
            out_p = seg_dir / f"{bid}.mp4"
            dur_a = render_video_segment_4k(part_a, blk["anime_clip"], blk["a_t0"], blk["a_t1"], speed_stretch=blk["stretch"], is_anime=True)
            dur_b = render_video_segment_4k(
                part_b, blk["gp_clip"], blk["g_t0"], blk["g_t1"],
                speed_stretch=blk["stretch"], overlay_png=blk["gp_badge"], is_anime=False,
            )
            tot_dur, gp_rel_start = join_two_with_xfade(part_a, dur_a, part_b, blk["xdur"], out_p)
            concat_parts.append(out_p)
            timeline[bid] = {
                "start": cur_t,
                "end": cur_t + tot_dur,
                "dur": tot_dur,
                "gp_start": cur_t + gp_rel_start,
                "dur_a": dur_a,
            }
            print(f"  [{bid}] {cur_t:6.2f}s -> {cur_t + tot_dur:6.2f}s (anime={dur_a:.2f}s + gp={dur_b:.2f}s | stretch={blk['stretch']:.3f})")
            cur_t += tot_dur

    print("=== [2/5] Concatenating silent 4K video track ===")
    concat_txt = work_tmp / "concat_4k.txt"
    concat_txt.write_text("\n".join(f"file '{p.as_posix()}'" for p in concat_parts) + "\n", encoding="utf-8")
    silent_4k = work_tmp / "video_silent_4k.mp4"
    run_cmd(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(concat_txt), "-c", "copy", str(silent_4k)])
    exact_video_dur = ffprobe_duration(silent_4k)
    total_samples = int(round(exact_video_dur * SAMPLE_RATE))
    print(f"[VIDEO SILENT 4K OK] {exact_video_dur:.2f}s")

    print("=== [3/5] Mixing 48 kHz Vasco narration, Flow ambience, SFX & ElevenLabs music ===")
    voice_bus = np.zeros((total_samples, 2), dtype=np.float32)
    amb_bus = np.zeros((total_samples, 2), dtype=np.float32)
    sfx_bus = np.zeros((total_samples, 2), dtype=np.float32)
    sub_events: list[dict[str, Any]] = []

    for blk in blocks:
        bid = blk["id"]
        tm = timeline[bid]
        if blk["kind"] == "clip":
            amb = decode_audio_stereo_f32(blk["clip"], blk["t0"], blk["t1"], speed_stretch=blk["stretch"])
            mix_at(amb_bus, apply_fades(amb, 0.35, 0.35), tm["start"], gain_db=blk["amb_db"])
        elif blk["kind"] == "hybrid":
            amb = decode_audio_stereo_f32(blk["anime_clip"], blk["a_t0"], blk["a_t1"], speed_stretch=blk["stretch"])
            mix_at(amb_bus, apply_fades(amb, 0.35, 0.55), tm["start"], gain_db=blk["amb_db"])

        if "voice" in blk:
            nid, lead = blk["voice"]
            arr, vdur, txt = voices[nid]
            t_start = tm["start"] + lead
            t_end = t_start + vdur
            assert t_end <= tm["end"] - 0.15, f"Voice overflow in {bid}/{nid}: end={t_end:.2f} > block_end={tm['end']:.2f}"
            mix_at(voice_bus, arr, t_start, gain_db=0.0)
            sub_events.append({"start": t_start, "end": t_end, "text": txt})
            print(f"  [SYNC:{nid}] block={tm['dur']:5.2f}s | voice={vdur:5.2f}s | tail={tm['end'] - t_end:+.2f}s")

    # ElevenLabs SFX cues
    sfx_ping = normalize_rms(decode_audio_stereo_f32(SFX_DIR / "vs_tr_sfx_telemetry_ping.mp3"), -15.0)
    sfx_swell = normalize_rms(decode_audio_stereo_f32(SFX_DIR / "vs_tr_sfx_grav_swell.mp3"), -14.5)
    sfx_finale = normalize_rms(decode_audio_stereo_f32(SFX_DIR / "vs_tr_sfx_finale_chord.mp3"), -14.5)

    mix_at(sfx_bus, sfx_ping, 0.35, gain_db=-4.0)
    mix_at(sfx_bus, sfx_ping, timeline["05_slate_act1"]["start"] + 0.15, gain_db=-4.0)
    mix_at(sfx_bus, sfx_swell, max(0.0, timeline["07_S05_liftoff"]["start"] - 0.40), gain_db=-4.0)
    mix_at(sfx_bus, sfx_ping, timeline["11_S09_GP4_airlock"]["start"] + 7.20, gain_db=-4.5)
    mix_at(sfx_bus, sfx_swell, max(0.0, timeline["12_S10_kurtz"]["start"] - 0.60), gain_db=-4.5)
    mix_at(sfx_bus, sfx_finale, timeline["13_slate_cliff"]["start"] + 0.15, gain_db=-3.0)

    music_bed = build_music_bed(
        total_samples,
        t_jemison_start=timeline["08_S06_GP1_scan"]["start"],
        t_climax_start=timeline["12_S10_kurtz"]["start"],
    )
    duck_curve = compute_speech_duck_curve(voice_bus, base_gain_db=-10.0, duck_gain_db=-20.5)
    master = voice_bus + amb_bus + sfx_bus + (music_bed * duck_curve)

    tail_n = int(1.4 * SAMPLE_RATE)
    master[-tail_n:] *= np.linspace(1.0, 0.0, tail_n, dtype=np.float32)[:, None]
    peak = float(np.max(np.abs(master)) + 1e-9)
    if peak > 0.90:
        master = np.tanh(master * 0.94) * 0.92

    raw_master_wav = work_tmp / f"raw_master_{lang}.wav"
    pcm16 = np.clip(master * 32767.0, -32768.0, 32767.0).astype("<i2")
    with wave.open(str(raw_master_wav), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SAMPLE_RATE)
        wf.writeframes(pcm16.tobytes())

    run_cmd([
        "ffmpeg", "-y", "-loglevel", "error",
        "-i", str(raw_master_wav),
        "-af", "loudnorm=I=-14.0:TP=-1.5:LRA=9.0",
        "-ar", str(SAMPLE_RATE), "-ac", "2", "-c:a", "pcm_s16le",
        str(out_master_wav),
    ])

    write_ass_subtitles(sub_events, out_ass, lang)
    print(f"[AUDIO + SUBS OK] {out_master_wav.name} | {out_ass.name} ({len(sub_events)} narration blocks)")

    print(f"=== [4/5] Encoding Final 4K UHD Master ({out_mp4.name}) ===")
    rel_ass = out_ass.relative_to(PROJ_DIR).as_posix()
    run_cmd(
        [
            "ffmpeg", "-y", "-loglevel", "error",
            "-i", str(silent_4k),
            "-i", str(out_master_wav),
            "-vf", f"ass={rel_ass}",
            "-map", "0:v:0", "-map", "1:a:0",
            "-c:v", "h264_nvenc", "-preset", "p6", "-rc", "vbr", "-cq", "17", "-b:v", "38M", "-maxrate", "56M",
            "-pix_fmt", "yuv420p", "-r", str(FPS),
            "-c:a", "aac", "-b:a", "320k", "-ar", str(SAMPLE_RATE), "-ac", "2",
            "-movflags", "+faststart",
            "-shortest",
            str(out_mp4),
        ],
        cwd=PROJ_DIR,
    )
    final_dur = ffprobe_duration(out_mp4)
    print(f"[MASTER 4K OK] {out_mp4} ({final_dur:.2f}s)")

    print(f"=== [5/5] Extracting 16-frame 4K QA contact sheet ({out_qa_jpg.name}) ===")
    sample_specs = [
        ("Open Slate", timeline["01_slate_open"]["start"] + 1.5),
        ("S01 Title", timeline["02_S01_lodge"]["start"] + 4.2),
        ("S02 Awaken", timeline["03_S02_awaken"]["start"] + 4.5),
        ("S03 Briefing", timeline["04_S03_briefing"]["start"] + 5.0),
        ("S04 Basement", timeline["06_S04_basement"]["start"] + 4.5),
        ("S05 Frontier", timeline["07_S05_liftoff"]["start"] + 5.0),
        ("S06 Orbit", timeline["08_S06_GP1_scan"]["start"] + 4.5),
        ("GP1 StarMap", timeline["08_S06_GP1_scan"]["gp_start"] + 3.5),
        ("S07 Jemison", timeline["09_S07_GP2_extractor"]["start"] + 4.5),
        ("GP2 Extractor", timeline["09_S07_GP2_extractor"]["gp_start"] + 3.5),
        ("S08 Solar", timeline["10_S08_GP3_solar"]["start"] + 5.0),
        ("GP3 Power", timeline["10_S08_GP3_solar"]["gp_start"] + 3.5),
        ("S09 Airlock", timeline["11_S09_GP4_airlock"]["start"] + 4.5),
        ("GP4 Sealed", timeline["11_S09_GP4_airlock"]["gp_start"] + 5.5),
        ("S10 Kurtz", timeline["12_S10_kurtz"]["start"] + 6.5),
        ("Cliffhanger", timeline["13_slate_cliff"]["start"] + 2.5),
    ]
    tiles: list[Image.Image] = []
    tw, th = 960, 540
    for idx, (lbl, ts) in enumerate(sample_specs):
        png_tmp = work_tmp / f"qa_{idx:02d}.png"
        run_cmd([
            "ffmpeg", "-y", "-loglevel", "error",
            "-ss", f"{ts:.3f}", "-i", str(out_mp4),
            "-frames:v", "1", "-vf", f"scale={tw}:{th}",
            str(png_tmp),
        ])
        im = Image.open(png_tmp).convert("RGB")
        dr = ImageDraw.Draw(im)
        dr.rectangle([tw - 310, 10, tw - 10, 48], fill=(8, 12, 20))
        dr.text((tw - 300, 18), f"#{idx+1:02d} {lbl} ({ts:5.1f}s)", fill=(232, 184, 75))
        tiles.append(im)

    sheet = Image.new("RGB", (tw * 4, th * 4), (8, 12, 20))
    for idx, im in enumerate(tiles):
        r, c = divmod(idx, 4)
        sheet.paste(im, (c * tw, r * th))
    sheet.save(out_qa_jpg, quality=92)
    print(f"[QA SHEET OK] {out_qa_jpg}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Assemble 4K UHD Act I of Vasco's Secret (ES & EN).")
    parser.add_argument("--lang", choices=["es", "en", "both"], default="both")
    args = parser.parse_args()
    langs = ["es", "en"] if args.lang == "both" else [args.lang]
    for lg in langs:
        build_act1_for_lang(lg)


if __name__ == "__main__":
    main()
