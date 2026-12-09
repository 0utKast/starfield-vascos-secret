# -*- coding: utf-8 -*-
"""
generar_audio_vasco_acto2.py — Sintetiza la narración inédita en primera persona de VASCO
para el Acto II («La Forja de Kurtz y Zamka», N11..N20) en ES & EN usando ElevenLabs
(`eleven_v4`) y la voz oficial de Vasco (`prnkruyBuKVEUfhCPf7y`).

Uso:
  python corto_animado_vascos_secret/generar_audio_vasco_acto2.py --lang both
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
        "id": "N11",
        "shot": "S11",
        "es": (
            "Ante el vacío helado de Kurtz y el riesgo creciente más allá de Nueva Atlántida, el Capitán sustituyó "
            "su traje ligero por blindaje táctico UC AntiXeno. Estábamos preparados para abrir la arteria principal."
        ),
        "en": (
            "Facing Kurtz's deep frost and mounting threats beyond New Atlantis, the Captain traded light plating "
            "for heavy crimson UC AntiXeno armor. We were ready to open Constellation's main artery."
        ),
    },
    {
        "id": "N12",
        "shot": "S12+GP5",
        "es": (
            "En los enlaces interestelares de carga un solo cable invertido detiene toda la red. Enlazamos la reserva "
            "de Aluminio directo hacia el contenedor rojo de salida y sellamos Kurtz como puerto exportador."
        ),
        "en": (
            "In interstellar cargo links, a single inverted wire halts the entire network. We routed Kurtz's Aluminum "
            "reserve straight into the red Outgoing bin and sealed the moon as an export hub."
        ),
    },
    {
        "id": "N13",
        "shot": "S13",
        "es": (
            "Desde órbita cruzamos hacia la meseta ocre de Zamka, la única luna del sector capaz de ofrecer vetas "
            "rentables de Hierro. Sobre este polvo oxidado convergerían por fin ambos metales."
        ),
        "en": (
            "From orbit we crossed onto the ochre plateau of Zamka—the only moon in range holding dense Iron veins. "
            "Across this rusted dust, both essential metals would finally converge."
        ),
    },
    {
        "id": "N14",
        "shot": "S14",
        "es": (
            "Sin embargo, los planos cifrados de Walter Stroud imponían un candado de seguridad: antes de desplegar "
            "fabricadores automáticos, el protocolo exigía superar Academia Pionera Uno en campo abierto."
        ),
        "en": (
            "Yet Walter Stroud's encrypted blueprints enforced a strict safety lock: before automating industrial "
            "fabricators, protocol required clearing Pioneer Academy One in live field trials."
        ),
    },
    {
        "id": "N15",
        "shot": "S15+GP6",
        "es": (
            "Seguimos las coordenadas del transceptor hasta los cañones áridos de Gagarin. Muestreo geológico real "
            "con el Cortador láser y barridos orbitales completados: la ingeniería de fabricación quedó desbloqueada."
        ),
        "en": (
            "We followed transceiver telemetry into the arid canyons of Gagarin. Live geological cutting drills "
            "and orbital scans cleared at last—autonomous outpost manufacturing was officially unlocked."
        ),
    },
    {
        "id": "N16",
        "shot": "S17+GP7",
        "es": (
            "De vuelta en Zamka conectamos Aluminio de Kurtz y Hierro local en un único flujo continuo. Sin manos "
            "humanas ni pausas, el Fabricador Simple comenzó a estampar Marcos Dinámicos directos al almacén."
        ),
        "en": (
            "Back on Zamka we wired Kurtz Aluminum and local Iron into one continuous feed. With zero manual labor "
            "and zero downtime, the Simple Fabricator began stamping Adaptive Frames straight into storage."
        ),
    },
    {
        "id": "N17",
        "shot": "S18",
        "es": (
            "En cuanto el primer lote automático quedó registrado, mi núcleo certificó la Capa Dos y liberó la Capa Tres: "
            "Barrett y Walter Stroud ocultaban una corbeta blindada en un hangar privado de Gagarin."
        ),
        "en": (
            "The moment our first automated batch hit storage, my core certified Layer Two and unlocked Layer Three: "
            "Barrett and Walter Stroud had hidden an armored corvette inside a private Gagarin hangar."
        ),
    },
    {
        "id": "N18",
        "shot": "S19",
        "es": (
            "A medianoche cruzamos las compuertas reservadas de Stroud-Eklund y validamos la llave criptográfica "
            "en la pista privada. El protocolo abandonaba por fin las rutas comerciales convencionales."
        ),
        "en": (
            "At midnight we stepped onto Stroud-Eklund's restricted bay and authenticated our encrypted key on the "
            "private pad. Pioneer Protocol was ready to leave settled lanes behind."
        ),
    },
    {
        "id": "N19",
        "shot": "S20A",
        "es": (
            "Bajo los focos aguardaba la corbeta Galileo Tres: casco reforzado, escudos mejorados al cincuenta por ciento "
            "y enlace telemétrico directo entre su bodega de carga y nuestra red de puestos."
        ),
        "en": (
            "Beneath the floodlights stood the Galileo Three corvette—armored hull, shields boosted fifty percent, "
            "and a direct telemetry bridge linking her cargo hold to our frontier network."
        ),
    },
    {
        "id": "N20",
        "shot": "S20B+GP8",
        "es": (
            "Encendimos los propulsores principales y despegamos hacia la noche orbital de Gagarin. El siguiente salto "
            "ya no pertenecía a Alfa Centauri, sino a la frontera inexplorada del sistema Narion."
        ),
        "en": (
            "We ignited main thrusters and climbed into Gagarin's midnight orbit. Our next grav jump no longer "
            "belonged to Alpha Centauri—it pointed straight toward the untamed Narion frontier."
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
    out_dir = AUDIO_OUT_ROOT / f"vasco_narration_act2_{lang}"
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

    meta_path = out_dir / f"narration_manifest_act2_{lang}.json"
    meta_path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"[MANIFEST OK] {meta_path}")
    return manifest


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate Act II custom Vasco narration (ES & EN).")
    parser.add_argument("--lang", choices=["es", "en", "both"], default="both")
    parser.add_argument("--force", action="store_true")
    args = parser.parse_args()
    langs = ["es", "en"] if args.lang == "both" else [args.lang]
    for lg in langs:
        generate_for_lang(lg, force=args.force)


if __name__ == "__main__":
    main()
