# -*- coding: utf-8 -*-
"""
generar_audio_vasco_acto4.py — Sintetiza la narración inédita en primera persona de VASCO
para el Acto IV — GRAN FINAL («Asedio en Narion y El Legado de Constelación», N31..N40)
en ES & EN usando ElevenLabs (`eleven_v4`) y la voz oficial de Vasco (`prnkruyBuKVEUfhCPf7y`).

Uso:
  python corto_animado_vascos_secret/generar_audio_vasco_acto4.py --lang both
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
        "id": "N31",
        "shot": "S31+GP14",
        "es": (
            "La firma de nuestro enlace intersistema delató la base ante una escuadra de la Flota Carmesí. "
            "Sus ráfagas rojas rasgaron la noche de Andraphon para tomar el núcleo de Helio Tres."
        ),
        "en": (
            "Our inter-system link signature betrayed the outpost to a Crimson Fleet strike patrol. "
            "Red laser bolts tore across the Andraphon night toward our Helium Three core."
        ),
    },
    {
        "id": "N32",
        "shot": "S32",
        "es": (
            "Las torretas Mark Uno barrieron la cresta con fuego cruzado mientras el Minibot de seguridad flanqueaba "
            "a los asaltantes y el Capitán abría fuego cian desde el cráter."
        ),
        "en": (
            "Mark One turrets swept the ridge with crossfire while the Security Mini Bot flanked the raiders "
            "and the Captain answered with cyan particle fire from the crater."
        ),
    },
    {
        "id": "N33",
        "shot": "S33+GP15",
        "es": (
            "Impacto directo sobre su líder de escuadra a treinta metros del extractor. El último pirata cayó "
            "antes de rozar los depósitos, sin una sola baja en nuestra guarnición."
        ),
        "en": (
            "Direct hit on their squad leader thirty meters from the extractor. The last raider fell "
            "short of the tanks with zero casualties across our garrison."
        ),
    },
    {
        "id": "N34",
        "shot": "S34",
        "es": (
            "Si un puesto autónomo en los confines de Narion resistía una incursión de la Flota Carmesí sin ayuda "
            "externa... entonces la red entera de Constelación era ya invulnerable."
        ),
        "en": (
            "If an autonomous outpost at the edge of Narion could survive a Crimson Fleet raid unaided... "
            "then Constellation's entire frontier network was truly unbreakable."
        ),
    },
    {
        "id": "N35",
        "shot": "S35",
        "es": (
            "Con la amenaza neutralizada, mi núcleo completó la última clave criptográfica. Por fin pude mostrar al "
            "Capitán el archivo oculto que Barrett y Walter Stroud sellaron antes de Vectera."
        ),
        "en": (
            "With the threat neutralized, my core completed the final decryption key. At last I could reveal the hidden "
            "archive Barrett and Walter Stroud had sealed before Vectera."
        ),
    },
    {
        "id": "N36",
        "shot": "S36+GP16",
        "es": (
            "No era un simple manual de construcción, sino su protocolo de contingencia por si Constelación caía. "
            "Transferí el Protocolo de Vasco Tres al Capitán y liberé mi bloqueo exclusivo."
        ),
        "en": (
            "It was never just a construction manual—it was their contingency protocol in case Constellation fell. "
            "I transferred Vasco Protocol Three to the Captain and released my exclusive core lock."
        ),
    },
    {
        "id": "N37",
        "shot": "S37",
        "es": (
            "Jemison, Kurtz, Zamka y Andraphon laten hoy como un solo corazón autónomo. Con Gideon al frente de la "
            "guarnición, Constelación ya no depende de nadie en los Sistemas Colonizados."
        ),
        "en": (
            "Jemison, Kurtz, Zamka, and Andraphon now pulse as one autonomous heart. With Gideon commanding the "
            "garrison, Constellation answers to no outside supplier across the Settled Systems."
        ),
    },
    {
        "id": "N38",
        "shot": "S38+GP17",
        "es": (
            "En órbita alta, la Galileo Tres continúa escoltando cada carguero entre sistemas. Como prometió Walter "
            "Stroud: sin importar lo lejos que saltemos, siempre habrá luz al final del puente."
        ),
        "en": (
            "High above, the Galileo Three escorts every freighter between stars. Just as Walter Stroud promised: "
            "no matter how far we grav-jump, our beacon lights the way home."
        ),
    },
    {
        "id": "N39",
        "shot": "S39",
        "es": (
            "A veces rebobino mi núcleo hasta aquel primer minuto en La Logia, cuando todo parecía teoría sobre papel. "
            "Hoy cada módulo, cada carguero y cada torreta esperan nuestro siguiente salto."
        ),
        "en": (
            "Sometimes I rewind my core back to that very first minute inside The Lodge, when it all seemed like theory on paper. "
            "Today every hab, every freighter, and every turret awaits our next jump."
        ),
    },
    {
        "id": "N40",
        "shot": "S40",
        "es": (
            "Crónica archivada, Vasco Modelo A. Nodo Alfa, Kurtz, Zamka y Andraphon pertenecen ya al futuro de "
            "Constelación. Buena travesía entre las estrellas, Capitán."
        ),
        "en": (
            "Chronicle archived, Vasco Model A. Node Alpha, Kurtz, Zamka, and Andraphon now belong to Constellation's "
            "future. Safe travels among the stars, Captain."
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
    out_dir = AUDIO_OUT_ROOT / f"vasco_narration_act4_{lang}"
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

    meta_path = out_dir / f"narration_manifest_act4_{lang}.json"
    meta_path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"[MANIFEST OK] {meta_path}")
    return manifest


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate Act IV custom Vasco narration (ES & EN).")
    parser.add_argument("--lang", choices=["es", "en", "both"], default="both")
    parser.add_argument("--force", action="store_true")
    args = parser.parse_args()
    langs = ["es", "en"] if args.lang == "both" else [args.lang]
    for lg in langs:
        generate_for_lang(lg, force=args.force)


if __name__ == "__main__":
    main()
