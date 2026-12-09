# -*- coding: utf-8 -*-
"""
generate_storyboard.py
======================
Generates the complete 36-page bilingual (ES + EN) graphic novel storyboard
for "Vasco's Secret: The Pioneer Protocol / El Secreto de Vasco: El Protocolo Pionero"
narrated in first person by VASCO (Model A), plus:
  - comic_vascos_secret/storyboard_vascos_secret.json
  - comic_vascos_secret/GUION_Y_STORYBOARD_VASCOS_SECRET.md (including Short-Film Bridge)

Every panel defines exact Bandicam source (V1..V7), timestamp, HUD-clean crop,
erase_boxes, char_box, shot_scale, strict chronological character state tags,
and bilingual balloons/Vasco captions.
"""

from __future__ import annotations

import json
import pathlib
import sys

sys.stdout.reconfigure(encoding="utf-8")

COMIC_DIR = pathlib.Path(__file__).resolve().parent
OUT_JSON = COMIC_DIR / "storyboard_vascos_secret.json"
OUT_MD = COMIC_DIR / "GUION_Y_STORYBOARD_VASCOS_SECRET.md"


def _b(
    speaker: str,
    btype: str,
    x: float,
    y: float,
    es: str,
    en: str,
    tail: list[float] | None = None,
    w: float | None = None,
) -> dict:
    item = {"speaker": speaker, "type": btype, "x": x, "y": y, "es": es, "en": en}
    if tail is not None:
        item["tail"] = tail
    if w is not None:
        item["w"] = w
    return item


def _p(
    pid: str,
    src: str,
    ts: float,
    crop: list[float],
    chars: list[str],
    shot_scale: str,
    scene_prompt: str,
    balloons: list[dict],
    *,
    erase_boxes: list[list[float]] | None = None,
    char_box: list[float] | None = None,
    anchor: list[float] | None = None,
    gamma: float = 1.16,
    alt_ts: float | None = None,
    direct_sheet: str | None = None,
    sfx: dict | None = None,
    seed_offset: int = 0,
    strength: float | None = None,
    control: float | None = None,
) -> dict:
    # Auto-clean Starfield bottom subtitle strip unless explicit erase_boxes passed
    eb = erase_boxes if erase_boxes is not None else [[0.0, 0.81, 1.0, 1.0]]
    d = {
        "frame_id": pid,
        "source": src,
        "ts": round(float(ts), 2),
        "crop": crop,
        "erase_boxes": eb,
        "char_box": char_box or [0.22, 0.12, 0.80, 0.90],
        "anchor": anchor or [0.5, 0.36],
        "gamma": gamma,
        "shot_scale": shot_scale,
        "characters": chars,
        "scene_prompt": scene_prompt,
        "balloons": balloons,
        "seed": 72000 + seed_offset,
    }
    if alt_ts is not None:
        d["alt_ts"] = round(float(alt_ts), 2)
    if direct_sheet is not None:
        d["direct_sheet"] = direct_sheet
    if sfx is not None:
        d["sfx"] = sfx
    if strength is not None:
        d["strength"] = float(strength)
    if control is not None:
        d["control"] = float(control)
    return d


def build_pages() -> list[dict]:
    pages: list[dict] = []

    # =========================================================================
    # PAGE 1 — COVER FULL BLEED
    # =========================================================================
    pages.append({
        "id": "p01",
        "layout": "cover_full_bleed",
        "chapter_es": "PORTADA",
        "chapter_en": "COVER",
        "title_es": "EL SECRETO DE VASCO",
        "title_en": "VASCO'S SECRET",
        "subtitle_es": "EL PROTOCOLO PIONERO  ·  NOVELA GRÁFICA COMPLETA",
        "subtitle_en": "THE PIONEER PROTOCOL  ·  COMPLETE GRAPHIC NOVEL",
        "badge_es": "BASADO EN STARFIELD  ·  ES / EN  ·  OPEN PERMISSIONS",
        "badge_en": "STARFIELD STORY EXPANSION  ·  ES / EN  ·  OPEN PERMISSIONS",
        "panels": [
            _p(
                "COV_HERO", "V1", 625.0, [0.28, 0.08, 0.78, 0.73],
                ["vasco:default", "player:lodge_white"], "medium",
                "sunlit outpost beacon sci-fi cover",
                [],
                erase_boxes=[],
                char_box=[0.24, 0.14, 0.82, 0.92],
                gamma=1.18,
                seed_offset=101,
            ),
        ],
    })

    # =========================================================================
    # PAGE 2 — CAST DOSSIER & ROUTE OVERVIEW
    # =========================================================================
    pages.append({
        "id": "p02",
        "layout": "dossier_cast",
        "chapter_es": "DOSSIER",
        "chapter_en": "DOSSIER",
        "header_es": "CONSTELACIÓN  //  EXPEDIENTE CLASIFICADO DEL PROTOCOLO PIONERO",
        "header_en": "CONSTELLATION  //  CLASSIFIED PIONEER PROTOCOL DOSSIER",
        "panels": [
            _p(
                "DOS_VASCO", "V1", 645.0, [0.40, 0.16, 0.72, 0.80],
                ["vasco:default"], "medium", "Constellation robot Vasco dossier portrait",
                [_b("VASCO", "caption", 0.04, 0.78,
                    "VASCO (MODELO A): Custodio de la directiva secreta de Barrett y Walter Stroud. Narrador de la expedición.",
                    "VASCO (MODEL A): Custodian of Barrett & Walter Stroud's encrypted contingency file. Chronicle narrator.",
                    w=0.92)],
                direct_sheet="char_vasco_default.png",
                seed_offset=201,
            ),
            _p(
                "DOS_PLAYER", "V1", 1512.0, [0.32, 0.22, 0.60, 0.88],
                ["player:uc_antixeno"], "medium", "Captain Outkast tactical spacesuit dossier portrait",
                [_b("VASCO", "caption", 0.04, 0.78,
                    "CAPITÁN DE LA FRONTERA: Piloto elegido tras entregar el primer Artefacto en La Logia. Portador del Transceptor.",
                    "CAPTAIN OF THE FRONTIER: Selected upon Artifact delivery at The Lodge to forge the autonomous frontier network.",
                    w=0.92)],
                direct_sheet="char_player_uc_antixeno.png",
                seed_offset=202,
            ),
            _p(
                "DOS_GIDEON", "V6", 619.0, [0.40, 0.12, 0.62, 0.58],
                ["gideon:viewport"], "closeup", "Gideon Aker dossier portrait",
                [_b("GIDEON", "caption", 0.04, 0.78,
                    "GIDEON AKER: Especialista en sistemas y armas reclutado en The Viewport para sostener la frontera de Narion.",
                    "GIDEON AKER: Systems and ordnance specialist recruited at The Viewport to anchor the Narion frontier.",
                    w=0.92)],
                direct_sheet="char_gideon_viewport.png",
                seed_offset=203,
            ),
            _p(
                "DOS_GALILEO", "V5", 741.0, [0.16, 0.14, 0.84, 0.86],
                ["galileo3:corvette"], "wide", "Galileo III Corvette dossier ship sheet",
                [_b("CODEX", "caption", 0.04, 0.78,
                    "CORBETA GALILEO III: Nave de aprovisionamiento blindada oculta por Stroud en Gagarin para el salto interestelar.",
                    "GALILEO III CORVETTE: Armored supply corvette hidden by Stroud on Gagarin for deep-space operations.",
                    w=0.92)],
                direct_sheet="char_galileo3_corvette.png",
                seed_offset=204,
            ),
            _p(
                "DOS_NETWORK", "V5", 739.0, [0.12, 0.16, 0.88, 0.84],
                ["galileo3:corvette"], "wide",
                "Galileo III corvette cruising through asteroid field in deep space orbit",
                [_b("VASCO", "caption_warm", 0.03, 0.08,
                    "RUTA ESTRATÉGICA SELLADA: JEMISON (Nodo Alfa) → KURTZ & ZAMKA (Arterias Industriales) → GAGARIN (Hangar Stroud) → ANDRAPHON (Helio-3).",
                    "SEALED STRATEGIC CORRIDOR: JEMISON (Node Alpha) → KURTZ & ZAMKA (Industrial Arteries) → GAGARIN (Stroud Hangar) → ANDRAPHON (Helium-3).",
                    w=0.94)],
                erase_boxes=[[0.0, 0.88, 1.0, 1.0]],
                gamma=1.18,
                seed_offset=205,
            ),
        ],
    })

    # =========================================================================
    # PROLOGUE — THE SEALED FILE OF VECTERA (PAGES 3–6)
    # =========================================================================
    pages.append({
        "id": "p03",
        "layout": "chapter_opener_3",
        "chapter_es": "PRÓLOGO",
        "chapter_en": "PROLOGUE",
        "chapter_title_es": "EL ARCHIVO SELLADO DE VECTERA",
        "chapter_title_en": "THE SEALED FILE OF VECTERA",
        "panels": [
            _p(
                "P03_A", "V1", 23.0, [0.20, 0.10, 0.82, 0.73],
                ["vasco:default", "player:lodge_white"], "wide",
                "warm mahogany Constellation Lodge hall",
                [_b("VASCO", "caption_warm", 0.03, 0.04,
                    "REGISTRO DE MEMORIA — VASCO: Semanas antes de partir hacia Vectera, Barrett y Walter Stroud escribieron una subrutina silenciosa en mi núcleo.",
                    "MEMORY LOG — VASCO: Weeks before departing for Vectera, Barrett and Walter Stroud wrote a silent subroutine into my core.",
                    w=0.92),
                 _b("VASCO", "caption", 0.03, 0.79,
                    "Tenía orden de permanecer dormida hasta que un nuevo piloto trajera el primer Artefacto vivo a La Logia.",
                    "It was ordered to stay dormant until a new pilot delivered the first living Artifact safely to The Lodge.",
                    w=0.92)],
                erase_boxes=[[0.56, 0.14, 0.78, 0.24]],
                char_box=[0.35, 0.16, 0.88, 0.90],
                gamma=1.24,
                seed_offset=301,
            ),
            _p(
                "P03_B", "V1", 31.0, [0.34, 0.12, 0.78, 0.73],
                ["vasco:default", "player:lodge_white"], "medium",
                "warm Constellation Lodge foyer briefing",
                [_b("VASCO", "speech", 0.06, 0.06,
                    "CAPITÁN. SU ENTREGA DEL ARTEFACTO ACABA DE DESBLOQUEAR EL PROTOCOLO PIONERO.",
                    "CAPTAIN. YOUR ARTIFACT DELIVERY JUST UNLOCKED THE PIONEER PROTOCOL.",
                    tail=[0.56, 0.42], w=0.84)],
                erase_boxes=[[0.56, 0.14, 0.78, 0.24]],
                char_box=[0.46, 0.20, 0.90, 0.92],
                gamma=1.24,
                seed_offset=302,
            ),
            _p(
                "P03_C", "V1", 36.0, [0.28, 0.12, 0.76, 0.73],
                ["vasco:default", "player:lodge_white"], "medium",
                "warm historic Constellation library hall",
                [_b("PLAYER", "speech", 0.06, 0.06,
                    "¿UNA DIRECTIVA DE BARRETT Y STROUD? ¿QUÉ ES EXACTAMENTE?",
                    "A DIRECTIVE FROM BARRETT AND STROUD? WHAT EXACTLY IS IT?",
                    tail=[0.14, 0.49], w=0.82)],
                erase_boxes=[[0.56, 0.14, 0.98, 0.28]],
                char_box=[0.30, 0.16, 0.85, 0.90],
                gamma=1.24,
                seed_offset=303,
            ),
        ],
    })

    pages.append({
        "id": "p04",
        "layout": "dialogue_4_story",
        "panels": [
            _p(
                "P04_A", "V1", 41.0, [0.34, 0.12, 0.78, 0.78],
                ["vasco:default", "player:lodge_white"], "wide",
                "Vasco standing beside explorer in warm Constellation Lodge hallway",
                [_b("VASCO", "speech", 0.04, 0.06,
                    "UNA RED AUTÓNOMA DE PRODUCCIÓN Y COMERCIO POR SI NUEVA ATLÁNTIDA QUEDA AISLADA.",
                    "AN AUTONOMOUS PRODUCTION AND TRADE GRID IN CASE NEW ATLANTIS IS EVER CUT OFF.",
                    tail=[0.28, 0.44], w=0.88)],
                erase_boxes=[[0.56, 0.16, 0.78, 0.28], [0.0, 0.78, 1.0, 1.0]],
                gamma=1.24,
                seed_offset=401,
            ),
            _p(
                "P04_B", "V1", 49.0, [0.36, 0.12, 0.74, 0.78],
                ["vasco:default"], "medium",
                "Vasco projecting calm glowing optical sensor in mahogany Lodge hall",
                [_b("VASCO", "caption", 0.05, 0.05,
                    "Evalué el perfil del Capitán al 99,4 % de idoneidad. Necesitaba una mente capaz de levantar industria bajo fuego real.",
                    "I assessed the Captain at 99.4% suitability. We needed a pilot capable of building industry under real fire.",
                    w=0.90)],
                erase_boxes=[[0.56, 0.16, 0.78, 0.28], [0.0, 0.78, 1.0, 1.0]],
                char_box=[0.36, 0.18, 0.86, 0.92],
                gamma=1.25,
                seed_offset=402,
            ),
            _p(
                "P04_C", "V1", 51.0, [0.28, 0.10, 0.68, 0.80],
                ["vasco:default", "player:lodge_white"], "medium",
                "white-helmeted Frontier captain beside Vasco turning toward door in Lodge study",
                [_b("PLAYER", "speech", 0.06, 0.08,
                    "NO SUENA MAL, VASCO. DAME LAS COORDENADAS Y EMPEZAMOS.",
                    "SOUNDS LIKE A MISSION, VASCO. SEND THE COORDINATES.",
                    tail=[0.34, 0.48], w=0.84)],
                erase_boxes=[[0.56, 0.16, 0.78, 0.28], [0.0, 0.78, 1.0, 1.0]],
                char_box=[0.36, 0.16, 0.86, 0.90],
                gamma=1.24,
                seed_offset=403,
            ),
            _p(
                "P04_D", "V1", 56.0, [0.26, 0.21, 0.82, 0.73],
                ["vasco:default", "player:lodge_white"], "wide",
                "Constellation Lodge foyer encrypted transceiver briefing",
                [_b("VASCO", "speech", 0.04, 0.06,
                    "TRANSCEPTOR DE CONSTELACIÓN ENTREGADO. CADA CAPA SE DESCIFRARÁ SOLO CUANDO MIS SENSORES VERIFIQUEN CADA BASE EN EL CAMPO.",
                    "CONSTELLATION TRANSCEIVER UPLOADED. EACH ARCHIVE LAYER WILL DECRYPT ONLY WHEN MY SENSORS VERIFY EACH OUTPOST IN THE FIELD.",
                    tail=[0.48, 0.40], w=0.92)],
                erase_boxes=[],
                gamma=1.24,
                seed_offset=404,
            ),
        ],
    })

    pages.append({
        "id": "p05",
        "layout": "asymmetric_4_hero_left",
        "panels": [
            _p(
                "P05_A", "V1", 513.0, [0.24, 0.08, 0.68, 0.82],
                [], "medium",
                "heavy steel Constellation Lodge basement vault doorway",
                [_b("VASCO", "caption", 0.05, 0.04,
                    "Antes de abandonar la ciudad, conduje al Capitán al sótano técnico de La Logia.",
                    "Before leaving the city, I guided the Captain down into The Lodge's technical sub-level.",
                    w=0.90)],
                erase_boxes=[[0.52, 0.14, 0.90, 0.30], [0.0, 0.80, 1.0, 1.0]],
                gamma=1.26,
                seed_offset=501,
            ),
            _p(
                "P05_B", "V1", 541.0, [0.22, 0.08, 0.88, 0.80],
                [], "medium",
                "Lodge basement laboratory with industrial workbench and research terminal",
                [_b("VASCO", "speech", 0.06, 0.06,
                    "AQUÍ FORJAREMOS LOS PRIMEROS MARCOS DINÁMICOS ANTES DE PISAR JEMISON.",
                    "THIS BENCH WILL FORGE OUR FIRST ADAPTIVE FRAMES BEFORE TOUCHDOWN.",
                    w=0.88)],
                erase_boxes=[[0.0, 0.78, 1.0, 1.0]],
                gamma=1.26,
                seed_offset=502,
            ),
            _p(
                "P05_C", "V1", 920.0, [0.26, 0.10, 0.84, 0.78],
                ["vasco:default", "player:lodge_white"], "medium",
                "Vasco standing inside red-lit Frontier cockpit airlock before departure",
                [_b("VASCO", "caption_warm", 0.06, 0.06,
                    "Con los planos iniciales en memoria, cerramos escotillas en la nave Frontera.",
                    "With initial schematics compiled, we sealed the Frontier's main airlock.",
                    w=0.88)],
                erase_boxes=[[0.52, 0.16, 0.92, 0.30], [0.0, 0.78, 1.0, 1.0]],
                char_box=[0.24, 0.08, 0.90, 0.94],
                gamma=1.28,
                seed_offset=503,
            ),
            _p(
                "P05_D", "V5", 270.0, [0.16, 0.14, 0.84, 0.84],
                [], "wide",
                "Constellation Frontier-class starship ascending with blazing main thrusters into starry void",
                [_b("VASCO", "caption", 0.03, 0.08,
                    "CAPA 01 ACTIVA: Establecer la primera cabeza de puente autónoma en las llanuras salvajes de Jemison.",
                    "LAYER 01 ACTIVE: Establish Constellation's first autonomous foothold across the wild plains of Jemison.",
                    w=0.92)],
                erase_boxes=[],
                gamma=1.20,
                sfx={"text": "ROOOAAAR!", "x": 0.62, "y": 0.68, "color": "#f5b841"},
                seed_offset=504,
            ),
        ],
    })

    pages.append({
        "id": "p06",
        "layout": "cinema_widescreen_3",
        "panels": [
            _p(
                "P06_A", "V1", 456.0, [0.30, 0.10, 0.82, 0.84],
                [], "wide",
                "holographic blue-green Jemison globe from orbit showing mineral survey markers",
                [_b("VASCO", "caption", 0.03, 0.05,
                    "En órbita de Jemison ejecutamos el escáner espectral. Buscábamos vetas superficiales de Plomo.",
                    "In Jemison orbit we triggered spectral telemetry, hunting surface Lead veins across the continents.",
                    w=0.90)],
                erase_boxes=[[0.0, 0.88, 1.0, 1.0]],
                gamma=1.18,
                seed_offset=601,
            ),
            _p(
                "P06_B", "V1", 485.0, [0.32, 0.12, 0.84, 0.84],
                [], "wide",
                "orbital target lock glowing amber over temperate Jemison coastline",
                [_b("CODEX", "holo", 0.04, 0.06,
                    "OBJETIVO LOCALIZADO: VETA DE PLOMO (Pb)  ·  MESETA TEMPLADA  ·  APTA PARA BALIZA.",
                    "TARGET ACQUIRED: LEAD (Pb) VEIN  ·  TEMPERATE PLATEAU  ·  BEACON GRADE.",
                    w=0.78)],
                erase_boxes=[[0.0, 0.88, 1.0, 1.0]],
                gamma=1.18,
                seed_offset=602,
            ),
            _p(
                "P06_C", "V1", 507.0, [0.16, 0.10, 0.86, 0.84],
                [], "wide",
                "Constellation Lodge upper balcony overlooking stained-glass emblem hall",
                [_b("PLAYER", "thought", 0.06, 0.10,
                    "Ahí abajo empieza el plan secreto de Barrett...",
                    "Down there begins whatever Barrett and Stroud hid in your core...",
                    tail=[0.16, 0.52], w=0.58)],
                erase_boxes=[[0.42, 0.14, 0.78, 0.28], [0.0, 0.82, 1.0, 1.0]],
                gamma=1.30,
                seed_offset=603,
            ),
        ],
    })

    # =========================================================================
    # CHAPTER I — NODE ALPHA: FIRST STONE ON JEMISON (PAGES 7–11)
    # =========================================================================
    pages.append({
        "id": "p07",
        "layout": "chapter_opener_3",
        "chapter_es": "CAPÍTULO I",
        "chapter_en": "CHAPTER I",
        "chapter_title_es": "NODO ALFA: LA PRIMERA PIEDRA",
        "chapter_title_en": "NODE ALPHA: FIRST STONE",
        "panels": [
            _p(
                "P07_A", "V1", 428.0, [0.18, 0.08, 0.86, 0.82],
                ["vasco:default"], "wide",
                "sunlit Jemison plains with Vasco beside industrial orange extractor and docked Frontier ship",
                [_b("VASCO", "caption_warm", 0.03, 0.04,
                    "CAPÍTULO I — NODO ALFA (JEMISON): Una civilización interestelar no sobrevive con promesas; sobrevive con energía y extracción.",
                    "CHAPTER I — NODE ALPHA (JEMISON): An interstellar guild does not survive on ideals; it survives on power and extraction.",
                    w=0.92)],
                erase_boxes=[[0.24, 0.0, 0.56, 0.24], [0.0, 0.80, 1.0, 1.0]],
                char_box=[0.46, 0.16, 0.90, 0.94],
                gamma=1.15,
                seed_offset=701,
            ),
            _p(
                "P07_B", "V1", 392.0, [0.24, 0.02, 0.72, 0.78],
                [], "medium",
                "heavy industrial orange mineral extractor anchored onto concrete base on Jemison",
                [_b("VASCO", "caption", 0.05, 0.05,
                    "Primero anclamos la baliza de Constelación y levantamos el extractor de plomo sobre la veta.",
                    "First we anchored the Constellation beacon and deployed the Lead extractor directly over the vein.",
                    w=0.90)],
                erase_boxes=[[0.0, 0.0, 0.25, 0.46], [0.70, 0.0, 1.0, 0.68], [0.0, 0.78, 1.0, 1.0]],
                gamma=1.18,
                strength=0.33,
                control=0.83,
                sfx={"text": "CLANK!", "x": 0.62, "y": 0.72, "color": "#28e3ff"},
                seed_offset=702,
            ),
            _p(
                "P07_C", "V1", 625.0, [0.26, 0.10, 0.78, 0.73],
                ["vasco:default", "player:lodge_white"], "medium",
                "rotating solar tower sunlit Jemison plains",
                [_b("VASCO", "speech", 0.06, 0.05,
                    "MATRIZ SOLAR CONECTADA. EL FLUJO ELÉCTRICO ESTÁ ACTIVO.",
                    "SOLAR ARRAY ONLINE. EXTRACTION POWER STABILIZED.",
                    tail=[0.72, 0.43], w=0.84)],
                erase_boxes=[],
                gamma=1.15,
                seed_offset=703,
            ),
        ],
    })

    pages.append({
        "id": "p08",
        "layout": "grid_4_classic",
        "panels": [
            _p(
                "P08_A", "V1", 400.0, [0.16, 0.06, 0.72, 0.78],
                [], "medium",
                "close angle on industrial orange mineral extractor pistons hammering ground",
                [_b("VASCO", "caption", 0.05, 0.04,
                    "El extractor trabaja día y noche, pero su tolva interna se llena en minutos...",
                    "The extractor runs day and night, yet its internal hopper chokes within minutes...",
                    w=0.90)],
                erase_boxes=[[0.0, 0.0, 0.26, 0.42], [0.0, 0.82, 1.0, 1.0]],
                gamma=1.14,
                seed_offset=801,
            ),
            _p(
                "P08_B", "V1", 645.0, [0.36, 0.12, 0.76, 0.80],
                ["vasco:default"], "medium",
                "Vasco robot standing alert across dusty sunlit alien horizon",
                [_b("VASCO", "speech", 0.06, 0.05,
                    "SIN ALMACÉN SÓLIDO CONECTADO, LA LÍNEA SE DETIENE.",
                    "WITHOUT SOLID STORAGE LINKED, PRODUCTION HALTS.",
                    tail=[0.62, 0.38], w=0.86)],
                erase_boxes=[[0.0, 0.78, 1.0, 1.0]],
                char_box=[0.30, 0.14, 0.82, 0.90],
                gamma=1.15,
                seed_offset=802,
            ),
            _p(
                "P08_C", "V1", 682.0, [0.22, 0.10, 0.72, 0.70],
                [], "medium",
                "industrial red extractor wired into heavy steel storage container",
                [_b("CODEX", "holo", 0.06, 0.06,
                    "ENLACE DE SALIDA: EXTRACTOR → ALMACÉN SÓLIDO.",
                    "OUTPUT LINK: EXTRACTOR → SOLID STORAGE.",
                    w=0.86)],
                erase_boxes=[[0.24, 0.0, 0.62, 0.34]],
                gamma=1.14,
                sfx={"text": "LINK!", "x": 0.68, "y": 0.72, "color": "#38d989"},
                seed_offset=803,
            ),
            _p(
                "P08_D", "V1", 710.0, [0.24, 0.21, 0.76, 0.72],
                ["vasco:default", "player:lodge_white"], "medium",
                "Vasco standing beside automated Jemison outpost across dusty horizon",
                [_b("VASCO", "speech", 0.06, 0.05,
                    "FLUJO CONTINUO CONFIRMADO. AHORA LEVANTE UN HÁBITAT Y UN BANCO EN EL LUGAR.",
                    "CONTINUOUS FLOW VERIFIED. NOW SEAL A HABITAT AND FIELD WORKBENCH.",
                    tail=[0.50, 0.38], w=0.88)],
                erase_boxes=[],
                char_box=[0.20, 0.12, 0.86, 0.92],
                gamma=1.16,
                seed_offset=804,
            ),
        ],
    })

    pages.append({
        "id": "p09",
        "layout": "dialogue_4_story",
        "panels": [
            _p(
                "P09_A", "V1", 828.0, [0.16, 0.10, 0.84, 0.82],
                [], "wide",
                "sealed outpost steel airlock door opening onto sunlit Jemison hills",
                [_b("VASCO", "caption", 0.03, 0.05,
                    "Esclusa presurizada, módulo habitacional y banco de trabajo industrial instalados sobre la llanura. Nodo Alfa ya no depende de la ciudad.",
                    "Pressurized airlock, hab module, and industrial workbench online. Node Alpha no longer relies on New Atlantis.",
                    w=0.92)],
                erase_boxes=[[0.0, 0.82, 1.0, 1.0]],
                gamma=1.22,
                seed_offset=901,
            ),
            _p(
                "P09_B", "V1", 874.0, [0.24, 0.20, 0.78, 0.73],
                ["vasco:default", "player:lodge_white"], "medium",
                "steel outpost airlock exterior dialogue with Vasco",
                [_b("VASCO", "speech", 0.06, 0.05,
                    "NODO ALFA CERTIFICADO. CAPA 01 DESCIFRADA.",
                    "NODE ALPHA CERTIFIED. LAYER 01 DECRYPTED.",
                    tail=[0.52, 0.40], w=0.84)],
                erase_boxes=[[0.74, 0.14, 1.0, 0.28]],
                char_box=[0.22, 0.12, 0.86, 0.92],
                gamma=1.20,
                seed_offset=902,
            ),
            _p(
                "P09_C", "V1", 878.0, [0.26, 0.20, 0.76, 0.73],
                ["vasco:default", "player:lodge_white"], "medium",
                "Vasco standing in steel airlock transmitting new coordinates",
                [_b("PLAYER", "speech", 0.06, 0.06,
                    "¿Y QUÉ REVELA EL SIGUIENTE ARCHIVO DE BARRETT?",
                    "AND WHAT DOES BARRETT'S NEXT FILE UNLOCK?",
                    w=0.84)],
                erase_boxes=[[0.74, 0.14, 1.0, 0.28]],
                char_box=[0.22, 0.12, 0.86, 0.92],
                gamma=1.20,
                seed_offset=903,
            ),
            _p(
                "P09_D", "V1", 920.0, [0.20, 0.20, 0.84, 0.73],
                ["vasco:default", "player:lodge_white"], "wide",
                "crimson-lit Frontier boarding airlock interior",
                [_b("VASCO", "speech", 0.04, 0.06,
                    "CAPA 02: LA LÍNEA DE SUMINISTRO. NINGUNA LUNA REÚNE HIERRO Y ALUMINIO JUNTOS. DEBEMOS CONECTAR DOS MUNDOS EN ALFA CENTAURI.",
                    "LAYER 02: THE SUPPLY LINE. NO SINGLE MOON HOLDS BOTH IRON AND ALUMINUM. WE MUST LINK TWO WORLDS IN ALPHA CENTAURI.",
                    tail=[0.54, 0.40], w=0.92)],
                erase_boxes=[],
                gamma=1.28,
                seed_offset=904,
            ),
        ],
    })

    pages.append({
        "id": "p10",
        "layout": "asymmetric_4_hero_right",
        "panels": [
            _p(
                "P10_A", "V1", 966.0, [0.24, 0.12, 0.78, 0.84],
                [], "wide",
                "lunar approach telemetry reticle targeting frozen craters of moon Kurtz",
                [_b("VASCO", "caption", 0.03, 0.05,
                    "DESTINO UNO DE LA LÍNEA: KURTZ. Luna sin atmósfera rica en aluminio puro.",
                    "LINE LEG ONE: KURTZ. Airless frozen moon rich in pure Aluminum deposits.",
                    w=0.92)],
                erase_boxes=[[0.0, 0.80, 1.0, 1.0]],
                gamma=1.18,
                seed_offset=1001,
            ),
            _p(
                "P10_B", "V1", 1011.0, [0.16, 0.18, 0.84, 0.74],
                [], "medium",
                "Frontier cockpit windshield gazing onto stark silver mountains and craters of Kurtz",
                [_b("CODEX", "holo", 0.06, 0.06,
                    "ATERRIZAJE CONFIRMADO: KURTZ  ·  GRAVEDAD 0.12 G.",
                    "TOUCHDOWN CONFIRMED: KURTZ  ·  LOW GRAVITY 0.12 G.",
                    w=0.86)],
                erase_boxes=[[0.0, 0.0, 0.34, 0.24]],
                gamma=1.18,
                seed_offset=1002,
            ),
            _p(
                "P10_C", "V1", 1057.0, [0.16, 0.10, 0.82, 0.84],
                [], "medium",
                "rocky icy crater horizon on frozen moon Kurtz under black starry sky",
                [_b("VASCO", "caption_warm", 0.05, 0.05,
                    "Bajo el vacío helado, cada gramo de aluminio alimentaría el corazón industrial de todo el sector.",
                    "Across the airless frost, every ton of Aluminum would feed the sector's industrial spine.",
                    w=0.88)],
                erase_boxes=[[0.56, 0.0, 0.84, 0.16], [0.0, 0.82, 1.0, 1.0]],
                gamma=1.14,
                seed_offset=1003,
            ),
            _p(
                "P10_D", "V1", 1103.0, [0.22, 0.08, 0.64, 0.86],
                ["player:lodge_white"], "medium",
                "astronaut in white helmet standing beside massive Frontier landing gear on frozen Kurtz",
                [_b("PLAYER", "speech", 0.06, 0.06,
                    "BIEN, VASCO. EMPECEMOS CON LA MINERÍA EN KURTZ.",
                    "ALRIGHT, VASCO. LET'S WIRE UP KURTZ ALUMINUM.",
                    tail=[0.24, 0.50], w=0.84)],
                erase_boxes=[[0.0, 0.0, 0.40, 0.22], [0.0, 0.82, 1.0, 1.0]],
                char_box=[0.18, 0.12, 0.72, 0.94],
                gamma=1.14,
                seed_offset=1004,
            ),
        ],
    })

    pages.append({
        "id": "p11",
        "layout": "cinema_widescreen_3",
        "panels": [
            _p(
                "P11_A", "V1", 1149.0, [0.24, 0.10, 0.82, 0.80],
                ["player:lodge_white"], "wide",
                "pioneer standing in white helmet inspecting towering red extractor on icy Kurtz",
                [_b("VASCO", "caption", 0.03, 0.05,
                    "El extractor de aluminio muerde la corteza lunar. Primera pieza de la cadena.",
                    "The Aluminum extractor bites into lunar bedrock. Link one of our off-world chain.",
                    w=0.90)],
                erase_boxes=[[0.0, 0.82, 1.0, 1.0]],
                char_box=[0.24, 0.16, 0.56, 0.90],
                gamma=1.14,
                seed_offset=1101,
            ),
            _p(
                "P11_B", "V1", 1195.0, [0.28, 0.10, 0.82, 0.84],
                [], "wide",
                "Alpha Centauri star map scanning planetary orbit link from Kurtz toward Zamka",
                [_b("CODEX", "holo", 0.04, 0.06,
                    "TRAZADO DE RUTA: KURTZ (ALUMINIO)  ⇄  ZAMKA (HIERRO + FABRICADOR).",
                    "CORRIDOR LOCK: KURTZ (ALUMINUM)  ⇄  ZAMKA (IRON + FABRICATOR).",
                    w=0.84)],
                erase_boxes=[[0.0, 0.88, 1.0, 1.0]],
                gamma=1.18,
                seed_offset=1102,
            ),
            _p(
                "P11_C", "V1", 1144.0, [0.24, 0.12, 0.84, 0.82],
                ["player:lodge_white"], "medium",
                "white-helmeted pioneer standing before red Aluminum extractor on frozen Kurtz plains",
                [_b("VASCO", "radio", 0.06, 0.05,
                    "EXCELENTE. AHORA NECESITARÁ EQUIPO TÁCTICO DE FRONTERA PARA LAS SIGUIENTES LUNAS.",
                    "EXCELLENT. NOW EQUIP FRONTIER ARMOR FOR LONG-RANGE OUTPOST DEPLOYMENT.",
                    w=0.88)],
                erase_boxes=[[0.0, 0.82, 1.0, 1.0]],
                char_box=[0.02, 0.24, 0.42, 0.94],
                gamma=1.15,
                seed_offset=1103,
            ),
        ],
    })

    # =========================================================================
    # CHAPTER II — ALPHA CENTAURI ARTERIES + SUIT UPGRADE (PAGES 12–19)
    # =========================================================================
    pages.append({
        "id": "p12",
        "layout": "chapter_opener_3",
        "chapter_es": "CAPÍTULO II",
        "chapter_en": "CHAPTER II",
        "chapter_title_es": "LAS ARTERIAS DE ALFA CENTAURI",
        "chapter_title_en": "ARTERIES OF ALPHA CENTAURI",
        "panels": [
            _p(
                "P12_A", "V1", 1498.0, [0.06, 0.16, 0.62, 0.84],
                ["player:uc_antixeno"], "medium",
                "crimson-helmeted Captain in heavy charcoal UC AntiXeno armor beside aluminum container on snowy moon",
                [_b("VASCO", "caption_warm", 0.03, 0.04,
                    "CAPÍTULO II — ESCUDO TÁCTICO: Antes de enlazar Kurtz y Zamka, el Capitán sustituyó su casco ligero por blindaje táctico carmesí UC AntiXeno.",
                    "CHAPTER II — TACTICAL UPGRADE: Before linking Kurtz and Zamka, the Captain traded his light Mk I rig for armored crimson UC AntiXeno plating.",
                    w=0.92)],
                erase_boxes=[[0.0, 0.74, 0.22, 1.0], [0.0, 0.84, 1.0, 1.0]],
                char_box=[0.04, 0.20, 0.56, 0.94],
                gamma=1.14,
                seed_offset=1201,
            ),
            _p(
                "P12_B", "V1", 1512.0, [0.32, 0.22, 0.60, 0.88],
                ["player:uc_antixeno"], "closeup",
                "crimson-helmeted Captain standing heroically in snowy Kurtz plains wearing red-striped black tactical suit",
                [_b("PLAYER", "speech", 0.06, 0.06,
                    "CASCO SELLADO. BLINDAJE ANTI-XENO LISTO.",
                    "HELMET SEALED. ANTI-XENO ARMOR ONLINE.",
                    tail=[0.18, 0.48], w=0.82)],
                erase_boxes=[[0.0, 0.78, 1.0, 1.0]],
                char_box=[0.14, 0.08, 0.78, 0.94],
                gamma=1.12,
                seed_offset=1202,
            ),
            _p(
                "P12_C", "V1", 1470.0, [0.22, 0.12, 0.82, 0.80],
                ["player:uc_antixeno"], "medium",
                "crimson-helmeted explorer looking across automated Kurtz industrial yard and cargo landing pad",
                [_b("VASCO", "caption", 0.05, 0.05,
                    "Con el traje sellado y la plataforma de carga en pie, Kurtz quedó listo para exportar aluminio.",
                    "With armor sealed and the Cargo Link pad anchored, Kurtz stood ready to ship Aluminum off-world.",
                    w=0.90)],
                erase_boxes=[[0.0, 0.76, 1.0, 1.0]],
                char_box=[0.18, 0.16, 0.56, 0.92],
                gamma=1.14,
                seed_offset=1203,
            ),
        ],
    })

    pages.append({
        "id": "p13",
        "layout": "grid_4_classic",
        "panels": [
            _p(
                "P13_A", "V1", 1506.0, [0.20, 0.22, 0.62, 0.88],
                ["player:uc_antixeno"], "closeup",
                "crimson-helmeted pilot beside tall industrial brown storage container on white moon Kurtz",
                [_b("VASCO", "caption", 0.05, 0.04,
                    "Un error común en los enlaces es invertir el flujo: la regla de hierro apunta siempre desde el origen hacia la caja roja de salida.",
                    "One inverted wire breaks the whole network: rule of thumb—link straight from Aluminum storage into the red Outgoing bin.",
                    w=0.90)],
                erase_boxes=[],
                char_box=[0.20, 0.10, 0.62, 0.94],
                gamma=1.14,
                seed_offset=1301,
            ),
            _p(
                "P13_B", "V1", 1607.0, [0.22, 0.10, 0.82, 0.80],
                [], "wide",
                "snowy Kurtz outpost plains with landing pad beneath dark starry void",
                [_b("CODEX", "holo", 0.06, 0.06,
                    "KURTZ OUTPOST 1  ·  PLATAFORMA DE CARGA EN ESPERA.",
                    "KURTZ OUTPOST 1  ·  CARGO LINK STANDBY.",
                    w=0.84)],
                erase_boxes=[[0.0, 0.82, 1.0, 1.0]],
                gamma=1.14,
                seed_offset=1302,
            ),
            _p(
                "P13_C", "V2", 3.0, [0.18, 0.12, 0.82, 0.80],
                ["player:uc_antixeno"], "medium",
                "Captain in crimson helmet standing before large Cargo Link pad on frozen moon",
                [_b("PLAYER", "speech", 0.06, 0.06,
                    "ALUMINIO CONECTADO. PRÓXIMA PARADA: ZAMKA.",
                    "ALUMINUM ROUTED. NEXT STOP: ZAMKA.",
                    tail=[0.08, 0.48], w=0.82)],
                erase_boxes=[[0.0, 0.82, 1.0, 1.0]],
                gamma=1.18,
                seed_offset=1303,
            ),
            _p(
                "P13_D", "V2", 119.0, [0.12, 0.10, 0.88, 0.82],
                [], "wide",
                "inside Frontier cockpit windshield gazing down onto ochre rusty terrain of Zamka outpost",
                [_b("VASCO", "radio", 0.06, 0.05,
                    "ATERRIZAJE EN ZAMKA CONFIRMADO. LOCALICE UNA VETA DE HIERRO.",
                    "LANDING ON ZAMKA CONFIRMED. SCAN FOR AN IRON DEPOSIT.",
                    w=0.86)],
                erase_boxes=[[0.0, 0.76, 1.0, 1.0]],
                gamma=1.24,
                seed_offset=1304,
            ),
        ],
    })

    pages.append({
        "id": "p14",
        "layout": "dialogue_4_story",
        "panels": [
            _p(
                "P14_A", "V2", 294.0, [0.22, 0.12, 0.78, 0.82],
                ["player:uc_antixeno"], "wide",
                "crimson-armored pilot striding briskly down sunlit New Atlantis commercial boulevard",
                [_b("VASCO", "caption", 0.03, 0.05,
                    "Construir dos bases en paralelo devoró las reservas de tungsteno y berilio. Activé la red de suministros hacia Nueva Atlántida.",
                    "Running dual off-world builds burned through Tungsten and Beryllium. We swung back through New Atlantis Commercial District.",
                    w=0.92)],
                erase_boxes=[[0.0, 0.82, 1.0, 1.0]],
                char_box=[0.02, 0.44, 0.42, 0.98],
                gamma=1.22,
                seed_offset=1401,
            ),
            _p(
                "P14_B", "V2", 672.0, [0.12, 0.12, 0.78, 0.80],
                ["player:uc_antixeno"], "wide",
                "crimson-helmeted Captain leaving UC Distribution kiosk toward spaceport transit car",
                [_b("PLAYER", "speech", 0.06, 0.06,
                    "CAJAS LLENAS DE BERILIO Y COBRE. VOLVEMOS A ÓRBITA.",
                    "CRATES PACKED WITH BERYLLIUM AND COPPER. HEADING BACK UP.",
                    tail=[0.14, 0.46], w=0.84)],
                erase_boxes=[[0.0, 0.76, 1.0, 1.0]],
                char_box=[0.04, 0.30, 0.44, 0.96],
                gamma=1.18,
                seed_offset=1402,
            ),
            _p(
                "P14_C", "V2", 701.0, [0.24, 0.12, 0.80, 0.82],
                [], "medium",
                "Amoli behind Jemison Mercantile counter managing industrial supply order",
                [_b("AMOLI", "speech", 0.08, 0.06,
                    "¿OTRO CARGAMENTO GRANDE PARA LOS SISTEMAS EXTERIORES, CAPITÁN?",
                    "ANOTHER BULK INDUSTRIAL ORDER FOR THE OUTER COLONIES, CAPTAIN?",
                    tail=[0.44, 0.36], w=0.84)],
                erase_boxes=[[0.0, 0.76, 1.0, 1.0]],
                gamma=1.18,
                seed_offset=1403,
            ),
            _p(
                "P14_D", "V4", 8.0, [0.18, 0.12, 0.84, 0.84],
                ["player:uc_antixeno"], "wide",
                "crimson-armored explorer organizing ochre Zamka outpost cargo containers at golden hour",
                [_b("VASCO", "caption_warm", 0.03, 0.06,
                    "De regreso en la penumbra ocre de Zamka, los extractores de hierro mordieron por fin la roca.",
                    "Back on Zamka's ochre twilight plateau, Iron extractors finally bit into the crust.",
                    w=0.92)],
                erase_boxes=[[0.0, 0.0, 0.30, 0.25], [0.0, 0.78, 1.0, 1.0]],
                char_box=[0.02, 0.30, 0.42, 0.96],
                gamma=1.22,
                seed_offset=1404,
            ),
        ],
    })

    pages.append({
        "id": "p15",
        "layout": "dialogue_5_top_wide",
        "panels": [
            _p(
                "P15_A", "V2", 818.0, [0.22, 0.10, 0.82, 0.80],
                ["player:uc_antixeno", "vasco:default"], "wide",
                "Constellation Lodge study where Vasco opens Pioneer Academy scientific qualification",
                [_b("VASCO", "speech", 0.04, 0.05,
                    "ANTES DE DESPLEGAR FABRICADORES AUTOMÁTICOS, EL PROTOCOLO EXIGE CERTIFICACIÓN DE CAMPO: ACADEMIA PIONERA I.",
                    "BEFORE DEPLOYING AUTOMATED FABRICATORS, PROTOCOL DEMANDS FIELD CERTIFICATION: PIONEER ACADEMY I.",
                    tail=[0.48, 0.34], w=0.90)],
                erase_boxes=[[0.56, 0.16, 0.78, 0.28], [0.0, 0.76, 1.0, 1.0]],
                gamma=1.24,
                seed_offset=1501,
            ),
            _p(
                "P15_B", "V3", 74.0, [0.16, 0.10, 0.84, 0.86],
                [], "wide",
                "top-down vertical view of Constellation starship descending toward amber rocky craters",
                [_b("VASCO", "caption", 0.05, 0.05,
                    "Descendimos sobre Gagarin para completar las pruebas de prospección geológica.",
                    "We dropped onto Gagarin to complete geological field trials.",
                    w=0.88)],
                erase_boxes=[],
                gamma=1.18,
                seed_offset=1502,
            ),
            _p(
                "P15_C", "V3", 215.0, [0.22, 0.10, 0.80, 0.84],
                ["player:uc_antixeno"], "medium",
                "crimson-armored explorer scanning wild red Gagarin rock formations with visor HUD",
                [_b("CODEX", "holo", 0.06, 0.06,
                    "ESCÁNER DE CAMPO: FLORA, FAUNA Y MINERALES REGISTRADOS.",
                    "FIELD SCAN: MINERALS & GEOLOGY LOGGED.",
                    w=0.84)],
                erase_boxes=[[0.0, 0.82, 1.0, 1.0]],
                gamma=1.16,
                seed_offset=1503,
            ),
            _p(
                "P15_D", "V3", 228.0, [0.22, 0.10, 0.80, 0.84],
                ["player:uc_antixeno"], "wide",
                "crimson-armored explorer striding across golden sunlit Gagarin desert plateau",
                [_b("VASCO", "radio", 0.06, 0.05,
                    "EJERCICIO DE GAGARIN SUPERADO. CRÉDITOS Y XP TRANSFERIDOS.",
                    "GAGARIN TRIAL COMPLETE. XP AND CREDITS TRANSFERRED.",
                    w=0.86)],
                erase_boxes=[[0.0, 0.82, 1.0, 1.0]],
                char_box=[0.22, 0.20, 0.64, 0.90],
                gamma=1.18,
                strength=0.32,
                control=0.84,
                seed_offset=1504,
            ),
            _p(
                "P15_E", "V3", 850.0, [0.18, 0.12, 0.88, 0.84],
                [], "wide",
                "crescent horizon of emerald planet glowing dramatically from orbit during planetary survey",
                [_b("VASCO", "caption_warm", 0.05, 0.05,
                    "Escaneo orbital completado entre Sol y Narion: rango de Construcción de Puestos desbloqueado.",
                    "Orbital surveys cleared across Sol and Narion—Outpost Construction Tier 1 unlocked.",
                    w=0.88)],
                erase_boxes=[],
                gamma=1.20,
                seed_offset=1505,
            ),
        ],
    })

    pages.append({
        "id": "p16",
        "layout": "action_diagonal_4",
        "panels": [
            _p(
                "P16_A", "V3", 1765.0, [0.24, 0.12, 0.62, 0.82],
                ["player:uc_antixeno"], "medium",
                "crimson-helmeted Captain standing over sunlit Zamka outpost facing Simple Fabricator unit",
                [_b("VASCO", "caption_warm", 0.04, 0.04,
                    "EL CORAZÓN DE ZAMKA: Enlazamos la plataforma de llegada, el almacén sólido de hierro y el Fabricador Simple.",
                    "THE HEART OF ZAMKA: Incoming pad, Iron storage, and Simple Fabricator wired into one continuous loop.",
                    w=0.92)],
                erase_boxes=[[0.0, 0.78, 1.0, 1.0]],
                char_box=[0.18, 0.12, 0.56, 0.92],
                gamma=1.22,
                seed_offset=1601,
            ),
            _p(
                "P16_B", "V5", 45.0, [0.16, 0.08, 0.84, 0.73],
                [], "wide",
                "heavy automated Cargo Link freighter descending on flaming retro-thrusters toward Zamka pad",
                [_b("VASCO", "caption", 0.06, 0.05,
                    "Desde Kurtz desciende el primer carguero automático...",
                    "Down from Kurtz drops Constellation's first automated freighter...",
                    w=0.86)],
                erase_boxes=[],
                gamma=1.18,
                sfx={"text": "THOOOM!", "x": 0.52, "y": 0.72, "color": "#f5b841"},
                seed_offset=1602,
            ),
            _p(
                "P16_C", "V4", 14.0, [0.18, 0.12, 0.82, 0.82],
                [], "medium",
                "glowing emerald logistics energy beam linking Iron extractor into orange storage container",
                [_b("CODEX", "holo", 0.06, 0.06,
                    "ALUMINIO (KURTZ) + HIERRO (ZAMKA) → FLUJO VERDE ACTIVO.",
                    "ALUMINUM (KURTZ) + IRON (ZAMKA) → GREEN LINK ONLINE.",
                    w=0.84)],
                erase_boxes=[[0.0, 0.82, 1.0, 1.0]],
                gamma=1.16,
                sfx={"text": "BZZZT!", "x": 0.62, "y": 0.72, "color": "#38d989"},
                seed_offset=1603,
            ),
            _p(
                "P16_D", "V4", 27.0, [0.18, 0.10, 0.82, 0.84],
                [], "wide",
                "Simple Fabricator machine assembling gleaming Adaptive Frames into warehouse stack on Zamka",
                [_b("VASCO", "caption", 0.03, 0.06,
                    "Sin manos humanas. Sin pausa. Marcos Dinámicos saliendo directamente hacia el almacén industrial.",
                    "Zero manual labor. Zero pause. Adaptive Frames rolling straight into the Warehouse container.",
                    w=0.92)],
                erase_boxes=[[0.0, 0.82, 1.0, 1.0]],
                gamma=1.16,
                seed_offset=1604,
            ),
        ],
    })

    pages.append({
        "id": "p17",
        "layout": "dialogue_5_mid_wide",
        "panels": [
            _p(
                "P17_A", "V5", 46.0, [0.22, 0.10, 0.80, 0.80],
                ["player:uc_antixeno"], "medium",
                "crimson-armored explorer beside automated industrial outpost watching freighter liftoff",
                [_b("VASCO", "radio", 0.06, 0.05,
                    "CADENA VERIFICADA. PRIMER LOTE DE MARCOS EN ALMACÉN.",
                    "CHAIN VERIFIED. FIRST ADAPTIVE FRAME BATCH STORED.",
                    w=0.88)],
                erase_boxes=[[0.0, 0.76, 1.0, 1.0]],
                gamma=1.20,
                seed_offset=1701,
            ),
            _p(
                "P17_B", "V3", 2050.0, [0.16, 0.10, 0.88, 0.82],
                [], "wide",
                "pressurized outpost dome illuminated against sweeping dusty alien hills",
                [_b("CODEX", "holo", 0.06, 0.06,
                    "GESTIÓN DE PUESTOS MEJORADA  ·  RED AUTÓNOMA ACTIVA.",
                    "OUTPOST MANAGEMENT ADVANCED  ·  AUTONOMOUS GRID ACTIVE.",
                    w=0.86)],
                erase_boxes=[[0.0, 0.82, 1.0, 1.0]],
                gamma=1.18,
                seed_offset=1702,
            ),
            _p(
                "P17_C", "V5", 90.0, [0.22, 0.21, 0.86, 0.74],
                ["player:uc_antixeno", "vasco:default"], "wide",
                "sunlit Zamka base hologram directive",
                [_b("VASCO", "speech", 0.04, 0.05,
                    "CAPA TRES DESBLOQUEADA. BARRETT ACTIVÓ EL HANGAR PRIVADO DE STROUD EN GAGARIN: UNA CORBETA GALILEO III ESPERA TRANSFERENCIA.",
                    "LAYER THREE UNLOCKED. BARRETT JUST OPENED STROUD'S PRIVATE GAGARIN HANGAR: AN UPGRADED GALILEO III CORVETTE AWAITS COMMAND.",
                    tail=[0.56, 0.42], w=0.92)],
                erase_boxes=[],
                gamma=1.16,
                seed_offset=1703,
            ),
            _p(
                "P17_D", "V5", 133.0, [0.20, 0.21, 0.82, 0.74],
                ["vasco:default", "player:uc_antixeno"], "medium",
                "Vasco standing beside crimson-armored explorer on Zamka hill",
                [_b("PLAYER", "speech", 0.06, 0.06,
                    "¿UN HANGAR SECRETO Y UNA CORBETA PROPIA?",
                    "A HIDDEN HANGAR AND OUR OWN CORVETTE?",
                    tail=[0.11, 0.34], w=0.84)],
                erase_boxes=[],
                char_box=[0.30, 0.12, 0.88, 0.92],
                gamma=1.18,
                seed_offset=1704,
            ),
            _p(
                "P17_E", "V5", 177.0, [0.20, 0.21, 0.84, 0.75],
                ["player:uc_antixeno", "vasco:default"], "medium",
                "Stroud-Eklund private docking bay Gagarin",
                [_b("VASCO", "speech", 0.06, 0.05,
                    "BIENVENIDO AL HANGAR PRIVADO DE STROUD-EKLUND.",
                    "WELCOME TO STROUD-EKLUND PRIVATE HANGAR.",
                    tail=[0.58, 0.34], w=0.86)],
                erase_boxes=[],
                gamma=1.28,
                seed_offset=1705,
            ),
        ],
    })

    # =========================================================================
    # PAGE 18 — CHAPTER III OPENER (GALILEO III HANGAR HANDOFF)
    # =========================================================================
    pages.append({
        "id": "p18",
        "layout": "chapter_opener_3",
        "chapter_es": "CAPÍTULO III",
        "chapter_en": "CHAPTER III",
        "chapter_title_es": "LA CORBETA GALILEO III",
        "chapter_title_en": "THE GALILEO III CORVETTE",
        "panels": [
            _p(
                "P18_A", "V5", 264.0, [0.12, 0.12, 0.88, 0.84],
                ["galileo3:corvette"], "wide",
                "dramatic night landing pad at Gagarin floodlit around sleek armored Galileo III corvette",
                [_b("VASCO", "caption_warm", 0.03, 0.04,
                    "CAPÍTULO III — SALTO INTERESTELAR: A medianoche, la Galileo III esperaba bajo los focos de Gagarin con casco reforzado y enlace comercial encriptado.",
                    "CHAPTER III — DEEP-SPACE HORIZON: Under Gagarin floodlights stood the Galileo III—armored hull, upgraded reactors, and an encrypted trade transponder.",
                    w=0.92)],
                erase_boxes=[],
                gamma=1.22,
                seed_offset=1801,
            ),
            _p(
                "P18_B", "V5", 220.0, [0.18, 0.12, 0.82, 0.80],
                ["player:uc_antixeno"], "wide",
                "crimson-armored Captain approaching boarding ramp of Galileo III at night pad",
                [_b("VASCO", "radio", 0.06, 0.05,
                    "TRANSFERENCIA COMPLETA. EL TRANSCEPTOR ENLAZA AHORA CON SU BODEGA DE CARGA EN ÓRBITA.",
                    "TRANSFER COMPLETE. YOUR TRANSCEIVER NOW LINKS DIRECTLY TO HER ORBITAL CARGO HOLD.",
                    w=0.88)],
                erase_boxes=[[0.0, 0.76, 1.0, 1.0]],
                char_box=[0.00, 0.26, 0.34, 0.98],
                gamma=1.26,
                seed_offset=1802,
            ),
            _p(
                "P18_C", "V5", 240.0, [0.22, 0.10, 0.80, 0.82],
                [], "wide",
                "massive floodlit underbelly and landing gear of Galileo III starship on night pad",
                [_b("PLAYER", "speech", 0.06, 0.06,
                    "VAMOS A PROBAR QUÉ PUEDEN HACER ESTOS MOTORES EN ÓRBITA.",
                    "LET'S SEE WHAT THESE THRUSTERS CAN DO IN ORBIT.",
                    w=0.84)],
                erase_boxes=[[0.0, 0.82, 1.0, 1.0]],
                gamma=1.26,
                seed_offset=1803,
            ),
        ],
    })

    # =========================================================================
    # PAGE 19 — FULL SPLASH PAGE: GALILEO III LIFTOFF THROUGH ASTEROIDS
    # =========================================================================
    pages.append({
        "id": "p19",
        "layout": "splash_full",
        "panels": [
            _p(
                "P19_SPLASH", "V5", 268.0, [0.16, 0.04, 0.80, 0.86],
                ["galileo3:corvette"], "wide",
                "epic full-page sci-fi comic splash of armored Galileo III corvette blazing upward into orbit",
                [_b("VASCO", "caption_warm", 0.04, 0.04,
                    "ENCENDIDO GRAVITATORIO: Antes de abrir ruta hacia el sistema Narion, los simuladores de Stroud exigieron una prueba de combate real entre asteroides.",
                    "GRAV-IGNITION: Before opening a corridor into the Narion system, Stroud's tactical routines demanded a live combat trial among deep-space asteroids.",
                    w=0.92),
                 _b("CODEX", "caption", 0.04, 0.86,
                    "CORBETA GALILEO III  ·  SISTEMAS DE ARMAS Y ESCUDOS AL 100 %  ·  ÓRBITA DE GAGARIN.",
                    "GALILEO III CORVETTE  ·  WEAPONS & SHIELDS 100%  ·  GAGARIN ORBIT.",
                    w=0.92)],
                erase_boxes=[],
                gamma=1.20,
                sfx={"text": "WHOOOOSH!", "x": 0.56, "y": 0.72, "color": "#28e3ff"},
                seed_offset=1901,
            ),
        ],
    })

    # =========================================================================
    # PAGE 20 — ORBITAL COMBAT DRILL & VICTORY
    # =========================================================================
    pages.append({
        "id": "p20",
        "layout": "action_diagonal_4",
        "panels": [
            _p(
                "P20_A", "V5", 394.0, [0.12, 0.10, 0.88, 0.82],
                [], "wide",
                "Galileo III starship cockpit bridge framing floating asteroid field and target HUD",
                [_b("VASCO", "radio", 0.04, 0.06,
                    "EJERCICIO UNO: REDIRIJA POTENCIA A ESCUDOS ANTES DE ABRIR FUEGO.",
                    "DRILL ONE: ROUTE POWER TO SHIELDS BEFORE ENGAGING HOSTILES.",
                    w=0.88)],
                erase_boxes=[[0.0, 0.82, 1.0, 1.0]],
                gamma=1.22,
                seed_offset=2001,
            ),
            _p(
                "P20_B", "V5", 524.0, [0.16, 0.10, 0.84, 0.80],
                [], "medium",
                "enemy fighter target lock inside asteroid field from cockpit canopy",
                [_b("RAIDER", "radio", 0.08, 0.06,
                    "MAPACHE ESPACIAL: ¡UN OBJETIVO FÁCIL ENTRE LAS ROCAS! ¡JA!",
                    "SPACER RACCOON: EASY PICKINGS AMONG THE ROCKS! HA!",
                    w=0.84)],
                erase_boxes=[[0.0, 0.76, 1.0, 1.0]],
                gamma=1.22,
                seed_offset=2002,
            ),
            _p(
                "P20_C", "V5", 543.0, [0.14, 0.10, 0.86, 0.82],
                [], "medium",
                "triple glowing golden particle laser beams firing from Galileo III nose cannons into asteroid dogfight",
                [_b("CODEX", "holo", 0.06, 0.06,
                    "FIJACIÓN ACTIVA: ¡CAÑONES DE PARTÍCULAS EN FUEGO!",
                    "TARGET LOCKED: PARTICLE CANNONS FIRING!",
                    w=0.84)],
                erase_boxes=[[0.0, 0.82, 1.0, 1.0]],
                gamma=1.22,
                sfx={"text": "ZZZAP!", "x": 0.62, "y": 0.72, "color": "#fcee0a"},
                seed_offset=2003,
            ),
            _p(
                "P20_D", "V5", 611.0, [0.14, 0.10, 0.86, 0.82],
                [], "wide",
                "spacefighter exploding in bright fireball sparks across cockpit horizon",
                [_b("VASCO", "caption_warm", 0.04, 0.06,
                    "Certificación naval completada. La bodega se reabasteció con piezas de repuesto y el salto a Narion quedó abierto.",
                    "Naval qualification passed. Ship Parts stocked and the Grav Jump corridor to Narion cleared for launch.",
                    w=0.92)],
                erase_boxes=[[0.0, 0.76, 1.0, 1.0]],
                gamma=1.22,
                sfx={"text": "KA-BOOM!", "x": 0.54, "y": 0.66, "color": "#ff5b3b"},
                seed_offset=2004,
            ),
        ],
    })

    # =========================================================================
    # PAGE 21 — GRAV JUMP TO NARION & ANDRAPHON ORBIT
    # =========================================================================
    pages.append({
        "id": "p21",
        "layout": "cinema_widescreen_3",
        "panels": [
            _p(
                "P21_A", "V5", 654.0, [0.10, 0.10, 0.90, 0.88],
                ["galileo3:corvette"], "wide",
                "brilliant amber-blue Grav Drive hyperspace burst around Galileo III starship engines",
                [_b("VASCO", "caption", 0.04, 0.06,
                    "SALTO GRAVITATORIO → SISTEMA NARION: Abandonamos Alfa Centauri rumbo a la frontera exterior.",
                    "GRAV JUMP → NARION SYSTEM: Leaving Alpha Centauri behind for the uncharted outer rim.",
                    w=0.90)],
                erase_boxes=[],
                gamma=1.14,
                sfx={"text": "VROOOOM!", "x": 0.56, "y": 0.72, "color": "#28e3ff"},
                seed_offset=2101,
            ),
            _p(
                "P21_B", "V5", 725.0, [0.28, 0.10, 0.84, 0.84],
                [], "wide",
                "Narion binary star system map highlighting planet Sumati and moon Andraphon",
                [_b("CODEX", "holo", 0.04, 0.06,
                    "SISTEMA NARION  ·  ÓRBITA DE SUMATI  ·  LUNA ANDRAPHON (DEPÓSITOS DE HELIO-3).",
                    "NARION SYSTEM  ·  SUMATI ORBIT  ·  ANDRAPHON MOON (HELIUM-3 DEPOSITS).",
                    w=0.84)],
                erase_boxes=[[0.0, 0.88, 1.0, 1.0]],
                gamma=1.18,
                seed_offset=2102,
            ),
            _p(
                "P21_C", "V5", 755.0, [0.16, 0.10, 0.88, 0.80],
                [], "wide",
                "looming grey cratered moon Andraphon rising quietly before Galileo III cockpit glass",
                [_b("VASCO", "caption_warm", 0.04, 0.06,
                    "ANDRAPHON. Roca silenciosa, ricas vetas de Helio-3... y el punto más expuesto de toda la ruta.",
                    "ANDRAPHON. Silent bedrock, dense Helium-3 veins... and the most exposed perimeter of the entire network.",
                    w=0.90)],
                erase_boxes=[[0.0, 0.78, 1.0, 1.0]],
                gamma=1.22,
                seed_offset=2103,
            ),
        ],
    })

    # =========================================================================
    # CHAPTER IV — HELIUM-3 HEART & NARION CREW (PAGES 22–28)
    # =========================================================================
    pages.append({
        "id": "p22",
        "layout": "chapter_opener_3",
        "chapter_es": "CAPÍTULO IV",
        "chapter_en": "CHAPTER IV",
        "chapter_title_es": "EL CORAZÓN DE HELIO-3 Y SU TRIPULACIÓN",
        "chapter_title_en": "THE HELIUM-3 HEART & CREW",
        "panels": [
            _p(
                "P22_A", "V5", 872.0, [0.18, 0.10, 0.82, 0.82],
                ["player:uc_antixeno"], "wide",
                "crimson-armored explorer standing on dark shadowed moon Andraphon under deep starlight",
                [_b("VASCO", "caption_warm", 0.03, 0.04,
                    "CAPÍTULO IV — COMBUSTIBLE INTERESTELAR: Los enlaces entre sistemas exigen Helio-3 puro para alimentar cada salto automático de los cargueros.",
                    "CHAPTER IV — INTERSTELLAR FUEL: Cross-system cargo routes burn pure Helium-3 to power every automated freighter jump.",
                    w=0.92)],
                erase_boxes=[[0.0, 0.82, 1.0, 1.0]],
                gamma=1.35,
                seed_offset=2201,
            ),
            _p(
                "P22_B", "V5", 1045.0, [0.16, 0.10, 0.74, 0.82],
                [], "medium",
                "spherical yellow-steel Helium-3 extractor tower humming against twilight Narion sky",
                [_b("VASCO", "caption", 0.05, 0.05,
                    "Anclamos el extractor de Helio-3 y el amplificador de escaneo sobre el cráter verde.",
                    "We locked the Helium-3 Extractor and Scan Booster into the crater ridge.",
                    w=0.90)],
                erase_boxes=[[0.0, 0.82, 1.0, 1.0]],
                gamma=1.28,
                seed_offset=2202,
            ),
            _p(
                "P22_C", "V5", 1351.0, [0.18, 0.10, 0.84, 0.82],
                [], "medium",
                "Andraphon inter-system Helium-3 cargo link spheres glowing against twilight ridge",
                [_b("CODEX", "holo", 0.06, 0.06,
                    "ENLACE INTERESTELAR ALFA CENTAURI ⇄ NARION EN LINEA.",
                    "INTER-SYSTEM LINK ALPHA CENTAURI ⇄ NARION ONLINE.",
                    w=0.86)],
                erase_boxes=[[0.0, 0.82, 1.0, 1.0]],
                gamma=1.30,
                seed_offset=2203,
            ),
        ],
    })

    pages.append({
        "id": "p23",
        "layout": "dialogue_4_story",
        "panels": [
            _p(
                "P23_A", "V6", 243.0, [0.20, 0.10, 0.82, 0.82],
                ["player:uc_antixeno"], "wide",
                "crimson-armored explorer beside illuminated Andraphon Inter-System Cargo towers and fuel spheres",
                [_b("VASCO", "caption", 0.03, 0.05,
                    "Faltaban materiales de alta tecnología para las estaciones de tripulación. Por primera vez, probamos la logística por radio en vivo.",
                    "We still lacked high-grade alloys for Crew Stations. For the first time, we fired up live orbital radio commerce.",
                    w=0.92)],
                erase_boxes=[[0.0, 0.82, 1.0, 1.0]],
                gamma=1.32,
                seed_offset=2301,
            ),
            _p(
                "P23_B", "V6", 30.0, [0.20, 0.12, 0.82, 0.80],
                ["player:uc_antixeno"], "medium",
                "pioneer standing near illuminated storage silos on moon receiving orbital cargo update",
                [_b("VASCO", "radio", 0.06, 0.05,
                    "PEDIDO POR RADIO PROCESADO. SUMINISTROS EN BODEGA DE LA GALILEO III.",
                    "RADIO ORDER CLEARED. SUPPLIES TRANSFERRED TO GALILEO III HOLD.",
                    w=0.86)],
                erase_boxes=[[0.0, 0.76, 1.0, 1.0]],
                gamma=1.30,
                seed_offset=2302,
            ),
            _p(
                "P23_C", "V6", 510.0, [0.22, 0.10, 0.80, 0.78],
                ["vasco:default", "player:uc_antixeno"], "medium",
                "Vasco standing beside crimson-armored pioneer on dark lunar ground issuing crew brief",
                [_b("VASCO", "speech", 0.06, 0.05,
                    "AHORA NECESITAMOS PERSONAL HUMANO REAL EN EL PUESTO.",
                    "NOW WE NEED REAL HUMAN SPECIALISTS STAFFING THIS STATION.",
                    tail=[0.50, 0.46], w=0.84)],
                erase_boxes=[[0.56, 0.16, 0.80, 0.28], [0.0, 0.72, 1.0, 1.0]],
                gamma=1.32,
                seed_offset=2303,
            ),
            _p(
                "P23_D", "V6", 590.0, [0.16, 0.08, 0.84, 0.84],
                ["player:uc_antixeno"], "wide",
                "crimson-armored explorer striding across sunny bright New Atlantis Spaceport Pad A",
                [_b("VASCO", "caption_warm", 0.03, 0.06,
                    "Regresamos al sol radiante de Nueva Atlántida. Si la frontera iba a resistir, debía atraer a los mejores especialistas.",
                    "We touched back down under the bright sun of New Atlantis. Holding the frontier required the finest specialists in town.",
                    w=0.92)],
                erase_boxes=[[0.0, 0.0, 0.30, 0.20], [0.0, 0.82, 1.0, 1.0]],
                gamma=1.14,
                seed_offset=2304,
            ),
        ],
    })

    pages.append({
        "id": "p24",
        "layout": "asymmetric_4_hero_left",
        "panels": [
            _p(
                "P24_A", "V6", 614.0, [0.28, 0.12, 0.76, 0.84],
                ["gideon:viewport", "player:uc_antixeno"], "medium",
                "glass-walled Viewport lounge sofa New Atlantis",
                [_b("VASCO", "caption", 0.05, 0.04,
                    "EN EL BAR THE VIEWPORT: Gideon Aker, antiguo experto en armamento y navegación.",
                    "AT THE VIEWPORT LOUNGE: Gideon Aker, veteran ordnance & navigation specialist.",
                    w=0.90)],
                erase_boxes=[[0.60, 0.22, 0.96, 0.30], [0.0, 0.82, 1.0, 1.0]],
                char_box=[0.42, 0.14, 0.76, 0.88],
                gamma=1.22,
                seed_offset=2401,
            ),
            _p(
                "P24_B", "V6", 619.0, [0.36, 0.10, 0.68, 0.76],
                ["gideon:viewport"], "closeup",
                "warm Viewport lounge portrait lighting",
                [_b("GIDEON", "speech", 0.06, 0.06,
                    "SI BUSCAS ESPECIALISTA EN ARMAS, ME VENDRÍA BIEN EL TRABAJO.",
                    "IF YOU NEED A WEAPONS SPECIALIST, I COULD USE THE WORK.",
                    tail=[0.54, 0.44], w=0.84)],
                erase_boxes=[[0.0, 0.82, 1.0, 1.0]],
                char_box=[0.22, 0.12, 0.78, 0.90],
                gamma=1.20,
                seed_offset=2402,
            ),
            _p(
                "P24_C", "V6", 643.0, [0.24, 0.12, 0.80, 0.82],
                ["gideon:viewport", "player:uc_antixeno"], "medium",
                "Viewport lounge bar recruitment meeting",
                [_b("PLAYER", "speech", 0.06, 0.06,
                    "BIENVENIDOS A CONSTELACIÓN. DESTINO: ANDRAPHON.",
                    "WELCOME TO CONSTELLATION. DESTINATION: ANDRAPHON.",
                    tail=[0.08, 0.38], w=0.84)],
                erase_boxes=[[0.56, 0.16, 0.80, 0.28], [0.0, 0.82, 1.0, 1.0]],
                gamma=1.20,
                seed_offset=2403,
            ),
            _p(
                "P24_D", "V7", 3.0, [0.14, 0.10, 0.86, 0.84],
                ["galileo3:corvette"], "wide",
                "massive Galileo III corvette landed gloriously on sunny New Atlantis concrete pad",
                [_b("VASCO", "caption_warm", 0.03, 0.06,
                    "Con Gideon Aker y Simeon Bankowski asignados a la plantilla de Andraphon, la Galileo III volvió a rugir hacia Narion.",
                    "With Gideon Aker and Simeon Bankowski rostered onto Andraphon, the Galileo III thundered back toward Narion.",
                    w=0.92)],
                erase_boxes=[[0.0, 0.78, 1.0, 1.0]],
                gamma=1.14,
                seed_offset=2404,
            ),
        ],
    })

    pages.append({
        "id": "p25",
        "layout": "dialogue_5_bot_wide",
        "panels": [
            _p(
                "P25_A", "V7", 28.0, [0.20, 0.10, 0.80, 0.74],
                ["player:uc_antixeno", "vasco:default"], "medium",
                "sunny New Atlantis plaza Rank 2 brief",
                [_b("VASCO", "speech", 0.06, 0.05,
                    "TRIPULACIÓN OPERATIVA. ACADEMIA II: HÁBITAT DE 5 MÓDULOS.",
                    "CREW OPERATIONAL. ACADEMY II: 5-MODULE HABITAT TRIAL.",
                    tail=[0.64, 0.44], w=0.86)],
                erase_boxes=[[0.0, 0.0, 0.30, 0.22]],
                gamma=1.15,
                seed_offset=2501,
            ),
            _p(
                "P25_B", "V7", 103.0, [0.20, 0.21, 0.82, 0.74],
                ["player:uc_antixeno", "vasco:default"], "medium",
                "rocky night Andraphon habitat terrain",
                [_b("PLAYER", "speech", 0.06, 0.06,
                    "TRES MÓDULOS Y UN LABORATORIO CIENTÍFICO. EMPECEMOS.",
                    "HABITAT, AIRLOCK, HALLWAY AND SCIENCE LAB. LET'S BUILD.",
                    tail=[0.08, 0.46], w=0.84)],
                erase_boxes=[],
                gamma=1.34,
                seed_offset=2502,
            ),
            _p(
                "P25_C", "V7", 227.0, [0.20, 0.10, 0.82, 0.82],
                ["player:uc_antixeno"], "medium",
                "crimson-armored explorer surveying sealed Four-Wall Habitat dome on twilight moon ridge",
                [_b("CODEX", "holo", 0.06, 0.06,
                    "ESTRUCTURA 2/5: ESCLUSA ACOPLADA.",
                    "MODULE 2/5: AIRLOCK LOCKED.",
                    w=0.82)],
                erase_boxes=[[0.0, 0.0, 0.30, 0.26], [0.0, 0.82, 1.0, 1.0]],
                gamma=1.34,
                seed_offset=2503,
            ),
            _p(
                "P25_D", "V7", 302.0, [0.20, 0.21, 0.82, 0.74],
                ["player:uc_antixeno", "vasco:default"], "medium",
                "sealed Andraphon multi-module lunar station",
                [_b("CODEX", "holo", 0.06, 0.06,
                    "5/5 MÓDULOS PRESURIZADOS  ·  ESTACIÓN HABITABLE.",
                    "5/5 MODULES SEALED  ·  HABITAT COMPLETE.",
                    w=0.84)],
                erase_boxes=[],
                gamma=1.34,
                seed_offset=2504,
            ),
            _p(
                "P25_E", "V7", 352.0, [0.20, 0.21, 0.82, 0.74],
                ["player:uc_antixeno", "vasco:default"], "wide",
                "rocky Andraphon defense unlock hub",
                [_b("VASCO", "speech", 0.04, 0.06,
                    "RANGO 2 VERIFICADO. INVESTIGACIÓN COMPLETADA: DEFENSA DE PUESTOS 1 ACTIVA. MONTE TORRETAS Y UN MINIBOT DE SEGURIDAD.",
                    "RANK 2 VERIFIED. OUTPOST DEFENSE RESEARCH COMPLETE. DEPLOY MARK I TURRETS AND SECURITY MINI BOT AT ONCE.",
                    tail=[0.52, 0.30], w=0.92)],
                erase_boxes=[],
                gamma=1.32,
                seed_offset=2505,
            ),
        ],
    })

    # =========================================================================
    # CHAPTER V — RAID IN THE ANDRAPHON NIGHT (PAGES 26–33 — DARK PAPER!)
    # Wait: let's keep 36 clean pages with balanced pacing! Let's check page numbering so far:
    # 1(Cov) 2(Dos) 3-6(Prol) 7-11(Ch1) 12-17(Ch2) 18-20(Ch3) 21(Ch3->4) 22-25(Ch4) -> Next is Page 26!
    # =========================================================================
    pages.append({
        "id": "p26",
        "layout": "grid_4_classic",
        "panels": [
            _p(
                "P26_A", "V7", 501.0, [0.20, 0.10, 0.82, 0.80],
                ["player:uc_antixeno"], "wide",
                "crimson-armored explorer outside lit Andraphon moon habitat and distant cargo towers under starlight",
                [_b("VASCO", "caption", 0.05, 0.04,
                    "Construimos un laboratorio dentro del hábitat presurizado y desbloqueamos la tecnología defensiva.",
                    "Inside the pressurized dome, a Research Lab unlocked automated defensive turrets.",
                    w=0.90)],
                erase_boxes=[[0.0, 0.76, 1.0, 1.0]],
                char_box=[0.02, 0.32, 0.44, 0.98],
                gamma=1.38,
                strength=0.33,
                control=0.83,
                seed_offset=2601,
            ),
            _p(
                "P26_B", "V7", 476.0, [0.22, 0.10, 0.80, 0.80],
                ["player:uc_antixeno"], "wide",
                "crimson-armored explorer standing guard beneath warm windows of lunar research dome",
                [_b("PLAYER", "speech", 0.06, 0.06,
                    "ÚLTIMOS SUMINISTROS EN MARCHA. PERÍMETRO LISTO.",
                    "FINAL SUPPLY CRATES ARRIVING. PERIMETER READY.",
                    tail=[0.16, 0.50], w=0.84)],
                erase_boxes=[[0.0, 0.76, 1.0, 1.0]],
                char_box=[0.04, 0.34, 0.48, 0.96],
                gamma=1.34,
                seed_offset=2602,
            ),
            _p(
                "P26_C", "V7", 551.0, [0.16, 0.08, 0.88, 0.82],
                [], "wide",
                "Andraphon outpost yard at night with green energy links, heavy turret, and patrolling Security Mini Bot",
                [_b("CODEX", "holo", 0.06, 0.06,
                    "2 TORRETAS MK I  +  1 MINIBOT DE SEGURIDAD EN LÍNEA.",
                    "2 MARK I TURRETS  +  1 SECURITY MINI BOT ONLINE.",
                    w=0.88)],
                erase_boxes=[[0.0, 0.82, 1.0, 1.0]],
                gamma=1.32,
                sfx={"text": "BEEP-WHIRR!", "x": 0.62, "y": 0.74, "color": "#28e3ff"},
                seed_offset=2603,
            ),
            _p(
                "P26_D", "V7", 571.0, [0.20, 0.10, 0.84, 0.80],
                ["player:uc_antixeno"], "medium",
                "crimson-armored defender raising rifle beside automated perimeter defenses on dark ridge",
                [_b("VASCO", "caption_warm", 0.05, 0.05,
                    "Justo cuando la última torreta calibró su mira... los radares largos de Narion gritaron.",
                    "The very second the final turret calibrated its optics... long-range Narion sensors screamed.",
                    w=0.90)],
                erase_boxes=[[0.0, 0.82, 1.0, 1.0]],
                gamma=1.34,
                seed_offset=2604,
            ),
        ],
    })

    # =========================================================================
    # PAGES 27–31 — CHAPTER V (DARK PAPER): CRIMSON FLEET RAID ON ANDRAPHON
    # =========================================================================
    pages.append({
        "id": "p27",
        "layout": "chapter_opener_3",
        "dark_paper": True,
        "chapter_es": "CAPÍTULO V",
        "chapter_en": "CHAPTER V",
        "chapter_title_es": "ASEDIO EN LA NOCHE DE ANDRAPHON",
        "chapter_title_en": "RAID IN THE ANDRAPHON NIGHT",
        "panels": [
            _p(
                "P27_A", "V7", 576.0, [0.16, 0.08, 0.88, 0.80],
                ["player:uc_antixeno", "vasco:default"], "wide",
                "nocturnal rocky outpost perimeter with red warning flashes as Vasco raises raid alert",
                [_b("VASCO", "caption_warm", 0.03, 0.04,
                    "CAPÍTULO V — ASEDIO EN NARION: La firma energética de nuestro enlace intersistema había delatado la base ante patrullas de la Flota Carmesí.",
                    "CHAPTER V — SIEGE IN NARION: Our inter-system Cargo Link signature had betrayed the outpost to a hostile Crimson Fleet strike patrol.",
                    w=0.92),
                 _b("VASCO", "radio", 0.04, 0.78,
                    "¡ALERTA DE SENSORES! ¡PATRULLA HOSTIL DE LA FLOTA CARMESÍ EN EL PERÍMETRO!",
                    "SENSOR ALERT! HOSTILE CRIMSON FLEET PATROL BREACHING THE PERIMETER!",
                    w=0.90)],
                erase_boxes=[[0.0, 0.72, 1.0, 1.0]],
                gamma=1.38,
                sfx={"text": "ALEEERT!", "x": 0.68, "y": 0.24, "color": "#ff3b3b"},
                seed_offset=2701,
            ),
            _p(
                "P27_B", "V7", 581.0, [0.16, 0.10, 0.86, 0.73],
                ["player:uc_antixeno", "vasco:default"], "medium",
                "crimson laser bolt night outpost firefight",
                [_b("RAIDER", "radio", 0.06, 0.06,
                    "¡TOMAD ESE DEPÓSITO DE HELIO-3! ¡NO DEJÉIS NADA EN PIE!",
                    "TAKE THAT HELIUM-3 DEPOT! BURN THE WHOLE BASE DOWN!",
                    w=0.86)],
                erase_boxes=[],
                gamma=1.38,
                sfx={"text": "PEW-KRAK!", "x": 0.52, "y": 0.66, "color": "#ff4444"},
                seed_offset=2702,
            ),
            _p(
                "P27_C", "V7", 591.0, [0.16, 0.10, 0.88, 0.78],
                [], "wide",
                "blue particle beam blazing across nocturnal rocky Andraphon outpost firefight",
                [_b("PLAYER", "speech", 0.06, 0.06,
                    "¡TORRETAS, FUEGO LIBRE! ¡NO TOCARÁN EL NÚCLEO!",
                    "TURRETS, WEAPONS FREE! HOLD THE HELIUM-3 CORE!",
                    w=0.84)],
                erase_boxes=[[0.36, 0.54, 0.56, 0.64], [0.0, 0.82, 1.0, 1.0]],
                gamma=1.40,
                sfx={"text": "ZZZAP!", "x": 0.60, "y": 0.26, "color": "#28e3ff"},
                seed_offset=2703,
            ),
        ],
    })

    pages.append({
        "id": "p28",
        "layout": "action_diagonal_4",
        "dark_paper": True,
        "panels": [
            _p(
                "P28_A", "V7", 600.0, [0.16, 0.10, 0.86, 0.82],
                ["player:uc_antixeno"], "wide",
                "crimson-armored explorer dashing between dark boulders exchanging gunfire with pirate raiders",
                [_b("VASCO", "caption", 0.03, 0.05,
                    "Las torretas Mk I abrieron fuego cruzado mientras el Minibot de seguridad flanqueaba los cráteres oscuros.",
                    "Mark I Turrets laid down crossfire while the Security Mini Bot flanked the shadowed ridges.",
                    w=0.92)],
                erase_boxes=[[0.0, 0.82, 1.0, 1.0]],
                gamma=1.42,
                sfx={"text": "DAKKA-DAK!", "x": 0.60, "y": 0.72, "color": "#ff5b3b"},
                seed_offset=2801,
            ),
            _p(
                "P28_B", "V7", 612.0, [0.16, 0.10, 0.86, 0.78],
                ["player:uc_antixeno", "crimson_fleet:raider"], "medium",
                "cyan energy beam canyon pirate fight",
                [_b("RAIDER", "speech", 0.06, 0.06,
                    "¡MANTENED LA PRESIÓN! ¡TIENEN TORRETAS AUTOMÁTICAS!",
                    "KEEP PUSHING! THEY'VE GOT AUTOMATED TURRETS UP!",
                    tail=[0.46, 0.50], w=0.84)],
                erase_boxes=[[0.0, 0.82, 1.0, 1.0]],
                gamma=1.40,
                seed_offset=2802,
            ),
            _p(
                "P28_C", "V7", 622.0, [0.18, 0.10, 0.86, 0.82],
                ["player:uc_antixeno"], "medium",
                "soldier aiming weapon across rocky moon ridge amidst laser tracer crossfire",
                [_b("PLAYER", "speech", 0.06, 0.06,
                    "¡UNO MENOS EN EL FLANCO NORTE!",
                    "NORTH RIDGE RAIDER DOWN!",
                    tail=[0.14, 0.48], w=0.82)],
                erase_boxes=[[0.0, 0.82, 1.0, 1.0]],
                gamma=1.40,
                seed_offset=2803,
            ),
            _p(
                "P28_D", "V7", 625.0, [0.16, 0.10, 0.88, 0.78],
                ["player:uc_antixeno"], "wide",
                "crimson-armored explorer firing across orange explosion fireball on Andraphon night canyon",
                [_b("VASCO", "caption_warm", 0.04, 0.06,
                    "Impacto directo sobre su líder de escuadra. La defensa autónoma y el Capitán quebraron el asalto.",
                    "Direct hit on their squad leader. Autonomous turrets and the Captain shattered the assault.",
                    w=0.90)],
                erase_boxes=[[0.0, 0.82, 1.0, 1.0]],
                char_box=[0.02, 0.34, 0.48, 0.96],
                gamma=1.35,
                sfx={"text": "KRA-KOOM!", "x": 0.44, "y": 0.62, "color": "#fcee0a"},
                seed_offset=2804,
            ),
        ],
    })

    pages.append({
        "id": "p29",
        "layout": "dialogue_4_story",
        "dark_paper": True,
        "panels": [
            _p(
                "P29_A", "V7", 639.0, [0.18, 0.10, 0.86, 0.82],
                ["player:uc_antixeno"], "wide",
                "crimson-armored explorer firing final blue beam across dark lunar base after gunfight",
                [_b("VASCO", "caption", 0.03, 0.05,
                    "El último asaltante cayó a treinta metros del extractor de Helio-3. Cero bajas en la tripulación.",
                    "The last raider dropped thirty meters from the Helium-3 core. Zero crew casualties.",
                    w=0.92)],
                erase_boxes=[[0.0, 0.82, 1.0, 1.0]],
                char_box=[0.02, 0.34, 0.48, 0.96],
                gamma=1.36,
                seed_offset=2901,
            ),
            _p(
                "P29_B", "V7", 643.0, [0.18, 0.10, 0.82, 0.82],
                ["player:uc_antixeno"], "medium",
                "exhausted explorer in crimson helmet lowering weapon toward illuminated moon base",
                [_b("PLAYER", "thought", 0.06, 0.06,
                    "Si este puesto sobrevive solo ante una incursión carmesí... la red entera es invulnerable.",
                    "If this base held on its own against a Crimson raid... the whole network is unbreakable.",
                    tail=[0.14, 0.50], w=0.86)],
                erase_boxes=[[0.0, 0.82, 1.0, 1.0]],
                gamma=1.36,
                seed_offset=2902,
            ),
            _p(
                "P29_C", "V7", 653.0, [0.24, 0.21, 0.84, 0.74],
                ["player:uc_antixeno", "vasco:default"], "medium",
                "quiet starlit canyon after battle",
                [_b("VASCO", "speech", 0.06, 0.05,
                    "AMENAZA NEUTRALIZADA, CAPITÁN. EL NÚCLEO COMPLETO DE LA DIRECTIVA ACABA DE DESCIFRARSE.",
                    "THREAT NEUTRALIZED, CAPTAIN. THE ENTIRE CONSTELLATION DIRECTIVE CORE JUST DECRYPTED.",
                    tail=[0.35, 0.28], w=0.88)],
                erase_boxes=[],
                gamma=1.32,
                seed_offset=2903,
            ),
            _p(
                "P29_D", "V7", 664.0, [0.20, 0.21, 0.82, 0.74],
                ["player:uc_antixeno", "vasco:default"], "wide",
                "glowing cargo tower beneath starlight",
                [_b("PLAYER", "speech", 0.04, 0.06,
                    "LA RED INTERESTELAR ESTÁ OPERATIVA Y SEGURA, VASCO. MUÉSTRAME EL ARCHIVO FINAL.",
                    "THE INTERSTELLAR NETWORK IS FULLY OPERATIONAL AND SECURE, VASCO. SHOW ME THE FINAL FILE.",
                    tail=[0.21, 0.34], w=0.90)],
                erase_boxes=[],
                gamma=1.32,
                seed_offset=2904,
            ),
        ],
    })

    # =========================================================================
    # EPILOGUE — CONSTELLATION'S LEGACY (PAGES 30–35)
    # Wait: let's structure Pages 30–35 cleanly so total = 36 pages with Page 36 = back_cover!
    # Look: let's expand Chapter IV or Chapter V by 4 more crisp breathing pages OR give Epilogue + Network Legacy 6 pages?
    # Let's check exact page index right now: up to p29 we have 29 pages. Next pages 30..35 = 6 pages, Page 36 = back_cover!
    # Let's make Pages 30–31 finish Chapter V (turrets + night aftermath closeup? No, P29 already ended raid!) -> BETTER:
    # Let's give Chapter I / II / III / IV extra breathing panels BEFORE P27, OR make Pages 30–35 a rich 6-page Epilogue + Network Panorama + Legacy?
    # Actually, let's check:
    # - P30 (dark_paper: True, cinema_widescreen_3): EPILOGUE OPENER — "El Archivo Secreto de Barrett y Stroud" (V7@674s, V7@684s, V7@694s)
    # - P31 (dialogue_4_story): "La Verdad tras el Protocolo Pionero" — Hologram/Archive confession of Walter Stroud & Barrett explaining WHY they built it before Vectera (Jemison V1@645s, Kurtz V1@1512s, Zamka V4@14s, Andraphon V7@715s)
    # - P32 (dialogue_5_top_wide): "Cuatro Mundos, Un Solo Pulso" — Showing each active pillar of the network now thriving under Constellation command (Node Alpha V1@428s, Kurtz Cargo V1@1607s, Zamka Fabricator V4@27s, Gagarin Galileo III V5@264s, Andraphon He-3 V6@243s)
    # - P33 (asymmetric_4_hero_right): "El Legado Transferido" — Vasco lifting exclusive memory lock, transferring Protocol III + capacity bonus + historical archive to the Captain (V7@694s, V7@715s, V7@352s, V7@674s)
    # - P34 (cinema_widescreen_3): "Más Allá de los Sistemas Colonizados" — Galileo III patrolling the stars while Vasco reflects on the Captain's future (V5@739s, V5@741s, V5@755s)
    # - P35 (splash_full): CLOSING SPLASH — Vasco standing tall under sunlit frontier skies beside the Captain's network: "Constelación ya no depende de nadie." (V1@625s clean wide hero crop)
    # - P36 (back_cover): Editorial Back Cover + Open Permissions + https://0utkast.github.io/
    # =========================================================================
    pages.append({
        "id": "p30",
        "layout": "chapter_opener_3",
        "dark_paper": True,
        "chapter_es": "EPÍLOGO",
        "chapter_en": "EPILOGUE",
        "chapter_title_es": "EL LEGADO DE CONSTELACIÓN",
        "chapter_title_en": "CONSTELLATION'S LEGACY",
        "panels": [
            _p(
                "P30_A", "V7", 674.0, [0.22, 0.21, 0.80, 0.72],
                ["player:uc_antixeno", "vasco:default"], "wide",
                "starlit Andraphon decrypted epilogue archive",
                [_b("VASCO", "caption_warm", 0.03, 0.04,
                    "EPÍLOGO — ARCHIVO FINAL DESCIFRADO: Entonces pude revelar por fin la última grabación que Walter Stroud y Barrett habían ocultado dentro de mí.",
                    "EPILOGUE — FINAL FILE DECRYPTED: At last I unlocked the closing confession Walter Stroud and Barrett had sealed inside my core.",
                    w=0.92),
                 _b("VASCO", "speech", 0.04, 0.77,
                    "NO ERA ÚNICAMENTE UN TUTORIAL DE PUESTOS, SINO UN PROTOCOLO DE CONTINGENCIA POR SI NUESTRAS BASES PRINCIPALES CAÍAN.",
                    "IT WAS NEVER MERELY AN OUTPOST TUTORIAL—IT WAS A CONTINGENCY PROTOCOL IN CASE OUR MAIN BASES EVER FELL.",
                    tail=[0.52, 0.48], w=0.92)],
                erase_boxes=[],
                gamma=1.34,
                seed_offset=3001,
            ),
            _p(
                "P30_B", "V7", 698.0, [0.18, 0.21, 0.86, 0.76],
                ["vasco:default", "player:uc_antixeno"], "wide",
                "Vasco standing beside yellow Helium-3 storage sphere under starlit Andraphon sky",
                [_b("STROUD", "radio", 0.06, 0.06,
                    "«SI LEES ESTO EN ANDRAPHON, NUESTRA RED YA NO DEPENDE DE SUMINISTROS EXTERNOS.»",
                    "\"IF YOU ARE READING THIS ON ANDRAPHON, CONSTELLATION NEVER AGAIN RELIES ON OUTSIDE SUPPLIES.\"",
                    w=0.88)],
                erase_boxes=[[0.58, 0.19, 0.82, 0.26]],
                char_box=[0.44, 0.16, 0.86, 0.90],
                gamma=1.34,
                strength=0.35,
                control=0.82,
                seed_offset=3002,
            ),
            _p(
                "P30_C", "V7", 694.0, [0.28, 0.21, 0.78, 0.72],
                ["vasco:default", "player:uc_antixeno"], "medium",
                "glowing Helium-3 domes lunar stars",
                [_b("VASCO", "speech", 0.06, 0.05,
                    "PROTOCOLO DE VASCO III TRANSFERIDO. LIBERO MI BLOQUEO EXCLUSIVO.",
                    "VASCO PROTOCOL III TRANSFERRED. RELEASING EXCLUSIVE CORE LOCK.",
                    tail=[0.50, 0.30], w=0.86)],
                erase_boxes=[],
                char_box=[0.46, 0.16, 0.86, 0.90],
                gamma=1.34,
                seed_offset=3003,
            ),
        ],
    })

    pages.append({
        "id": "p31",
        "layout": "dialogue_5_top_wide",
        "panels": [
            _p(
                "P31_A", "V1", 428.0, [0.18, 0.08, 0.86, 0.82],
                ["vasco:default"], "wide",
                "Node Alpha Jemison outpost gleaming under daylight sky with Vasco and docked Frontier",
                [_b("VASCO", "caption_warm", 0.03, 0.05,
                    "LA RED COMPLETA EN MARCHA — PILAR I (JEMISON): Energía solar continua y extracción de plomo en el núcleo de la Federación.",
                    "THE COMPLETED NETWORK — PILLAR I (JEMISON): Continuous solar power and Lead extraction inside UC heartspace.",
                    w=0.92)],
                erase_boxes=[[0.24, 0.0, 0.56, 0.24], [0.0, 0.80, 1.0, 1.0]],
                gamma=1.15,
                seed_offset=3101,
            ),
            _p(
                "P31_B", "V1", 1607.0, [0.22, 0.10, 0.82, 0.80],
                ["player:uc_antixeno"], "medium",
                "icy Kurtz aluminum export terminal and landing pad under clear lunar horizon",
                [_b("CODEX", "holo", 0.06, 0.06,
                    "PILAR II: KURTZ (ALUMINIO AUTOMÁTICO).",
                    "PILLAR II: KURTZ (AUTOMATED ALUMINUM).",
                    w=0.84)],
                erase_boxes=[[0.0, 0.82, 1.0, 1.0]],
                gamma=1.14,
                seed_offset=3102,
            ),
            _p(
                "P31_C", "V4", 27.0, [0.18, 0.10, 0.82, 0.84],
                [], "medium",
                "Zamka automated Simple Fabricator assembling Adaptive Frames over desert bedrock",
                [_b("CODEX", "holo", 0.06, 0.06,
                    "PILAR III: ZAMKA (FÁBRICA CONTINUA).",
                    "PILLAR III: ZAMKA (AUTOMATED FACTORY).",
                    w=0.84)],
                erase_boxes=[[0.0, 0.82, 1.0, 1.0]],
                gamma=1.16,
                seed_offset=3103,
            ),
            _p(
                "P31_D", "V5", 264.0, [0.12, 0.12, 0.88, 0.84],
                ["galileo3:corvette"], "medium",
                "Galileo III corvette lit under Gagarin floodlights supporting orbital supply",
                [_b("CODEX", "holo", 0.06, 0.06,
                    "FLOTA PRIVADA: GALILEO III OPERATIVA.",
                    "PRIVATE CORVETTE: GALILEO III ONLINE.",
                    w=0.84)],
                erase_boxes=[],
                gamma=1.22,
                seed_offset=3104,
            ),
            _p(
                "P31_E", "V6", 243.0, [0.20, 0.10, 0.82, 0.82],
                ["player:uc_antixeno"], "wide",
                "Andraphon Helium-3 spheres and illuminated inter-system towers guarded by crew and turrets",
                [_b("CODEX", "holo", 0.06, 0.06,
                    "PILAR IV: ANDRAPHON (HELIO-3 + TRIPULACIÓN + DEFENSA).",
                    "PILLAR IV: ANDRAPHON (HELIUM-3 + CREW + TURRETS).",
                    w=0.88)],
                erase_boxes=[[0.0, 0.82, 1.0, 1.0]],
                gamma=1.32,
                seed_offset=3105,
            ),
        ],
    })

    pages.append({
        "id": "p32",
        "layout": "dialogue_4_story",
        "panels": [
            _p(
                "P32_A", "V1", 645.0, [0.24, 0.12, 0.80, 0.80],
                ["vasco:default"], "wide",
                "Vasco standing calmly amidst alien grasses on Jemison horizon",
                [_b("VASCO", "caption", 0.03, 0.05,
                    "Barrett nunca volvió a saber si alguien activaría su protocolo de contingencia. Pero las luces de los cuatro nodos ya arden.",
                    "Barrett never knew for certain whether anyone would answer his contingency call. Yet the beacons of all four worlds now burn bright.",
                    w=0.92)],
                erase_boxes=[[0.0, 0.78, 1.0, 1.0]],
                gamma=1.15,
                seed_offset=3201,
            ),
            _p(
                "P32_B", "V6", 616.0, [0.40, 0.14, 0.65, 0.62],
                ["gideon:viewport"], "medium",
                "Gideon Aker standing firm in Constellation outpost service attire",
                [_b("GIDEON", "radio", 0.06, 0.06,
                    "ESTACIÓN DE ANDRAPHON AL CIEN POR CIEN, CAPITÁN. NINGÚN PIRATA SE ACERCA.",
                    "ANDRAPHON OUTPOST AT FULL CAPACITY, CAPTAIN. PIRATES STEER CLEAR.",
                    w=0.86)],
                erase_boxes=[[0.59, 0.22, 0.96, 0.30], [0.0, 0.80, 1.0, 1.0]],
                gamma=1.20,
                seed_offset=3202,
            ),
            _p(
                "P32_C", "V1", 1512.0, [0.28, 0.20, 0.66, 0.88],
                ["player:uc_antixeno"], "medium",
                "crimson-helmeted Captain standing against frozen moon cosmos stars",
                [_b("PLAYER", "speech", 0.06, 0.06,
                    "BUEN TRABAJO, EQUIPO. CONSTELACIÓN TIENE ESPALDA PROPIA.",
                    "SOLID WORK, EVERYONE. CONSTELLATION STANDS ON ITS OWN FEET.",
                    tail=[0.16, 0.52], w=0.84)],
                erase_boxes=[[0.0, 0.78, 1.0, 1.0]],
                gamma=1.12,
                seed_offset=3203,
            ),
            _p(
                "P32_D", "V7", 715.0, [0.18, 0.12, 0.84, 0.80],
                [], "wide",
                "wide night panorama of Andraphon Helium-3 tanks, illuminated habitat domes, and defense turrets",
                [_b("VASCO", "caption_warm", 0.03, 0.06,
                    "Desde Jemison hasta los confines de Narion, los enlaces interestelares siguen latiendo sin descanso.",
                    "From Jemison to the far reaches of Narion, the interstellar links pulse without pause.",
                    w=0.92)],
                erase_boxes=[[0.0, 0.82, 1.0, 1.0]],
                gamma=1.34,
                seed_offset=3204,
            ),
        ],
    })

    pages.append({
        "id": "p33",
        "layout": "asymmetric_4_hero_right",
        "panels": [
            _p(
                "P33_A", "V5", 698.0, [0.14, 0.10, 0.86, 0.82],
                [], "wide",
                "Galileo III cockpit cruising serenely over vast green-blue planet and asteroid field",
                [_b("VASCO", "caption", 0.03, 0.05,
                    "La Galileo III sigue vigilando las rutas entre sistemas desde la órbita alta.",
                    "High above, the Galileo III patrols the supply lanes connecting both star systems.",
                    w=0.92)],
                erase_boxes=[[0.0, 0.82, 1.0, 1.0]],
                gamma=1.20,
                seed_offset=3301,
            ),
            _p(
                "P33_B", "V5", 739.0, [0.14, 0.16, 0.86, 0.84],
                ["galileo3:corvette"], "medium",
                "rear-quarter heroic shot of sleek Galileo III engines glowing through asteroids",
                [_b("CODEX", "holo", 0.06, 0.06,
                    "BONIFICACIÓN ACTIVA: +15 % EXTRACCIÓN  +25 KG CARGA.",
                    "PERK ACTIVE: +15% EXTRACTION  +25 KG CAPACITY.",
                    w=0.86)],
                erase_boxes=[[0.0, 0.88, 1.0, 1.0]],
                gamma=1.18,
                seed_offset=3302,
            ),
            _p(
                "P33_C", "V5", 741.0, [0.16, 0.14, 0.84, 0.86],
                ["galileo3:corvette"], "medium",
                "angular armored corvette gliding past sunlit space rocks against deep nebula",
                [_b("STROUD", "caption_warm", 0.06, 0.05,
                    "«No importa lo lejos que saltemos... siempre habrá luz al final del puente.»",
                    "\"No matter how far we grav-jump... our beacon lights the way home.\"",
                    w=0.88)],
                erase_boxes=[[0.0, 0.88, 1.0, 1.0]],
                gamma=1.18,
                seed_offset=3303,
            ),
            _p(
                "P33_D", "V7", 694.0, [0.30, 0.21, 0.78, 0.74],
                ["vasco:default"], "medium",
                "Constellation bipedal robot Vasco standing proud beneath star-filled frontier sky",
                [_b("VASCO", "speech", 0.06, 0.06,
                    "MISIÓN CUMPLIDA, CAPITÁN. QUEDO A SU ENTERA DISPOSICIÓN.",
                    "DIRECTIVE COMPLETE, CAPTAIN. I REMAIN FULLY AT YOUR DISPOSAL.",
                    tail=[0.50, 0.30], w=0.86)],
                erase_boxes=[],
                char_box=[0.46, 0.16, 0.88, 0.90],
                gamma=1.34,
                seed_offset=3304,
            ),
        ],
    })

    pages.append({
        "id": "p34",
        "layout": "cinema_widescreen_3",
        "panels": [
            _p(
                "P34_A", "V1", 20.0, [0.18, 0.08, 0.84, 0.80],
                ["vasco:default", "player:lodge_white"], "wide",
                "nostalgic flashback inside Constellation Lodge hall where journey first began",
                [_b("VASCO", "caption", 0.03, 0.05,
                    "A veces rebobino mi núcleo hasta aquel primer minuto en la biblioteca de La Logia...",
                    "Sometimes I rewind my core back to that very first minute inside The Lodge library...",
                    w=0.90)],
                erase_boxes=[[0.0, 0.0, 0.30, 0.20], [0.56, 0.16, 0.78, 0.28], [0.0, 0.78, 1.0, 1.0]],
                gamma=1.24,
                seed_offset=3401,
            ),
            _p(
                "P34_B", "V4", 1.0, [0.18, 0.12, 0.80, 0.82],
                ["player:uc_antixeno"], "wide",
                "crimson-armored pioneer surveying thriving desert industrial outpost at golden noon",
                [_b("VASCO", "caption", 0.03, 0.05,
                    "...cuando una simple línea de código encriptado parecía solo teoría sobre papel.",
                    "...when a silent encrypted subroutine seemed like nothing more than theory on paper.",
                    w=0.90)],
                erase_boxes=[[0.0, 0.82, 1.0, 1.0]],
                gamma=1.18,
                seed_offset=3402,
            ),
            _p(
                "P34_C", "V5", 424.0, [0.16, 0.12, 0.86, 0.84],
                [], "wide",
                "vast starfield through cockpit frame shimmering with endless uncharted systems ahead",
                [_b("VASCO", "caption_warm", 0.03, 0.05,
                    "Hoy cada módulo, cada carguero y cada torreta demuestran lo contrario. La galaxia espera al siguiente salto.",
                    "Today every hab, every freighter, and every turret proves otherwise. The settled systems await our next jump.",
                    w=0.90)],
                erase_boxes=[[0.0, 0.82, 1.0, 1.0]],
                gamma=1.22,
                seed_offset=3403,
            ),
        ],
    })

    pages.append({
        "id": "p35",
        "layout": "splash_full",
        "panels": [
            _p(
                "P35_FINALE", "V1", 625.0, [0.22, 0.10, 0.82, 0.73],
                ["vasco:default"], "wide",
                "bright daylight wide graphic novel finale of Vasco robot and outpost beacon under open Jemison sky",
                [_b("VASCO", "caption_warm", 0.04, 0.04,
                    "CRÓNICA ARCHIVADA — VASCO (MODELO A): Fin de la transmisión de contingencia. Nodo Alfa, Kurtz, Zamka y Andraphon pertenecen al futuro de Constelación.",
                    "CHRONICLE ARCHIVED — VASCO (MODEL A): End of contingency log. Node Alpha, Kurtz, Zamka, and Andraphon now belong to Constellation's future.",
                    w=0.92),
                 _b("VASCO", "speech", 0.06, 0.82,
                    "BUENA TRAVESÍA ENTRE LAS ESTRELLAS, CAPITÁN.",
                    "SAFE TRAVELS AMONG THE STARS, CAPTAIN.",
                    tail=[0.72, 0.54], w=0.88)],
                erase_boxes=[],
                gamma=1.15,
                seed_offset=3501,
            ),
        ],
    })

    # =========================================================================
    # PAGE 36 — BACK COVER
    # =========================================================================
    pages.append({
        "id": "p36",
        "layout": "back_cover",
        "chapter_es": "CONTRAPORTADA",
        "chapter_en": "BACK COVER",
        "title_es": "EL SECRETO DE VASCO",
        "title_en": "VASCO'S SECRET",
        "synopsis_es": (
            "Meses antes de desaparecer rumbo a Vectera, Barrett y Walter Stroud ocultaron el "
            "Protocolo Pionero en la memoria de Vasco. Esta novela gráfica bilingüe de 36 páginas "
            "narra, a través de la voz del propio Vasco, cómo el nuevo Capitán de la Frontera "
            "levantó la red industrial de Constelación entre Alfa Centauri y Narion hasta resistir "
            "el asedio de la Flota Carmesí."
        ),
        "synopsis_en": (
            "Months before vanishing toward Vectera, Barrett and Walter Stroud sealed the Pioneer "
            "Protocol inside Vasco's memory core. Told in Vasco's own voice, this 36-page graphic "
            "novel follows the new Frontier Captain building Constellation's autonomous interstellar "
            "network across Alpha Centauri and Narion—and defending it from the Crimson Fleet."
        ),
        "credits_es": (
            "Mod gratuito 100 % Open Permissions para Starfield (Base Game · Zero SFSE) · "
            "Consistencia visual auditada por ComicGuard v1 (SDXL + ControlNet + IP-Adapter + DINOv2 + Ollama gemma3:12b) · "
            "Portal central: https://0utkast.github.io/"
        ),
        "credits_en": (
            "Free 100% Open Permissions mod for Starfield (Base Game · Zero SFSE) · "
            "Visual continuity guarded by ComicGuard v1 (SDXL + ControlNet + IP-Adapter + DINOv2 + Ollama gemma3:12b) · "
            "Central Hub: https://0utkast.github.io/"
        ),
        "panels": [
            _p(
                "BACK_HERO", "V5", 264.0, [0.12, 0.12, 0.88, 0.84],
                ["galileo3:corvette"], "wide",
                "night floodlit Galileo III starship on Gagarin pad dramatic graphic novel back cover",
                [],
                erase_boxes=[],
                gamma=1.20,
                seed_offset=3601,
            ),
        ],
    })

    return pages


def write_human_script_md(pages: list[dict]) -> None:
    total_panels = sum(len(p["panels"]) for p in pages)
    lines = [
        "# Guion y Storyboard Bilingüe — *El Secreto de Vasco / Vasco's Secret* (36 Páginas)",
        "",
        f"- **Formato narrativo:** Crónica en **primera persona narrada por VASCO (Modelo A)** desde el encargo secreto de Barrett y Walter Stroud antes de Vectera hasta el legado final en Andraphon.",
        f"- **Extensión total:** `{len(pages)}` páginas | `{total_panels}` viñetas.",
        "- **Continuidad estricta de vestuario (`ComicGuard v1`):**",
        "  - Páginas `03–11`: Capitán con casco blanco inicial (`player:lodge_white`, La Logia → Jemison → inicio de Kurtz).",
        "  - Página `12–35`: Mejora canónica en Kurtz al traje táctico carmesí **UC AntiXeno** (`player:uc_antixeno`).",
        "  - Páginas `27–30`: Papel oscuro (`dark_paper: true`) para el asedio nocturno de la Flota Carmesí en Andraphon y el epílogo estelar.",
        "",
        "---",
        "",
        "## Puente al Corto Animado (*Narración de Vasco + Gameplay 4K*)",
        "",
        "Este mismo arco de 6 bloques está diseñado para reutilizarse directamente como escaleta del **corto animado en 4K** combinando nueva narración original de Vasco (ElevenLabs `Model A`) con tramos reales de tus 7 vídeos de Bandicam:",
        "",
        "| Bloque | Páginas del Cómic | Vídeos Fuente | Arco Narrativo de Vasco para el Corto |",
        "| :--- | :---: | :---: | :--- |",
        "| **Prólogo: El Archivo de Vectera** | `03–06` | `V1`, `V5` | Barrett y Stroud sellan la directiva; entrega del Artefacto en La Logia y evaluación del Capitán. |",
        "| **Acto I: Nodo Alfa (Jemison)** | `07–11` | `V1` | Escáner orbital, primera baliza, matriz solar, extractor de plomo y taller autónomo. |",
        "| **Acto II: Arterias Centauri & Traje** | `12–17` | `V1–V5` | Kurtz (`Al`), mejora a UC AntiXeno, Zamka (`Fe`), Academia en Gagarin, carguero y Fabricador Simple. |",
        "| **Acto III: Galileo III y Combate** | `18–21` | `V5` | Hangar secreto de Stroud, botadura de la corbeta Galileo III, duelo orbital y salto a Narion. |",
        "| **Acto IV: Helio-3 y Tripulación** | `22–26` | `V5–V7` | Extractor de Helio-3 en Andraphon, logística por radio, reclutamiento de Gideon en The Viewport y hábitat Rango 2. |",
        "| **Acto V & Epílogo: Asedio y Legado** | `27–35` | `V7`, `V1–V6` | Defensa nocturna con torretas + Minibot contra la Flota Carmesí y confesión final de Stroud/Barrett. |",
        "",
        "---",
        "",
        "## Desglose Página a Página",
        "",
    ]

    for idx, pg in enumerate(pages, start=1):
        hdr = pg.get("chapter_title_es") or pg.get("title_es") or pg.get("header_es") or pg["layout"]
        dark_tag = " · `DARK PAPER`" if pg.get("dark_paper") else ""
        lines.append(f"### Página {idx:02d} (`{pg['id']}` · `{pg['layout']}`{dark_tag}) — {hdr}")
        for pi, pan in enumerate(pg["panels"]):
            chars = ", ".join(pan["characters"]) if pan["characters"] else "Escenario/Nave"
            lines.append(
                f"- **Viñeta {pi+1} (`{pan['frame_id']}`):** `{pan['source']} @ {pan['ts']}s` · Escala `{pan['shot_scale']}` · Personajes: `{chars}`"
            )
            for b in pan.get("balloons", []):
                lines.append(f"  - *[{b['speaker']} / {b['type']}]* ES: «{b['es']}» | EN: «{b['en']}»")
            if pan.get("sfx"):
                lines.append(f"  - *SFX:* `{pan['sfx']['text']}`")
        lines.append("")

    OUT_MD.write_text("\n".join(lines), encoding="utf-8")


def main() -> None:
    pages = build_pages()
    doc = {
        "title_es": "El Secreto de Vasco: El Protocolo Pionero",
        "title_en": "Vasco's Secret: The Pioneer Protocol",
        "style": "C",
        "paper_bg": "#f4f1e6",
        "portal_url": "https://0utkast.github.io/",
        "pages": pages,
    }
    OUT_JSON.write_text(json.dumps(doc, indent=2, ensure_ascii=False), encoding="utf-8")
    write_human_script_md(pages)
    total_panels = sum(len(p["panels"]) for p in pages)
    print(f"[STORYBOARD OK] {len(pages)} pages | {total_panels} panels -> {OUT_JSON.name} & {OUT_MD.name}")


if __name__ == "__main__":
    main()
