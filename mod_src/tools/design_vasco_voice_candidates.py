"""
Generate 3 original Castilian Spanish voice candidates for Vasco ("El secreto de Vasco")
using ElevenLabs Voice Design (eleven_ttv_v3) WITHOUT cloning any real voice and WITHOUT
consuming permanent voice slots yet.

Saves:
- Cleanly mastered 48 kHz mono 16-bit WAV auditions in Desktop\\Voces_ElSecretoDeVasco\\
- Metadata & generated_voice_id values in voice_src\\vasco_candidates.json
"""

from __future__ import annotations

import base64
import json
import os
import shutil
import subprocess
import sys
import urllib.error
import urllib.request
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")

MOD_ROOT = Path(__file__).resolve().parent
WORKSPACE_DIR = MOD_ROOT.parent.parent
sys.path.insert(0, str(WORKSPACE_DIR / "scripts"))

import sf_config as cfg  # noqa: E402

CANDIDATES_PATH = MOD_ROOT / "voice_src" / "vasco_candidates.json"
DESKTOP_AUDITION_DIR = Path(os.path.expandvars(r"%USERPROFILE%\Desktop\Voces_ElSecretoDeVasco"))

AUDITION_TEXT = (
    "Capitán. Tras concluir la entrega en La Logia se ha desbloqueado una directiva "
    "encriptada en mi núcleo de memoria. Para descifrar el primer nivel de producción "
    "y comercio galáctico debemos levantar un puesto operativo en Jemison."
)

PROFILES = [
    {
        "id": "01_sobrio_formal",
        "name": "SF_Vasco_SobrioFormal_ES",
        "desktop_wav": "01_Vasco_Sobrio_Formal.wav",
        "voice_description": (
            "Adult Castilian Spanish male voice from Spain, sober, formal and calm scientific "
            "expedition robot baritone, unhurried even cadence, polite and methodical delivery, "
            "crystal-clear studio diction, warm restrained poise, zero theatrical exaggeration."
        ),
    },
    {
        "id": "02_analitico_seco",
        "name": "SF_Vasco_AnaliticoSeco_ES",
        "desktop_wav": "02_Vasco_Analitico_Seco.wav",
        "voice_description": (
            "Adult Castilian Spanish male voice from Spain, medium-deep register, analytical, "
            "logical and slightly dry engineering AI assistant, measured pauses between clauses, "
            "sharp articulation, subtle deadpan wit, clean neutral studio recording."
        ),
    },
    {
        "id": "03_sintetico_limpio",
        "name": "SF_Vasco_SinteticoLimpio_ES",
        "desktop_wav": "03_Vasco_Sintetico_Limpio.wav",
        "voice_description": (
            "Adult Castilian Spanish male voice from Spain with a subtle clean synthetic timbre "
            "of an onboard ship robotics unit, calm respectful and calculated tone, steady pitch, "
            "ultra-clear pronunciation of technical terms, smooth studio audio without harshness."
        ),
    },
]


def _api_post(api_key: str, url: str, payload: dict) -> dict:
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "xi-api-key": api_key,
            "Content-Type": "application/json",
            "Accept": "application/json",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=90) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"HTTP {exc.code} on {url}: {body}") from exc


def main() -> None:
    api_key = cfg.load_env_var("ELEVENLABS_API_KEY", required=True)
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        raise FileNotFoundError("ffmpeg no encontrado en PATH.")

    DESKTOP_AUDITION_DIR.mkdir(parents=True, exist_ok=True)
    tmp_dir = cfg.BUILD_DIR / "el_secreto_de_vasco" / "_voice_candidates_tmp"
    tmp_dir.mkdir(parents=True, exist_ok=True)

    results: list[dict] = []

    for profile in PROFILES:
        print(f"[DESIGN] Generando previews para {profile['id']} ({profile['name']})...")
        data = _api_post(
            api_key,
            "https://api.elevenlabs.io/v1/text-to-voice/design?output_format=mp3_44100_128",
            {
                "voice_description": profile["voice_description"],
                "text": AUDITION_TEXT,
                "model_id": "eleven_ttv_v3",
                "guidance_scale": 5,
                "auto_generate_text": False,
            },
        )
        previews = data.get("previews") or []
        if not previews:
            raise RuntimeError(f"Sin previews para {profile['id']}: {data}")

        chosen = previews[0]
        audio_b64 = chosen.get("audio_base_64")
        if not audio_b64:
            raise RuntimeError(f"El preview seleccionado para {profile['id']} no trajo audio_base_64.")

        tmp_mp3 = tmp_dir / f"{profile['id']}.mp3"
        tmp_mp3.write_bytes(base64.b64decode(audio_b64))
        out_wav = DESKTOP_AUDITION_DIR / profile["desktop_wav"]
        subprocess.run(
            [
                ffmpeg,
                "-y",
                "-i",
                str(tmp_mp3),
                "-af",
                "highpass=f=65,alimiter=limit=0.88",
                "-ar",
                "48000",
                "-ac",
                "1",
                "-c:a",
                "pcm_s16le",
                str(out_wav),
            ],
            check=True,
            capture_output=True,
        )
        wav_size = out_wav.stat().st_size
        print(f"  [WAV OK] {out_wav} ({wav_size} bytes, duration_secs={chosen.get('duration_secs')})")

        results.append(
            {
                "id": profile["id"],
                "name": profile["name"],
                "desktop_wav": str(out_wav),
                "voice_description": profile["voice_description"],
                "audition_text": AUDITION_TEXT,
                "selected_generated_voice_id": chosen["generated_voice_id"],
                "selected_duration_secs": chosen.get("duration_secs"),
                "all_previews": [
                    {
                        "generated_voice_id": p.get("generated_voice_id"),
                        "duration_secs": p.get("duration_secs"),
                        "media_type": p.get("media_type"),
                    }
                    for p in previews
                ],
            }
        )

    CANDIDATES_PATH.parent.mkdir(parents=True, exist_ok=True)
    CANDIDATES_PATH.write_text(
        json.dumps({"audition_text": AUDITION_TEXT, "candidates": results}, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    print(f"[OK] Candidatas guardadas en {CANDIDATES_PATH} (sin consumir slots permanentes).")


if __name__ == "__main__":
    main()
