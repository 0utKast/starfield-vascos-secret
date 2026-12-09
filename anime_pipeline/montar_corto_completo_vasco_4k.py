# -*- coding: utf-8 -*-
"""
montar_corto_completo_vasco_4k.py — Ensamblador del Corto Animado Completo 4K UHD
(Actos I–IV continuos, ~12 min 01 s, 3840x2160 @ 24 fps, ES & EN) de
"El Secreto de Vasco / Vasco's Secret".

Une limpiamente los 4 másteres por acto eliminando las cartelas intermedias redundantes
de «Continuará» (6.50 s al final de los Actos I, II y III) con un fundido suave a negro
de 0.70 s hacia la cartela de capítulo del acto siguiente, conservando íntegras las 40
escenas, todos los insertos gameplay 4K, subtítulos quemados, capítulos MP4 embebidos y
la cartela Gran Final del Acto IV (https://0utkast.github.io/).

Uso:
  python corto_animado_vascos_secret/montar_corto_completo_vasco_4k.py --lang both
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path
from typing import Any

from PIL import Image, ImageDraw

sys.stdout.reconfigure(encoding="utf-8")

PROJ_DIR = Path(__file__).resolve().parent
RENDER_DIR = PROJ_DIR / "05_RENDER_4K"
QA_DIR = PROJ_DIR / "02_QA_SHEETS"

CLIFF_CUT_OFFSET_S = 6.54
FADE_OUT_DUR_S = 0.70

ACT_FILES: dict[str, list[str]] = {
    "es": [
        "ElSecretoDeVasco_Corto_Acto1_ES_4K.mp4",
        "ElSecretoDeVasco_Corto_Acto2_ES_4K.mp4",
        "ElSecretoDeVasco_Corto_Acto3_ES_4K.mp4",
        "ElSecretoDeVasco_Corto_Acto4_ES_4K.mp4",
    ],
    "en": [
        "VascosSecret_Short_Act1_EN_4K.mp4",
        "VascosSecret_Short_Act2_EN_4K.mp4",
        "VascosSecret_Short_Act3_EN_4K.mp4",
        "VascosSecret_Short_Act4_EN_4K.mp4",
    ],
}

CHAPTER_TITLES: dict[str, list[str]] = {
    "es": [
        "Acto I: El Despertar en La Logia y Nodo Alfa (Jemison)",
        "Acto II: La Forja de Kurtz y Zamka",
        "Acto III: La Ruta del Helio-3 (Narion)",
        "Acto IV: Asedio en Narion y El Legado de Constelación",
    ],
    "en": [
        "Act I: Awakening at The Lodge & Node Alpha (Jemison)",
        "Act II: The Forge of Kurtz & Zamka",
        "Act III: The Helium-3 Corridor (Narion)",
        "Act IV: Siege in Narion & Constellation's Legacy",
    ],
}


def run_cmd(cmd: list[str]) -> None:
    res = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if res.returncode != 0:
        raise RuntimeError(f"Command failed ({res.returncode}): {' '.join(cmd)}\nSTDERR:\n{res.stderr}")


def ffprobe_duration(path: Path) -> float:
    out = subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", str(path)],
        text=True,
    ).strip()
    return float(out)


def fmt_mmss(sec: float) -> str:
    total = int(round(max(0.0, sec)))
    m, s = divmod(total, 60)
    return f"{m:02d}:{s:02d}"


def escape_ffmeta(text: str) -> str:
    return text.replace("\\", "\\\\").replace("=", "\\=").replace(";", "\\;").replace("#", "\\#").replace("\n", "\\\n")


def write_ffmetadata(chapters: list[tuple[float, float, str]], out_path: Path) -> None:
    lines = [";FFMETADATA1"]
    for start_s, end_s, title in chapters:
        lines.extend([
            "[CHAPTER]",
            "TIMEBASE=1/1000",
            f"START={int(round(start_s * 1000.0))}",
            f"END={int(round(end_s * 1000.0))}",
            f"title={escape_ffmeta(title)}",
        ])
    out_path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def build_complete_for_lang(lang: str) -> dict[str, Any]:
    is_es = lang == "es"
    work_tmp = PROJ_DIR / f"_build_completo_{lang}"
    work_tmp.mkdir(parents=True, exist_ok=True)
    QA_DIR.mkdir(parents=True, exist_ok=True)

    act_paths = [RENDER_DIR / name for name in ACT_FILES[lang]]
    for p in act_paths:
        if not p.is_file():
            raise FileNotFoundError(f"Missing Act master: {p}")

    durs = [ffprobe_duration(p) for p in act_paths]
    cut_1 = durs[0] - CLIFF_CUT_OFFSET_S
    cut_2 = durs[1] - CLIFF_CUT_OFFSET_S
    cut_3 = durs[2] - CLIFF_CUT_OFFSET_S
    dur_4 = durs[3]

    t_act1 = 0.0
    t_act2 = cut_1
    t_act3 = cut_1 + cut_2
    t_act4 = cut_1 + cut_2 + cut_3
    t_expected_total = t_act4 + dur_4

    chapters = [
        (t_act1, t_act2, CHAPTER_TITLES[lang][0]),
        (t_act2, t_act3, CHAPTER_TITLES[lang][1]),
        (t_act3, t_act4, CHAPTER_TITLES[lang][2]),
        (t_act4, t_expected_total, CHAPTER_TITLES[lang][3]),
    ]
    meta_path = work_tmp / f"chapters_{lang}.txt"
    write_ffmetadata(chapters, meta_path)

    out_mp4 = RENDER_DIR / (
        "ElSecretoDeVasco_Corto_Completo_ES_4K.mp4" if is_es else "VascosSecret_Short_Complete_EN_4K.mp4"
    )
    out_qa_jpg = QA_DIR / f"qa_corto_completo_{lang}_4k.jpg"

    print(f"\n==================== BUILDING COMPLETE VASCO'S SECRET ({lang.upper()} 4K) ====================")
    print(
        f"  Cuts: Act1={cut_1:.3f}s (raw {durs[0]:.3f}s) | Act2={cut_2:.3f}s (raw {durs[1]:.3f}s) | "
        f"Act3={cut_3:.3f}s (raw {durs[2]:.3f}s) | Act4={dur_4:.3f}s -> Total~={t_expected_total:.3f}s"
    )

    cuts = [cut_1, cut_2, cut_3]
    fc_parts: list[str] = []
    concat_inputs: list[str] = []
    for idx in range(3):
        c = cuts[idx]
        fade_st = max(0.10, c - FADE_OUT_DUR_S)
        fc_parts.append(
            f"[{idx}:v]trim=start=0:end={c:.4f},setpts=PTS-STARTPTS,fps=24,format=yuv420p,"
            f"fade=t=out:st={fade_st:.4f}:d={FADE_OUT_DUR_S:.2f}[v{idx}];"
        )
        fc_parts.append(
            f"[{idx}:a]atrim=start=0:end={c:.4f},asetpts=PTS-STARTPTS,aresample=48000,"
            f"afade=t=out:st={fade_st:.4f}:d={FADE_OUT_DUR_S:.2f}[a{idx}];"
        )
        concat_inputs.append(f"[v{idx}][a{idx}]")

    fc_parts.append("[3:v]setpts=PTS-STARTPTS,fps=24,format=yuv420p[v3];")
    fc_parts.append("[3:a]asetpts=PTS-STARTPTS,aresample=48000[a3];")
    concat_inputs.append("[v3][a3]")
    fc_parts.append(f"{''.join(concat_inputs)}concat=n=4:v=1:a=1[v][a]")
    filter_complex = "".join(fc_parts)

    cmd = [
        "ffmpeg", "-y", "-loglevel", "error",
        "-i", str(act_paths[0]),
        "-i", str(act_paths[1]),
        "-i", str(act_paths[2]),
        "-i", str(act_paths[3]),
        "-i", str(meta_path),
        "-filter_complex", filter_complex,
        "-map", "[v]", "-map", "[a]",
        "-map_metadata", "4", "-map_chapters", "4",
        "-c:v", "h264_nvenc", "-preset", "p6", "-rc", "vbr", "-cq", "17", "-b:v", "38M", "-maxrate", "56M",
        "-pix_fmt", "yuv420p", "-r", "24",
        "-c:a", "aac", "-b:a", "320k", "-ar", "48000", "-ac", "2",
        "-movflags", "+faststart",
        str(out_mp4),
    ]
    run_cmd(cmd)
    final_dur = ffprobe_duration(out_mp4)
    print(f"[COMPLETE 4K OK] {out_mp4} ({final_dur:.2f}s | {out_mp4.stat().st_size / 1e6:.2f} MB)")

    sample_specs = [
        ("Act I Open", 1.5),
        ("Act I End Fade", t_act2 - 1.2),
        ("Act II Chapter Slate", t_act2 + 1.5),
        ("Act II End Fade", t_act3 - 1.2),
        ("Act III Chapter Slate", t_act3 + 1.5),
        ("Act III End Fade", t_act4 - 1.2),
        ("Act IV Chapter Slate", t_act4 + 1.5),
        ("Grand Finale End Card", final_dur - 4.0),
    ]
    tiles: list[Image.Image] = []
    tw, th = 960, 540
    for idx, (lbl, ts) in enumerate(sample_specs):
        png_tmp = work_tmp / f"qa_comp_{idx:02d}.png"
        run_cmd([
            "ffmpeg", "-y", "-loglevel", "error",
            "-ss", f"{ts:.3f}", "-i", str(out_mp4),
            "-frames:v", "1", "-vf", f"scale={tw}:{th}",
            str(png_tmp),
        ])
        im = Image.open(png_tmp).convert("RGB")
        dr = ImageDraw.Draw(im)
        dr.rectangle([tw - 380, 10, tw - 10, 48], fill=(8, 12, 20))
        dr.text((tw - 370, 18), f"#{idx+1:02d} {lbl} ({fmt_mmss(ts)} / {ts:5.1f}s)", fill=(232, 184, 75))
        tiles.append(im)

    sheet = Image.new("RGB", (tw * 4, th * 2), (8, 12, 20))
    for idx, im in enumerate(tiles):
        r, c = divmod(idx, 4)
        sheet.paste(im, (c * tw, r * th))
    sheet.save(out_qa_jpg, quality=92)
    print(f"[QA SHEET OK] {out_qa_jpg}")

    return {
        "lang": lang,
        "out_mp4": str(out_mp4),
        "qa_jpg": str(out_qa_jpg),
        "duration_s": round(final_dur, 3),
        "chapters": [
            {"mmss": fmt_mmss(st), "sec": round(st, 2), "title": title}
            for st, _, title in chapters
        ],
    }


def write_youtube_descriptions(results: dict[str, dict[str, Any]]) -> Path:
    out_txt = RENDER_DIR / "YOUTUBE_DESCRIPCION_CORTO_COMPLETO_ES_EN.txt"
    blocks: list[str] = []

    if "es" in results:
        r_es = results["es"]
        chap_lines = "\n".join(f"{c['mmss']} - {c['title']}" for c in r_es["chapters"])
        blocks.append(
            f"""================================================================================
VERSIÓN ESPAÑOL (ES) — 4K UHD ({fmt_mmss(r_es['duration_s'])})
Archivo: {Path(r_es['out_mp4']).name}
================================================================================

TÍTULO SUGERIDO YOUTUBE:
El Secreto de Vasco (Corto Animado 4K Completo) | Starfield: Vasco's Secret

DESCRIPCIÓN (copiar y pegar en YouTube Studio):
Cortometraje animado completo en 4K UHD narrado en primera persona por Vasco (Modelo A), combinando animación estilo años 90 (Planetes x NASA-punk cel-shading) con gameplay real en 4K del mod gratuito "El Secreto de Vasco" para Starfield.

Meses antes de desaparecer rumbo a Vectera, Barrett y Walter Stroud ocultaron el Protocolo Pionero dentro del núcleo de Vasco. Desde La Logia en Nueva Atlántida hasta los confines del sistema Narion, sigue la construcción de la red industrial autónoma de Constelación entre Jemison, Kurtz, Zamka y Andraphon... hasta el asalto nocturno de la Flota Carmesí.

Portal central y descarga de todos nuestros proyectos y mods:
https://0utkast.github.io/

CAPÍTULOS:
{chap_lines}

CRÉDITOS Y PERMISOS ABIERTOS:
- Mod 100 % gratuito y Open Permissions para Starfield (Base Game, sin SFSE).
- Voz de Vasco generada con ElevenLabs (eleven_v4), banda sonora original ElevenLabs y animaciones IA reescaladas localmente a 4K UHD con Real-ESRGAN AnimeVideo v3.
- Subtítulos integrados y masterización de audio a -14 LUFS.
"""
        )

    if "en" in results:
        r_en = results["en"]
        chap_lines = "\n".join(f"{c['mmss']} - {c['title']}" for c in r_en["chapters"])
        blocks.append(
            f"""================================================================================
ENGLISH VERSION (EN) — 4K UHD ({fmt_mmss(r_en['duration_s'])})
File: {Path(r_en['out_mp4']).name}
================================================================================

SUGGESTED YOUTUBE TITLE:
Vasco's Secret (Full 4K Animated Short Film) | Starfield Custom Mod Story

DESCRIPTION (copy & paste into YouTube Studio):
Full 4K UHD animated short film narrated in first person by Vasco (Model A), blending 1990s hard-sci-fi cel-shaded anime (Planetes x NASA-punk aesthetic) with real 4K gameplay from the free "Vasco's Secret" Starfield mod.

Months before vanishing toward Vectera, Barrett and Walter Stroud sealed the Pioneer Protocol inside Vasco's core. From The Lodge in New Atlantis to the outer Narion frontier, follow the rise of Constellation's autonomous supply network across Jemison, Kurtz, Zamka, and Andraphon—culminating in a nocturnal Crimson Fleet raid.

Central hub for all projects, mods, and releases:
https://0utkast.github.io/

CHAPTERS:
{chap_lines}

OPEN CREDITS & PERMISSIONS:
- 100% Free & Open Permissions Starfield mod (Base Game, zero SFSE required).
- Original Vasco narration via ElevenLabs (eleven_v4), original ElevenLabs score, and local 4K UHD AI upscaling via Real-ESRGAN AnimeVideo v3.
- Full burned 4K subtitles and -14 LUFS broadcast mastering.
"""
        )

    text = "\n".join(blocks).strip() + "\n"
    assert "<" not in text and ">" not in text, "Angle brackets forbidden in YouTube descriptions"
    out_txt.write_text(text, encoding="utf-8")
    print(f"[YOUTUBE DESC OK] {out_txt}")
    return out_txt


def main() -> None:
    parser = argparse.ArgumentParser(description="Assemble complete 4K UHD short film (Acts I-IV, ES & EN).")
    parser.add_argument("--lang", choices=["es", "en", "both"], default="both")
    args = parser.parse_args()
    langs = ["es", "en"] if args.lang == "both" else [args.lang]

    results: dict[str, dict[str, Any]] = {}
    for lg in langs:
        results[lg] = build_complete_for_lang(lg)
    write_youtube_descriptions(results)


if __name__ == "__main__":
    main()
