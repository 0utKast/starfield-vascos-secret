# -*- coding: utf-8 -*-
"""
storyboard_corto_vasco_acto1.py — Storyboard Maestro del Acto I (S01..S10, 20 tomas en Google Flow)
para el corto animado 4K «EL SECRETO DE VASCO / VASCO'S SECRET»
(estilo Cowboy Bebop 1998 × Planetes × Moebius/Otomo NASA-punk cel-shading).

Valida 100 % de los vídeos 4K de Bandicam en disco, crea las 6 subcarpetas del proyecto
y genera storyboard_corto_vasco_acto1.json.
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
    "V6": BANDICAM_DIR / "Starfield 2026-12-08 13-54-45-218.mp4",
    "V7": BANDICAM_DIR / "Starfield 2026-12-08 14-15-09-030.mp4",
}

SUBDIRS = (
    "00_CHARACTER_INGREDIENTS",
    "01_KEYFRAMES_16x9",
    "02_QA_SHEETS",
    "03_CLIPS_FLOW",
    "04_AUDIO_MASTER",
    "05_RENDER_4K",
)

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
CAPTAIN_MK1_LOCK = (
    "Use the uploaded white-helmet explorer reference image strictly for the Captain's appearance "
    "(round white Mk I helmet, clear glass visor, dark red-striped armored spacesuit, backpack)."
)
AUDIO_TEXT_GUARD = (
    "No spoken dialogue, no voiceover, no text, no subtitles, no UI or HUD overlays. "
    "Pure atmospheric ambient soundscape only."
)
LIPSYNC_TEXT_GUARD = (
    "Strictly NO burned-in subtitles, NO captions, NO text overlays, NO speech bubbles, NO UI or HUD overlays."
)

CHARACTER_INGREDIENTS: list[dict[str, Any]] = [
    {
        "id": "char_vasco",
        "filename": "char_vasco.png",
        "name": "Vasco (Modelo A · Canon Busto)",
        "source_type": "extract_flow_canon",
        "flow_video": "03_CLIPS_FLOW/Robot_and_pilot_in_lodge_d5cb27fe.mp4",
        "ts": 10.5,
        "crop": [0.51, 0.03, 0.99, 0.98],
        "anchor": [0.50, 0.50],
        "erase_boxes": [],
        "gamma": 1.0,
        "seed": 510101,
        "char_lock": (
            "non-humanoid industrial Model A robot Vasco, dark crimson-red rectangular sensor head, "
            "twin black antennas, single glowing amber eye, wide white boxy chest"
        ),
        "scene_hint": "Veo-native close-up canonical bust of Vasco inside Constellation Lodge",
        "desc": "Referencia principal de rostro/sensor/torso extraída directamente de Robot_and_pilot_in_lodge_d5cb27fe.mp4 (t=10.5s): cabezal rojo carmesí rectangular, doble antena negra, lente ámbar único y torso blanco ancho.",
    },
    {
        "id": "char_vasco_fullbody",
        "filename": "char_vasco_fullbody.png",
        "name": "Vasco (Modelo A · Cuerpo Completo)",
        "source_type": "extract_flow_canon",
        "flow_video": "03_CLIPS_FLOW/Robot_and_pilot_in_lodge_d5cb27fe.mp4",
        "ts": 1.5,
        "crop": [0.51, 0.14, 0.89, 0.98],
        "anchor": [0.50, 0.50],
        "erase_boxes": [],
        "gamma": 1.0,
        "seed": 510107,
        "char_lock": (
            "full-body non-humanoid Model A robot Vasco, dark crimson rectangular head, "
            "wide white boxy chest, tall exposed mechanical legs"
        ),
        "scene_hint": "Veo-native full-body standing proportion reference of Vasco from Lodge scene",
        "desc": "Referencia secundaria de cuerpo entero extraída de Robot_and_pilot_in_lodge_d5cb27fe.mp4 (t=1.5s) para planos amplios de Jemison (S07, S08, S09).",
    },
    {
        "id": "char_captain_mk1",
        "filename": "char_captain_mk1.png",
        "name": "Capitán Outkast (Traje Mk I · Acto I)",
        "source": "V1",
        "ts": 1103.0,
        "crop": [0.24, 0.14, 0.64, 0.80],
        "anchor": [0.42, 0.45],
        "erase_boxes": [[0.0, 0.0, 0.40, 0.22], [0.0, 0.82, 1.0, 1.0]],
        "gamma": 1.14,
        "seed": 510102,
        "char_lock": (
            "space explorer wearing white round Mk I helmet, clear glass visor, "
            "dark red-striped armored spacesuit, Constellation backpack"
        ),
        "scene_hint": "standing heroically beside Frontier landing gear under frosty twilight sky, theatrical anime character sheet",
        "desc": "Piloto pionero en el Acto I: casco espacial blanco redondeado Mk I con visor transparente y traje oscuro con franjas rojas de Constelación.",
    },
    {
        "id": "char_captain_antixeno",
        "filename": "char_captain_antixeno.png",
        "name": "Capitán Outkast (Blindaje UC AntiXeno · Actos II–IV)",
        "source": "V1",
        "ts": 1512.0,
        "crop": [0.20, 0.16, 0.62, 0.77],
        "anchor": [0.36, 0.45],
        "erase_boxes": [],
        "gamma": 1.12,
        "seed": 510103,
        "char_lock": (
            "space explorer wearing crimson tactical helmet, sealed dark visor, "
            "heavy charcoal red-striped UC AntiXeno armor"
        ),
        "scene_hint": "standing heroically on snowy Kurtz moon plains, theatrical sci-fi anime character sheet",
        "desc": "Evolución táctica a partir del Acto II: casco blindado carmesí sellado y armadura pesada carbón con franjas rojas UC AntiXeno.",
    },
    {
        "id": "char_gideon",
        "filename": "char_gideon.png",
        "name": "Gideon Aker (Especialista de Tripulación)",
        "source": "V6",
        "ts": 619.0,
        "crop": [0.35, 0.10, 0.68, 0.74],
        "anchor": [0.50, 0.36],
        "erase_boxes": [[0.0, 0.80, 1.0, 1.0]],
        "gamma": 1.20,
        "seed": 510104,
        "char_lock": (
            "clean-shaven young olive-skinned man, short dark combed hair, "
            "blue-grey utility jacket over brown collar, determined eyes"
        ),
        "scene_hint": "warm illuminated New Atlantis Viewport bar portrait, crisp anime cel shading",
        "desc": "Veterano especialista en armamento y navegación reclutado en The Viewport para comandar la defensa y logística de Andraphon.",
    },
    {
        "id": "char_galileo3",
        "filename": "char_galileo3.png",
        "name": "Corbeta Galileo III",
        "source": "V5",
        "ts": 741.0,
        "crop": [0.14, 0.12, 0.86, 0.86],
        "anchor": [0.50, 0.50],
        "erase_boxes": [[0.0, 0.86, 1.0, 1.0]],
        "gamma": 1.18,
        "seed": 510105,
        "char_lock": (
            "heavy angular white-grey and dark-slate Constellation explorer starship Galileo III, "
            "armored hull thrusters"
        ),
        "scene_hint": "cruising among asteroid boulders in deep orbital space, crisp theatrical space anime sheet",
        "desc": "Corbeta de aprovisionamiento blindada oculta por Walter Stroud en el hangar privado de Gagarin para el salto hacia Narion.",
    },
    {
        "id": "char_raider",
        "filename": "char_raider.png",
        "name": "Asaltante de la Flota Carmesí",
        "source": "V7",
        "ts": 612.0,
        "crop": [0.38, 0.55, 0.56, 0.74],
        "anchor": [0.50, 0.50],
        "erase_boxes": [],
        "strength": 0.46,
        "control": 0.72,
        "gamma": 1.48,
        "seed": 510106,
        "char_lock": (
            "hostile Crimson Fleet space pirate in crimson and black horned tactical helmet, "
            "scavenged armor, laser rifle"
        ),
        "scene_hint": "nocturnal rocky Andraphon moon perimeter laser skirmish, anime cel-shaded character sheet",
        "desc": "Escuadrón pirata de la Flota Carmesí que rastrea el enlace de Helio-3 hasta Andraphon en el clímax del Acto IV.",
    },
]


def _shot(
    shot_id: str,
    act: str,
    title_es: str,
    source: str,
    ts: float,
    flow_mode: str,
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
    seed: int = 520100,
    scene_hint: str = "",
    ip_char: str | None = None,
    end_source: str | None = None,
    end_ts: float | None = None,
    end_crop: list[float] | None = None,
    end_anchor: list[float] | None = None,
    end_erase_boxes: list[list[float]] | None = None,
    end_seed: int | None = None,
    end_scene_hint: str = "",
    end_ip_char: str | None = None,
    ingredients: list[str] | None = None,
    narrator_cue_es: str = "",
    narrator_cue_en: str = "",
    notes_es: str = "",
    lip_sync: bool = False,
    vasco_lock: bool = False,
    captain_mk1_lock: bool = False,
) -> dict[str, Any]:
    guard = LIPSYNC_TEXT_GUARD if lip_sync else AUDIO_TEXT_GUARD
    locks = []
    if vasco_lock:
        locks.append(VASCO_CANON_LOCK)
    if captain_mk1_lock:
        locks.append(CAPTAIN_MK1_LOCK)
    prompt_parts = [STYLE_PREFIX, *locks, motion_prompt, guard]
    return {
        "shot_id": shot_id,
        "batch": 1,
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
        "end_source": end_source,
        "end_ts": round(float(end_ts), 2) if end_ts is not None else None,
        "end_crop": end_crop,
        "end_anchor": end_anchor or [0.50, 0.45],
        "end_erase_boxes": end_erase_boxes if end_erase_boxes is not None else [],
        "end_seed": int(end_seed) if end_seed is not None else int(seed) + 10,
        "end_scene_hint": end_scene_hint,
        "end_ip_char": end_ip_char,
        "flow_mode": flow_mode,
        "duration_gen_sec": 15,
        "target_edit_sec": float(target_sec),
        "versions": 2,
        "credits": 120,
        "ingredients": ingredients or [],
        "gameplay_cue_es": gameplay_cue_es,
        "narrator_cue_es": narrator_cue_es,
        "narrator_cue_en": narrator_cue_en,
        "notes_es": notes_es,
        "lip_sync": lip_sync,
        "prompt": " ".join(p for p in prompt_parts if p),
    }


SHOTS: list[dict[str, Any]] = [
    _shot(
        "S01",
        "Opening · La Logia",
        "La subrutina silenciosa sellada antes de Vectera",
        "V1",
        23.0,
        "Ingredients to Video",
        14.0,
        (
            "Slow atmospheric crane push-in inside the warm mahogany Constellation Lodge hall. "
            "Strictly match Vasco from the uploaded reference sheet (char_vasco: white and crimson bipedal Model A robot, "
            "rectangular optical sensor head glowing softly amber) standing beside the pilot matching char_captain_mk1. "
            "Floating dust motes drift through warm amber window shafts while Vasco turns his optic torso subtly toward camera. "
            "Warm acoustic room tone, subtle servo hum, soft clockwork ambiance."
        ),
        "Plano cinematográfico de apertura (título «EL SECRETO DE VASCO» sobre La Logia).",
        crop=[0.16, 0.12, 0.80, 0.75],
        anchor=[0.50, 0.42],
        erase_boxes=[[0.52, 0.12, 1.0, 0.32], [0.0, 0.78, 1.0, 1.0]],
        gamma=1.24,
        seed=520101,
        scene_hint="warm mahogany Constellation Lodge hall, golden light shafts, dusty starfaring interior",
        ip_char="char_vasco.png",
        ingredients=["char_vasco.png", "char_captain_mk1.png"],
        narrator_cue_es="Semanas antes de partir hacia Vectera, Barrett y Walter Stroud escribieron una subrutina silenciosa en mi núcleo. Debía permanecer dormida hasta que un nuevo piloto trajera el primer Artefacto vivo a La Logia.",
        narrator_cue_en="Weeks before departing for Vectera, Barrett and Walter Stroud sealed a silent subroutine inside my core. It was ordered to remain dormant until a new pilot delivered the first living Artifact to The Lodge.",
        notes_es="Subir S01.png + char_vasco.png + char_captain_mk1.png en Ingredients to Video. Nota: Robot_and_pilot_in_lodge_d5cb27fe.mp4 ya cumple al 100 % el canon visual de Vasco y sirve como toma válida S01a.mp4.",
        vasco_lock=True,
        captain_mk1_lock=True,
    ),
    _shot(
        "S02",
        "Prólogo · La Logia",
        "Despertar del Protocolo Pionero y activación de sensores",
        "V1",
        31.0,
        "Ingredients to Video",
        14.0,
        (
            "Medium theatrical shot inside the historic Constellation library hall. "
            "Vasco's single amber optical lens brightens briefly inside his dark crimson rectangular sensor head as brass gears and servo pistons "
            "shift smoothly; slow subtle push-in around his wide white chest while shadows stretch across oak bookshelves. "
            "Soft crystalline chime, gentle mechanical servo whir, quiet library stillness."
        ),
        "V1 @ 00:25–00:36 (primer contacto y activación de la misión en La Logia).",
        crop=[0.20, 0.12, 0.84, 0.74],
        anchor=[0.50, 0.44],
        erase_boxes=[[0.52, 0.12, 1.0, 0.32], [0.0, 0.78, 1.0, 1.0]],
        gamma=1.24,
        seed=520102,
        scene_hint="Constellation library foyer, warm oak paneling, robot core awakening",
        ip_char="char_vasco.png",
        ingredients=["char_vasco.png"],
        narrator_cue_es="Cuando cruzaste el umbral con el Artefacto, mis protocolos de contingencia despertaron. No bastaba con explorar el vacío: Nueva Atlántida necesitaba una red autónoma imposible de cortar.",
        narrator_cue_en="The moment you crossed the threshold with the Artifact, my contingency routines unlocked. Exploring the void was not enough—Constellation needed an autonomous supply network no blockade could sever.",
        notes_es="Subir S02.png + char_vasco.png. Mantener plano sobrio sin texto para encajar con la locución grave de Vasco.",
        vasco_lock=True,
    ),
    _shot(
        "S03",
        "Prólogo · La Logia",
        "El piloto elegido acepta el Transceptor de Constelación",
        "V1",
        51.0,
        "Ingredients to Video",
        14.0,
        (
            "Medium reverse dialogue framing in Constellation's warm study. "
            "The white-helmeted pioneer standing opposite Vasco gives a calm, resolute nod and shifts weight toward the doorway "
            "as Vasco tilts his crimson-red optical sensor head in acknowledgment. "
            "Natural fabric creak, muted footsteps on oak floorboards, subtle atmospheric hum."
        ),
        "V1 @ 00:40–01:02 (entrega del Transceptor encriptado y coordenadas de Nodo Alfa).",
        crop=[0.20, 0.14, 0.80, 0.75],
        anchor=[0.46, 0.45],
        erase_boxes=[[0.52, 0.12, 1.0, 0.32], [0.0, 0.78, 1.0, 1.0]],
        gamma=1.24,
        seed=520103,
        scene_hint="warm Constellation study doorway briefing between white-helmet pilot and Vasco",
        ip_char="char_captain_mk1.png",
        ingredients=["char_captain_mk1.png", "char_vasco.png"],
        narrator_cue_es="Evalué tu perfil al noventa y nueve coma cuatro por ciento de idoneidad y transferí a tu muñeca el Transceptor de Constelación. Cada capa del archivo se descifraría únicamente sobre el terreno.",
        narrator_cue_en="I assessed your profile at ninety-nine point four percent suitability and uploaded the encrypted Constellation Transceiver. Each archive layer would decrypt only when verified in the field.",
        notes_es="Subir S03.png + char_captain_mk1.png + char_vasco.png en Ingredients to Video.",
        vasco_lock=True,
        captain_mk1_lock=True,
    ),
    _shot(
        "S04",
        "Prólogo · Sótano Técnico",
        "Forja en el banco industrial del sótano de La Logia",
        "V1",
        541.0,
        "Ingredients to Video",
        13.0,
        (
            "Smooth slow dolly-in across The Lodge's cool steel basement engineering workshop; illuminated blue industrial "
            "workbenches and research screens flicker softly while subtle residual welding sparks and dust motes drift across "
            "the metal-grated floor. "
            "Cool ventilation hum, soft metallic bench resonance, faint electric circuit tick."
        ),
        "V1 @ 08:45–09:08 (fabricación real de los primeros Marcos Dinámicos en el sótano).",
        crop=[0.12, 0.08, 0.88, 0.78],
        anchor=[0.50, 0.45],
        erase_boxes=[[0.0, 0.78, 1.0, 1.0]],
        gamma=1.26,
        seed=520114,
        scene_hint="underground steel laboratory with illuminated industrial workbench and research console",
        narrator_cue_es="Antes de despegar, bajamos al subnivel técnico de La Logia para forjar los primeros Marcos Dinámicos: el esqueleto metálico de toda colonia autónoma.",
        narrator_cue_en="Before lifting off, we descended into The Lodge's sub-level to forge our initial Adaptive Frames—the steel backbone of every autonomous outpost.",
        notes_es="Ingredients to Video (keyframe único): subir S04.png. Sin transiciones Start->End; en montaje entra justo después el clip real de Bandicam fabricando los marcos (o Extend si se necesita más duración).",
    ),
    _shot(
        "S05",
        "Prólogo · Despegue",
        "La nave Frontera ruge hacia órbita desde Nueva Atlántida",
        "V5",
        270.0,
        "Ingredients to Video",
        14.0,
        (
            "Epic theatrical space-anime exterior tracking shot of the Constellation Frontier explorer starship ascending "
            "steadily across deep indigo starry space on blazing white-amber thrusters, glowing exhaust plumes expanding "
            "smoothly behind the armored hull. "
            "Deep ignition rumble, roaring main thrusters fading into crisp cosmic hum."
        ),
        "Intro cinemática del salto hacia la primera localización fuera de la ciudad.",
        crop=[0.08, 0.08, 0.92, 0.88],
        anchor=[0.50, 0.48],
        erase_boxes=[],
        gamma=1.24,
        seed=520115,
        scene_hint="Constellation Frontier starship soaring upward with blazing exhaust into dark starfield",
        narrator_cue_es="Cerramos escotillas en la nave Frontera. Capa Uno de la directiva activa: levantar nuestra primera cabeza de puente autónoma en las llanuras salvajes de Jemison.",
        narrator_cue_en="We sealed the Frontier's airlock. Directive Layer One active: establish Constellation's first autonomous foothold on the wild plains of Jemison.",
        notes_es="Ingredients to Video (keyframe único): subir solo S05.png (sin Vasco dentro ni Start->End para mantener la nave 100 % limpia).",
    ),
    _shot(
        "S06",
        "Acto I · Órbita de Jemison",
        "Barrido orbital espectral sobre el horizonte de Jemison",
        "V3",
        850.0,
        "Ingredients to Video",
        13.0,
        (
            "Sweeping Planetes-inspired orbital camera glide over the glowing emerald crescent horizon of Jemison against "
            "pitch-black stars as a delicate luminous cyan spectral scan line sweeps slowly across the sunlit clouds and continents below. "
            "Deep orbital silence, faint telemetry sonar ping, soft planetary hum."
        ),
        "V1 @ 07:35–08:15 (escáner planetario real localizando veta de Plomo en Jemison).",
        crop=[0.06, 0.06, 0.94, 0.92],
        anchor=[0.50, 0.48],
        erase_boxes=[],
        gamma=1.18,
        seed=520106,
        scene_hint="glowing green emerald planet horizon in deep black starry space",
        narrator_cue_es="Desde órbita barrimos el hemisferio con el escáner espectral hasta fijar una veta superficial de Plomo lejos de la jurisdicción portuaria.",
        narrator_cue_en="From orbit we swept the hemisphere with spectral sensors until locking onto a surface Lead vein far beyond New Atlantis port control.",
        notes_es="Ingredients to Video (keyframe único): subir solo S06.png. Cero HUD para enlazar suavemente hacia el escáner real de Bandicam.",
    ),
    _shot(
        "S07",
        "Acto I · Nodo Alfa",
        "La primera piedra: Vasco ante el extractor de Plomo en Jemison",
        "V1",
        428.0,
        "Ingredients to Video",
        15.0,
        (
            "Sunlit wide western-sci-fi anime establishing shot on the dusty temperate plains of Jemison. "
            "Strictly match Vasco from char_vasco (white and crimson bipedal Model A robot) standing watch in the foreground as a "
            "heavy orange industrial mineral extractor hammers steadily beside the docked Frontier starship in the sunlit hills behind. "
            "Gentle wind across dry alien brush swirls dust around Vasco's mechanical feet while the horizon shimmers under heat haze. "
            "Breezy alien wind, rhythmic distant piston thud, soft metallic tick."
        ),
        "V1 @ 06:25–07:05 (plantado de baliza de puesto y primer extractor de Plomo).",
        crop=[0.08, 0.08, 0.90, 0.80],
        anchor=[0.55, 0.44],
        erase_boxes=[[0.22, 0.0, 0.58, 0.24], [0.0, 0.80, 1.0, 1.0]],
        gamma=1.15,
        seed=520107,
        scene_hint="sunlit dusty Jemison plains with Vasco, orange industrial extractor, and docked starship",
        ip_char="char_vasco.png",
        ingredients=["char_vasco.png", "char_vasco_fullbody.png"],
        narrator_cue_es="Una organización interestelar no sobrevive con discursos; sobrevive con energía y extracción. Anclamos la baliza de Constelación y plantamos el primer extractor de Plomo.",
        narrator_cue_en="An interstellar guild does not survive on ideals; it survives on power and extraction. We anchored the Constellation beacon and planted our first Lead extractor.",
        notes_es="Subir S07.png + char_vasco.png + char_vasco_fullbody.png en Ingredients to Video.",
        vasco_lock=True,
    ),
    _shot(
        "S08",
        "Acto I · Ingeniería de Campo",
        "Matriz solar en marcha junto a Vasco en la meseta de Jemison",
        "V1",
        625.0,
        "Ingredients to Video",
        14.0,
        (
            "Sunlit wide NASA-punk industrial shot on Jemison plateau: Vasco stands sentry beside the towering outpost Solar Array "
            "as its panels rotate smoothly toward the sun, power conduits hum alive, and warm frontier dust drifts across the rocky ground. "
            "Rising turbine power-up hum, crisp circuit relay lock, warm alien breeze."
        ),
        "V1 @ 10:20–11:55 (despliegue de matriz solar y enlace real Extractor -> Almacén Sólido).",
        crop=[0.12, 0.10, 0.86, 0.74],
        anchor=[0.50, 0.44],
        erase_boxes=[[0.0, 0.76, 1.0, 1.0]],
        gamma=1.16,
        seed=520118,
        scene_hint="rotating industrial solar array tower beside Vasco on sunlit Jemison hill",
        ip_char="char_vasco.png",
        ingredients=["char_vasco.png", "char_vasco_fullbody.png"],
        narrator_cue_es="Sin energía ni almacenamiento continuo, un extractor colapsa en minutos. Levantamos la matriz solar y conectamos la salida directa al Almacén Sólido.",
        narrator_cue_en="Without steady power and storage, an extractor chokes within minutes. We raised a Solar Array and wired the output straight into Solid Storage.",
        notes_es="Ingredients to Video (keyframe único): subir S08.png + char_vasco.png + char_vasco_fullbody.png. Precede al tutorial visual real de enlace en Bandicam.",
        vasco_lock=True,
    ),
    _shot(
        "S09",
        "Acto I · Nodo Alfa Certificado",
        "Esclusa presurizada sellada y descifrado de la Capa 01",
        "V1",
        874.0,
        "Ingredients to Video",
        14.0,
        (
            "Medium theatrical shot beside the freshly sealed crimson-and-steel outpost airlock door on Jemison. "
            "Strictly match Vasco from char_vasco standing steadily by the pressurized steel bulkhead as warm sunlight catches "
            "weathered paint and an internal amber lamp flickers gently behind the thick viewport window. Subtle camera push-in "
            "while Vasco projects encrypted telemetry tones. "
            "Pressurized airlock seal hiss, quiet generator thrum, crisp encrypted decryption chime."
        ),
        "V1 @ 13:40–14:40 (instalación del hábitat, esclusa, banco de campo y diálogo Capa 01).",
        crop=[0.14, 0.18, 0.84, 0.74],
        anchor=[0.50, 0.44],
        erase_boxes=[[0.60, 0.16, 0.98, 0.31], [0.0, 0.76, 1.0, 1.0]],
        gamma=1.20,
        seed=520109,
        scene_hint="Vasco standing outside crimson steel pressurized outpost airlock on Jemison",
        ip_char="char_vasco.png",
        ingredients=["char_vasco.png", "char_vasco_fullbody.png"],
        narrator_cue_es="Esclusa presurizada, hábitat y banco de trabajo sellados. Nodo Alfa quedaba certificado. En ese instante, mi núcleo desbloqueó la Capa Dos: conectar dos mundos que jamás podrían coexistir en una sola roca.",
        narrator_cue_en="Pressurized airlock, hab, and field workbench sealed. Node Alpha was certified—and my core immediately decrypted Layer Two: linking two worlds across Alpha Centauri.",
        notes_es="Subir S09.png + char_vasco.png + char_vasco_fullbody.png en Ingredients to Video.",
        vasco_lock=True,
    ),
    _shot(
        "S10",
        "Clímax Acto I · Salto a Kurtz",
        "El Capitán ante la frontera helada de Kurtz junto a la Frontera",
        "V1",
        1103.0,
        "Ingredients to Video",
        15.0,
        (
            "Slow cinematic semi-orbital dolly around the white-helmeted Captain standing heroically on the frost-covered airless "
            "moon of Kurtz beside the massive docked Frontier landing gear beneath a jet-black starfield, subtle sunlight rimming "
            "his clear glass visor while cold lunar dust rests motionless at his boots. "
            "Dead silent airless lunar resonance, faint suit oxygen breather, low dramatic sci-fi brass swell."
        ),
        "V1 @ 16:40–19:10 (aterrizaje en Kurtz y primer extractor de Aluminio, puente al Acto II).",
        crop=[0.22, 0.14, 0.90, 0.80],
        anchor=[0.44, 0.46],
        erase_boxes=[[0.0, 0.0, 0.25, 0.42], [0.0, 0.82, 1.0, 1.0]],
        gamma=1.15,
        seed=520120,
        scene_hint="white-helmet explorer standing proudly beside docked Frontier starship on frozen Kurtz moon",
        ip_char="char_captain_mk1.png",
        ingredients=["char_captain_mk1.png"],
        narrator_cue_es="Ninguna luna reúne hierro y aluminio juntos. Nuestro primer salto fuera del mundo habitable nos llevó al vacío helado de Kurtz... antes de que el frío exigiera un blindaje superior.",
        narrator_cue_en="No single moon holds both Iron and Aluminum together. Our first off-world leap landed on the airless frost of Kurtz—just before the frontier demanded heavier armor.",
        notes_es="Ingredients to Video (keyframe único): subir S10.png + char_captain_mk1.png. Si hiciera falta más tiempo en el cierre, usar Extend de Flow sobre esta toma.",
        captain_mk1_lock=True,
    ),
]


def main() -> None:
    missing = [f"{k}: {p}" for k, p in VIDEOS.items() if not p.is_file()]
    if missing:
        raise FileNotFoundError("Faltan vídeos 4K de Bandicam:\n  " + "\n  ".join(missing))

    for sub in SUBDIRS:
        (PROJECT_DIR / sub).mkdir(parents=True, exist_ok=True)

    keyframes_needed = 0
    for sh in SHOTS:
        keyframes_needed += 2 if sh.get("end_source") else 1

    payload = {
        "project": "El Secreto de Vasco / Vasco's Secret — Corto Animado 4K (Acto I)",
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

    out_json = PROJECT_DIR / "storyboard_corto_vasco_acto1.json"
    out_json.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    print(
        f"[STORYBOARD ACTO I OK] {len(CHARACTER_INGREDIENTS)} ingredientes canon | "
        f"{len(SHOTS)} escenas ({keyframes_needed} keyframes 16:9 | {len(SHOTS)*2} tomas Flow) -> {out_json}"
    )


if __name__ == "__main__":
    main()
