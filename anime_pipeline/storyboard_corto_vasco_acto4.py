# -*- coding: utf-8 -*-
"""
storyboard_corto_vasco_acto4.py — Storyboard Maestro del Acto IV (S31..S40, 20 tomas en Google Flow)
«Asedio en Narion y El Legado de Constelación — GRAN FINAL» para el corto animado 4K
«EL SECRETO DE VASCO / VASCO'S SECRET» (estilo Planetes × NASA-punk cel-shading,
100 % Ingredients to Video sin transiciones Start->End).

Valida los vídeos fuente de Bandicam en disco y genera storyboard_corto_vasco_acto4.json.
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
    "V5": BANDICAM_DIR / "Starfield 2026-12-08 13-21-45-510.mp4",
    "V7": BANDICAM_DIR / "Starfield 2026-12-08 14-15-09-030.mp4",
}

STYLE_PREFIX = (
    "High-budget theatrical 1990s hard-sci-fi space anime in the style of Planetes and classic NASA-punk cel animation, "
    "crisp hand-drawn black ink linework, rich cel-shading, subtle 35mm film grain, "
    "dramatic nocturnal lunar combat contrast and golden sunlit epilogue warmth, 24fps fluid anime cinematography."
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

CHARACTER_INGREDIENTS: list[dict[str, Any]] = [
    {
        "id": "char_vasco",
        "filename": "char_vasco.png",
        "name": "Vasco (Modelo A · Canon Busto)",
        "char_lock": (
            "non-humanoid industrial Model A robot Vasco, dark crimson-red rectangular sensor head, "
            "twin black antennas, single glowing amber eye, wide white boxy chest"
        ),
        "desc": "Referencia principal de Vasco (cabezal carmesí rectangular, doble antena, lente ámbar, torso blanco). Subir en S35, S36 y S40.",
    },
    {
        "id": "char_captain_antixeno",
        "filename": "char_captain_antixeno.png",
        "name": "Capitán Outkast (Blindaje UC AntiXeno · Final)",
        "char_lock": (
            "space explorer wearing crimson tactical helmet, sealed dark visor, "
            "heavy charcoal red-striped UC AntiXeno armor"
        ),
        "desc": "Armadura táctica carmesí UC AntiXeno del Capitán. Subir en S31, S32, S33, S34, S35, S36 y S37.",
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
    gamma: float = 1.28,
    strength: float | None = None,
    control: float | None = None,
    seed: int = 520400,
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
        "batch": 4,
        "act": act,
        "title_es": title_es,
        "source": source,
        "ts": round(float(ts), 2),
        "crop": crop,
        "anchor": anchor or [0.50, 0.45],
        "erase_boxes": erase_boxes if erase_boxes is not None else [],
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
        "S31",
        "Acto IV · Emboscada Nocturna en Andraphon",
        "Fuego láser carmesí rompe la noche sobre el perímetro de Andraphon",
        "V7",
        581.0,
        14.0,
        (
            "Intense nocturnal space-anime combat tracking shot across rocky moon Andraphon: the crimson-armored Captain in "
            "UC AntiXeno gear dives toward defensive boulders as crimson pirate laser bolts lance out of the starry dark "
            "while automated outpost turrets swivel into action near floodlit Helium-3 tanks. "
            "Sharp laser rifle cracks, low perimeter alarm pulse, muffled dust crunch under armored boots."
        ),
        "clip_15_[129s-140s]_(2m09s)_climax_crimson_fleet_raid.mp4 (inicio del asalto nocturno de la Flota Carmesí).",
        crop=[0.16, 0.08, 0.88, 0.74],
        anchor=[0.48, 0.46],
        erase_boxes=[[0.36, 0.0, 0.62, 0.14]],
        gamma=1.36,
        seed=520401,
        scene_hint="crimson-armored explorer dodging crimson laser fire in rocky Andraphon night beside illuminated base",
        ip_char="char_captain_antixeno.png",
        ingredients=["char_captain_antixeno.png"],
        narrator_cue_es=(
            "La firma de nuestro enlace intersistema delató la base ante una escuadra de la Flota Carmesí. "
            "Sus ráfagas rojas rasgaron la noche de Andraphon para tomar el núcleo de Helio Tres."
        ),
        narrator_cue_en=(
            "Our inter-system link signature betrayed the outpost to a Crimson Fleet strike patrol. "
            "Red laser bolts tore across the Andraphon night toward our Helium Three core."
        ),
        notes_es="Ingredients to Video: subir S31.png + char_captain_antixeno.png.",
        antixeno_lock=True,
    ),
    _shot(
        "S32",
        "Acto IV · Fuego Cruzado en el Cañón",
        "Rayos de partículas cian y fuego cruzado entre torretas y piratas",
        "V7",
        612.0,
        14.0,
        (
            "Dynamic hand-drawn space-anime battle shot across shadowy basalt boulders: the crimson-armored Captain leans "
            "around dark crater cover firing electric-cyan particle beams as heavy Mark I turrets hammer the flanking pirate "
            "raiders amidst drifting impact sparks and swirling moon dust. "
            "Crackling particle discharges, metallic turret servo bursts, distant crater echoes."
        ),
        "clip_15_[129s-140s]_(2m09s)_climax_crimson_fleet_raid.mp4 (fuego cruzado con torretas y Minibot).",
        crop=[0.12, 0.10, 0.88, 0.78],
        anchor=[0.48, 0.46],
        erase_boxes=[[0.40, 0.42, 0.62, 0.56]],
        gamma=1.38,
        seed=520402,
        scene_hint="crimson-armored explorer firing cyan particle rifle beam across nocturnal lunar canyon firefight",
        ip_char="char_captain_antixeno.png",
        ingredients=["char_captain_antixeno.png"],
        narrator_cue_es=(
            "Las torretas Mark Uno barrieron la cresta con fuego cruzado mientras el Minibot de seguridad flanqueaba "
            "a los asaltantes y el Capitán abría fuego cian desde el cráter."
        ),
        narrator_cue_en=(
            "Mark One turrets swept the ridge with crossfire while the Security Mini Bot flanked the raiders "
            "and the Captain answered with cyan particle fire from the crater."
        ),
        notes_es="Ingredients to Video: subir S32.png + char_captain_antixeno.png.",
        antixeno_lock=True,
    ),
    _shot(
        "S33",
        "Acto IV · Golpe Decisivo ante el Núcleo",
        "Impacto final sobre el líder asaltante ante el depósito de Helio-3",
        "V7",
        639.0,
        14.0,
        (
            "Dramatic theatrical anime climax shot on starlit Andraphon: the crimson-armored Captain fires one decisive "
            "blinding-cyan particle blast across rocky ground as the last Crimson Fleet raider drops just short of the "
            "floodlit Helium-3 sphere while glowing embers fade in the dark sky. "
            "Resonant final particle shot, fading distant thruster rumble, settling lunar silence."
        ),
        "V7 @ 625–642s (impacto decisivo y caída del último asaltante frente al núcleo de Helio-3).",
        crop=[0.10, 0.08, 0.88, 0.78],
        anchor=[0.48, 0.46],
        erase_boxes=[[0.42, 0.40, 0.62, 0.54]],
        gamma=1.36,
        seed=520403,
        scene_hint="crimson-armored explorer firing final cyan beam across dark lunar outpost defending Helium-3 tanks",
        ip_char="char_captain_antixeno.png",
        ingredients=["char_captain_antixeno.png"],
        narrator_cue_es=(
            "Impacto directo sobre su líder de escuadra a treinta metros del extractor. El último pirata cayó "
            "antes de rozar los depósitos, sin una sola baja en nuestra guarnición."
        ),
        narrator_cue_en=(
            "Direct hit on their squad leader thirty meters from the extractor. The last raider fell "
            "short of the tanks with zero casualties across our garrison."
        ),
        notes_es="Ingredients to Video: subir S33.png + char_captain_antixeno.png.",
        antixeno_lock=True,
    ),
    _shot(
        "S34",
        "Acto IV · Silencio Tras el Asedio",
        "El Capitán baja el arma contemplando la base iluminada e intacta",
        "V7",
        643.0,
        14.0,
        (
            "Quiet reflective space-anime aftermath pan on Andraphon: the crimson-armored Captain slowly lowers his rifle "
            "and turns his dark visor toward the undamaged glowing moon base as turret barrels cool beneath crisp milky stars "
            "and thin dust settles softly across dark rock. "
            "Calm vacuum stillness, steady low suit ventilator hum, distant intact beacon pulse."
        ),
        "V7 @ 643–652s (pausa silenciosa tras neutralizar la incursión en Andraphon).",
        crop=[0.16, 0.08, 0.88, 0.78],
        anchor=[0.48, 0.46],
        erase_boxes=[[0.38, 0.42, 0.58, 0.56]],
        gamma=1.34,
        seed=520404,
        scene_hint="crimson-armored explorer lowering weapon looking across quiet undamaged starlit lunar base",
        ip_char="char_captain_antixeno.png",
        ingredients=["char_captain_antixeno.png"],
        narrator_cue_es=(
            "Si un puesto autónomo en los confines de Narion resistía una incursión de la Flota Carmesí sin ayuda "
            "externa... entonces la red entera de Constelación era ya invulnerable."
        ),
        narrator_cue_en=(
            "If an autonomous outpost at the edge of Narion could survive a Crimson Fleet raid unaided... "
            "then Constellation's entire frontier network was truly unbreakable."
        ),
        notes_es="Ingredients to Video: subir S34.png + char_captain_antixeno.png.",
        antixeno_lock=True,
    ),
    _shot(
        "S35",
        "Acto IV · Núcleo Descifrado",
        "Vasco anuncia la amenaza neutralizada y desbloquea el archivo final",
        "V7",
        648.0,
        14.0,
        (
            "Atmospheric theatrical two-shot beneath warm golden floodlights and glowing amber Helium-3 spheres: Vasco "
            "(dark crimson rectangular sensor head, single glowing amber optical eye, wide white boxy chest) tilts calmly "
            "toward the crimson-helmeted Captain standing opposite as decrypted golden telemetry glimmers across his lens. "
            "Warm robotic chime, quiet computer decryption whir, peaceful lunar night ambiance."
        ),
        "V7 @ 653–674s (Vasco confirma el descifrado completo del núcleo en Andraphon).",
        crop=[0.18, 0.06, 0.90, 0.74],
        anchor=[0.50, 0.48],
        erase_boxes=[[0.0, 0.0, 0.30, 0.28]],
        gamma=1.38,
        strength=0.38,
        seed=520425,
        scene_hint="Vasco and crimson-armored Captain standing before glowing golden Helium-3 sphere under starlit sky",
        ip_char="char_vasco.png",
        ingredients=["char_vasco.png", "char_captain_antixeno.png"],
        narrator_cue_es=(
            "Con la amenaza neutralizada, mi núcleo completó la última clave criptográfica. Por fin pude mostrar al "
            "Capitán el archivo oculto que Barrett y Walter Stroud sellaron antes de Vectera."
        ),
        narrator_cue_en=(
            "With the threat neutralized, my core completed the final decryption key. At last I could reveal the hidden "
            "archive Barrett and Walter Stroud had sealed before Vectera."
        ),
        notes_es="Ingredients to Video: subir S35.png + char_vasco.png + char_captain_antixeno.png.",
        vasco_lock=True,
        antixeno_lock=True,
    ),
    _shot(
        "S36",
        "Epílogo · La Confesión de Stroud y Barrett",
        "Transferencia del Protocolo de Vasco III bajo las estrellas de Narion",
        "V7",
        680.0,
        14.0,
        (
            "Intimate nocturnal anime close-medium shot of Vasco standing tall beside glowing yellow Helium-3 storage domes "
            "facing the crimson-helmeted Captain: Vasco's amber optic burns gently as holographic starlight shimmers over his "
            "crimson sensor head, releasing his exclusive core lock in quiet solemnity. "
            "Gentle emotional synth underscore resonance, soft data-transfer chime, tranquil starlight stillness."
        ),
        "clip_16_[140s-150s]_(2m20s)_epilogue_constellation_legacy.mp4 (transferencia del Protocolo III y archivo final).",
        crop=[0.14, 0.04, 0.92, 0.74],
        anchor=[0.50, 0.46],
        erase_boxes=[],
        gamma=1.38,
        strength=0.38,
        seed=520426,
        scene_hint="Vasco standing proud beside illuminated Helium-3 tanks transferring final directive under starlight",
        ip_char="char_vasco.png",
        ingredients=["char_vasco.png", "char_captain_antixeno.png"],
        narrator_cue_es=(
            "No era un simple manual de construcción, sino su protocolo de contingencia por si Constelación caía. "
            "Transferí el Protocolo de Vasco Tres al Capitán y liberé mi bloqueo exclusivo."
        ),
        narrator_cue_en=(
            "It was never just a construction manual—it was their contingency protocol in case Constellation fell. "
            "I transferred Vasco Protocol Three to the Captain and released my exclusive core lock."
        ),
        notes_es="Ingredients to Video: subir S36.png + char_vasco.png + char_captain_antixeno.png.",
        vasco_lock=True,
        antixeno_lock=True,
    ),
    _shot(
        "S37",
        "Epílogo · Los Cuatro Pilares Activos",
        "Fortaleza luminosa de Andraphon operando al cien por cien en Narion",
        "V7",
        715.0,
        14.0,
        (
            "Sweeping cinematic wide crane shot across the thriving illuminated Andraphon outpost beneath deep cosmic stars: "
            "pressurized habitats glow warmly, automated turrets guard high basalt ridges, amber Helium-3 silos pulse steadily "
            "and the crimson-armored Captain watches the four-world network beat as one. "
            "Deep tranquil industrial reactor hum, crisp interstellar relay ping."
        ),
        "V7 @ 705–725s (panorámica nocturna completa de la base fortificada de Andraphon).",
        crop=[0.14, 0.08, 0.88, 0.78],
        anchor=[0.50, 0.46],
        erase_boxes=[],
        gamma=1.34,
        seed=520407,
        scene_hint="wide starlit panorama of thriving illuminated Andraphon fortress, Helium-3 domes, and armored explorer",
        ip_char="char_captain_antixeno.png",
        ingredients=["char_captain_antixeno.png"],
        narrator_cue_es=(
            "Jemison, Kurtz, Zamka y Andraphon laten hoy como un solo corazón autónomo. Con Gideon al frente de la "
            "guarnición, Constelación ya no depende de nadie en los Sistemas Colonizados."
        ),
        narrator_cue_en=(
            "Jemison, Kurtz, Zamka, and Andraphon now pulse as one autonomous heart. With Gideon commanding the "
            "garrison, Constellation answers to no outside supplier across the Settled Systems."
        ),
        notes_es="Ingredients to Video: subir S37.png + char_captain_antixeno.png.",
        antixeno_lock=True,
    ),
    _shot(
        "S38",
        "Epílogo · Patrulla de la Galileo III",
        "La corbeta Galileo III surca la órbita estelar rumbo al horizonte",
        "V5",
        741.0,
        14.0,
        (
            "Heroic Theatrical 1990s space-anime exterior flyby shot of the angular armored corvette Galileo III gliding past "
            "sunlit space rocks against a vast crisp nebula: twin main engines burn steady cobalt-white as navigation lights "
            "sweep across the deep corridor linking Alpha Centauri and Narion. "
            "Smooth resonant deep-space thruster glide, serene interstellar radio ambiance."
        ),
        "V5 @ 735–755s (patrulla orbital de la Galileo III sobre el cinturón de asteroides).",
        crop=[0.06, 0.06, 0.94, 0.92],
        anchor=[0.50, 0.48],
        erase_boxes=[],
        gamma=1.18,
        seed=520408,
        scene_hint="heroic Galileo III armored Constellation corvette gliding past asteroids against deep sunlit nebula",
        ip_char=None,
        ingredients=[],
        narrator_cue_es=(
            "En órbita alta, la Galileo Tres continúa escoltando cada carguero entre sistemas. Como prometió Walter "
            "Stroud: sin importar lo lejos que saltemos, siempre habrá luz al final del puente."
        ),
        narrator_cue_en=(
            "High above, the Galileo Three escorts every freighter between stars. Just as Walter Stroud promised: "
            "no matter how far we grav-jump, our beacon lights the way home."
        ),
        notes_es="Ingredients to Video (nave pura): subir únicamente S38.png.",
    ),
    _shot(
        "S39",
        "Epílogo · Horizonte de los Sistemas Colonizados",
        "Vista serena desde el puente de mando hacia mundos inexplorados",
        "V5",
        698.0,
        14.0,
        (
            "Poetic space-anime forward view from the illuminated cockpit bridge of the Galileo III gliding slowly over a "
            "luminous green-blue frontier planet and sunlit asteroid ring: instrument telemetry glows softly across the wide "
            "canopy as endless uncharted star systems glimmer ahead. "
            "Quiet cockpit telemetry hum, soft nostalgic stellar drift ambiance."
        ),
        "V5 @ 690–710s (vuelo sereno sobre planeta azul-verde desde cabina de mando).",
        crop=[0.06, 0.06, 0.94, 0.90],
        anchor=[0.50, 0.46],
        erase_boxes=[],
        gamma=1.16,
        seed=520409,
        scene_hint="serene Galileo III cockpit view gliding over green-blue planet and sunlit asteroids into uncharted stars",
        ip_char=None,
        ingredients=[],
        narrator_cue_es=(
            "A veces rebobino mi núcleo hasta aquel primer minuto en La Logia, cuando todo parecía teoría sobre papel. "
            "Hoy cada módulo, cada carguero y cada torreta esperan nuestro siguiente salto."
        ),
        narrator_cue_en=(
            "Sometimes I rewind my core back to that very first minute inside The Lodge, when it all seemed like theory on paper. "
            "Today every hab, every freighter, and every turret awaits our next jump."
        ),
        notes_es="Ingredients to Video (puente/horizonte puro): subir únicamente S39.png.",
    ),
    _shot(
        "S40",
        "Gran Final · Buena Travesía, Capitán",
        "Vasco en Nodo Alfa bajo la luz dorada de Jemison despide la crónica",
        "V1",
        645.0,
        15.0,
        (
            "Grand golden-hour theatrical anime finale shot at Node Alpha on Jemison: Vasco (dark crimson rectangular sensor "
            "head, twin black antennas, glowing amber eye, wide white chest) stands proud beside the illuminated outpost "
            "beacon beneath open warm skies and swaying frontier grasses, tilting his head slightly in loyal farewell. "
            "Warm frontier wind rustling grass, soft golden beacon hum, uplifting acoustic closure."
        ),
        "clip_16_[140s-150s]_(2m20s)_epilogue_constellation_legacy.mp4 (cierre dorado en Nodo Alfa con Vasco).",
        crop=[0.39, 0.04, 0.98, 0.78],
        anchor=[0.54, 0.46],
        erase_boxes=[],
        gamma=1.12,
        seed=520420,
        scene_hint="Vasco Model A robot alone beside sunlit Node Alpha outpost beacon under bright golden Jemison sky finale",
        ip_char="char_vasco.png",
        ingredients=["char_vasco.png"],
        narrator_cue_es=(
            "Crónica archivada, Vasco Modelo A. Nodo Alfa, Kurtz, Zamka y Andraphon pertenecen ya al futuro de "
            "Constelación. Buena travesía entre las estrellas, Capitán."
        ),
        narrator_cue_en=(
            "Chronicle archived, Vasco Model A. Node Alpha, Kurtz, Zamka, and Andraphon now belong to Constellation's "
            "future. Safe travels among the stars, Captain."
        ),
        notes_es="Ingredients to Video (Gran Final): subir S40.png + char_vasco.png.",
        vasco_lock=True,
    ),
]


def main() -> None:
    missing = [f"{k}: {p}" for k, p in VIDEOS.items() if not p.is_file()]
    if missing:
        raise FileNotFoundError("Faltan vídeos 4K de Bandicam:\n  " + "\n  ".join(missing))

    keyframes_needed = sum(2 if sh.get("end_source") else 1 for sh in SHOTS)
    payload = {
        "project": "El Secreto de Vasco / Vasco's Secret — Corto Animado 4K (Acto IV: Asedio en Narion y El Legado de Constelación)",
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

    out_json = PROJECT_DIR / "storyboard_corto_vasco_acto4.json"
    out_json.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    print(
        f"[STORYBOARD ACTO IV OK] {len(CHARACTER_INGREDIENTS)} ingredientes canon | "
        f"{len(SHOTS)} escenas S31..S40 ({keyframes_needed} keyframes 16:9 | {len(SHOTS)*2} tomas Flow) -> {out_json}"
    )


if __name__ == "__main__":
    main()
