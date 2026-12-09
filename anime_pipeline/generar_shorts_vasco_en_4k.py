# -*- coding: utf-8 -*-
"""
generar_shorts_vasco_en_4k.py — Generador de 3 YouTube Shorts Nativos en 4K Vertical
(2160x3840 @ 24 fps, 9:16, English) para «VASCO'S SECRET / EL SECRETO DE VASCO»:

  1. Short01_Barretts_Secret_EN_4K.mp4   (~35.4s, Act I Mystery Hook)
  2. Short02_Galileo_Corvette_EN_4K.mp4 (~38.4s, Acts II-III Galileo III Reveal & Dogfight)
  3. Short03_Crimson_Fleet_Raid_EN_4K.mp4 (~47.1s, Acts III-IV Night Raid Climax & Protocol III)

Características:
  - Recorte y paneo horizontal dinámico 9:16 desde los másteres Anime 4K limpios (`03_CLIPS_FLOW_4K/Sxx_4k.mp4`).
  - Voces inglesas reales de Vasco (48 kHz `04_AUDIO_MASTER/vasco_narration*_en/`) + ducking musical ElevenLabs + SFX.
  - Subtítulos verticales ASS en zona segura de YouTube Shorts (PlayRes 2160x3840, MarginV=960, MarginR=260).
  - Cartela final vertical 4K NASA-punk con enlace a https://0utkast.github.io/ y flecha hacia Related Video.
  - Metadatos listos para YouTube Studio (`METADATOS_YOUTUBE_SHORTS_EN.txt`) y hoja QA 3x4 (`qa_shorts_vasco_en_4k.jpg`).

Uso:
  python corto_animado_vascos_secret/generar_shorts_vasco_en_4k.py
"""

from __future__ import annotations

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
SHORTS_DIR = PROJ_DIR / "06_YOUTUBE_SHORTS"
QA_DIR = PROJ_DIR / "02_QA_SHEETS"
WORK_TMP = PROJ_DIR / "_build_shorts_en_4k"

TRAILER_AUDIO_DIR = WORKSPACE_DIR / "KIT_CAMTASIA_TRAILER_VASCOS_SECRET_EN" / "01_AUDIO" / "stems_individuales"
MUSIC_DIR = TRAILER_AUDIO_DIR / "music_elevenlabs"
SFX_DIR = TRAILER_AUDIO_DIR / "sfx_elevenlabs"

SAMPLE_RATE = 48000
FPS = 24
W_VERT, H_VERT = 2160, 3840

COL_BG = (8, 12, 20, 255)
COL_GOLD = (232, 184, 75, 255)
COL_CRIMSON = (200, 62, 55, 255)
COL_CYAN = (79, 209, 255, 255)
COL_WHITE = (236, 243, 252, 255)
COL_MUTED = (182, 204, 228, 238)

FULL_FILM_EN_URL = "https://youtu.be/ILAREshz_t0"
TRAILER_EN_URL = "https://youtu.be/xjc0WCQw45U"
PORTAL_URL = "https://0utkast.github.io/"


def run_cmd(cmd: list[str], cwd: Path | None = None) -> None:
    proc = subprocess.run(
        cmd,
        cwd=str(cwd) if cwd else None,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    if proc.returncode != 0:
        raise RuntimeError(f"Command failed ({proc.returncode}): {' '.join(cmd)}\n{proc.stderr[-2500:]}")


def ffprobe_video_dims(path: Path) -> tuple[int, int, float]:
    info = json.loads(
        subprocess.check_output(
            [
                "ffprobe", "-v", "error", "-select_streams", "v:0",
                "-show_entries", "stream=width,height:format=duration",
                "-of", "json", str(path),
            ],
            text=True,
        )
    )
    st = info["streams"][0]
    return int(st["width"]), int(st["height"]), float(info["format"]["duration"])


def ffprobe_duration(path: Path) -> float:
    out = subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", str(path)],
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
        cmd.extend(["-af", f"atempo={1.0 / speed_stretch:.6f}"])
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
    idx = np.where(mono > (10.0 ** (thresh_db / 20.0)))[0]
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


def normalize_rms(samples: np.ndarray, target_dbfs: float = -16.0) -> np.ndarray:
    if samples.shape[0] == 0:
        return samples
    mono = np.sqrt(np.mean(samples ** 2, axis=1))
    active = mono[mono > (10.0 ** (-42.0 / 20.0))]
    cur_rms = float(np.sqrt(np.mean(active ** 2))) if active.size > 100 else float(np.sqrt(np.mean(samples ** 2)))
    if cur_rms < 1e-7:
        return samples
    gain = min((10.0 ** (target_dbfs / 20.0)) / cur_rms, 4.5)
    return (samples * gain).astype(np.float32)


def apply_vasco_presence(samples: np.ndarray) -> np.ndarray:
    if samples.shape[0] < 128:
        return samples
    sos = butter(2, [95.0, 7800.0], btype="bandpass", fs=SAMPLE_RATE, output="sos")
    filt = np.zeros_like(samples)
    for ch in range(2):
        filt[:, ch] = sosfiltfilt(sos, samples[:, ch]).astype(np.float32)
    return (0.72 * samples + 0.28 * filt).astype(np.float32)


def apply_fades(samples: np.ndarray, fade_in_s: float = 0.02, fade_out_s: float = 0.02) -> np.ndarray:
    out = samples.copy()
    n_in = min(int(fade_in_s * SAMPLE_RATE), out.shape[0] // 2)
    n_out = min(int(fade_out_s * SAMPLE_RATE), out.shape[0] // 2)
    if n_in > 1:
        out[:n_in] *= np.linspace(0.0, 1.0, n_in, dtype=np.float32)[:, None]
    if n_out > 1:
        out[-n_out:] *= np.linspace(1.0, 0.0, n_out, dtype=np.float32)[:, None]
    return out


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
    buf[dst_start : dst_start + n] += clip[src_start : src_start + n] * float(10.0 ** (gain_db / 20.0))


def _loop_music_window(track: np.ndarray, start_s: float, end_s: float, fade_in_s: float, fade_out_s: float, total_samples: int) -> np.ndarray:
    buf = np.zeros((total_samples, 2), dtype=np.float32)
    i0 = max(0, int(round(start_s * SAMPLE_RATE)))
    i1 = min(total_samples, int(round(end_s * SAMPLE_RATE)))
    if i1 <= i0 + SAMPLE_RATE:
        return buf
    xf = min(int(2.0 * SAMPLE_RATE), track.shape[0] // 3)
    win_len = i1 - i0
    local = np.zeros((win_len, 2), dtype=np.float32)
    pos = 0
    while pos < win_len:
        chunk = track.copy()
        if pos > 0 and xf > 1:
            chunk[:xf] *= np.linspace(0.0, 1.0, xf, dtype=np.float32)[:, None]
        rem = win_len - pos
        take = min(chunk.shape[0], rem)
        seg = chunk[:take].copy()
        if pos + take < win_len and xf > 1 and seg.shape[0] > xf:
            seg[-xf:] *= np.linspace(1.0, 0.0, xf, dtype=np.float32)[:, None]
        local[pos : pos + take] += seg
        pos += max(SAMPLE_RATE, chunk.shape[0] - xf)
    buf[i0:i1] = apply_fades(local, fade_in_s=fade_in_s, fade_out_s=fade_out_s)
    return buf


def compute_speech_duck_curve(voice_bus: np.ndarray, base_gain_db: float = -9.5, duck_gain_db: float = -20.0) -> np.ndarray:
    mono = np.max(np.abs(voice_bus), axis=1)
    hop = SAMPLE_RATE // 100
    n_blocks = (mono.shape[0] + hop - 1) // hop
    padded = np.zeros(n_blocks * hop, dtype=np.float32)
    padded[: mono.shape[0]] = mono
    active = (padded.reshape(n_blocks, hop).max(axis=1) > 0.015).astype(np.float32)
    env = np.zeros_like(active)
    cur = 0.0
    att = 1.0 - math.exp(-0.01 / 0.10)
    rel = 1.0 - math.exp(-0.01 / 0.55)
    for i, a in enumerate(active):
        cur += (a - cur) * (att if a > cur else rel)
        env[i] = cur
    gain_db = base_gain_db + env * (duck_gain_db - base_gain_db)
    gain_lin = (10.0 ** (gain_db / 20.0)).astype(np.float32)
    return np.interp(np.arange(voice_bus.shape[0], dtype=np.float32), np.arange(n_blocks, dtype=np.float32) * hop, gain_lin).astype(np.float32)[:, None]


def load_en_narration_map() -> dict[str, dict[str, Any]]:
    manifests = [
        AUDIO_DIR / "vasco_narration_en" / "narration_manifest_en.json",
        AUDIO_DIR / "vasco_narration_act2_en" / "narration_manifest_act2_en.json",
        AUDIO_DIR / "vasco_narration_act3_en" / "narration_manifest_act3_en.json",
        AUDIO_DIR / "vasco_narration_act4_en" / "narration_manifest_act4_en.json",
    ]
    out: dict[str, dict[str, Any]] = {}
    for mp in manifests:
        if not mp.is_file():
            raise FileNotFoundError(f"Missing EN narration manifest: {mp}")
        for it in json.loads(mp.read_text(encoding="utf-8")):
            out[it["id"]] = it
    return out


# ---------------------------------------------------------------------------
# Vertical Visual Assets & Subtitles (2160x3840)
# ---------------------------------------------------------------------------

def _font(name: str, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(Path(r"C:\Windows\Fonts") / name), size=size)


def _draw_tracked_center(
    draw: ImageDraw.ImageDraw,
    y: int,
    text: str,
    font: ImageFont.FreeTypeFont,
    fill: tuple[int, int, int, int],
    tracking: int = 8,
    center_x: int = 1030,
) -> None:
    widths = [draw.textlength(ch, font=font) for ch in text]
    x = center_x - (sum(widths) + tracking * max(0, len(text) - 1)) / 2.0
    for ch, w in zip(text, widths):
        draw.text((x, y), ch, font=font, fill=fill)
        x += w + tracking


def generate_vertical_cta_png(out_png: Path) -> Path:
    out_png.parent.mkdir(parents=True, exist_ok=True)
    img = Image.new("RGBA", (W_VERT, H_VERT), COL_BG)
    d = ImageDraw.Draw(img)

    # Frame strictly inside Shorts safe zone
    d.rectangle([140, 560, 1920, 3040], outline=(79, 209, 255, 56), width=3)
    d.line([(260, 560), (760, 560)], fill=COL_GOLD, width=7)
    d.line([(1320, 3040), (1820, 3040)], fill=COL_CRIMSON, width=7)
    for sx, sy in [(260, 720), (1780, 820), (310, 2860), (1740, 2780)]:
        d.ellipse([sx - 3, sy - 3, sx + 3, sy + 3], fill=(220, 238, 255, 110))

    cx = 1030
    _draw_tracked_center(d, 860, "VASCO'S SECRET", _font("bahnschrift.ttf", 122), COL_WHITE, tracking=14, center_x=cx)
    _draw_tracked_center(d, 1025, "THE PIONEER PROTOCOL", _font("bahnschrift.ttf", 64), COL_GOLD, tracking=11, center_x=cx)
    d.line([(480, 1175), (1580, 1175)], fill=COL_CYAN, width=4)

    _draw_tracked_center(d, 1300, "WATCH THE FULL", _font("bahnschrift.ttf", 84), COL_WHITE, tracking=8, center_x=cx)
    _draw_tracked_center(d, 1415, "12-MIN 4K FILM", _font("bahnschrift.ttf", 94), COL_CYAN, tracking=10, center_x=cx)
    _draw_tracked_center(d, 1575, "ALL 4 ACTS · STARFIELD ANIME", _font("consolab.ttf", 42), COL_MUTED, tracking=5, center_x=cx)
    d.line([(560, 1745), (1500, 1745)], fill=COL_GOLD, width=3)

    _draw_tracked_center(d, 1865, "PLAY THE FREE", _font("bahnschrift.ttf", 64), COL_WHITE, tracking=7, center_x=cx)
    _draw_tracked_center(d, 1960, "STARFIELD MOD", _font("bahnschrift.ttf", 72), COL_GOLD, tracking=7, center_x=cx)
    _draw_tracked_center(d, 2095, "OPEN PERMISSIONS · ZERO SFSE", _font("consolab.ttf", 38), COL_MUTED, tracking=4, center_x=cx)
    _draw_tracked_center(d, 2220, PORTAL_URL, _font("consolab.ttf", 44), COL_CYAN, tracking=4, center_x=cx)

    _draw_tracked_center(d, 2580, "TAP RELATED VIDEO BELOW", _font("bahnschrift.ttf", 56), COL_CYAN, tracking=6, center_x=cx)
    _draw_tracked_center(d, 2675, "v  v  v", _font("consolab.ttf", 56), COL_GOLD, tracking=16, center_x=cx)

    img.save(out_png)
    return out_png


def _split_subtitle_chunks(text: str, max_line_len: int = 24, max_chunk_lines: int = 2) -> list[str]:
    words = text.strip().split()
    if not words:
        return []
    max_chunk_chars = max_line_len * max_chunk_lines
    n_blocks = max(1, math.ceil(len(" ".join(words)) / (max_chunk_chars * 0.88)))
    blocks_words: list[list[str]] = []
    start = 0
    for b in range(n_blocks):
        rem = n_blocks - b
        if rem == 1:
            blocks_words.append(words[start:])
            break
        target_chars = sum(len(w) + 1 for w in words[start:]) / rem
        acc, best_idx, best_score = 0, start + 1, 1e9
        for i in range(start + 1, len(words) - (rem - 1) + 1):
            acc += len(words[i - 1]) + 1
            if acc > max_chunk_chars + 5 and i > start + 1:
                break
            score = abs(acc - target_chars)
            if words[i - 1][-1] in ".?!…":
                score -= 22.0
            elif words[i - 1][-1] in ",;:":
                score -= 10.0
            if score < best_score:
                best_score, best_idx = score, i
        blocks_words.append(words[start:best_idx])
        start = best_idx

    chunks: list[str] = []
    for bw in blocks_words:
        s = " ".join(bw)
        if len(s) <= max_line_len:
            chunks.append(s)
        else:
            mid = len(s) / 2.0
            cur, cut, best_d = 0, 1, 1e9
            for k in range(1, len(bw)):
                cur += len(bw[k - 1]) + 1
                d = abs(cur - mid)
                if d < best_d:
                    best_d, cut = d, k
            l1, l2 = " ".join(bw[:cut]), " ".join(bw[cut:])
            chunks.append(f"{l1}\\N{l2}" if l2 else l1)
    return chunks


def _fmt_ass_time(sec: float) -> str:
    sec = max(0.0, sec)
    h = int(sec // 3600)
    m = int((sec % 3600) // 60)
    s = int(sec % 60)
    cs = int(round((sec - math.floor(sec)) * 100))
    return f"{h}:{m:02d}:{s:02d}.{min(cs, 99):02d}"


def write_vertical_ass(events: list[dict[str, Any]], out_ass: Path, title: str) -> None:
    header = f"""[Script Info]
Title: {title}
ScriptType: v4.00+
PlayResX: 2160
PlayResY: 3840
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Vasco,Segoe UI,96,&H00FFEAF4,&H00FFFFFF,&H00080C14,&HA0000000,-1,0,0,0,100,100,0.5,0,1,6.0,3.0,2,140,260,960,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    rows: list[str] = []
    for ev in events:
        t0, dur = float(ev["start"]), float(ev["end"] - ev["start"])
        chunks = _split_subtitle_chunks(ev["text"], max_line_len=24, max_chunk_lines=2)
        if not chunks:
            continue
        weights = [max(6, len(c.replace(r"\N", " "))) for c in chunks]
        tot_w = float(sum(weights))
        cur_t = t0
        for idx, (chunk, w) in enumerate(zip(chunks, weights)):
            c_end = t0 + dur if idx == len(chunks) - 1 else cur_t + dur * (w / tot_w)
            rows.append(f"Dialogue: 0,{_fmt_ass_time(cur_t)},{_fmt_ass_time(c_end)},Vasco,VASCO,0,0,0,,{chunk}")
            cur_t = c_end
    out_ass.write_text(header + "\n".join(rows) + "\n", encoding="utf-8-sig")


# ---------------------------------------------------------------------------
# Vertical Video Renderers (2160x3840 @ 24 fps, NVENC)
# ---------------------------------------------------------------------------

def render_vertical_segment_4k(
    out_mp4: Path,
    clip_path: Path,
    t0: float,
    t1: float,
    speed_stretch: float = 1.0,
    cx0: float = 0.50,
    cx1: float | None = None,
) -> float:
    in_w, in_h, _ = ffprobe_video_dims(clip_path)
    raw_dur = t1 - t0
    expected_dur = raw_dur * speed_stretch
    if cx1 is None:
        cx1 = cx0

    ch = in_h - (in_h % 2)
    cw = int(round(ch * 9.0 / 16.0))
    cw -= cw % 2
    max_x = max(0, in_w - cw)
    x0 = int(round(max(0.0, min(1.0, cx0)) * max_x))
    x1 = int(round(max(0.0, min(1.0, cx1)) * max_x))

    vf_parts = [f"trim=start={t0:.4f}:end={t1:.4f}", "setpts=PTS-STARTPTS"]
    if abs(speed_stretch - 1.0) > 1e-4:
        vf_parts.append(f"setpts={speed_stretch:.6f}*PTS")
    vf_parts.append(f"fps={FPS}")

    if abs(x1 - x0) <= 2:
        vf_parts.append(f"crop={cw}:{ch}:{x0}:0")
    else:
        vf_parts.append(f"crop={cw}:{ch}:'trunc({x0}+({x1 - x0})*min(1,t/{expected_dur:.4f}))':0")

    vf_parts.extend([
        f"scale={W_VERT}:{H_VERT}:flags=lanczos+accurate_rnd+full_chroma_int",
        "unsharp=5:5:0.40:5:5:0.0",
        "eq=contrast=1.03:saturation=1.05",
        "format=yuv420p",
    ])
    run_cmd([
        "ffmpeg", "-y", "-loglevel", "error",
        "-i", str(clip_path),
        "-vf", ",".join(vf_parts),
        "-t", f"{expected_dur:.4f}",
        "-an",
        "-c:v", "h264_nvenc", "-preset", "p5", "-rc", "vbr", "-cq", "16", "-b:v", "36M", "-maxrate", "52M",
        "-pix_fmt", "yuv420p", "-r", str(FPS),
        str(out_mp4),
    ])
    return ffprobe_duration(out_mp4)


def render_vertical_slate_4k(out_mp4: Path, slate_png: Path, dur: float = 3.40, fade_in: float = 0.35, fade_out: float = 0.65) -> float:
    vf = (
        f"scale={W_VERT}:{H_VERT},fps={FPS},format=yuv420p,"
        f"fade=t=in:st=0:d={fade_in:.2f},fade=t=out:st={max(0.1, dur - fade_out):.2f}:d={fade_out:.2f}"
    )
    run_cmd([
        "ffmpeg", "-y", "-loglevel", "error",
        "-loop", "1", "-t", f"{dur:.4f}", "-i", str(slate_png),
        "-vf", vf,
        "-an",
        "-c:v", "h264_nvenc", "-preset", "p5", "-rc", "vbr", "-cq", "15", "-b:v", "24M",
        "-pix_fmt", "yuv420p", "-r", str(FPS),
        str(out_mp4),
    ])
    return ffprobe_duration(out_mp4)


def join_with_xfade(seg_paths: list[Path], durations: list[float], xfade_durs: list[float], out_mp4: Path) -> tuple[float, list[float]]:
    assert len(seg_paths) == len(durations) == len(xfade_durs) + 1
    cmd = ["ffmpeg", "-y", "-loglevel", "error"]
    for p in seg_paths:
        cmd.extend(["-i", str(p)])
    fc_parts = [f"[{idx}:v]settb=1/24000,fps={FPS},format=yuv420p[n{idx}]" for idx in range(len(seg_paths))]
    starts: list[float] = [0.0]
    cur_len = durations[0]
    prev_lbl = "n0"
    for i, xdur in enumerate(xfade_durs):
        offset = max(0.10, cur_len - xdur)
        starts.append(offset)
        out_lbl = "v" if i == len(xfade_durs) - 1 else f"xf{i}"
        fc_parts.append(f"[{prev_lbl}][n{i+1}]xfade=transition=fade:duration={xdur:.3f}:offset={offset:.4f}[{out_lbl}]")
        cur_len = offset + durations[i + 1]
        prev_lbl = out_lbl
    cmd.extend([
        "-filter_complex", ";".join(fc_parts),
        "-map", "[v]", "-an",
        "-c:v", "h264_nvenc", "-preset", "p5", "-rc", "vbr", "-cq", "16", "-b:v", "36M", "-maxrate", "52M",
        "-pix_fmt", "yuv420p", "-r", str(FPS),
        str(out_mp4),
    ])
    run_cmd(cmd)
    return ffprobe_duration(out_mp4), starts


# ---------------------------------------------------------------------------
# Short Builders (EN 4K)
# ---------------------------------------------------------------------------

def build_short(
    spec_def: dict[str, Any],
    narr_map: dict[str, dict[str, Any]],
    cta_png: Path,
    music_tracks: dict[str, np.ndarray],
    sfx_tracks: dict[str, np.ndarray],
) -> tuple[Path, list[float], float]:
    short_id = spec_def["id"]
    out_filename = spec_def["out_filename"]
    work = WORK_TMP / short_id
    seg_dir = work / "segs"
    seg_dir.mkdir(parents=True, exist_ok=True)

    seg_specs: list[dict[str, Any]] = [dict(s) for s in spec_def["segs"]]
    xfades: list[float] = spec_def["xfades"]
    cta_spec = spec_def["cta"]

    def load_voice(nid: str) -> tuple[np.ndarray, float, str]:
        it = narr_map[nid]
        arr = trim_audio_silence(decode_audio_stereo_f32(Path(it["wav"])), thresh_db=-46.0, pad_ms=40.0)
        arr = normalize_rms(apply_vasco_presence(arr), target_dbfs=-15.5)
        return arr, arr.shape[0] / SAMPLE_RATE, it["text"]

    print(f"\n==================== BUILDING {out_filename} ====================")
    for sp in seg_specs:
        out_seg = seg_dir / f"{sp['id']}.mp4"
        sp["seg_path"] = out_seg
        sp["seg_dur"] = render_vertical_segment_4k(
            out_seg,
            CLIPS_4K_DIR / sp["clip"],
            sp["t0"],
            sp["t1"],
            speed_stretch=sp.get("stretch", 1.0),
            cx0=sp["cx0"],
            cx1=sp["cx1"],
        )

    cta_seg = seg_dir / f"{cta_spec['id']}.mp4"
    cta_dur = render_vertical_slate_4k(cta_seg, cta_png, dur=cta_spec["dur"])

    body_mp4 = work / "body_xfade.mp4"
    body_dur, rel_starts = join_with_xfade(
        [sp["seg_path"] for sp in seg_specs],
        [sp["seg_dur"] for sp in seg_specs],
        xfades,
        body_mp4,
    )
    for sp, st in zip(seg_specs, rel_starts):
        sp["abs_start"] = st

    marks: dict[str, tuple[float, float]] = {
        sp["id"]: (sp["abs_start"], sp["abs_start"] + sp["seg_dur"])
        for sp in seg_specs
    }
    marks[cta_spec["id"]] = (body_dur, body_dur + cta_dur)

    concat_txt = work / "concat.txt"
    concat_txt.write_text(
        f"file '{body_mp4.as_posix()}'\nfile '{cta_seg.as_posix()}'\n",
        encoding="utf-8",
    )
    silent_mp4 = work / "video_silent_vert_4k.mp4"
    run_cmd(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(concat_txt), "-c", "copy", str(silent_mp4)])
    exact_dur = ffprobe_duration(silent_mp4)
    assert exact_dur < 58.0, f"Short {short_id} exceeds 58s: {exact_dur:.2f}s"
    total_samples = int(round(exact_dur * SAMPLE_RATE))

    voice_bus = np.zeros((total_samples, 2), dtype=np.float32)
    amb_bus = np.zeros((total_samples, 2), dtype=np.float32)
    sfx_bus = np.zeros((total_samples, 2), dtype=np.float32)
    sub_events: list[dict[str, Any]] = []

    for idx, sp in enumerate(seg_specs):
        amb = apply_fades(
            decode_audio_stereo_f32(CLIPS_4K_DIR / sp["clip"], sp["t0"], sp["t1"], speed_stretch=sp.get("stretch", 1.0)),
            0.30,
            0.35,
        )
        mix_at(amb_bus, amb, sp["abs_start"], gain_db=sp.get("amb_db", -13.5))

        nid = sp["voice"]
        arr, vdur, txt = load_voice(nid)
        v_start = sp["abs_start"] + sp.get("lead", 0.25)
        v_end = v_start + vdur
        if idx < len(seg_specs) - 1:
            next_sp = seg_specs[idx + 1]
            next_v_start = next_sp["abs_start"] + next_sp.get("lead", 0.25)
            assert v_end <= next_v_start - 0.10, (
                f"Voice overlap {nid} ({v_end:.2f}s) >= next voice ({next_v_start:.2f}s)"
            )
            headroom = next_v_start - v_end
        else:
            cta_start = marks[cta_spec["id"]][0]
            assert v_end <= cta_start - 0.10, (
                f"Voice overflow {nid} ({v_end:.2f}s) into CTA ({cta_start:.2f}s)"
            )
            headroom = cta_start - v_end
        mix_at(voice_bus, arr, v_start, gain_db=0.0)
        sub_events.append({"start": v_start, "end": v_end, "text": txt})
        print(f"  [SYNC:{nid}] start={v_start:5.2f}s | dur={vdur:5.2f}s | headroom={headroom:+.2f}s")

    for sfx_key, seg_id, rel_off, gain_db in spec_def["sfx"]:
        t_ref = max(0.0, marks[seg_id][0] + rel_off)
        mix_at(sfx_bus, sfx_tracks[sfx_key], t_ref, gain_db=gain_db)

    music_bed = _loop_music_window(music_tracks[spec_def["music"]], 0.10, exact_dur, 0.25, 1.15, total_samples)
    duck_curve = compute_speech_duck_curve(voice_bus, base_gain_db=-9.5, duck_gain_db=-20.0)
    master = voice_bus + amb_bus + sfx_bus + (music_bed * duck_curve)

    tail_n = int(0.9 * SAMPLE_RATE)
    master[-tail_n:] *= np.linspace(1.0, 0.0, tail_n, dtype=np.float32)[:, None]
    if float(np.max(np.abs(master)) + 1e-9) > 0.90:
        master = np.tanh(master * 0.95) * 0.92

    raw_wav = work / "raw_master.wav"
    norm_wav = work / "master_norm.wav"
    with wave.open(str(raw_wav), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SAMPLE_RATE)
        wf.writeframes(np.clip(master * 32767.0, -32768.0, 32767.0).astype("<i2").tobytes())

    run_cmd([
        "ffmpeg", "-y", "-loglevel", "error", "-i", str(raw_wav),
        "-af", "loudnorm=I=-14.0:TP=-1.5:LRA=9.0",
        "-ar", str(SAMPLE_RATE), "-ac", "2", "-c:a", "pcm_s16le", str(norm_wav),
    ])

    out_ass = work / "subs.ass"
    write_vertical_ass(sub_events, out_ass, title=f"Vasco's Secret {short_id.upper()} (EN 4K Shorts)")
    rel_ass = out_ass.relative_to(PROJ_DIR).as_posix()

    out_mp4 = SHORTS_DIR / out_filename
    run_cmd([
        "ffmpeg", "-y", "-loglevel", "error",
        "-i", str(silent_mp4), "-i", str(norm_wav),
        "-vf", f"ass={rel_ass}",
        "-map", "0:v:0", "-map", "1:a:0",
        "-c:v", "h264_nvenc", "-preset", "p6", "-rc", "vbr", "-cq", "17", "-b:v", "34M", "-maxrate", "50M",
        "-pix_fmt", "yuv420p", "-r", str(FPS),
        "-c:a", "aac", "-b:a", "320k", "-ar", str(SAMPLE_RATE), "-ac", "2",
        "-movflags", "+faststart", "-shortest",
        str(out_mp4),
    ], cwd=PROJ_DIR)

    final_dur = ffprobe_duration(out_mp4)
    print(f"[SHORT OK] {out_mp4.name} ({final_dur:.2f}s | {W_VERT}x{H_VERT} | {out_mp4.stat().st_size / 1e6:.1f} MB)")

    sample_ts = [
        round(min(final_dur - 0.5, exact_dur * 0.05), 2),
        round(exact_dur * 0.34, 2),
        round(exact_dur * 0.68, 2),
        round(max(0.5, final_dur - 1.6), 2),
    ]
    return out_mp4, sample_ts, final_dur


def build_qa_sheet(entries: list[tuple[str, Path, list[float]]], out_jpg: Path) -> None:
    tw, th = 540, 960
    sheet = Image.new("RGB", (tw * 4, th * 3), (8, 12, 20))
    tmp_dir = WORK_TMP / "qa_tiles"
    tmp_dir.mkdir(parents=True, exist_ok=True)
    for row, (label, mp4_path, ts_list) in enumerate(entries):
        for col, ts in enumerate(ts_list):
            png = tmp_dir / f"r{row}_c{col}.png"
            run_cmd([
                "ffmpeg", "-y", "-loglevel", "error",
                "-ss", f"{ts:.3f}", "-i", str(mp4_path),
                "-frames:v", "1", "-vf", f"scale={tw}:{th}",
                str(png),
            ])
            im = Image.open(png).convert("RGB")
            dr = ImageDraw.Draw(im)
            dr.rectangle([10, 10, 320, 48], fill=(8, 12, 20))
            dr.text((18, 18), f"{label} t={ts:4.1f}s", fill=(232, 184, 75))
            sheet.paste(im, (col * tw, row * th))
    sheet.save(out_jpg, quality=92)
    print(f"[QA SHORTS EN OK] {out_jpg}")


def write_shorts_metadata(durs: dict[str, float]) -> Path:
    out_txt = SHORTS_DIR / "METADATOS_YOUTUBE_SHORTS_EN.txt"
    txt = f"""================================================================================
YOUTUBE SHORTS METADATA (ENGLISH — 9:16 4K UHD) | VASCO'S SECRET
================================================================================

--------------------------------------------------------------------------------
SHORT 01 — File: Short01_Barretts_Secret_EN_4K.mp4 ({durs['short01']:.1f}s)
--------------------------------------------------------------------------------
TITLE:
Barrett Hid a Secret Protocol Inside Vasco?! #Shorts #Starfield

DESCRIPTION:
Weeks before disappearing toward Vectera, Barrett and Walter Stroud sealed the Pioneer Protocol inside Vasco's core—and only unlocked it when the right pilot reached The Lodge.

Watch the full 12-min 4K animated film:
{FULL_FILM_EN_URL}

Official 4K Mod Trailer:
{TRAILER_EN_URL}

Play the free Starfield mod (Base Game, Zero SFSE, 100% Open Permissions):
{PORTAL_URL}

#Shorts #Starfield #StarfieldMods #Vasco #Constellation #SciFiAnime

--------------------------------------------------------------------------------
SHORT 02 — File: Short02_Galileo_Corvette_EN_4K.mp4 ({durs['short02']:.1f}s)
--------------------------------------------------------------------------------
TITLE:
The Secret Armored Corvette Barrett & Stroud Hid on Gagarin #Shorts #Starfield

DESCRIPTION:
Once your automated outposts pass Layer Two, Vasco unlocks Stroud-Eklund's hidden hangar on Gagarin—revealing the custom Galileo III corvette with boosted shields before your first jump to Narion.

Watch the full 12-min 4K animated film:
{FULL_FILM_EN_URL}

Official 4K Mod Trailer:
{TRAILER_EN_URL}

Play the free Starfield mod (Base Game, Zero SFSE, 100% Open Permissions):
{PORTAL_URL}

#Shorts #Starfield #StarfieldMods #StarfieldShipbuilding #GalileoIII #SciFiAnime

--------------------------------------------------------------------------------
SHORT 03 — File: Short03_Crimson_Fleet_Raid_EN_4K.mp4 ({durs['short03']:.1f}s)
--------------------------------------------------------------------------------
TITLE:
Crimson Fleet Night Raid on Our Helium-3 Outpost! #Shorts #Starfield

DESCRIPTION:
Automated Mark I Turrets, a Security Mini Bot, and UC AntiXeno firepower vs. a nocturnal Crimson Fleet strike patrol on Andraphon—before Vasco finally transfers Protocol III.

Watch the full 12-min 4K animated film:
{FULL_FILM_EN_URL}

Official 4K Mod Trailer:
{TRAILER_EN_URL}

Play the free Starfield mod (Base Game, Zero SFSE, 100% Open Permissions):
{PORTAL_URL}

#Shorts #Starfield #StarfieldMods #CrimsonFleet #Vasco #SciFiAnime
"""
    assert "<" not in txt and ">" not in txt, "Angle brackets forbidden in YouTube descriptions"
    out_txt.write_text(txt, encoding="utf-8")
    print(f"[METADATA OK] {out_txt}")
    return out_txt


def main() -> None:
    for d in (SHORTS_DIR, QA_DIR, WORK_TMP):
        d.mkdir(parents=True, exist_ok=True)

    narr_map = load_en_narration_map()
    music_tracks = {
        "m1": normalize_rms(decode_audio_stereo_f32(MUSIC_DIR / "01_VS_Lodge_And_Frontier.mp3"), -16.8),
        "m2": normalize_rms(decode_audio_stereo_f32(MUSIC_DIR / "02_VS_Cargo_And_Galileo.mp3"), -16.5),
        "m3": normalize_rms(decode_audio_stereo_f32(MUSIC_DIR / "03_VS_Raid_And_Constellation_Finale.mp3"), -16.8),
    }
    sfx_tracks = {
        "ping":   normalize_rms(decode_audio_stereo_f32(SFX_DIR / "vs_tr_sfx_telemetry_ping.mp3"), -14.5),
        "swell":  normalize_rms(decode_audio_stereo_f32(SFX_DIR / "vs_tr_sfx_grav_swell.mp3"), -14.5),
        "alert":  normalize_rms(decode_audio_stereo_f32(SFX_DIR / "vs_tr_sfx_raid_alert.mp3"), -14.0),
        "finale": normalize_rms(decode_audio_stereo_f32(SFX_DIR / "vs_tr_sfx_finale_chord.mp3"), -14.5),
    }

    cta_png = generate_vertical_cta_png(WORK_TMP / "cta_vert_en.png")

    short_defs: list[dict[str, Any]] = [
        {
            "id": "short01",
            "qa_label": "S01_Barrett",
            "out_filename": "Short01_Barretts_Secret_EN_4K.mp4",
            "music": "m1",
            "segs": [
                {"id": "01_lodge",   "clip": "S01_4k.mp4", "t0": 0.50, "t1": 11.40, "cx0": 0.32, "cx1": 0.68, "voice": "N01", "lead": 0.25, "amb_db": -13.5},
                {"id": "02_unlock",  "clip": "S02_4k.mp4", "t0": 0.50, "t1": 12.00, "cx0": 0.58, "cx1": 0.54, "voice": "N02", "lead": 0.25, "amb_db": -13.5},
                {"id": "03_liftoff", "clip": "S05_4k.mp4", "t0": 0.50, "t1": 11.10, "cx0": 0.35, "cx1": 0.55, "voice": "N05", "lead": 0.25, "amb_db": -13.0},
            ],
            "xfades": [0.50, 0.50],
            "cta": {"id": "04_cta", "dur": 3.40},
            "sfx": [
                ("ping",   "01_lodge",   0.10, -4.0),
                ("swell",  "03_liftoff", -0.35, -4.0),
                ("finale", "04_cta",     0.10, -3.5),
            ],
        },
        {
            "id": "short02",
            "qa_label": "S02_Galileo",
            "out_filename": "Short02_Galileo_Corvette_EN_4K.mp4",
            "music": "m2",
            "segs": [
                {"id": "01_layer3",   "clip": "S18_4k.mp4",  "t0": 0.50, "t1": 10.90, "cx0": 0.28, "cx1": 0.72, "voice": "N17", "lead": 0.25, "amb_db": -13.5},
                {"id": "02_galileo",  "clip": "S20A_4k.mp4", "t0": 0.50, "t1": 10.00, "cx0": 0.32, "cx1": 0.62, "voice": "N19", "lead": 0.25, "amb_db": -13.0},
                {"id": "03_dogfight", "clip": "S21_4k.mp4",  "t0": 0.50, "t1": 9.00,  "cx0": 0.50, "cx1": 0.50, "voice": "N21", "lead": 0.25, "amb_db": -13.5},
                {"id": "04_gravjump", "clip": "S22_4k.mp4",  "t0": 0.50, "t1": 8.60,  "cx0": 0.50, "cx1": 0.50, "voice": "N22", "lead": 0.25, "amb_db": -13.0},
            ],
            "xfades": [0.50, 0.50, 0.50],
            "cta": {"id": "05_cta", "dur": 3.40},
            "sfx": [
                ("ping",   "01_layer3",   0.10, -4.0),
                ("swell",  "04_gravjump", -0.40, -4.0),
                ("finale", "05_cta",      0.10, -3.5),
            ],
        },
        {
            "id": "short03",
            "qa_label": "S03_Raid",
            "out_filename": "Short03_Crimson_Fleet_Raid_EN_4K.mp4",
            "music": "m3",
            "segs": [
                {"id": "01_alert",     "clip": "S30_4k.mp4", "t0": 0.50, "t1": 9.80,  "cx0": 0.24, "cx1": 0.58, "voice": "N30", "lead": 0.25, "amb_db": -13.0},
                {"id": "02_ambush",    "clip": "S31_4k.mp4", "t0": 0.50, "t1": 9.80,  "cx0": 0.45, "cx1": 0.55, "voice": "N31", "lead": 0.25, "amb_db": -13.5},
                {"id": "03_crossfire", "clip": "S32_4k.mp4", "t0": 0.50, "t1": 9.20,  "cx0": 0.42, "cx1": 0.58, "voice": "N32", "lead": 0.25, "amb_db": -13.5},
                {"id": "04_finalshot", "clip": "S33_4k.mp4", "t0": 0.50, "t1": 8.60,  "cx0": 0.28, "cx1": 0.56, "voice": "N33", "lead": 0.25, "amb_db": -13.5},
                {"id": "05_protocol3", "clip": "S36_4k.mp4", "t0": 4.60, "t1": 14.80, "cx0": 0.56, "cx1": 0.64, "voice": "N36", "lead": 0.20, "amb_db": -13.5},
            ],
            "xfades": [0.45, 0.45, 0.45, 0.55],
            "cta": {"id": "06_cta", "dur": 3.40},
            "sfx": [
                ("alert",  "01_alert",     0.15, -3.5),
                ("swell",  "05_protocol3", 0.00, -4.5),
                ("finale", "06_cta",       0.10, -3.5),
            ],
        },
    ]

    qa_entries: list[tuple[str, Path, list[float]]] = []
    durs: dict[str, float] = {}
    for sdef in short_defs:
        mp4_path, ts_list, dur_s = build_short(sdef, narr_map, cta_png, music_tracks, sfx_tracks)
        qa_entries.append((sdef["qa_label"], mp4_path, ts_list))
        durs[sdef["id"]] = dur_s

    build_qa_sheet(qa_entries, QA_DIR / "qa_shorts_vasco_en_4k.jpg")
    write_shorts_metadata(durs)
    print("\n=== ALL 3 ENGLISH 4K SHORTS READY ===")


if __name__ == "__main__":
    main()
