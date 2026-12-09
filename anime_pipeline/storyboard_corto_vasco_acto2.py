# -*- coding: utf-8 -*-
"""
storyboard_corto_vasco_acto2.py — Storyboard Maestro del Acto II (S11..S20, 20 tomas en Google Flow)
«La Forja de Kurtz y Zamka» para el corto animado 4K «EL SECRETO DE VASCO / VASCO'S SECRET»
(estilo Planetes × NASA-punk cel-shading, 100 % Ingredients to Video sin transiciones Start->End).

Valida 100 % de los vídeos 4K de Bandicam en disco y genera storyboard_corto_vasco_acto2.json.
"""

from __future__ import annotations

import json
import pathlib
import sys
from typing import Any

sys.stdout.reconfigure(encoding="utf-8")

PROJECT_DIR = pathlib.Path(__file__).resolve().parent
BANDICAM_DIR = pathlib.Path(r"C:\Users\educa\Documents\Bandicam")

VIDEOS: dict[str, pathlib.Path] = {
    "V1": BANDICAM_DIR / "Starfield 2026-12-08 10-19-47-309.mp4",
    "V2": BANDICAM_DIR / "Starfield 2026-12-08 10-48-30-622.mp4",
    "V3": BANDICAM_DIR / "Starfield 2026-12-08 12-36-30-397.mp4",
    "V4": BANDICAM_DIR / "Starfield 2026-12-08 13-17-59-264.mp4",
    "V5": BANDICAM_DIR / "Starfield 2026-12-08 13-21-45-510.mp4",
}

STYLE_PREFIX = (
    "High-budget theatrical 1990s hard-sci-fi space anime in the style of Planetes and classic NASA-punk cel animation, "
    "crisp hand-drawn black ink linework, rich cel-shading, subtle 35mm film grain, "
    "sunlit frontier atmosphere and crisp orbital starlight, 24fps fluid anime cinematography."
)

VASCO_CANON_LOCK = (
    "CANONICAL ROBOT IDENTITY LOCK: Use the uploaded close-up robot character reference image as the STRICT canonical "
    "design of Vasco—a non-humanoid industrial Model A robot with a DARK CRIMSON-RED rectangular sensor head mounted on top, "
    "twin thin vertical black antennas, a single glowing warm-amber circular optical lens, a wide horizontal white boxy chest "
    "module, and exposed dark-gray mechanical limbs. NEVER render Vasco as a humanoid android and NEVER give him a white head. "
    "Use the uploaded wide 16:9 scene image strictly for camera framing, environment layout, and lighting."
)

CAPTAIN_ANTIXENO_LOCK = (
    "CANONICAL CAPTAIN ARMOR LOCK: Use the uploaded crimson-helmeted explorer reference image strictly for the Captain's appearance—"
    "a heavy charcoal UC AntiXeno armored spacesuit with crimson shoulder plating and red-striped sleeves, topped by a crimson tactical "
    "helmet with a dark tinted sealed visor. NEVER revert to a white helmet or exposed face without crimson tactical armor."
)

AUDIO_TEXT_GUARD = (
    "No spoken dialogue, no voiceover, no text, no subtitles, no UI or HUD overlays. "
    "Pure atmospheric ambient soundscape only."
)

# Fichas canónicas activas reutilizadas en el Acto II (ya verificadas en 00_CHARACTER_INGREDIENTS/)
CHARACTER_INGREDIENTS: list[dict[str, Any]] = [
    {
        "id": "char_vasco",
        "filename": "char_vasco.png",
        "name": "Vasco (Modelo A · Canon Busto)",
        "char_lock": (
            "non-humanoid industrial Model A robot Vasco, dark crimson-red rectangular sensor head, "
            "twin black antennas, single glowing amber eye, wide white boxy chest"
        ),
        "desc": "Referencia principal de Vasco (cabezal carmesí rectangular, doble antena, lente ámbar, torso blanco). Subir en S14, S18 y S19.",
    },
    {
        "id": "char_vasco_fullbody",
        "filename": "char_vasco_fullbody.png",
        "name": "Vasco (Modelo A · Cuerpo Completo)",
        "char_lock": (
            "full-body non-humanoid Model A robot Vasco, dark crimson rectangular head, "
            "wide white boxy chest, tall exposed mechanical legs"
        ),
        "desc": "Proporciones completas de Vasco para planos medios y amplios con el Capitán en S14, S18 y S19.",
    },
    {
        "id": "char_captain_antixeno",
        "filename": "char_captain_antixeno.png",
        "name": "Capitán Outkast (Blindaje UC AntiXeno · Actos II–IV)",
        "char_lock": (
            "space explorer wearing crimson tactical helmet, sealed dark visor, "
            "heavy charcoal red-striped UC AntiXeno armor"
        ),
        "desc": "Evolución táctica del Capitán en el Acto II: casco carmesí sellado y blindaje pesado carbón con franjas rojas. Subir en S11, S12, S13, S14, S15, S18 y S19.",
    },
]


def _shot(
    shot_id: str,
    act: str,
    title_es: str,
    source: str,
    ts: float,
    target_sec: float,
    motion_prompt: str,
    gameplay_cue_es: str,
    *,
    crop: list[float],
    anchor: list[float] | None = None,
    erase_boxes: list[list[float]] | None = None,
    gamma: float = 1.18,
    strength: float | None = None,
    control: float | None = None,
    seed: int = 520200,
    scene_hint: str = "",
    ip_char: str | None = None,
    ingredients: list[str] | None = None,
    narrator_cue_es: str = "",
    narrator_cue_en: str = "",
    notes_es: str = "",
    vasco_lock: bool = False,
    antixeno_lock: bool = False,
) -> dict[str, Any]:
    locks = []
    if vasco_lock:
        locks.append(VASCO_CANON_LOCK)
    if antixeno_lock:
        locks.append(CAPTAIN_ANTIXENO_LOCK)
    prompt_parts = [STYLE_PREFIX, *locks, motion_prompt, AUDIO_TEXT_GUARD]
    return {
        "shot_id": shot_id,
        "batch": 2,
        "act": act,
        "title_es": title_es,
        "source": source,
        "ts": round(float(ts), 2),
        "crop": crop,
        "anchor": anchor or [0.50, 0.45],
        "erase_boxes": erase_boxes if erase_boxes is not None else [[0.0, 0.80, 1.0, 1.0]],
        "gamma": float(gamma),
        "strength": strength,
        "control": control,
        "seed": int(seed),
        "scene_hint": scene_hint,
        "ip_char": ip_char,
        "end_source": None,
        "end_ts": None,
        "end_crop": None,
        "end_anchor": [0.50, 0.45],
        "end_erase_boxes": [],
        "end_seed": int(seed) + 10,
        "end_scene_hint": "",
        "end_ip_char": None,
        "flow_mode": "Ingredients to Video",
        "duration_gen_sec": 15,
        "target_edit_sec": float(target_sec),
        "versions": 2,
        "credits": 120,
        "ingredients": ingredients or [],
        "gameplay_cue_es": gameplay_cue_es,
        "narrator_cue_es": narrator_cue_es,
        "narrator_cue_en": narrator_cue_en,
        "notes_es": notes_es,
        "lip_sync": False,
        "prompt": " ".join(p for p in prompt_parts if p),
    }


SHOTS: list[dict[str, Any]] = [
    _shot(
        "S11",
        "Acto II · Escudo Táctico en Kurtz",
        "El Capitán estrena el blindaje carmesí UC AntiXeno en la escarcha de Kurtz",
        "V1",
        1512.0,
        14.0,
        (
            "Slow dramatic lateral dolly around the Captain standing heroically in snowy airless Kurtz plains wearing his "
            "heavy crimson-and-charcoal UC AntiXeno tactical spacesuit and sealed crimson visor helmet beneath crisp stars. "
            "Sunlight glints softly across dark metallic shoulder armor while icy lunar dust remains still beside his boots. "
            "Faint pressurized suit circulation hum, subtle lunar vacuum resonance, deep low brass undertone."
        ),
        "V1 @ 24:50–25:20 (presentación del nuevo blindaje UC AntiXeno antes de cerrar el enlace de Kurtz).",
        crop=[0.14, 0.16, 0.88, 0.78],
        anchor=[0.42, 0.45],
        erase_boxes=[[0.0, 0.78, 1.0, 1.0]],
        gamma=1.14,
        seed=520201,
        scene_hint="crimson-helmeted Captain in dark charcoal UC AntiXeno armor standing on snowy airless Kurtz moon under stars",
        ip_char="char_captain_antixeno.png",
        ingredients=["char_captain_antixeno.png"],
        narrator_cue_es=(
            "Ante el frío extremo y el riesgo de hostiles en las rutas exteriores, el Capitán sustituyó su traje ligero "
            "por blindaje táctico UC AntiXeno. Estábamos listos para abrir la arteria principal."
        ),
        narrator_cue_en=(
            "Facing deep frost and outer-system threats, the Captain traded light plating for heavy crimson "
            "UC AntiXeno armor. We were ready to open Constellation's main artery."
        ),
        notes_es="Ingredients to Video: subir S11.png + char_captain_antixeno.png.",
        antixeno_lock=True,
    ),
    _shot(
        "S12",
        "Acto II · Nodo de Exportación (Kurtz)",
        "Plataforma de carga en Kurtz enlazada para exportar Aluminio",
        "V1",
        1470.0,
        14.0,
        (
            "Atmospheric medium-wide shot across the automated snowy industrial outpost on Kurtz under jet-black space: "
            "the crimson-armored Captain watches the towering Cargo Link pad and stacked mineral containers as subtle amber "
            "beacon lights pulse along the frosted landing gantry. "
            "Soft cold steel windless hum, rhythmic Cargo Link beacon pulse, quiet suit breathing."
        ),
        "V1 @ 23:45–24:40 / V2 @ 00:00–00:25 (enlace de Almacén de Aluminio hacia caja roja Saliente de Kurtz).",
        crop=[0.16, 0.12, 0.88, 0.76],
        anchor=[0.44, 0.45],
        erase_boxes=[[0.0, 0.76, 1.0, 1.0]],
        gamma=1.15,
        seed=520202,
        scene_hint="crimson-armored explorer surveying snowy Kurtz aluminum outpost storage containers and Cargo Link landing pad",
        ip_char="char_captain_antixeno.png",
        ingredients=["char_captain_antixeno.png"],
        narrator_cue_es=(
            "En los enlaces de carga un solo cable invertido detiene toda la cadena. Conectamos la reserva de Aluminio "
            "directo al contenedor rojo de salida y sellamos Kurtz como puerto exportador."
        ),
        narrator_cue_en=(
            "One inverted wire breaks an entire cargo chain. We routed Kurtz's Aluminum reserve straight "
            "into the red Outgoing container and sealed the moon for export."
        ),
        notes_es="Ingredients to Video: subir S12.png + char_captain_antixeno.png.",
        antixeno_lock=True,
    ),
    _shot(
        "S13",
        "Acto II · Meseta Ocre de Zamka",
        "Aterrizaje en Zamka al crepúsculo para extraer Hierro y unificar suministros",
        "V5",
        38.0,
        14.0,
        (
            "Warm golden-hour slow tracking shot across the dusty ochre plateau of moon Zamka: the crimson-armored Captain "
            "walks calmly past newly wired steel industrial storage stacks while dusty amber wind swirls across rusted cranes "
            "and distant sunlit hills. "
            "Warm alien sunlight wind, distant mechanical drill cadence, soft gravel footsteps."
        ),
        "V2 @ 01:45–02:15 y 11:30–12:15 (llegada a Zamka y despliegue de extractores de Hierro).",
        crop=[0.18, 0.08, 0.90, 0.76],
        anchor=[0.46, 0.46],
        erase_boxes=[[0.0, 0.76, 1.0, 1.0]],
        gamma=1.18,
        seed=520213,
        scene_hint="crimson-armored Captain inspecting golden sunlit Zamka industrial outpost storage stacks",
        ip_char="char_captain_antixeno.png",
        ingredients=["char_captain_antixeno.png"],
        narrator_cue_es=(
            "Cruzamos órbita hasta la penumbra oxidada de Zamka, la única roca del sector con vetas rentables de Hierro. "
            "Aquí convergerían ambos metales."
        ),
        narrator_cue_en=(
            "We crossed orbit to the rusted plateau of Zamka, the only rock in range holding dense Iron veins. "
            "Here both metals would finally converge."
        ),
        notes_es="Ingredients to Video: subir S13.png + char_captain_antixeno.png.",
        antixeno_lock=True,
    ),
    _shot(
        "S14",
        "Acto II · Academia Pionera I (Briefing de Campo)",
        "Vasco exige certificación geológica de campo antes de liberar fabricadores",
        "V3",
        84.0,
        14.0,
        (
            "Balanced medium theatrical shot on an amber frontier plateau beneath a docked starship underbelly. "
            "Vasco (crimson rectangular sensor head, amber eye, white chest) turns toward the crimson-helmeted Captain in "
            "heavy charcoal AntiXeno armor while activating field certification telemetry before departing on survey. "
            "Warm frontier breeze, soft holographic briefing ping, subtle servo shift."
        ),
        "V2 @ 13:25–13:55 (diálogo abriendo Academia Pionera I antes de la prospección en Gagarin).",
        crop=[0.02, 0.12, 0.72, 0.78],
        anchor=[0.30, 0.46],
        erase_boxes=[[0.0, 0.78, 1.0, 1.0]],
        gamma=1.20,
        seed=520224,
        scene_hint="Vasco beside crimson-armored Captain on dusty amber Gagarin plateau beneath docked starship",
        ip_char="char_vasco.png",
        ingredients=["char_vasco.png", "char_captain_antixeno.png"],
        narrator_cue_es=(
            "Pero los planos de Stroud tenían un candado de seguridad: antes de automatizar fabricadores en serie, "
            "el protocolo exigía superar las pruebas de prospección de Academia Pionera."
        ),
        narrator_cue_en=(
            "Yet Stroud's blueprints carried a safety lock: before automating industrial fabricators, "
            "protocol demanded passing the Pioneer Academy field survey trials."
        ),
        notes_es="Ingredients to Video: subir S14.png + char_vasco.png + char_captain_antixeno.png.",
        vasco_lock=True,
        antixeno_lock=True,
    ),
    _shot(
        "S15",
        "Acto II · Prospección en Gagarin",
        "Reconocimiento geológico en las mesetas áridas de Gagarin",
        "V3",
        88.0,
        14.0,
        (
            "Cinematic wide lateral tracking shot following the crimson-armored Captain striding purposefully across the "
            "golden desert ridges of planet Gagarin beneath warm hazy clouds, raising a gloved arm briefly to calibrate "
            "short-range planetary scanner telemetry. "
            "Crisp arid canyon breeze, subtle handheld scanner chirp, rhythmic boot crunch on rock."
        ),
        "V3 @ 03:20–04:05 y 14:00–14:30 (escaneo real en Gagarin y subida a rango Construcción de Puestos).",
        crop=[0.16, 0.12, 0.88, 0.78],
        anchor=[0.46, 0.45],
        erase_boxes=[[0.0, 0.78, 1.0, 1.0]],
        gamma=1.18,
        strength=0.35,
        control=0.80,
        seed=520215,
        scene_hint="crimson-armored explorer striding across golden sunlit rocky desert ridge of planet Gagarin",
        ip_char="char_captain_antixeno.png",
        ingredients=["char_captain_antixeno.png"],
        narrator_cue_es=(
            "Descendimos sobre los cañones dorados de Gagarin y completamos los barridos orbitales entre Sol y Narion, "
            "desbloqueando por fin la ingeniería de manufactura autónoma."
        ),
        narrator_cue_en=(
            "We dropped onto the sunlit canyons of Gagarin and cleared orbital surveys across Sol and Narion, "
            "unlocking autonomous outpost manufacturing at last."
        ),
        notes_es="Ingredients to Video: subir S15.png + char_captain_antixeno.png.",
        antixeno_lock=True,
    ),
    _shot(
        "S16",
        "Acto II · Carguero Automático en Zamka",
        "El transporte orbital de enlace desciende sobre la plataforma de Zamka",
        "V3",
        1758.0,
        14.0,
        (
            "Dynamic upward theatrical space-anime angle on dusty Zamka landing yard: the crimson-armored Captain watches from "
            "the foreground as a massive automated Cargo Link freighter descends steadily through warm dusty Zamka atmosphere "
            "on blazing orange-amber retro-thrusters toward the illuminated steel Cargo Link pad below. "
            "Deep retro-thruster roar, metallic landing hydraulic hiss, dusty shockwave rumble."
        ),
        "clip_06_[044s-054s]_(0m44s)_act2_cargo_ship_arrival.mp4 (aterrizaje real del carguero automático en Zamka).",
        crop=[0.18, 0.02, 0.92, 0.74],
        anchor=[0.54, 0.42],
        erase_boxes=[[0.0, 0.76, 1.0, 1.0]],
        gamma=1.18,
        seed=520216,
        scene_hint="heavy automated Cargo Link freighter descending on flaming amber retro-thrusters toward Zamka pad",
        ip_char=None,
        ingredients=["char_captain_antixeno.png"],
        narrator_cue_es=(
            "De regreso en Zamka encendimos el puente aéreo: el primer carguero automático descendió desde Kurtz "
            "con toneladas de Aluminio listo para fundirse con nuestro Hierro local."
        ),
        narrator_cue_en=(
            "Back on Zamka we lit the sky bridge: our first automated freighter dropped out of orbit from Kurtz "
            "carrying raw Aluminum to meet our local Iron supply."
        ),
        notes_es="Ingredients to Video: subir S16.png + char_captain_antixeno.png para fijar la armadura del piloto en primer plano.",
        antixeno_lock=True,
    ),
    _shot(
        "S17",
        "Acto II · Fabricador Simple en Marcha",
        "La línea autónoma ensambla Marcos Dinámicos hacia el almacén industrial",
        "V4",
        27.0,
        14.0,
        (
            "Crisp slow push-in along the humming industrial Simple Fabricator machine on sunlit Zamka plateau: pneumatic "
            "arms press gleaming metallic Adaptive Frames along steel rails beside green status indicator pipes feeding a "
            "heavy storage container yard. "
            "Rhythmic hydraulic press thump, crisp mechanical conveyor click, steady electric turbine hum."
        ),
        "clip_07_[054s-064s]_(0m54s)_act2_zamka_fabricator_flow.mp4 (flujo verde y ensamblado real de Marcos Dinámicos).",
        crop=[0.16, 0.10, 0.88, 0.80],
        anchor=[0.50, 0.46],
        erase_boxes=[[0.0, 0.80, 1.0, 1.0]],
        gamma=1.16,
        seed=520207,
        scene_hint="industrial Simple Fabricator machinery pressing gleaming steel Adaptive Frames into Zamka warehouse container",
        ip_char=None,
        ingredients=[],
        narrator_cue_es=(
            "Aluminio de Kurtz y Hierro de Zamka circulando por un único flujo continuo. Sin manos humanas ni pausas, "
            "el Fabricador Simple comenzó a producir Marcos Dinámicos en serie."
        ),
        narrator_cue_en=(
            "Kurtz Aluminum and Zamka Iron merged in one continuous loop. Without human hands or pauses, "
            "the Simple Fabricator began churning out Adaptive Frames around the clock."
        ),
        notes_es="Ingredients to Video (maquinaria pura): subir únicamente S17.png.",
    ),
    _shot(
        "S18",
        "Acto II · Capa Tres Desbloqueada",
        "Vasco certifica la arteria de Zamka y revela el hangar secreto de Stroud",
        "V5",
        105.0,
        14.0,
        (
            "Medium theatrical reverse shot on Zamka's sunlit industrial deck: Vasco (crimson rectangular head, glowing "
            "amber eye, boxy white chest) pivots slightly toward the crimson-armored Captain while encrypted telemetry rings "
            "shimmer briefly beside Vasco's optical lens. Behind them sit stacked outpost storage modules and sunlit ridges. "
            "Encrypted file decryption chime, soft servo rotation, warm desert wind."
        ),
        "V5 @ 01:25–01:55 (diálogo en Zamka certificando Capa 02 y revelando la corbeta en Gagarin).",
        crop=[0.14, 0.14, 0.88, 0.74],
        anchor=[0.50, 0.45],
        erase_boxes=[[0.54, 0.20, 0.90, 0.34], [0.0, 0.74, 1.0, 1.0]],
        gamma=1.18,
        seed=520218,
        scene_hint="Vasco facing crimson-armored Captain on sunlit Zamka industrial deck beside storage containers",
        ip_char="char_vasco.png",
        ingredients=["char_vasco.png", "char_captain_antixeno.png"],
        narrator_cue_es=(
            "En cuanto el primer lote entró en almacén, la Capa Dos quedó certificada. Mi núcleo descifró la Capa Tres: "
            "Barrett y Walter Stroud ocultaban una nave propia en un hangar privado de Gagarin."
        ),
        narrator_cue_en=(
            "The instant the first batch cleared storage, Layer Two locked certified. My core decrypted Layer Three: "
            "Barrett and Walter Stroud had hidden a dedicated ship in a private Gagarin hangar."
        ),
        notes_es="Ingredients to Video: subir S18.png + char_vasco.png + char_captain_antixeno.png.",
        vasco_lock=True,
        antixeno_lock=True,
    ),
    _shot(
        "S19",
        "Acto II · Hangar Privado Stroud-Eklund",
        "Llegada al acceso nocturno del hangar reservado de Stroud en Gagarin",
        "V5",
        168.0,
        14.0,
        (
            "Moody industrial anime shot inside the floodlit private Stroud-Eklund docking bay corridor on Gagarin at night: "
            "Vasco (crimson rectangular sensor head, amber lens, boxy white chest) stands beside the crimson-helmeted Captain "
            "looking toward the floodlit landing deck as amber warning lamps reflect off wet steel decking. "
            "Deep hangar ventilation hum, heavy security lock release hiss, distant metallic echo."
        ),
        "V5 @ 02:48–03:35 (acceso al hangar privado de Stroud-Eklund en Gagarin y transferencia de la corbeta).",
        crop=[0.18, 0.14, 0.88, 0.76],
        anchor=[0.52, 0.46],
        erase_boxes=[[0.0, 0.0, 0.24, 0.28], [0.0, 0.76, 1.0, 1.0]],
        gamma=1.26,
        seed=520219,
        scene_hint="Vasco standing with crimson-armored Captain at floodlit night Stroud-Eklund private hangar bay in Gagarin",
        ip_char="char_vasco.png",
        ingredients=["char_vasco.png", "char_captain_antixeno.png"],
        narrator_cue_es=(
            "A medianoche cruzamos las compuertas selladas de Stroud-Eklund en Gagarin. Ya no dependíamos de naves "
            "de patrulla prestadas para saltar más allá de Alfa Centauri."
        ),
        narrator_cue_en=(
            "At midnight we stepped through Stroud-Eklund's sealed hangar doors on Gagarin. We would no longer "
            "rely on a light starter vessel to push beyond Alpha Centauri."
        ),
        notes_es="Ingredients to Video: subir S19.png + char_vasco.png + char_captain_antixeno.png.",
        vasco_lock=True,
        antixeno_lock=True,
    ),
    _shot(
        "S20",
        "Clímax Acto II · La Corbeta Galileo III",
        "Revelación nocturna de la corbeta blindada Galileo III bajo los focos de Gagarin",
        "V5",
        264.0,
        15.0,
        (
            "Epic slow sweeping crane reveal across the floodlit night landing pad of Gagarin framing the sleek angular "
            "white-and-charcoal Constellation explorer corvette Galileo III standing ready on heavy landing struts while "
            "searchlight beams cut through night mist and navigation strobes pulse along armored wings beneath deep stars. "
            "Majestic hangar power-up swell, distant turbine spin-up whine, soaring dramatic sci-fi chord."
        ),
        "clip_09_[074s-084s]_(1m14s)_act3_galileo3_gagarin_pad.mp4 (abordaje nocturno real de la Galileo III en Gagarin).",
        crop=[0.10, 0.10, 0.90, 0.84],
        anchor=[0.50, 0.48],
        erase_boxes=[[0.0, 0.84, 1.0, 1.0]],
        gamma=1.20,
        seed=520210,
        scene_hint="dramatic night Gagarin landing pad floodlit around sleek angular armored Constellation Galileo III corvette",
        ip_char=None,
        ingredients=[],
        narrator_cue_es=(
            "Bajo los focos esperaba la corbeta Galileo III: casco blindado, bodega conectada al transceptor "
            "y motor gravitatorio listo para abrir la frontera hacia el sistema Narion."
        ),
        narrator_cue_en=(
            "Beneath the floodlights stood the Galileo III corvette—armored hull, cargo hold wired into your rig, "
            "and grav drive spooled for our jump into the Narion system."
        ),
        notes_es="Ingredients to Video (nave pura): subir únicamente S20.png. Cierre dramático del Acto II.",
    ),
]


def main() -> None:
    missing = [f"{k}: {p}" for k, p in VIDEOS.items() if not p.is_file()]
    if missing:
        raise FileNotFoundError("Faltan vídeos 4K de Bandicam:\n  " + "\n  ".join(missing))

    keyframes_needed = sum(2 if sh.get("end_source") else 1 for sh in SHOTS)
    payload = {
        "project": "El Secreto de Vasco / Vasco's Secret — Corto Animado 4K (Acto II: La Forja de Kurtz y Zamka)",
        "style_prefix": STYLE_PREFIX,
        "videos": {k: str(v) for k, v in VIDEOS.items()},
        "characters": CHARACTER_INGREDIENTS,
        "shots": SHOTS,
        "summary": {
            "total_characters": len(CHARACTER_INGREDIENTS),
            "total_shots": len(SHOTS),
            "total_keyframes": keyframes_needed,
            "total_flow_takes": len(SHOTS) * 2,
            "total_credits": sum(s["credits"] for s in SHOTS),
            "target_edit_sec": round(sum(s["target_edit_sec"] for s in SHOTS), 1),
        },
    }

    out_json = PROJECT_DIR / "storyboard_corto_vasco_acto2.json"
    out_json.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    print(
        f"[STORYBOARD ACTO II OK] {len(CHARACTER_INGREDIENTS)} ingredientes canon | "
        f"{len(SHOTS)} escenas S11..S20 ({keyframes_needed} keyframes 16:9 | {len(SHOTS)*2} tomas Flow) -> {out_json}"
    )


if __name__ == "__main__":
    main()
