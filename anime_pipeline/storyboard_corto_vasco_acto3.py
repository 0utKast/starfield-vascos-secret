# -*- coding: utf-8 -*-
"""
storyboard_corto_vasco_acto3.py — Storyboard Maestro del Acto III (S21..S30, 20 tomas en Google Flow)
«La Ruta del Helio-3 · Narion» para el corto animado 4K «EL SECRETO DE VASCO / VASCO'S SECRET»
(estilo Planetes × NASA-punk cel-shading, 100 % Ingredients to Video sin transiciones Start->End).

Valida los vídeos fuente de Bandicam en disco y genera storyboard_corto_vasco_acto3.json.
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
    "V5": BANDICAM_DIR / "Starfield 2026-12-08 13-21-45-510.mp4",
    "V6": BANDICAM_DIR / "Starfield 2026-12-08 13-54-45-218.mp4",
    "V7": BANDICAM_DIR / "Starfield 2026-12-08 14-15-09-030.mp4",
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

GIDEON_CANON_LOCK = (
    "CANONICAL GIDEON AKER LOCK: Use the uploaded portrait reference image strictly for Gideon Aker—a clean-shaven young "
    "olive-skinned man with short combed dark hair and warm determined brown eyes, wearing a structured blue-grey utility "
    "flight jacket over an olive undershirt."
)

AUDIO_TEXT_GUARD = (
    "No spoken dialogue, no voiceover, no text, no subtitles, no UI or HUD overlays. "
    "Pure atmospheric ambient soundscape only."
)

CHARACTER_INGREDIENTS: list[dict[str, Any]] = [
    {
        "id": "char_vasco",
        "filename": "char_vasco.png",
        "name": "Vasco (Modelo A · Canon Busto)",
        "char_lock": (
            "non-humanoid industrial Model A robot Vasco, dark crimson-red rectangular sensor head, "
            "twin black antennas, single glowing amber eye, wide white boxy chest"
        ),
        "desc": "Referencia principal de Vasco (cabezal carmesí rectangular, doble antena, lente ámbar, torso blanco). Subir en S26.",
    },
    {
        "id": "char_captain_antixeno",
        "filename": "char_captain_antixeno.png",
        "name": "Capitán Outkast (Blindaje UC AntiXeno · Actos II–IV)",
        "char_lock": (
            "space explorer wearing crimson tactical helmet, sealed dark visor, "
            "heavy charcoal red-striped UC AntiXeno armor"
        ),
        "desc": "Armadura táctica carmesí UC AntiXeno del Capitán. Subir en S24, S26, S27, S28, S29 y S30.",
    },
    {
        "id": "char_gideon",
        "filename": "char_gideon.png",
        "name": "Gideon Aker (Especialista de Tripulación)",
        "char_lock": (
            "clean-shaven young olive-skinned man, short dark combed hair, "
            "blue-grey utility jacket over brown collar, determined eyes"
        ),
        "desc": "Veterano especialista en armamento y navegación reclutado en The Viewport para comandar Andraphon. Subir en S28.",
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
    seed: int = 520300,
    scene_hint: str = "",
    ip_char: str | None = None,
    ingredients: list[str] | None = None,
    narrator_cue_es: str = "",
    narrator_cue_en: str = "",
    notes_es: str = "",
    vasco_lock: bool = False,
    antixeno_lock: bool = False,
    gideon_lock: bool = False,
) -> dict[str, Any]:
    locks = []
    if vasco_lock:
        locks.append(VASCO_CANON_LOCK)
    if antixeno_lock:
        locks.append(CAPTAIN_ANTIXENO_LOCK)
    if gideon_lock:
        locks.append(GIDEON_CANON_LOCK)
    prompt_parts = [STYLE_PREFIX, *locks, motion_prompt, AUDIO_TEXT_GUARD]
    return {
        "shot_id": shot_id,
        "batch": 3,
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
        "S21",
        "Acto III · Simulacro Orbital (Galileo III)",
        "Cañones de partículas de la Galileo III en combate real entre asteroides",
        "V5",
        543.0,
        14.0,
        (
            "Dynamic cockpit perspective inside the Galileo III corvette as luminous triple golden particle beams flash across "
            "floating asteroid boulders toward an agile enemy pirate fighter banking through deep starry void while cockpit "
            "console gauges glow steadily. "
            "Sharp particle cannon discharges, low cockpit shield hum, subtle hull impact vibration."
        ),
        "clip_10_[084s-094s]_(1m24s)_act3_orbital_combat_drill.mp4 (combate real de prueba con la Galileo III entre asteroides).",
        crop=[0.10, 0.10, 0.90, 0.84],
        anchor=[0.50, 0.46],
        erase_boxes=[],
        gamma=1.18,
        seed=520301,
        scene_hint="Galileo III cockpit framing triple golden particle laser beams firing among floating asteroids in deep space",
        ip_char=None,
        ingredients=[],
        narrator_cue_es=(
            "Antes de abandonar Alfa Centauri, las rutinas tácticas de Stroud exigieron fuego real entre asteroides "
            "para certificar escudos y cañones de partículas de la Galileo Tres."
        ),
        narrator_cue_en=(
            "Before leaving Alpha Centauri, Stroud's tactical routines demanded a live asteroid dogfight to certify "
            "the Galileo Three's shields and particle cannons."
        ),
        notes_es="Ingredients to Video (cabina/combate puro): subir únicamente S21.png.",
    ),
    _shot(
        "S22",
        "Acto III · Salto Gravitatorio a Narion",
        "Destello hiperespacial propulsando la Galileo III hacia la frontera exterior",
        "V5",
        654.0,
        14.0,
        (
            "Epic theatrical space-anime exterior rear shot of the armored Constellation corvette Galileo III igniting its "
            "Grav Drive: brilliant golden-amber and electric-cyan warp energy blooms around heavy rear engines as starlight "
            "stretches dramatically toward the outer Narion system. "
            "Deep resonant Grav Drive charge rumble, shimmering hyperspace fold surge."
        ),
        "V5 @ 10:50–11:10 (salto gravitatorio oficial desde Alfa Centauri hacia el sistema Narion).",
        crop=[0.04, 0.04, 0.96, 0.96],
        anchor=[0.50, 0.50],
        erase_boxes=[],
        gamma=1.14,
        seed=520302,
        scene_hint="brilliant amber and cyan Grav Drive hyperspace burst blooming around Galileo III starship engines",
        ip_char=None,
        ingredients=[],
        narrator_cue_es=(
            "Con la bodega reabastecida de piezas de repuesto, cargamos el motor gravitatorio y saltamos al sistema "
            "Narion: el límite entre las colonias seguras y el espacio sin ley."
        ),
        narrator_cue_en=(
            "With Ship Parts stocked in the hold, we spooled the Grav Drive and jumped to Narion—the boundary between "
            "settled space and lawless frontier."
        ),
        notes_es="Ingredients to Video (nave pura): subir únicamente S22.png.",
    ),
    _shot(
        "S23",
        "Acto III · Órbita de Andraphon",
        "La Galileo III se desliza sobre el cinturón orbital rumbo a Andraphon",
        "V5",
        739.0,
        14.0,
        (
            "Calm atmospheric space-anime exterior pan gliding beneath the heavy armored engines and ventral hull of the "
            "Galileo III corvette as it cruises quietly past drifting asteroids toward the twilight orbit of Andraphon. "
            "Quiet deep-space bridge ambiance, faint telemetry sonar pulse, slow engine hum."
        ),
        "V5 @ 12:25–12:45 (aproximación orbital a Sumati y escaneo de Andraphon para localizar Helio-3).",
        crop=[0.06, 0.04, 0.94, 0.92],
        anchor=[0.50, 0.48],
        erase_boxes=[],
        gamma=1.18,
        seed=520313,
        scene_hint="armored Constellation Galileo III corvette cruising past floating asteroids against starry Narion orbit",
        ip_char=None,
        ingredients=[],
        narrator_cue_es=(
            "En la órbita de Sumati detectamos la luna gris de Andraphon: roca desnuda rica en Helio-3, "
            "el combustible imprescindible para sostener rutas de carga entre estrellas."
        ),
        narrator_cue_en=(
            "Orbiting Sumati we locked onto the stark grey moon of Andraphon—bare rock rich in pure Helium-3, "
            "the fuel every inter-system freighter burns."
        ),
        notes_es="Ingredients to Video (nave en órbita): subir únicamente S23.png.",
    ),
    _shot(
        "S24",
        "Acto III · Frontera Nocturna de Andraphon",
        "El Capitán AntiXeno inspecciona la primera base iluminada en Andraphon",
        "V6",
        243.0,
        14.0,
        (
            "Slow moody tracking shot across rocky moon Andraphon under deep starlight: the crimson-armored Captain in "
            "charcoal UC AntiXeno gear patrols past newly built floodlit cargo towers and glowing amber storage units as "
            "thin lunar shadows stretch across the basalt ridge. "
            "Silent airless lunar stillness, quiet suit breather, distant generator hum."
        ),
        "V6 @ 03:45–04:20 (enlaces iniciales de Helio-3 y logística de radio en Andraphon).",
        crop=[0.16, 0.10, 0.88, 0.78],
        anchor=[0.46, 0.48],
        erase_boxes=[[0.0, 0.78, 1.0, 1.0]],
        gamma=1.35,
        seed=520304,
        scene_hint="crimson-armored explorer beside illuminated Andraphon lunar cargo towers and fuel tanks under deep starlight",
        ip_char="char_captain_antixeno.png",
        ingredients=["char_captain_antixeno.png"],
        narrator_cue_es=(
            "Plantamos la baliza sobre la penumbra helada de Andraphon y conectamos el transceptor con la red comercial "
            "orbital para traer piezas de alta tecnología sin abandonar el puesto."
        ),
        narrator_cue_en=(
            "We anchored the beacon across Andraphon's cold twilight and linked the transceiver to orbital trade, "
            "ordering high-grade components straight from orbit."
        ),
        notes_es="Ingredients to Video: subir S24.png + char_captain_antixeno.png.",
        antixeno_lock=True,
    ),
    _shot(
        "S25",
        "Acto III · Corazón de Helio-3",
        "Esferas de Helio-3 y torres del enlace intersistema latiendo en la noche lunar",
        "V5",
        1351.0,
        14.0,
        (
            "Cinematic wide panning shot over the automated nocturnal outpost valley of Andraphon under a crisp Milky Way "
            "starfield: glowing industrial Helium-3 spheres, floodlit cargo landing pads, and green conduit pipelines hum "
            "quietly across crater ridges. "
            "Steady pressurized fuel pump thrum, soft relay beacon blink, low atmospheric drone."
        ),
        "clip_11_[094s-103s]_(1m34s)_act3_andraphon_he3_link.mp4 (depósito real de Helio-3 y enlace intersistema Alfa Centauri <-> Narion).",
        crop=[0.12, 0.10, 0.88, 0.80],
        anchor=[0.50, 0.46],
        erase_boxes=[[0.0, 0.80, 1.0, 1.0]],
        gamma=1.35,
        seed=520305,
        scene_hint="Andraphon nocturnal lunar valley with glowing Helium-3 spheres and Inter-System Cargo Link towers under stars",
        ip_char=None,
        ingredients=[],
        narrator_cue_es=(
            "Por primera vez el corazón de Helio-3 latió con fuerza propia: Alfa Centauri y Narion quedaban unidos "
            "mediante un puente interestelar autónomo."
        ),
        narrator_cue_en=(
            "For the first time our Helium-3 heart pulsed at full pressure, tying Alpha Centauri and Narion together "
            "across an autonomous star lane."
        ),
        notes_es="Ingredients to Video (infraestructura pura): subir únicamente S25.png.",
    ),
    _shot(
        "S26",
        "Acto III · Demanda de Tripulación",
        "Vasco solicita especialistas humanos bajo la esfera de Helio-3 en Andraphon",
        "V6",
        510.0,
        14.0,
        (
            "Medium theatrical night shot beneath glowing golden Helium-3 storage tanks on Andraphon: Vasco (dark crimson "
            "rectangular sensor head, glowing amber circular eye, white boxy chest) tilts his head calmly toward the "
            "crimson-armored Captain while warning telemetry shimmers softly in the cold dark air. "
            "Soft robotic servo whir, subtle fuel tank resonance, quiet encrypted ping."
        ),
        "V6 @ 08:25–08:50 (Vasco pide reclutar tripulación especialista antes de regresar a Nueva Atlántida).",
        crop=[0.12, 0.10, 0.88, 0.72],
        anchor=[0.48, 0.46],
        erase_boxes=[[0.0, 0.0, 0.30, 0.34], [0.56, 0.20, 0.88, 0.36], [0.0, 0.72, 1.0, 1.0]],
        gamma=1.42,
        seed=520316,
        scene_hint="Vasco standing beside crimson-armored Captain near golden Helium-3 sphere on dark moon ridge",
        ip_char="char_vasco.png",
        ingredients=["char_vasco.png", "char_captain_antixeno.png"],
        narrator_cue_es=(
            "Una estación interestelar no puede sobrevivir solo con circuitos automáticos: advertí al Capitán que "
            "necesitábamos especialistas humanos vigilando Andraphon sobre el terreno."
        ),
        narrator_cue_en=(
            "An outer-system hub cannot survive on circuits alone. I warned the Captain that Andraphon needed seasoned "
            "human specialists stationed on the ground."
        ),
        notes_es="Ingredients to Video: subir S26.png + char_vasco.png + char_captain_antixeno.png.",
        vasco_lock=True,
        antixeno_lock=True,
    ),
    _shot(
        "S27",
        "Acto III · Regreso a Nueva Atlántida",
        "Contraste soleado en el Espaciopuerto de Nueva Atlántida rumbo a The Viewport",
        "V6",
        590.0,
        14.0,
        (
            "Bright sunlit tracking shot following the crimson-armored Captain from behind striding briskly across the "
            "bustling concrete Pad A concourse of New Atlantis Spaceport beneath palm trees, glass concourse arches, and "
            "distant city skyscrapers under crisp blue daylight. "
            "Distant city spaceport hum, brisk armored footsteps on concrete, warm outdoor breeze."
        ),
        "V6 @ 09:45–10:15 (llegada al Espaciopuerto de Nueva Atlántida en busca de especialistas).",
        crop=[0.16, 0.18, 0.88, 0.84],
        anchor=[0.46, 0.48],
        erase_boxes=[[0.0, 0.0, 0.32, 0.38], [0.0, 0.82, 1.0, 1.0]],
        gamma=1.14,
        seed=520317,
        scene_hint="crimson-armored explorer striding across sunny bright New Atlantis Spaceport Pad A toward lounge",
        ip_char="char_captain_antixeno.png",
        ingredients=["char_captain_antixeno.png"],
        narrator_cue_es=(
            "Dejando atrás la oscuridad de Narion, descendimos bajo el sol limpio de Nueva Atlántida en busca de "
            "veteranos dispuestos a firmar destino permanente en la frontera."
        ),
        narrator_cue_en=(
            "Leaving Narion's darkness behind, we touched down under the crisp daylight of New Atlantis to recruit "
            "veterans willing to hold an outer-rim post."
        ),
        notes_es="Ingredients to Video: subir S27.png + char_captain_antixeno.png.",
        antixeno_lock=True,
    ),
    _shot(
        "S28",
        "Acto III · Reclutamiento en The Viewport",
        "Gideon Aker acepta comandar el armamento y la plaza de Andraphon",
        "V6",
        619.0,
        14.0,
        (
            "Warm intimate close-medium anime shot inside New Atlantis Viewport lounge: Gideon Aker (olive-skinned man, "
            "short combed dark hair, blue-grey utility jacket) meets the gaze of the crimson-helmeted Captain beside him "
            "with a calm, resolute nod as warm amber lounge lights shimmer off glass partitions. "
            "Soft lounge murmur, quiet glass clink, subtle atmospheric underscore."
        ),
        "clip_12_[103s-112s]_(1m43s)_act3_viewport_crew_hire.mp4 (contratación real de Gideon Aker en The Viewport).",
        crop=[0.14, 0.06, 0.86, 0.76],
        anchor=[0.50, 0.42],
        erase_boxes=[[0.0, 0.0, 0.32, 0.38], [0.70, 0.0, 1.0, 0.38], [0.0, 0.78, 1.0, 1.0]],
        gamma=1.20,
        seed=520318,
        scene_hint="Gideon Aker speaking calmly with crimson-helmeted Captain inside warm illuminated Viewport bar",
        ip_char="char_gideon.png",
        ingredients=["char_gideon.png", "char_captain_antixeno.png"],
        narrator_cue_es=(
            "En The Viewport encontramos a Gideon Aker, experto en armamento y navegación espacial. Con Gideon al frente "
            "de la guarnición, pusimos proa de regreso hacia Andraphon."
        ),
        narrator_cue_en=(
            "Inside The Viewport we signed Gideon Aker, a seasoned ordnance and navigation specialist. With Gideon "
            "leading our garrison, we charted course back to Andraphon."
        ),
        notes_es="Ingredients to Video: subir S28.png + char_gideon.png + char_captain_antixeno.png.",
        gideon_lock=True,
        antixeno_lock=True,
    ),
    _shot(
        "S29",
        "Acto III · Estación Presurizada (Academia II)",
        "Complejo habitable de cinco módulos sellado sobre las crestas de Andraphon",
        "V7",
        501.0,
        14.0,
        (
            "Slow sweeping nocturnal crane shot on rocky Andraphon ridge: the crimson-armored Captain stands before a newly "
            "sealed multi-module pressurized Constellation outpost station glowing warmly through thick reinforced windows "
            "beneath floodlit fuel silos and crisp starlight. "
            "Pressurized habitat interior thrum, subtle airlock seal resonance, deep lunar night breeze."
        ),
        "clip_13_[112s-121s]_(1m52s)_academy2_rank2_habitat_build.mp4 (levantamiento del hábitat de 5 módulos y rango 2).",
        crop=[0.16, 0.10, 0.88, 0.76],
        anchor=[0.50, 0.45],
        erase_boxes=[[0.0, 0.76, 1.0, 1.0]],
        gamma=1.38,
        seed=520309,
        scene_hint="crimson-armored explorer outside glowing pressurized 5-module Andraphon habitat complex and cargo towers at night",
        ip_char="char_captain_antixeno.png",
        ingredients=["char_captain_antixeno.png"],
        narrator_cue_es=(
            "Sellamos el complejo habitable de cinco módulos y su laboratorio de investigación para certificar el Rango Dos, "
            "desbloqueando por fin las tecnologías de defensa automática."
        ),
        narrator_cue_en=(
            "We sealed a five-module pressurized habitat and research lab to certify Rank Two—unlocking automated "
            "outpost defense engineering just in time."
        ),
        notes_es="Ingredients to Video: subir S29.png + char_captain_antixeno.png.",
        antixeno_lock=True,
    ),
    _shot(
        "S30",
        "Clímax Acto III · Perímetro Armado y Alerta Carmesí",
        "Torretas Mk I y Minibot patrullan la noche cuando estalla la alerta hostil",
        "V7",
        571.0,
        15.0,
        (
            "Tense theatrical night tracking shot across the rocky perimeter of Andraphon: the crimson-armored Captain raises "
            "his rifle beside a patrolling Security Mini Bot and newly deployed automated Mark I turrets as red warning lights "
            "flicker and glowing laser beams slice through the dark horizon. "
            "Rising perimeter alarm chime, turret servo lock whine, tense dramatic sci-fi brass crescendo."
        ),
        "clip_14_[121s-129s]_(2m01s)_act3_turrets_minibot_alert.mp4 (activación de torretas, Minibot y alerta de incursión).",
        crop=[0.14, 0.10, 0.88, 0.78],
        anchor=[0.48, 0.46],
        erase_boxes=[[0.0, 0.78, 1.0, 1.0]],
        gamma=1.38,
        seed=520310,
        scene_hint="crimson-armored defender raising weapon beside automated turrets, Security Mini Bot, and Helium-3 domes at night",
        ip_char="char_captain_antixeno.png",
        ingredients=["char_captain_antixeno.png"],
        narrator_cue_es=(
            "En el instante en que la última torreta Mk I y el Minibot de seguridad calibraron sus miras... "
            "los sensores de largo alcance detectaron firmas hostiles de la Flota Carmesí aproximándose."
        ),
        narrator_cue_en=(
            "The very second our final Mark I Turrets and Security Mini Bot calibrated their sights... "
            "long-range Narion sensors flagged Crimson Fleet strike signatures closing fast."
        ),
        notes_es="Ingredients to Video: subir S30.png + char_captain_antixeno.png. Clímax de enlace directo al Acto IV.",
        antixeno_lock=True,
    ),
]


def main() -> None:
    missing = [f"{k}: {p}" for k, p in VIDEOS.items() if not p.is_file()]
    if missing:
        raise FileNotFoundError("Faltan vídeos 4K de Bandicam:\n  " + "\n  ".join(missing))

    keyframes_needed = sum(2 if sh.get("end_source") else 1 for sh in SHOTS)
    payload = {
        "project": "El Secreto de Vasco / Vasco's Secret — Corto Animado 4K (Acto III: La Ruta del Helio-3 · Narion)",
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

    out_json = PROJECT_DIR / "storyboard_corto_vasco_acto3.json"
    out_json.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    print(
        f"[STORYBOARD ACTO III OK] {len(CHARACTER_INGREDIENTS)} ingredientes canon | "
        f"{len(SHOTS)} escenas S21..S30 ({keyframes_needed} keyframes 16:9 | {len(SHOTS)*2} tomas Flow) -> {out_json}"
    )


if __name__ == "__main__":
    main()
