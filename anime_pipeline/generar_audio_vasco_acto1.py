# -*- coding: utf-8 -*-
"""
generar_audio_vasco_acto1.py — Sintetiza la narración inédita en primera persona de VASCO
para el Acto I del Corto Animado 4K (ES & EN) usando ElevenLabs (`eleven_v4`) y la voz
oficial de Vasco en El Secreto de Vasco (`prnkruyBuKVEUfhCPf7y`).

Uso:
  python corto_animado_vascos_secret/generar_audio_vasco_acto1.py --lang both
"""

from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

sys.stdout.reconfigure(encoding="utf-8")

PROJ_DIR = Path(__file__).resolve().parent
WORKSPACE_DIR = PROJ_DIR.parent
SCRIPTS_DIR = WORKSPACE_DIR / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import sf_config as cfg  # noqa: E402

AUDIO_OUT_ROOT = PROJ_DIR / "04_AUDIO_MASTER"
VASCO_VOICE_ID = "prnkruyBuKVEUfhCPf7y"
ELEVENLABS_MODEL = "eleven_v4"
TTS_URL = f"https://api.elevenlabs.io/v1/text-to-speech/{VASCO_VOICE_ID}?output_format=mp3_44100_128"

# Narración inédita en primera persona de Vasco para los 10 bloques del Acto I.
NARRATION_SCRIPT: list[dict[str, Any]] = [
    {
        "id": "N01",
        "shot": "S01",
        "es": (
            "Semanas antes de partir hacia Vectera, Barrett y Walter Stroud sellaron una subrutina "
            "silenciosa en mi núcleo. Debía permanecer dormida hasta que un nuevo piloto entregara "
            "el primer Artefacto vivo en La Logia."
        ),
        "en": (
            "Weeks before departing for Vectera, Barrett and Walter Stroud sealed a silent subroutine "
            "inside my core. It was ordered to remain dormant until a new pilot delivered "
            "the first living Artifact to The Lodge."
        ),
    },
    {
        "id": "N02",
        "shot": "S02",
        "es": (
            "En cuanto cruzaste el umbral con el Artefacto, mis protocolos de contingencia despertaron. "
            "Explorar el vacío ya no bastaba: Constelación necesitaba una red autónoma imposible de cortar "
            "desde el exterior."
        ),
        "en": (
            "The moment you crossed the threshold with the Artifact, my contingency protocols unlocked. "
            "Exploring the void was no longer enough—Constellation needed an autonomous supply network "
            "no outside power could sever."
        ),
    },
    {
        "id": "N03",
        "shot": "S03",
        "es": (
            "Evalué tu perfil al noventa y nueve coma cuatro por ciento de idoneidad y transferí a tu muñeca "
            "el Transceptor de Constelación. Cada capa del archivo se descifraría únicamente cuando mis sensores "
            "validaran la obra sobre el terreno."
        ),
        "en": (
            "I assessed your profile at ninety-nine point four percent suitability and uploaded the encrypted "
            "Constellation Transceiver to your rig. Each layer of the archive would decrypt only when my sensors "
            "verified your work in the field."
        ),
    },
    {
        "id": "N04",
        "shot": "S04",
        "es": (
            "Antes de despegar, bajamos al subnivel técnico de La Logia para forjar los primeros Marcos Dinámicos: "
            "el esqueleto metálico sobre el que se levantaría cada colonia autónoma."
        ),
        "en": (
            "Before lifting off, we descended into The Lodge's sub-level to forge our first Adaptive Frames—"
            "the industrial steel backbone upon which every autonomous outpost would rise."
        ),
    },
    {
        "id": "N05",
        "shot": "S05",
        "es": (
            "Cerramos escotillas en la nave Frontera y encendimos motores rumbo a órbita alta. "
            "Capa Uno de la directiva activa: levantar nuestra primera cabeza de puente autónoma "
            "en las llanuras salvajes de Jemison."
        ),
        "en": (
            "We sealed the Frontier's airlock and ignited main thrusters toward high orbit. "
            "Directive Layer One active: establish Constellation's first autonomous foothold "
            "on the wild plains of Jemison."
        ),
    },
    {
        "id": "N06",
        "shot": "S06+GP1",
        "es": (
            "Desde órbita barrimos todo el hemisferio con el escáner espectral del mapa estelar. "
            "En la superficie no bastaba con aterrizar a ciegas: debíamos fijar una veta real de Plomo "
            "lo bastante alejada de la jurisdicción portuaria de Nueva Atlántida."
        ),
        "en": (
            "From orbit we swept the hemisphere with the star map's spectral scanner. "
            "Touching down blind would yield nothing—we needed a verified surface Lead vein "
            "well clear of New Atlantis port authority."
        ),
    },
    {
        "id": "N07",
        "shot": "S07+GP2",
        "es": (
            "Una organización interestelar no sobrevive con discursos; sobrevive con energía y extracción constante. "
            "En cuanto tocamos tierra firme, anclamos la baliza de Constelación y plantamos nuestro primer "
            "extractor industrial de Plomo."
        ),
        "en": (
            "An interstellar guild does not survive on ideals; it survives on power and steady extraction. "
            "As soon as we touched solid ground, we anchored the Constellation beacon and drove our first "
            "industrial Lead extractor into the crust."
        ),
    },
    {
        "id": "N08",
        "shot": "S08+GP3",
        "es": (
            "Sin suministro eléctrico ni almacenamiento continuo, cualquier extractor colapsa en cuestión de minutos. "
            "Desplegamos la matriz solar orientada al zenit y cableamos el flujo de salida directo hacia "
            "el Almacén Sólido junto a la Frontera."
        ),
        "en": (
            "Without stable power and continuous storage, an extractor chokes within minutes. "
            "We raised a high-output Solar Array and wired its mineral feed straight into Solid Storage "
            "beside the parked Frontier."
        ),
    },
    {
        "id": "N09",
        "shot": "S09+GP4",
        "es": (
            "Esclusa presurizada, módulo habitable y banco de campo sellados. Nodo Alfa quedaba certificado, "
            "y en ese instante mi núcleo descifró la Capa Dos: enlazar dos mundos incapaces de coexistir "
            "en una sola roca."
        ),
        "en": (
            "Pressurized airlock, living habitat, and field workbench sealed. Node Alpha was officially certified—"
            "and my core immediately decrypted Layer Two: linking two worlds that could never coexist "
            "on a single rock."
        ),
    },
    {
        "id": "N10",
        "shot": "S10",
        "es": (
            "Ninguna luna de Alfa Centauri reúne hierro y aluminio bajo el mismo horizonte. "
            "Nuestro primer salto fuera del mundo habitable nos llevó al vacío helado de Kurtz... "
            "justo antes de que la frontera nos exigiera un blindaje superior."
        ),
        "en": (
            "No single moon in Alpha Centauri holds both Iron and Aluminum beneath one horizon. "
            "Our first off-world leap carried us to the airless frost of Kurtz—"
            "just before the frontier demanded heavier armor."
        ),
    },
]


def _synthesize_mp3(api_key: str, text: str, lang: str, out_mp3: Path) -> None:
    payload: dict[str, Any] = {
        "text": text,
        "model_id": ELEVENLABS_MODEL,
        "language_code": lang,
        "voice_settings": {
            "stability": 0.50,
            "similarity_boost": 0.75,
        },
    }
    req = urllib.request.Request(
        TTS_URL,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "xi-api-key": api_key,
            "Content-Type": "application/json",
            "Accept": "audio/mpeg",
        },
        method="POST",
    )
    out_mp3.parent.mkdir(parents=True, exist_ok=True)
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            out_mp3.write_bytes(resp.read())
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"ElevenLabs API error ({exc.code}): {body}") from exc


def _probe_wav(wav_path: Path) -> tuple[float, int, int]:
    out = subprocess.check_output(
        [
            "ffprobe",
            "-v",
            "error",
            "-show_entries",
            "stream=sample_rate,channels:format=duration",
            "-of",
            "default=noprint_wrappers=1:nokey=1",
            str(wav_path),
        ],
        text=True,
    ).strip().splitlines()
    sr = int(out[0])
    ch = int(out[1])
    dur = float(out[2])
    return dur, sr, ch


def generate_for_lang(lang: str, force: bool = False) -> list[dict[str, Any]]:
    out_dir = AUDIO_OUT_ROOT / f"vasco_narration_{lang}"
    out_dir.mkdir(parents=True, exist_ok=True)

    ffmpeg_exe = shutil.which("ffmpeg")
    if not ffmpeg_exe:
        raise FileNotFoundError("ffmpeg not found in PATH")

    api_key: str | None = None
    manifest: list[dict[str, Any]] = []

    for item in NARRATION_SCRIPT:
        cid = item["id"]
        text = item[lang]
        wav_path = out_dir / f"{cid}_vasco_{lang}.wav"

        if wav_path.is_file() and wav_path.stat().st_size > 16000 and not force:
            print(f"[SKIP TTS] {wav_path.name} already exists")
        else:
            if api_key is None:
                api_key = cfg.load_env_var("ELEVENLABS_API_KEY", required=True)
            tmp_mp3 = out_dir / f"_tmp_{cid}_{lang}.mp3"
            print(f"[TTS:{lang.upper()}] Synthesizing {cid} ({item['shot']})...")
            _synthesize_mp3(api_key, text, lang, tmp_mp3)
            res = subprocess.run(
                [
                    ffmpeg_exe,
                    "-y",
                    "-loglevel",
                    "error",
                    "-i",
                    str(tmp_mp3),
                    "-af",
                    "highpass=f=65,alimiter=limit=0.88",
                    "-ar",
                    "48000",
                    "-ac",
                    "2",
                    "-c:a",
                    "pcm_s16le",
                    str(wav_path),
                ],
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
            )
            tmp_mp3.unlink(missing_ok=True)
            if res.returncode != 0 or not wav_path.is_file():
                raise RuntimeError(f"FFmpeg mastering failed for {cid}: {res.stderr}")

        dur, sr, ch = _probe_wav(wav_path)
        if dur <= 2.0 or sr != 48000 or ch != 2:
            raise RuntimeError(f"Invalid mastered WAV {wav_path}: dur={dur}, sr={sr}, ch={ch}")
        print(f"  [OK] {wav_path.name}: {dur:.2f}s | {sr} Hz | {ch} ch")
        manifest.append(
            {
                "id": cid,
                "shot": item["shot"],
                "wav": str(wav_path),
                "dur_s": round(dur, 3),
                "text": text,
            }
        )

    meta_path = out_dir / f"narration_manifest_{lang}.json"
    meta_path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"[MANIFEST OK] {meta_path}")
    return manifest


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate Act I custom Vasco narration (ES & EN).")
    parser.add_argument("--lang", choices=["es", "en", "both"], default="both")
    parser.add_argument("--force", action="store_true")
    args = parser.parse_args()
    langs = ["es", "en"] if args.lang == "both" else [args.lang]
    for lg in langs:
        generate_for_lang(lg, force=args.force)


if __name__ == "__main__":
    main()
