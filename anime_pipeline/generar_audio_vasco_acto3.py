# -*- coding: utf-8 -*-
"""
generar_audio_vasco_acto3.py — Sintetiza la narración inédita en primera persona de VASCO
para el Acto III («La Ruta del Helio-3 · Narion», N21..N30) en ES & EN usando ElevenLabs
(`eleven_v4`) y la voz oficial de Vasco (`prnkruyBuKVEUfhCPf7y`).

Uso:
  python corto_animado_vascos_secret/generar_audio_vasco_acto3.py --lang both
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

NARRATION_SCRIPT: list[dict[str, Any]] = [
    {
        "id": "N21",
        "shot": "S21+GP9",
        "es": (
            "Antes de abandonar Alfa Centauri, las rutinas tácticas de Stroud exigieron fuego real entre asteroides "
            "para certificar escudos y cañones de partículas de la Galileo Tres."
        ),
        "en": (
            "Before leaving Alpha Centauri, Stroud's tactical routines demanded a live asteroid dogfight to certify "
            "the Galileo Three's shields and particle cannons."
        ),
    },
    {
        "id": "N22",
        "shot": "S22",
        "es": (
            "Con la bodega reabastecida de piezas de repuesto, cargamos el motor gravitatorio y saltamos al sistema "
            "Narion: el límite entre las colonias seguras y el espacio sin ley."
        ),
        "en": (
            "With Ship Parts stocked in the hold, we spooled the Grav Drive and jumped to Narion—the boundary "
            "between settled space and the lawless frontier."
        ),
    },
    {
        "id": "N23",
        "shot": "S23",
        "es": (
            "En la órbita de Sumati detectamos la luna gris de Andraphon: roca desnuda rica en Helio Tres, "
            "el combustible imprescindible para sostener rutas de carga entre estrellas."
        ),
        "en": (
            "Orbiting Sumati we locked onto the stark grey moon of Andraphon—bare rock rich in pure Helium Three, "
            "the fuel every inter-system freighter burns."
        ),
    },
    {
        "id": "N24",
        "shot": "S24",
        "es": (
            "Plantamos la baliza sobre la penumbra helada de Andraphon y conectamos el transceptor con la red "
            "comercial orbital para recibir componentes avanzados sin abandonar el puesto."
        ),
        "en": (
            "We anchored the beacon across Andraphon's cold twilight and linked the transceiver to orbital trade, "
            "ordering high-grade components straight from orbit."
        ),
    },
    {
        "id": "N25",
        "shot": "S25+GP10",
        "es": (
            "Por primera vez el corazón de Helio Tres latió con fuerza propia: Alfa Centauri y Narion quedaban "
            "unidos mediante un puente interestelar completamente autónomo."
        ),
        "en": (
            "For the first time our Helium Three heart pulsed at full pressure, tying Alpha Centauri and Narion "
            "together across a fully autonomous star lane."
        ),
    },
    {
        "id": "N26",
        "shot": "S26",
        "es": (
            "Una estación interestelar no puede sobrevivir solo con circuitos automáticos: advertí al Capitán que "
            "necesitábamos especialistas humanos vigilando Andraphon sobre el terreno."
        ),
        "en": (
            "An outer-system hub cannot survive on circuits alone. I warned the Captain that Andraphon needed "
            "seasoned human specialists stationed on the ground."
        ),
    },
    {
        "id": "N27",
        "shot": "S27",
        "es": (
            "Dejando atrás la oscuridad de Narion, descendimos bajo el sol limpio de Nueva Atlántida en busca de "
            "veteranos dispuestos a firmar destino permanente en la frontera."
        ),
        "en": (
            "Leaving Narion's darkness behind, we touched down under the crisp daylight of New Atlantis to recruit "
            "veterans willing to hold an outer-rim post."
        ),
    },
    {
        "id": "N28",
        "shot": "S28+GP11",
        "es": (
            "En The Viewport encontramos a Gideon Aker, experto en armamento y navegación espacial. Con Gideon al "
            "mando de la guarnición, pusimos proa de regreso hacia Andraphon."
        ),
        "en": (
            "Inside The Viewport we signed Gideon Aker, a seasoned ordnance and navigation specialist. With Gideon "
            "commanding our garrison, we charted course back to Andraphon."
        ),
    },
    {
        "id": "N29",
        "shot": "S29+GP12",
        "es": (
            "Sellamos el complejo habitable de cinco módulos y su laboratorio de investigación para certificar el "
            "Rango Dos, desbloqueando por fin las defensas automatizadas del puesto."
        ),
        "en": (
            "We sealed a five-module pressurized habitat and research lab to certify Rank Two—unlocking automated "
            "outpost defense engineering just in time."
        ),
    },
    {
        "id": "N30",
        "shot": "S30+GP13",
        "es": (
            "En el instante en que la última torreta Mark Uno y el Minibot de seguridad calibraron sus miras, los "
            "sensores de Narion detectaron firmas hostiles de la Flota Carmesí aproximándose."
        ),
        "en": (
            "The very second our final Mark One Turrets and Security Mini Bot calibrated their sights, long-range "
            "Narion sensors flagged Crimson Fleet strike signatures closing fast."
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
    out_dir = AUDIO_OUT_ROOT / f"vasco_narration_act3_{lang}"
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

    meta_path = out_dir / f"narration_manifest_act3_{lang}.json"
    meta_path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"[MANIFEST OK] {meta_path}")
    return manifest


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate Act III custom Vasco narration (ES & EN).")
    parser.add_argument("--lang", choices=["es", "en", "both"], default="both")
    parser.add_argument("--force", action="store_true")
    args = parser.parse_args()
    langs = ["es", "en"] if args.lang == "both" else [args.lang]
    for lg in langs:
        generate_for_lang(lg, force=args.force)


if __name__ == "__main__":
    main()
