"""
Generates ElSecretoDeVasco.esm Act I ("El secreto de Vasco")
100% programmatically via Spriggit.Yaml.Starfield (Mutagen 0.41.0).

Small Master [Master, Light], zero external dependencies beyond Starfield.esm,
and zero destructive edits to vanilla NPCs or interior cells:
- Hooks Crew_Elite_Vasco (0057BB:Starfield.esm) strictly via QuestReferenceAlias
- Uses RobotModelAVasco (000057BC:Starfield.esm) + PlayerVoiceMale01/Female01
- MagicEffect 000810 + Ingestible 000811 Transceptor de Constelacion (0 kg)
- Messages 000830..000845 (Xbox controller prompts, exact COBJ recipes)
- Quest 000820 ElSecretoDeVasco_Quest (MQ101 Stage 1800 gate, Stages 10..100, Objectives 10..80 + Supply 201..205, 8 Aliases)
- DialogTopics: 000851..000860 (16 Vasco lines), 000871..000875 (5 Player lines M/F)
"""

from __future__ import annotations

import shutil
import struct
import subprocess
import sys
import zlib
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")

MOD_ROOT = Path(__file__).resolve().parent
WORKSPACE_DIR = MOD_ROOT.parent.parent
sys.path.insert(0, str(WORKSPACE_DIR / "scripts"))

import sf_config as cfg  # noqa: E402

MOD_KEY = "ElSecretoDeVasco.esm"
SPRIGGIT_SRC = cfg.BUILD_DIR / "el_secreto_de_vasco" / "spriggit_src"
ROUNDTRIP_DIR = cfg.BUILD_DIR / "el_secreto_de_vasco" / "roundtrip_check"
OUT_ESM = MOD_ROOT / "plugin" / MOD_KEY


def _rmtree_long(path: Path) -> None:
    if not path.exists():
        return
    resolved = path.resolve()
    unc = f"\\\\?\\{resolved}"
    shutil.rmtree(unc)


def _write_yaml(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content.lstrip("\n"), encoding="utf-8")


def _yq(text: str) -> str:
    """Return a single-quoted YAML scalar safe for colons, accents, and apostrophes."""
    return "'" + text.replace("'", "''") + "'"


def _yaml_block(text: str, indent: int = 4) -> str:
    pad = " " * indent
    lines = text.strip("\n").splitlines()
    return "\n".join(pad + ln if ln else "" for ln in lines)


def _wem_id_from_fid(info_fid: str) -> int:
    return int(f"FE{info_fid}", 16)


def _write_message(
    form_id_hex: str,
    editor_id: str,
    title: str,
    body: str,
    is_box: bool = True,
    display_time: int = 2,
    buttons: list[str] | None = None,
) -> None:
    flags_block = "Flags:\n- MessageBox\n" if is_box else ""
    display_time_block = "" if is_box else f"DisplayTime: {display_time}\n"
    name_block = f"Name:\n  TargetLanguage: English\n  Value: |\n{_yaml_block(title, 4)}\n" if title else ""
    btn_block = ""
    if buttons:
        parts = ["MenuButtons:"]
        for b in buttons:
            parts.append("- Text:")
            parts.append("    TargetLanguage: English")
            parts.append(f"    Value: {_yq(b)}")
        btn_block = "\n".join(parts) + "\n"

    _write_yaml(
        SPRIGGIT_SRC / "Messages" / f"{editor_id} - {form_id_hex}_{MOD_KEY}.yaml",
        f"""FormKey: {form_id_hex}:{MOD_KEY}
EditorID: {editor_id}
FormVersion: 582
Description:
  TargetLanguage: English
  Value: |
{_yaml_block(body, 4)}
{name_block}{flags_block}{display_time_block}BNAM: 4294967295
{btn_block}""",
    )


def _write_custom_topic(
    q_dir: Path,
    topic_fid: str,
    editor_id: str,
    info_fid: str,
    text: str,
    speaker_npc_fid: str | None = None,
    quest_fid: str = "000820",
) -> None:
    t_dir = q_dir / "DialogTopics" / f"{topic_fid}_{MOD_KEY}"
    _write_yaml(
        t_dir / "RecordData.yaml",
        f"""FormKey: {topic_fid}:{MOD_KEY}
EditorID: {editor_id}
FormVersion: 582
Quest: {quest_fid}:{MOD_KEY}
Category: Scene
Subtype: CustomScene
SubtypeName: CustomScene
TopicInfoList:
- {info_fid}:{MOD_KEY}
""",
    )
    cond_block = "Conditions: []"
    if speaker_npc_fid:
        cond_block = f"""Conditions:
- MutagenObjectType: ConditionFloat
  Data:
    MutagenObjectType: GetIsIDConditionData
    FirstParameter: {speaker_npc_fid}
  ComparisonValue: 1"""
    _write_yaml(
        t_dir / "Responses" / f"{info_fid}_{MOD_KEY}.yaml",
        f"""FormKey: {info_fid}:{MOD_KEY}
FormVersion: 582
Flags: {{}}
Responses:
- Emotion: None
  WEMFile: {_wem_id_from_fid(info_fid)}
  EmotionOut: -1
  ResponseText:
    TargetLanguage: English
    Value: {_yq(text.strip())}
  ScriptNotes: ''
  Edits: ''
  AlternateLipText: ''
{cond_block}
StartScenePhase: ''
SubtitlePriority: High
""",
    )


def generate_spriggit_tree() -> None:
    _rmtree_long(SPRIGGIT_SRC)
    SPRIGGIT_SRC.mkdir(parents=True, exist_ok=True)

    # 1. ModHeader (Small Master, solo Starfield.esm)
    _write_yaml(
        SPRIGGIT_SRC / "RecordData.yaml",
        f"""
SpriggitSource:
  PackageName: Spriggit.Yaml.Starfield
  Version: 0.41.0
ModKey: {MOD_KEY}
GameRelease: Starfield
ModHeader:
  Flags:
  - Master
  - Light
  FormVersion: 582
  Author: 0utKast
  Description: El secreto de Vasco (Acto I, Acto II y Acto III) - Campaña guiada de producción, enlaces de carga, tripulación, defensa y red interestelar con Vasco, voces ES originales y progresión imperativa.
  MasterReferences:
  - Master: Starfield.esm
  Branch: Main
""",
    )

    # 1b. Custom Faction Keyword 000805 (Creations custom quest icon hook -> VascoPioneerIcon)
    _write_yaml(
        SPRIGGIT_SRC / "Keywords" / f"FactionTypeVascoPionero - 000805_{MOD_KEY}.yaml",
        f"""
FormKey: 000805:{MOD_KEY}
EditorID: FactionTypeVascoPionero
FormVersion: 582
Color: '#00FFFFFF'
Type: Faction
FNAM: 0x00000000
Name:
  TargetLanguage: English
  Value: 'Protocolo Pionero'
FlashLinkageName: VascoPioneerIcon
""",
    )

    # 1c. Silent Vasco AI Packages (000818 Follow, 000819 Wait) to prevent vanilla greetings/idle chatter
    _write_yaml(
        SPRIGGIT_SRC / "Packages" / f"ElSecretoDeVasco_VascoFollowPkg - 000818_{MOD_KEY}.yaml",
        f"""
FormKey: 000818:{MOD_KEY}
EditorID: ElSecretoDeVasco_VascoFollowPkg
FormVersion: 582
Flags:
- AllowSwimming
Type: Package
PreferredSpeed: Run
InterruptFlags:
- OffForImportantScene
ScheduleDayOfWeek: Any
ScheduleHour: -1
ScheduleMinute: -1
Unknown3: 0x000000
OwnerQuest: 000820:{MOD_KEY}
PackageTemplate: 09C176:Starfield.esm
DataInputVersion: 2
Data:
- Key: 0
  Value:
    MutagenObjectType: PackageDataTarget
    Type: SingleRef
    Target:
      MutagenObjectType: PackageTargetSpecificReference
      Reference: 000014:Starfield.esm
- Key: 1
  Value:
    MutagenObjectType: PackageDataFloat
    Data: 2.2
- Key: 2
  Value:
    MutagenObjectType: PackageDataFloat
    Data: 4.5
- Key: 4
  Value:
    MutagenObjectType: PackageDataBool
    Data: True
- Key: 6
  Value:
    MutagenObjectType: PackageDataBool
    Data: True
PackageGroup: FollowPlayer
OnBegin:
  Topics:
  - MutagenObjectType: TopicReference
OnEnd:
  Topics:
  - MutagenObjectType: TopicReference
OnChange:
  Topics:
  - MutagenObjectType: TopicReference
""",
    )
    _write_yaml(
        SPRIGGIT_SRC / "Packages" / f"ElSecretoDeVasco_VascoSilentWaitPkg - 000819_{MOD_KEY}.yaml",
        f"""
FormKey: 000819:{MOD_KEY}
EditorID: ElSecretoDeVasco_VascoSilentWaitPkg
FormVersion: 582
Type: Package
PreferredSpeed: Walk
InterruptFlags:
- OffForImportantScene
ScheduleDayOfWeek: Any
ScheduleHour: -1
ScheduleMinute: -1
Unknown3: 0x000000
OwnerQuest: 000820:{MOD_KEY}
PackageTemplate: 002CB0:Starfield.esm
DataInputVersion: 2
Data:
- Key: 1
  Value:
    MutagenObjectType: PackageDataLocation
    Location:
      Target:
        MutagenObjectType: LocationFallback
        Type: NearSelf
- Key: 3
  Value:
    MutagenObjectType: PackageDataBool
    Data: False
- Key: 5
  Value:
    MutagenObjectType: PackageDataBool
    Data: False
- Key: 7
  Value:
    MutagenObjectType: PackageDataBool
    Data: False
- Key: 8
  Value:
    MutagenObjectType: PackageDataBool
    Data: False
OnBegin:
  Topics:
  - MutagenObjectType: TopicReference
OnEnd:
  Topics:
  - MutagenObjectType: TopicReference
OnChange:
  Topics:
  - MutagenObjectType: TopicReference
""",
    )

    # 2. MagicEffect + Ingestible (Transceptor de Constelación, 0 kg)
    _write_yaml(
        SPRIGGIT_SRC / "MagicEffects" / f"ElSecretoDeVasco_TransceiverEffect - 000810_{MOD_KEY}.yaml",
        f"""
FormKey: 000810:{MOD_KEY}
EditorID: ElSecretoDeVasco_TransceiverEffect
FormVersion: 582
VirtualMachineAdapter:
  Scripts:
  - Name: ElSecretoDeVasco_TransceiverScript
    Properties:
    - MutagenObjectType: ScriptObjectProperty
      Name: ControllerQuest
      Object: 000820:{MOD_KEY}
    - MutagenObjectType: ScriptObjectProperty
      Name: TransceiverItem
      Object: 000811:{MOD_KEY}
Name:
  TargetLanguage: English
  Value: Enlace con Vasco
Archetype:
  MutagenObjectType: MagicEffectArchetype
  Type: Script
Flags:
- Recover
- NoHitEvent
- NoDuration
- NoMagnitude
- NoArea
- HideInUI
- NoRecast
- Painless
- NoHitEffect
- NoDeathDispel
Description:
  TargetLanguage: English
  Value: Abre el transceptor de Constelación para consultar el protocolo actual de Vasco, materiales y recetas.
""",
    )
    _write_yaml(
        SPRIGGIT_SRC / "Ingestibles" / f"ElSecretoDeVasco_Transceiver - 000811_{MOD_KEY}.yaml",
        f"""
FormKey: 000811:{MOD_KEY}
EditorID: ElSecretoDeVasco_Transceiver
FormVersion: 582
Transforms:
  Inventory: 0162A7:Starfield.esm
Name:
  TargetLanguage: English
  Value: Transceptor de Constelación
Model:
  File: Items\\DataSlate\\DataSlate01.nif
  LightLayer: 1
Weight: 0
Value: 0
Description:
  TargetLanguage: English
  Value: Enlace de campo con Vasco (Ayuda o Favoritos [Y] -> Cruceta). Consulta el paso actual, inventario + bodega de la nave y recetas de puestos.
Effects:
- BaseEffect: 000810:{MOD_KEY}
  Data: {{}}
""",
    )

    # 2b. Passive non-stackable Carry Weight Abilities (Protocolo de Vasco I-III)
    for ab_fid, ab_edid, ab_name, ab_desc in (
        (
            "00081A",
            "ElSecretoDeVasco_AbProtocolo1",
            "Protocolo de Vasco I",
            "Aumenta permanentemente la capacidad de carga en +25 kg (no acumulable entre universos NG+).",
        ),
        (
            "00081B",
            "ElSecretoDeVasco_AbProtocolo2",
            "Protocolo de Vasco II",
            "Aumenta permanentemente la capacidad de carga en +25 kg adicionales (no acumulable entre universos NG+).",
        ),
        (
            "00081C",
            "ElSecretoDeVasco_AbProtocolo3",
            "Protocolo de Vasco III",
            "Aumenta permanentemente la capacidad de carga en +25 kg adicionales, hasta un máximo de +75 kg en total (no acumulable entre universos NG+).",
        ),
    ):
        _write_yaml(
            SPRIGGIT_SRC / "Spells" / f"{ab_edid} - {ab_fid}_{MOD_KEY}.yaml",
            f"""
FormKey: {ab_fid}:{MOD_KEY}
EditorID: {ab_edid}
FormVersion: 582
Name:
  TargetLanguage: English
  Value: '{ab_name}'
Description:
  TargetLanguage: English
  Value: '{ab_desc}'
Type:
- Ability
Effects:
- BaseEffect: 04B24F:Starfield.esm
  Data:
    Magnitude: 25
""",
        )

    # 3. Messages 000830..000848
    _write_message(
        "000830",
        "ElSecretoDeVasco_MsgVascoStartMenu",
        "Vasco - Protocolo Pionero (Encriptado)",
        (
            "Se ha detectado una subrutina encriptada de Constelación en el núcleo de memoria de Vasco.\n\n"
            "Lista completa de materiales para la Capa 01 (Jemison):\n"
            "- 28 Aluminio (Al), 14 Hierro (Fe), 7 Sellador, 3 Cobre (Cu)\n"
            "- 3 Marcos dinámicos, 2 Berilio (Be), 2 Tungsteno (W) (+ 8 Plomo minado en Jemison)\n\n"
            "Elige cómo proceder:"
        ),
        is_box=True,
        buttons=[
            "Escuchar la directiva encriptada de Vasco",
            "Hablar normalmente con Vasco",
            "Ahora no",
        ],
    )
    _write_message(
        "000831",
        "ElSecretoDeVasco_MsgOtherCompanionLocked",
        "Acompañante Exclusivo en Curso",
        "Otro miembro de la tripulación está bloqueado actualmente por una misión prioritaria.\n\nTermina ese encargo primero para que Vasco pueda enlazarse como tu compañero exclusivo durante el Acto I.",
        is_box=True,
        buttons=["Entendido"],
    )
    _write_message(
        "000832",
        "ElSecretoDeVasco_MsgTransceiverMenu",
        "Transceptor de Constelación (Vasco)",
        "Enlace de campo activo (fíjalo en Favoritos [Y] -> Cruceta o tecla rápida para abrirlo en cualquier momento):",
        is_box=True,
        buttons=[
            "Leer instrucciones del paso actual",
            "Volver a oír a Vasco (con voz)",
            "Materiales que llevo (+ bodega nave)",
            "¿Dónde consigo un material? (Vasco)",
            "Recetas y dónde conseguir piezas",
            "Llamar a Vasco junto a mí",
            "Cerrar",
        ],
    )
    _write_message("000833", "ElSecretoDeVasco_MsgStep10Detail", "Paso actual: La Logia", "Habla con Vasco en La Logia para iniciar la directiva encriptada Protocolo Pionero.", is_box=True, buttons=["Cerrar", "Volver"])
    _write_message("000834", "ElSecretoDeVasco_MsgStep20Detail", "Paso actual: Despegar a órbita", "Sube a tu nave en el Espaciopuerto, siéntate al mando [A] y despega [X] a la órbita de Jemison.\n(Marca el Transceptor de Constelación en Favoritos [Y] para abrirlo con la Cruceta).", is_box=True, buttons=["Cerrar", "Volver"])
    _write_message("000835", "ElSecretoDeVasco_MsgStep30Detail", "Paso actual: Escanear Jemison", "Desde la órbita de Jemison, abre el Mapa Estelar y pulsa [LB] para escanear sus depósitos minerales.\n(Desde una ciudad a pie el juego no muestra los minerales ni deja aterrizar en zonas nuevas).\nSi ya habías escaneado Jemison antes, elige una zona con Plomo (Pb) y aterriza directamente.", is_box=True, buttons=["Cerrar", "Volver"])
    _write_message("000836", "ElSecretoDeVasco_MsgStep35Detail", "Paso actual: Aterrizar en Plomo", "En el mapa escaneado de Jemison, selecciona con [A] una zona con PLOMO (Pb) fuera de Nueva Atlántida y pulsa [X] para aterrizar.", is_box=True, buttons=["Cerrar", "Volver"])
    _write_message("000837", "ElSecretoDeVasco_MsgStep40Detail", "Paso actual: Plantar la Baliza", "Sal de la nave, aléjate de la rampa y abre el escáner [LB].\n\nIMPORTANTE: NO hace falta buscar rocas sueltas (esas solo son para picar a mano). Los extractores usan las manchas grandes de color subterráneas del suelo.\n\nTruco infalible: pulsa [X] para llevar la baliza en la mano y camina mirando la lista de recursos disponibles arriba a la izquierda. En cuanto aparezca Plomo (Pb), pulsa [A] para fundar el puesto.", is_box=True, buttons=["Cerrar", "Volver"])
    _write_message("000838", "ElSecretoDeVasco_MsgStep50Detail", "Paso actual: Extractor de Plomo", "Pestaña Extractores ([LB]/[RB]) -> coloca un Extractor de Plomo sobre la veta con [A].\nCoste: 5 Hierro + 4 Aluminio + 2 Tungsteno.\nPulsa [Vista] para usar cámara aérea.", is_box=True, buttons=["Cerrar", "Volver"])
    _write_message("000839", "ElSecretoDeVasco_MsgStep60Detail", "Paso actual: Matriz solar", "Pestaña Energía ([LB]/[RB]) -> coloca 1 Matriz solar con [A].\nCoste: 4 Aluminio + 3 Cobre + 2 Berilio.\nAlimenta automáticamente todo el círculo sin cables.", is_box=True, buttons=["Cerrar", "Volver"])
    _write_message("00083A", "ElSecretoDeVasco_MsgStep70Detail", "Paso actual: Almacén: sólido", "4 almacenes según estado: Sólido (minerales), Líquido (agua), Gas y Almacén: pequeño/mediano/grande (piezas fabricadas).\nEvita que el extractor se detenga al llenarse.\nPestaña Capacidad [LB]/[RB] -> Almacén: sólido [A] en terreno llano, cerca del extractor o de tu nave.\nCoste: 3 Marcos dinámicos + 6 Hierro + 5 Aluminio.", is_box=True, buttons=["Cerrar", "Volver"])
    _write_message("00083B", "ElSecretoDeVasco_MsgStep75Detail", "Paso actual: Enlace de Salida", "Pulsa [B] (toque corto) para entrar en Modo Modificar.\nApunta al Extractor -> pulsa [RT] (Crear enlace de salida) -> apunta al Almacén: sólido -> pulsa [A].", is_box=True, buttons=["Cerrar", "Volver"])
    _write_message("00083C", "ElSecretoDeVasco_MsgStep80Detail", "Paso actual: Esclusa + Cuarto + Mesa", "1. Estructuras -> coloca Esclusa (3 Al, 2 Pb, 3 Sellador) + acopla Cuarto pequeño (8 Al, 6 Pb, 4 Sellador).\n2. Entra dentro y en Artesanía pon una Mesa de trabajo industrial (4 Al, 3 Fe).\n\nTruco clave para futuras lunas: siempre que tengas los ingredientes (y 4 Al + 3 Fe para la mesa), puedes montar una Mesa industrial en cualquier puesto para fabricar Marcos dinámicos o Cables de ingravidez al instante sin viajar a Jemison.", is_box=True, buttons=["Cerrar", "Volver"])
    _write_message(
        "00083D",
        "ElSecretoDeVasco_MsgAct1Complete",
        "Capa 01 Descifrada - Nodo Alfa",
        (
            "Los sensores de Vasco han certificado tu primer puesto autosuficiente.\n\n"
            "Recompensas recibidas:\n"
            "- Perk permanente: Protocolo de Vasco I (+15 % ritmo de extracción, +25 kg capacidad de carga)\n"
            "- 4.500 créditos del fondo cifrado de Constelación y 500 XP\n\n"
            "Adelanto Capa 02: el puesto ya extrae Plomo, pero la Capa 02 te enseñará a viajar a otras lunas, conectar enlaces de carga y fabricar Marcos Dinámicos automáticamente. Vasco queda relevado del enlace exclusivo y disponible: habla con él o usa el Transceptor cuando quieras iniciar el Acto II."
        ),
        is_box=True,
        buttons=["Perfecto"],
    )
    _write_message(
        "00083E",
        "ElSecretoDeVasco_MsgSupplyCheck",
        "Materiales (Inventario + Bodega Nave)",
        (
            "- Plomo (Pb): %.0f   | Hierro (Fe): %.0f\n"
            "- Aluminio (Al): %.0f | Marcos Dinámicos: %.0f\n"
            "- Cobre (Cu): %.0f   | Berilio (Be): %.0f\n"
            "- Tungsteno (W): %.0f | Sellador: %.0f\n\n"
            "Total Capa 01 (Jemison): 28 Al, 14 Fe, 8 Pb (en Jemison), 7 Sellador, 3 Cu, 3 Marcos dinámicos, 2 Be, 2 W."
        ),
        is_box=True,
        buttons=["Cerrar", "Volver"],
    )
    _write_message(
        "00083F",
        "ElSecretoDeVasco_MsgRecipeMenu",
        "Recetas y Dónde Conseguir Piezas",
        "Elige qué material o estructura quieres revisar:",
        is_box=True,
        buttons=[
            "Marcos dinámicos (Almacén)",
            "Extractor de Plomo (5 Fe, 4 Al, 2 W)",
            "Matriz solar (4 Al, 3 Cu, 2 Be)",
            "Esclusa + Cuarto + Mesa industrial",
            "Volver",
            "Cerrar",
        ],
    )
    _write_message(
        "000840",
        "ElSecretoDeVasco_MsgRecipeMarcos",
        "Cómo conseguir Marcos dinámicos",
        (
            "ALMACÉN: SÓLIDO necesita: 3 Marcos dinámicos + 6 Hierro + 5 Aluminio.\n\n"
            "1. FABRICAR EN EL TALLER DE LA LOGIA (gratis): 1 Hierro + 1 Aluminio cada marco.\n"
            "   Las 6 mesas del sótano (Armas, Trajes, Farmacéutica, Cocina, Investigación y Mesa de trabajo industrial detrás de la de Investigación) comparten automáticamente tu inventario y la bodega de la nave.\n"
            "2. COMPRAR: Amoli en Jemison Mercantile (Espaciopuerto) o Wen en Centro de distribución de las CU (Distrito Comercial).\n"
            "3. MINAR: Aluminio en luna Kurtz (órbita Jemison) y Hierro en luna Zamka (Alpha Centauri)."
        ),
        is_box=True,
        buttons=["Cerrar", "Volver"],
    )
    _write_message(
        "000841",
        "ElSecretoDeVasco_MsgRecipeExtractor",
        "Extractor de Plomo: 5 Fe + 4 Al + 2 W",
        (
            "- Hierro (Fe): tiendas de Nueva Atlántida o minar en Zamka.\n"
            "- Aluminio (Al): tiendas de Nueva Atlántida o minar en Kurtz.\n"
            "- Tungsteno (W): Jemison Mercantile (Amoli) o Centro de distribución de las CU (Wen)."
        ),
        is_box=True,
        buttons=["Cerrar", "Volver"],
    )
    _write_message(
        "000842",
        "ElSecretoDeVasco_MsgRecipeEnergia",
        "Matriz solar: 4 Al + 3 Cu + 2 Be",
        (
            "- Aluminio (Al): Jemison Mercantile, Centro de distribución de las CU o luna Kurtz.\n"
            "- Cobre (Cu) y Berilio (Be): Jemison Mercantile (Amoli) o Centro de distribución de las CU (Wen). Si se agota el stock, espera 24-48h en un banco."
        ),
        is_box=True,
        buttons=["Cerrar", "Volver"],
    )
    _write_message(
        "000843",
        "ElSecretoDeVasco_MsgRecipeRefugio",
        "Esclusa + Cuarto + Mesa industrial",
        (
            "- Esclusa: 3 Aluminio + 2 Plomo + 3 Sellador.\n"
            "- Cuarto pequeño: 8 Aluminio + 6 Plomo + 4 Sellador.\n"
            "- Mesa de trabajo industrial: 4 Aluminio + 3 Hierro.\n"
            "(Nota: el Plomo ya lo produce tu propio extractor; el Sellador lo venden Amoli y Wen).\n"
            "Truco portátil: puedes construir una Mesa de trabajo industrial (4 Al + 3 Fe) en cualquier puesto futuro para fabricar piezas sobre la marcha sin regresar a La Logia."
        ),
        is_box=True,
        buttons=["Cerrar", "Volver"],
    )
    _write_message("000844", "ElSecretoDeVasco_HelpFlycam", "", "Pulsa [Vista] para activar la Cámara Aérea (muévete con sticks y cambia pestaña con [LB]/[RB]).", is_box=False, display_time=8)
    _write_message("000845", "ElSecretoDeVasco_HelpOutputLink", "", "Pulsa [B] (Modificar), apunta al Extractor, pulsa [RT] (Crear enlace de salida) y [A] en el Almacén: sólido.", is_box=False, display_time=10)
    _write_message("000846", "ElSecretoDeVasco_MsgVascoCalled", "Vasco", "Vasco ha regresado junto a tu posición.", is_box=False, display_time=3)
    _write_message(
        "000847",
        "ElSecretoDeVasco_MsgVascoTallerMenu",
        "Vasco - Taller de Constelación",
        "Estamos en el taller del sótano de La Logia. ¿Quieres que repase cómo funcionan las mesas de trabajo y cómo fabricar los 3 Marcos Dinámicos?",
        is_box=True,
        buttons=[
            "Explícame las mesas y los Marcos Dinámicos",
            "Ver receta y materiales actuales",
            "Hablar con Vasco (opciones habituales)",
            "Cerrar",
        ],
    )

    _write_message("000848", "ElSecretoDeVasco_HelpTransceiverHotkey", "", "Transceptor de Constelación en Ayuda: márcalo en Favoritos [Y] (Cruceta o tecla rápida) para leer o volver a oír a Vasco en cualquier momento.", is_box=False, display_time=8)

    # 3b. Acto II Messages (000A30..000A4E)
    _write_message(
        "000A30",
        "ElSecretoDeVasco_MsgAct2OfferMenu",
        "Vasco - Protocolo Pionero (Capa 02)",
        (
            "Capa 01 certificada. Vasco está disponible cuando desees descifrar la Capa 02 (La Línea de Suministro: viajes planetarios, Enlaces de cargamento entre Kurtz y Zamka, Fabricante simple y Almacén: pequeño).\n\n"
            "Lista completa de materiales para la Capa 02 (Kurtz + Zamka + Construcción 1):\n"
            "- 68 Al (se extrae en Kurtz), 65 Fe (se extrae en Zamka; lleva ~31 a Kurtz)\n"
            "- 12 Marcos dinám. (9 si ya investigaste Construcción 1), 10 Be, 9 Cu\n"
            "- 9 Cable ingravidez (7 con Constr. 1), 8 W, 5 Ti, 5 Sellador (2 con Constr. 1)"
        ),
        is_box=True,
        buttons=[
            "Iniciar Acto II: Capa 02 (La Línea de Suministro)",
            "Hablar con Vasco (opciones habituales)",
            "Ahora no",
        ],
    )
    _write_message(
        "000A31",
        "ElSecretoDeVasco_MsgAct2TransceiverReady",
        "Transceptor - Capa 02 Lista",
        (
            "La Capa 01 está completada. Puedes iniciar el Acto II ahora o consultar tu resumen anterior.\n\n"
            "Lista completa Capa 02 (Kurtz + Zamka + Constr. 1):\n"
            "- 68 Al (extraído en Kurtz), 65 Fe (en Zamka; lleva ~31 a Kurtz)\n"
            "- 12 Marcos dinám. (9 con Constr. 1), 10 Be, 9 Cu, 9 Cable ingrav. (7 con Constr. 1), 8 W, 5 Ti, 5 Sellador (2 con Constr. 1)"
        ),
        is_box=True,
        buttons=[
            "Iniciar Acto II: Capa 02 (La Línea de Suministro)",
            "Leer resumen del Acto I",
            "Volver a oír el resumen de Vasco",
            "Materiales que llevo (+ bodega nave)",
            "¿Dónde consigo un material? (Vasco)",
            "Recetas y dónde conseguir piezas",
            "Llamar a Vasco junto a mí",
            "Cerrar",
        ],
    )
    _write_message(
        "000A32",
        "ElSecretoDeVasco_MsgAct2TransceiverMenu",
        "Transceptor - Capa 02 (La Línea de Suministro)",
        "Enlace de campo Capa 02 activo. Selecciona una consulta:",
        is_box=True,
        buttons=[
            "Leer instrucciones del paso actual",
            "Volver a oír a Vasco (con voz)",
            "Comprobar requisitos y materiales (activar guía)",
            "¿Dónde consigo un material? (Vasco)",
            "Recetas Capa 02 (Enlace, Fabricante, Almacén)",
            "Llamar a Vasco junto a mí",
            "Cerrar",
        ],
    )
    _write_message("000A33", "ElSecretoDeVasco_MsgAct2Step20Detail", "Capa 02: Viajar a Kurtz", "Sube a tu nave, abre el Mapa Estelar, haz zoom sobre Jemison para ver su luna KURTZ, fíjala como destino y pulsa [X] para viajar a su órbita.", is_box=True, buttons=["Cerrar", "Volver"])
    _write_message("000A34", "ElSecretoDeVasco_MsgAct2Step30Detail", "Capa 02: Escanear Kurtz", "Desde la órbita de Kurtz, abre el Mapa Estelar, pulsa [LB] para escanear los recursos, elige una zona de ALUMINIO (Al) con [A] y pulsa [X] para aterrizar.", is_box=True, buttons=["Cerrar", "Volver"])
    _write_message("000A35", "ElSecretoDeVasco_MsgAct2Step40Detail", "Capa 02: Baliza en Kurtz", "Sal de la nave en Kurtz (baja gravedad), abre el escáner [LB] y pulsa [X] para llevar la baliza en la mano.\nRecuerda: no busques rocas sueltas; camina sobre las manchas coloreadas del suelo mirando la lista arriba a la izquierda hasta que aparezca Aluminio (Al) y pulsa [A].", is_box=True, buttons=["Cerrar", "Volver"])
    _write_message("000A36", "ElSecretoDeVasco_MsgAct2Step50Detail", "Capa 02: Extracción en Kurtz", "En Kurtz: coloca Extractor: aluminio (5 Fe, 4 Al, 2 W) + Matriz solar (4 Al, 3 Cu, 2 Be) + Almacén: sólido (3 Marcos dinámicos, 6 Fe, 5 Al) y crea enlace [B] -> [RT] -> [A] del Extractor al Almacén: sólido.", is_box=True, buttons=["Cerrar", "Volver"])
    _write_message(
        "000A37",
        "ElSecretoDeVasco_MsgAct2Step60Detail",
        "Capa 02: Enlace de cargamento (Kurtz)",
        (
            "Pestaña Varios -> Enlace de cargamento (el 2.º de la lista, sin combustible; NO el intersistema).\n"
            "Coste: 20 Fe, 12 Al, 2 Be, 2 Cable de ingravidez.\n\n"
            "CAJAS DE LA PLATAFORMA:\n"
            "- Caja ROJA (junto a la consola) = 'Enlace carg. saliente' (para ENVIAR fuera de Kurtz).\n"
            "- Caja VERDE (al otro lado) = 'Enlace carg. entrante' (para recibir envíos).\n\n"
            "REGLA DE DIRECCIÓN EN STARFIELD:\n"
            "El botón siempre se llama 'Crear enlace de salida [RT]' y SIEMPRE empieza donde ESTÁ el material hacia donde VIAJA.\n"
            "En Kurtz: Modificar [B] -> apunta al 'Almacén: sólido' de Aluminio -> [RT] -> apunta a la caja ROJA ('Enlace carg. saliente') -> [A]. Vasco verificará el enlace."
        ),
        is_box=True,
        buttons=["Cerrar", "Volver"],
    )
    _write_message("000A38", "ElSecretoDeVasco_MsgAct2Step70Detail", "Capa 02: Viajar a Zamka", "Abre el Mapa Estelar, aléjate al sistema Alpha Centauri, entra en OLIVAS y viaja a su luna ZAMKA.\nEn órbita escanea con [LB], elige HIERRO (Fe) y aterriza [X].", is_box=True, buttons=["Cerrar", "Volver"])
    _write_message("000A39", "ElSecretoDeVasco_MsgAct2Step80Detail", "Capa 02: Baliza en Zamka", "Sal de la nave en Zamka, abre el escáner [LB] y pulsa [X] para llevar la baliza en la mano.\nRecuerda: no hace falta buscar rocas físicas; camina sobre las manchas coloreadas mirando la lista arriba a la izquierda hasta que aparezca Hierro (Fe) y pulsa [A].", is_box=True, buttons=["Cerrar", "Volver"])
    _write_message("000A3A", "ElSecretoDeVasco_MsgAct2Step90Detail", "Capa 02: Nodo de Hierro + Enlace", "En Zamka: coloca Extractor: hierro + energía suficiente + Almacén: sólido enlazado, y construye el segundo Enlace de cargamento en Varios (20 Fe, 12 Al, 2 Be, 2 Cable de ingravidez).", is_box=True, buttons=["Cerrar", "Volver"])
    _write_message("000A3B", "ElSecretoDeVasco_MsgAct2Step100Detail", "Capa 02: Emparejar Ruta Kurtz -> Zamka", "Acércate a la consola de control del Enlace de cargamento de Zamka, pulsa [A], selecciona el puesto de Kurtz y confirma para activar la ruta de carga.", is_box=True, buttons=["Cerrar", "Volver"])
    _write_message("000A3C", "ElSecretoDeVasco_MsgAct2Step110Detail", "Capa 02 - Paso 1: Fabricante simple", "Entra en modo construcción [X] en Zamka, abre la pestaña 'Constructores' -> 'Constructor: básico' y coloca un Fabricante simple.\nMateriales: 8 Aluminio, 3 Cable de ingravidez, 4 Tungsteno y 2 Sellador (recuerda tener energía suficiente).\nIMPORTANTE: tras colocarlo, sal del modo construcción, acércate al terminal del Fabricante simple, pulsa [A] y selecciona la receta 'Marco dinámico'.\n(Si no aparece en Constructores, investiga antes 'Construcción 1' en Desarrollo de puestos).", is_box=True, buttons=["Cerrar", "Volver"])
    _write_message("000A81", "ElSecretoDeVasco_MsgAct2Step112Detail", "Capa 02 - Paso 2: Almacén: pequeño", "Los marcos dinámicos son piezas fabricadas y necesitan un almacén de mercancías.\nEn modo construcción [X], ve a la pestaña 'Capacidad' y coloca un Almacén: pequeño junto al Fabricante simple.\nMateriales: 3 Marcos dinámicos, 6 Aluminio y 5 Titanio.", is_box=True, buttons=["Cerrar", "Volver"])
    _write_message(
        "000A82",
        "ElSecretoDeVasco_MsgAct2Step114Detail",
        "Capa 02 - Paso 3: Conectar los 3 enlaces",
        (
            "REGLA CLAVE EN ZAMKA:\n"
            "La acción siempre se llama 'Crear enlace de salida [RT]' porque el material SALE del origen hacia el destino.\n"
            "NO enlaces nunca desde el Fabricante hacia el Enlace de cargamento ni toques la caja ROJA ('Enlace carg. saliente'), o enviarás tus Marcos dinámicos de vuelta a Kurtz.\n\n"
            "Conecta estos 3 enlaces en este orden y dirección ([B] -> [RT] en origen -> [A] en destino):\n"
            "1. Almacén: sólido (Hierro) [RT] -> Fabricante simple [A].\n"
            "2. Caja VERDE 'Enlace carg. entrante' (Aluminio de Kurtz) [RT] -> Fabricante simple [A].\n"
            "   (Sí: pulsa 'Crear enlace de salida' sobre la caja VERDE entrante para que el Aluminio salga hacia el Fabricante.)\n"
            "3. Fabricante simple [RT] -> Almacén: pequeño [A].\n\n"
            "Nota: mientras el Extractor tiene enlace verde hacia su almacén, su inventario siempre marca 0/10 porque vacía al instante; es normal."
        ),
        is_box=True,
        buttons=["Cerrar", "Volver"],
    )
    _write_message(
        "000A3D",
        "ElSecretoDeVasco_MsgAct2Step115Detail",
        "Capa 02: Producción Automática",
        (
            "Los 3 enlaces están verificados: espera a que la caja VERDE ('entrante') entregue Aluminio de Kurtz y el Fabricante simple ensamble el primer Marco dinámico hacia el Almacén: pequeño.\n"
            "Recuerda que un extractor enlazado siempre marca 0/10 porque envía el Hierro al instante al Almacén: sólido.\n"
            "Abre el Transceptor para ver la telemetría en directo de Zamka y Kurtz."
        ),
        is_box=True,
        buttons=["Cerrar", "Volver"],
    )
    _write_message(
        "000A83",
        "ElSecretoDeVasco_MsgA2PowerDeficit",
        "¡Falta energía en el puesto!",
        (
            "Vasco ha detectado que al menos una máquina del puesto (Extractor o Fabricante simple) está SIN ENERGÍA y detenida.\n\n"
            "En Starfield no salta ninguna alarma global al faltar electricidad: la máquina nueva simplemente queda apagada en silencio.\n"
            "- Balance eléctrico detectado: %.0f generada / %.0f necesaria.\n"
            "- Dónde verlo en pantalla: entra en modo construcción [X] y mira abajo a la izquierda 'Energía total' frente a 'Energía necesaria' (o apunta a la máquina en modo Modificar [B] buscando el rayo rojo).\n\n"
            "SOLUCIÓN: abre la pestaña 'Energía' y añade más Matrices solares, Turbinas eólicas o un Generador hasta que Energía total >= Energía necesaria."
        ),
        is_box=True,
        buttons=["Entendido"],
    )
    _write_message(
        "000A84",
        "ElSecretoDeVasco_MsgA2CraftLocalTip",
        "Vasco: ¡Puedes fabricarlo aquí sin viajar!",
        (
            "No hace falta viajar a Nueva Atlántida ni a La Logia: ya tienes los ingredientes necesarios entre tu inventario, la nave y este puesto.\n\n"
            "Piezas que faltan por fabricar:\n"
            "- Marcos dinámicos: faltan %.0f (1 Hierro + 1 Aluminio c/u)\n"
            "- Cable de ingravidez: faltan %.0f (1 Plata + 1 Cobre c/u)\n\n"
            "SOLUCIÓN RÁPIDA EN ESTE PUESTO:\n"
            "1. Si aún no tienes una, abre Construcción [X] -> pestaña Artesanía y coloca una Mesa de trabajo industrial (4 Aluminio + 3 Hierro).\n"
            "2. Usa la mesa [A] para fabricar las piezas al instante: toma automáticamente los materiales de tu nave y del puesto."
        ),
        is_box=True,
        buttons=["Entendido (fabricar aquí)", "Ver dónde conseguir materiales", "Cerrar"],
    )
    _write_message(
        "000A85",
        "ElSecretoDeVasco_MsgAct2ProdDiag",
        "Diagnóstico de Producción (Zamka + Kurtz)",
        (
            "Telemetría en directo de la cadena Kurtz -> Zamka:\n"
            "- Energía en Zamka: %.0f generada / %.0f necesaria\n"
            "- Máquinas dañadas o sin energía en Zamka: %.0f\n"
            "- Hierro en Extractor (0 es normal si está enlazado): %.0f\n"
            "- Hierro en Almacén: sólido (Zamka): %.0f\n"
            "- Aluminio en caja ROJA SALIENTE (Kurtz): %.0f\n"
            "- Aluminio en caja VERDE ENTRANTE (Zamka): %.0f\n"
            "- Marcos dinámicos en Almacén: pequeño (Zamka): %.0f\n"
            "- Marcos dinámicos fugados a SALIENTE / Kurtz: %.0f\n\n"
            "Usa 'Ver causa principal detectada' para ver el detalle o 'Asistencia de Vasco' para reparar y reconectar Zamka en 1 clic."
        ),
        is_box=True,
        buttons=[
            "Asistencia de Vasco: reparar y reconectar Zamka",
            "Ver causa principal detectada",
            "Cerrar",
        ],
    )
    _write_message(
        "000A86",
        "ElSecretoDeVasco_MsgProdFaultDamaged",
        "Diagnóstico de Vasco: Máquina dañada en Zamka",
        (
            "Vasco ha detectado %.0f máquina(s) dañada(s) o destruida(s) en Zamka (extractor, generador, fabricante o enlace).\n\n"
            "En Starfield una máquina dañada tras un ataque o sobrecarga se detiene en silencio y deja de producir.\n"
            "Puedes apuntarla en Modo Construcción [B] y pulsar Reparar, o dejar que Vasco la repare ahora mismo junto con toda la línea."
        ),
        is_box=True,
        buttons=[
            "Asistencia de Vasco: reparar y reconectar",
            "Ver telemetría completa",
            "Cerrar",
        ],
    )
    _write_message(
        "000A87",
        "ElSecretoDeVasco_MsgProdFaultPowerDeficit",
        "Diagnóstico de Vasco: Falta energía en Zamka",
        (
            "Balance eléctrico real en Zamka: %.0f generada / %.0f necesaria.\n\n"
            "La demanda supera la generación actual, así que las máquinas de mayor consumo se apagan en silencio.\n"
            "SOLUCIÓN: entra en Construcción [X] -> Energía y añade Paneles solares o Turbinas eólicas hasta igualar o superar la energía necesaria."
        ),
        is_box=True,
        buttons=[
            "Ver telemetría completa",
            "Cerrar",
        ],
    )
    _write_message(
        "000A88",
        "ElSecretoDeVasco_MsgProdFaultSilentStop",
        "Diagnóstico de Vasco: Máquina detenida pese a energía OK",
        (
            "Aunque el panel marca %.0f / %.0f de energía, el motor de Starfield indica %.0f extractor(es) y %.0f fabricante(s) APAGADOS o DETENIDOS.\n\n"
            "Causas típicas en Starfield:\n"
            "1. Un Generador de combustible sin Helio-3 (suma al total del panel pero no alimenta las máquinas).\n"
            "2. Bug de red eléctrica de Starfield tras editar el puesto: añade 1 Panel solar extra o recoge en Modificar [B] y vuelve a colocar la máquina afectada."
        ),
        is_box=True,
        buttons=[
            "Intentar reparación y reconexión con Vasco",
            "Ver telemetría completa",
            "Cerrar",
        ],
    )
    _write_message(
        "000A89",
        "ElSecretoDeVasco_MsgProdFaultNoIronHarv",
        "Diagnóstico de Vasco: Falta Extractor de Hierro",
        (
            "Hay %.0f extractor(es) colocado(s) en Zamka, pero NINGUNO es un Extractor: hierro.\n\n"
            "Es fácil colocar por error un extractor de Agua, Níquel, Cobalto, Cobre o Helio-3 si la veta es distinta.\n"
            "SOLUCIÓN: en Construcción [X] -> Extractores, elige específicamente Extractor: hierro y colócalo sobre una zona verde de veta de Hierro."
        ),
        is_box=True,
        buttons=[
            "Ver telemetría completa",
            "Cerrar",
        ],
    )
    _write_message(
        "000A8A",
        "ElSecretoDeVasco_MsgProdFaultIronStuck",
        "Diagnóstico de Vasco: Hierro atascado en el Extractor",
        (
            "El Extractor: hierro SÍ está extrayendo (tiene %.0f Hierro dentro), pero NO llega al Almacén: sólido (0 Fe; peso actual en almacenes sólidos: %.0f).\n\n"
            "Causa: el Enlace de Salida falta, está invertido (Almacén -> Extractor) o el Almacén: sólido está lleno de otro mineral.\n"
            "Usa la asistencia de Vasco abajo para corregir y recrear los enlaces de Zamka al instante."
        ),
        is_box=True,
        buttons=[
            "Reconectar enlaces de Zamka con Vasco",
            "Ver telemetría completa",
            "Cerrar",
        ],
    )
    _write_message(
        "000A8B",
        "ElSecretoDeVasco_MsgProdFaultIronDiverted",
        "Diagnóstico de Vasco: Hierro desviado o almacén bloqueado",
        (
            "El Almacén: sólido tiene 0 Hierro, pero Vasco detecta este desvío o bloqueo:\n"
            "- Hierro en caja SALIENTE del Enlace de cargamento: %.0f\n"
            "- Hierro en Contenedor de transferencia: %.0f\n"
            "- Peso ocupado por otros objetos en Almacén: sólido: %.0f\n\n"
            "Si el Hierro va a SALIENTE, la nave de carga lo manda fuera del puesto; y si el almacén está lleno de otro recurso, vacía primero ese depósito."
        ),
        is_box=True,
        buttons=[
            "Corregir enlaces de Zamka con Vasco",
            "Ver telemetría completa",
            "Cerrar",
        ],
    )
    _write_message(
        "000A8C",
        "ElSecretoDeVasco_MsgProdFaultCargoLink",
        "Diagnóstico de Vasco: Enlace de cargamento inactivo",
        (
            "Estado del Enlace de cargamento de Zamka:\n"
            "- Emparejado con Kurtz: %.0f (1=Sí / 0=No)\n"
            "- Enlace interestelar con depósito de combustible: %.0f (1=Sí / 0=No)\n\n"
            "- Si Emparejado = 0: activa el ordenador lateral del Enlace de cargamento en Zamka y selecciona tu puesto de Kurtz.\n"
            "- Si Interestelar = 1: entre Kurtz y Zamka (mismo sistema Alfa Centauri) usa el Enlace de cargamento normal (sin combustible), o suministra Helio-3."
        ),
        is_box=True,
        buttons=[
            "Ver telemetría completa",
            "Cerrar",
        ],
    )
    _write_message(
        "000A8D",
        "ElSecretoDeVasco_MsgProdFaultKurtzAl",
        "Diagnóstico de Vasco: No llega Aluminio desde Kurtz",
        (
            "Telemetría remota de la ruta Kurtz -> Zamka:\n"
            "- Aluminio en caja SALIENTE de Kurtz: %.0f\n"
            "- Aluminio en caja ENTRANTE de Kurtz (error típico): %.0f\n"
            "- Aluminio a bordo de la nave de carga: %.0f\n"
            "- Aluminio en caja ENTRANTE de Zamka: %.0f\n\n"
            "Si ENTRANTE de Kurtz > 0, en Kurtz enlazaste la caja equivocada (debe ir a la caja ROJA SALIENTE).\n"
            "Si todo marca 0, viaja a Kurtz para revisar la energía, el extractor de Aluminio y el enlace Almacén: sólido -> caja ROJA SALIENTE."
        ),
        is_box=True,
        buttons=[
            "Ver telemetría completa",
            "Cerrar",
        ],
    )
    _write_message(
        "000A8E",
        "ElSecretoDeVasco_MsgProdFaultBuilderFlow",
        "Diagnóstico de Vasco: Flujo hacia el Fabricante simple",
        (
            "Materiales detectados en Zamka:\n"
            "- Aluminio en caja VERDE Enlace carg. entrante: %.0f\n"
            "- Hierro en Almacén: sólido: %.0f\n\n"
            "Comprueba en este orden:\n"
            "1. Confirma el enlace caja VERDE 'Enlace carg. entrante' [RT] -> Fabricante simple [A] y Almacén: sólido [RT] -> Fabricante simple [A].\n"
            "2. Abre el terminal del Fabricante simple [A] y confirma que 'Marco dinámico' figura como 'YA SE HA INTEGRADO'.\n"
            "3. Confirma el enlace Fabricante simple [RT] -> Almacén: pequeño [A]."
        ),
        is_box=True,
        buttons=[
            "Reconectar enlaces de Zamka con Vasco",
            "Ver telemetría completa",
            "Cerrar",
        ],
    )
    _write_message(
        "000A8F",
        "ElSecretoDeVasco_MsgProdAssistResult",
        "Asistencia de Vasco completada (Zamka)",
        (
            "Resultado de la intervención automática en Zamka:\n"
            "- Máquinas reparadas/desbloqueadas: %.0f\n"
            "- Enlaces de salida verificados/creados: %.0f (Extractor Hierro -> Almacén sólido -> Fabricante simple; Enlace ENTRANTE -> Fabricante simple; Fabricante simple -> Almacén pequeño)\n"
            "- Contenedores sincronizados: %.0f\n\n"
            "Abre el terminal del Fabricante simple [A] para confirmar la receta 'Marco dinámico' y espera unos segundos."
        ),
        is_box=True,
        buttons=[
            "Ver telemetría actualizada",
            "Cerrar",
        ],
    )
    _write_message(
        "000A90",
        "ElSecretoDeVasco_MsgProdFaultEngineStall",
        "Diagnóstico de Vasco: Extractor sin producción (pausa de Starfield)",
        (
            "Energía %.0f / %.0f OK y %.0f Extractor(es) de hierro activos según el motor, pero siguen en %.0f Fe (%.0f Al recibido de Kurtz).\n\n"
            "Cuando todo figura activo pero sigue en 0 tras esperar en silla:\n"
            "1. Bug conocido de Starfield (reloj de producción congelado tras editar el puesto): prueba primero la Asistencia de Vasco abajo; si sigue igual, recoge [B] y vuelve a colocar el Extractor: hierro o viaja un instante a órbita y regresa.\n"
            "2. Confirma que el extractor está sobre una veta de Hierro y que el Almacén: sólido no esté bloqueado."
        ),
        is_box=True,
        buttons=[
            "Reparar y reconectar con Vasco",
            "Ver telemetría completa",
            "Cerrar",
        ],
    )
    _write_message(
        "000A91",
        "ElSecretoDeVasco_MsgLinkErrKurtzWrongBox",
        "Vasco: ¡Caja equivocada en Kurtz!",
        (
            "Has conectado hacia la caja VERDE ('Enlace carg. entrante') de Kurtz en lugar de la caja ROJA ('Enlace carg. saliente').\n\n"
            "Para ENVIAR Aluminio hacia Zamka:\n"
            "1. En Modificar [B], apunta a esa línea y elimínala.\n"
            "2. Apunta al 'Almacén: sólido' de Aluminio -> pulsa [RT] ('Crear enlace de salida') -> apunta a la caja ROJA ('Enlace carg. saliente', junto a la consola) y pulsa [A]."
        ),
        is_box=True,
        buttons=["Entendido"],
    )
    _write_message(
        "000A92",
        "ElSecretoDeVasco_MsgLinkErrReversed",
        "Vasco: ¡Enlace en dirección invertida!",
        (
            "En Starfield el botón siempre se llama 'Crear enlace de salida [RT]', pero SIEMPRE debes empezar donde ESTÁ el material y terminar hacia donde VIAJA:\n"
            "- En Kurtz: Almacén: sólido [RT] -> caja ROJA 'saliente' [A].\n"
            "- En Zamka: caja VERDE 'entrante' [RT] -> Fabricante simple [A]; Almacén: sólido [RT] -> Fabricante simple [A]; y Fabricante simple [RT] -> Almacén: pequeño [A].\n\n"
            "Borra la línea invertida en Modificar [B] y vuelve a lanzarla desde el origen correcto."
        ),
        is_box=True,
        buttons=["Entendido"],
    )
    _write_message(
        "000A93",
        "ElSecretoDeVasco_MsgLinkErrZamkaToOut",
        "Vasco: ¡Cuidado, conectado a caja SALIENTE!",
        (
            "Acabas de enlazar hacia la caja ROJA ('Enlace carg. saliente') de Zamka. Si la conectas aquí, la nave enviará tus materiales o Marcos dinámicos fuera de Zamka hacia Kurtz.\n\n"
            "En Zamka la caja ROJA NO se toca:\n"
            "1. Borra esa línea en Modificar [B].\n"
            "2. Para llevar Aluminio al Fabricante, empieza en la caja VERDE ('Enlace carg. entrante') -> pulsa [RT] -> termina en el Fabricante simple [A]."
        ),
        is_box=True,
        buttons=["Entendido"],
    )
    _write_message(
        "000A94",
        "ElSecretoDeVasco_MsgLinkErrZamkaFromOut",
        "Vasco: ¡Has salido de la caja ROJA (vacía)!",
        (
            "Has lanzado el enlace desde la caja ROJA ('Enlace carg. saliente') hacia el Fabricante, pero el Aluminio de Kurtz llega a la caja VERDE ('Enlace carg. entrante').\n\n"
            "SOLUCIÓN: borra esa línea en Modificar [B], acércate a la caja VERDE ('Enlace carg. entrante', al otro lado de la plataforma), pulsa [RT] ('Crear enlace de salida') y conéctala al Fabricante simple [A]."
        ),
        is_box=True,
        buttons=["Entendido"],
    )
    _write_message(
        "000A95",
        "ElSecretoDeVasco_MsgProdFaultFramesEscaped",
        "Diagnóstico de Vasco: ¡Marcos dinámicos enviándose a Kurtz!",
        (
            "¡Tu línea SÍ está fabricando Marcos dinámicos! Vasco detecta %.0f Marco(s) en la caja ROJA SALIENTE de Zamka o devueltos a Kurtz (y %.0f en Almacén: pequeño).\n\n"
            "Causa: hay un enlace conectado hacia la caja ROJA ('Enlace carg. saliente') de Zamka, y la nave de carga se los está llevando a Kurtz nada más salir.\n"
            "Pulsa el botón de Vasco abajo para cortar ese desvío y reconectar Zamka hacia tu Almacén: pequeño."
        ),
        is_box=True,
        buttons=[
            "Desconectar fuga y reconectar con Vasco",
            "Ver telemetría completa",
            "Cerrar",
        ],
    )
    _write_message(
        "000A3E",
        "ElSecretoDeVasco_MsgAct2Complete",
        "Capa 02 Descifrada - La Línea de Suministro",
        (
            "Vasco ha certificado la cadena automatizada Kurtz -> Zamka -> Marcos dinámicos.\n\n"
            "Recompensas recibidas:\n"
            "- Perk permanente: Protocolo de Vasco II (+15 % ritmo de extracción en Kurtz y Zamka, +25 kg capacidad de carga)\n"
            "- 9.000 créditos del fondo cifrado y 1.000 XP\n\n"
            "Adelanto Capa 03: comercio interestelar con Helio-3, Puesto de tripulación y defensa armada del puesto. Vasco queda libre y listo cuando desees cerrar el protocolo."
        ),
        is_box=True,
        buttons=["Excelente"],
    )
    _write_message(
        "000A3F",
        "ElSecretoDeVasco_MsgAct2SupplyCheck",
        "Materiales Capa 02 (Inventario + Bodega + Puesto)",
        (
            "- Aluminio (Al): %.0f | Hierro (Fe): %.0f\n"
            "- Berilio (Be): %.0f  | Tungsteno (W): %.0f\n"
            "- Cable de ingravidez: %.0f | Titanio (Ti): %.0f\n"
            "- Sellador: %.0f      | Marcos dinám.: %.0f\n\n"
            "Total Capa 02: 68 Al (en Kurtz), 65 Fe (en Zamka; ~31 para Kurtz), 12 Marcos dinám. (9 con Constr. 1), 10 Be, 9 Cu, 9 Cable ingravidez (7 con Constr. 1), 8 W, 5 Ti, 5 Sellador (2 con Constr. 1)."
        ),
        is_box=True,
        buttons=["Cerrar", "Volver"],
    )
    _write_message(
        "000A40",
        "ElSecretoDeVasco_MsgAct2RecipeMenu",
        "Recetas Clave - Capa 02",
        "Selecciona una estructura de la Capa 02:",
        is_box=True,
        buttons=[
            "Enlace de cargamento (20 Fe, 12 Al, 2 Be, 2 Cable ingrav.)",
            "Fabricante simple (8 Al, 3 Cable ingrav., 4 W, 2 Sellador)",
            "Almacén: pequeño (3 Marcos din., 6 Al, 5 Titanio)",
            "Dónde conseguir Cable de ingravidez y Titanio",
            "Volver",
            "Cerrar",
        ],
    )
    _write_message(
        "000A41",
        "ElSecretoDeVasco_MsgAct2RecipeCargoLink",
        "Enlace de cargamento (Varios, el 2.º de la lista)",
        "Coste: 20 Hierro + 12 Aluminio + 2 Berilio + 2 Cable de ingravidez.\n\nATENCIÓN: en Varios elige 'Enlace de cargamento' (el 2.º de arriba, sin combustible), NO 'Enlace de cargamento: intersistema' del final. Incluye dos cajas: Enlace carg. saliente (en Kurtz) y Enlace carg. entrante (en Zamka).",
        is_box=True,
        buttons=["Cerrar", "Volver"],
    )
    _write_message(
        "000A42",
        "ElSecretoDeVasco_MsgAct2RecipeBuilder",
        "Fabricante simple (Constructores -> Constructor: básico)",
        "Coste: 8 Aluminio + 3 Cable de ingravidez + 4 Tungsteno + 2 Sellador.\n\nRequiere haber investigado 'Construcción 1', energía de tu puesto (Matriz solar / generador) y recibir Aluminio + Hierro por enlaces de entrada [B]->[RT]->[A].",
        is_box=True,
        buttons=["Cerrar", "Volver"],
    )
    _write_message(
        "000A43",
        "ElSecretoDeVasco_MsgAct2RecipeWarehouse",
        "Almacén: pequeño (Capacidad -> Piezas fabricadas)",
        "Coste: 3 Marcos dinámicos + 6 Aluminio + 5 Titanio.\n\nRequiere investigar 'Construcción 1'. A diferencia de Almacén: sólido (solo minerales en bruto), 'Almacén: pequeño' (o mediano/grande) guarda componentes manufacturados como los Marcos dinámicos.",
        is_box=True,
        buttons=["Cerrar", "Volver"],
    )
    _write_message(
        "000A44",
        "ElSecretoDeVasco_MsgAct2RecipeExotic",
        "Cable de ingravidez y Titanio",
        (
            "- Cable de ingravidez: fabrícalo gratis en Mesa de trabajo industrial con 1 Plata (Ag) + 1 Cobre (Cu), o cómpralo a Amoli (Jemison Mercantile) / Wen (Centro de distribución de las CU).\n"
            "- Titanio (Ti) y Sellador: cómpralos a Amoli o Wen en Nueva Atlántida."
        ),
        is_box=True,
        buttons=["Cerrar", "Volver"],
    )
    _write_message(
        "000A45",
        "ElSecretoDeVasco_MsgMaterialLookupMenu",
        "¿Dónde consigo un material? (Vasco)",
        "Elige el material o pieza que te falta para ver tiendas, planetas y escuchar a Vasco:",
        is_box=True,
        buttons=[
            "Hierro (Fe) y Aluminio (Al)",
            "Marcos dinámicos y Cable de ingravidez",
            "Cobre, Plata, Níquel, Cobalto, Tungsteno",
            "Titanio, Sellador, Polímero y Fibra",
            "Volver",
            "Cerrar",
        ],
    )
    _write_message(
        "000A46",
        "ElSecretoDeVasco_MsgMatGuideFeAl",
        "Hierro (Fe) y Aluminio (Al)",
        (
            "COMPRAR (Nueva Atlántida):\n"
            "- Jemison Mercantile (Espaciopuerto, junto a la rampa): Amoli Bavat suele vender Fe y Al.\n"
            "- Centro de distribución de las CU (Distrito Comercial, frente a Outland): Wen Tseng vende lotes de minerales.\n"
            "EXTRAER GRATIS:\n"
            "- Kurtz (Aluminio) o Zamka (Hierro): escanea vetas con [LB] y pícalas con el Cortador."
        ),
        is_box=True,
        buttons=["Escuchar a Vasco", "Cerrar", "Volver"],
    )
    _write_message(
        "000A47",
        "ElSecretoDeVasco_MsgMatGuideMfg",
        "Marcos dinámicos y Cable de ingravidez",
        (
            "FABRICAR GRATIS EN MESA DE TRABAJO INDUSTRIAL (La Logia o tu puesto):\n"
            "- Marco dinámico: 1 Hierro (Fe) + 1 Aluminio (Al).\n"
            "- Cable de ingravidez: 1 Plata (Ag) + 1 Cobre (Cu).\n"
            "- Imán isocéntrico / otros: consulta la Mesa de trabajo industrial.\n"
            "COMPRAR: Amoli (Jemison Mercantile), Wen (Centro de distribución de las CU) o Denis (Cydonia)."
        ),
        is_box=True,
        buttons=["Escuchar a Vasco", "Cerrar", "Volver"],
    )
    _write_message(
        "000A48",
        "ElSecretoDeVasco_MsgMatGuideMetals",
        "Cobre, Plata, Níquel, Cobalto y Tungsteno",
        (
            "COMPRAR:\n"
            "- Jemison Mercantile y Centro de distribución de las CU (Nueva Atlántida).\n"
            "- Midtown Minerals (Akila City) y Mining League (Neon).\n"
            "MINAR / EXTRAER:\n"
            "- En las lunas de Alpha Centauri (Kurtz, Zamka, Olivas) abundan vetas de Cu, Ag y Ni."
        ),
        is_box=True,
        buttons=["Escuchar a Vasco", "Cerrar", "Volver"],
    )
    _write_message(
        "000A49",
        "ElSecretoDeVasco_MsgMatGuideRare",
        "Titanio, Sellador, Polímero y Fibra",
        (
            "COMPRAR:\n"
            "- Titanio (Ti) y Polímero: Centro de distribución de las CU (Nueva Atlántida), Sieghart's Outfitters (Neon) o Midtown Minerals (Akila).\n"
            "- Sellador y Fibra: Jemison Mercantile o Outland (Distrito Comercial).\n"
            "CAMPO: escanea y recolecta flora/fauna local en planetas habitables como Jemison."
        ),
        is_box=True,
        buttons=["Escuchar a Vasco", "Cerrar", "Volver"],
    )
    _write_message(
        "000A4A",
        "ElSecretoDeVasco_MsgA2Missing50",
        "Faltan materiales para Kurtz",
        (
            "Vasco ha pausado el objetivo actual y activado 'Suministros de Vasco' con marcadores (comprar, fabricar o extraer).\n\n"
            "Para lo que aún falta por construir en Kurtz - TE FALTAN (0 = cubierto):\n"
            "- Hierro (Fe): %.0f  | Aluminio (Al): %.0f\n"
            "- Tungsteno (W): %.0f | Cobre (Cu): %.0f\n"
            "- Berilio (Be): %.0f  | Marco dinámico: %.0f"
        ),
        is_box=True,
        buttons=["Ver dónde conseguirlos", "Activar misión de búsqueda", "Cerrar"],
    )
    _write_message(
        "000A4B",
        "ElSecretoDeVasco_MsgA2Missing60",
        "Faltan materiales: Enlace de cargamento",
        (
            "Vasco ha pausado el objetivo actual y activado 'Suministros de Vasco' con opciones para comprar, fabricar o extraer.\n\n"
            "Para 'Enlace de cargamento' (pestaña Varios, 2.º de la lista, sin Helio-3) - TIENES / NECESITAS:\n"
            "- Hierro (Fe): %.0f / 20  | Aluminio (Al): %.0f / 12\n"
            "- Berilio (Be): %.0f / 2  | Cable de ingravidez: %.0f / 2\n\n"
            "Consejo: fabrica Cable de ingravidez gratis en Mesa de trabajo industrial (1 Plata + 1 Cobre) o cómpralo a Amoli / Wen."
        ),
        is_box=True,
        buttons=["Ver dónde conseguirlos", "Activar misión de búsqueda", "Cerrar"],
    )
    _write_message(
        "000A4C",
        "ElSecretoDeVasco_MsgA2Missing90",
        "Faltan materiales para Zamka",
        (
            "Vasco ha pausado el objetivo actual y activado 'Suministros de Vasco' con marcadores.\n\n"
            "Para lo que aún falta por construir en Zamka - TE FALTAN (0 = cubierto):\n"
            "- Hierro (Fe): %.0f  | Aluminio (Al): %.0f | Berilio (Be): %.0f\n"
            "- Tungsteno (W): %.0f | Cobre (Cu): %.0f\n"
            "- Cable ingravidez: %.0f | Marco dinámico: %.0f"
        ),
        is_box=True,
        buttons=["Ver dónde conseguirlos", "Activar misión de búsqueda", "Cerrar"],
    )
    _write_message(
        "000A4D",
        "ElSecretoDeVasco_MsgA2Missing110",
        "Faltan materiales: Fabricante simple",
        (
            "Vasco ha pausado el objetivo actual y activado 'Suministros de Vasco' con marcadores.\n\n"
            "Para construir el Fabricante simple en Zamka - TE FALTAN (0 = cubierto):\n"
            "- Aluminio (Al): %.0f  | Cable de ingravidez: %.0f\n"
            "- Tungsteno (W): %.0f  | Sellador: %.0f"
        ),
        is_box=True,
        buttons=["Ver dónde conseguirlos", "Activar misión de búsqueda", "Cerrar"],
    )
    _write_message(
        "000A80",
        "ElSecretoDeVasco_MsgA2Missing112",
        "Faltan materiales: Almacén: pequeño",
        (
            "Vasco ha pausado el objetivo actual y activado 'Suministros de Vasco' con marcadores.\n\n"
            "Para construir el Almacén: pequeño (Capacidad) en Zamka - TE FALTAN (0 = cubierto):\n"
            "- Marco dinámico: %.0f | Aluminio (Al): %.0f\n"
            "- Titanio (Ti): %.0f"
        ),
        is_box=True,
        buttons=["Ver dónde conseguirlos", "Activar misión de búsqueda", "Cerrar"],
    )
    _write_message(
        "000A4E",
        "ElSecretoDeVasco_MsgA2ResearchReq",
        "Investigación requerida: Construcción 1",
        (
            "Para que aparezcan 'Fabricante simple' (Constructores -> Constructor: básico) y 'Almacén: pequeño' (Capacidad), primero debes completar el proyecto 'Construcción 1' en un Laboratorio de investigación (La Logia o tu nave).\n\n"
            "Vasco ha pausado la construcción y activado 'Investigación de Vasco' apuntando al taller de La Logia.\n\n"
            "Materiales para investigar Construcción 1 (TIENES / NECESITAS):\n"
            "- Cable de ingravidez: %.0f / 2  | Marco dinámico: %.0f / 3\n"
            "- Hierro (Fe): %.0f / 3          | Sellador: %.0f / 3"
        ),
        is_box=True,
        buttons=["Ver dónde conseguir materiales", "Ir a investigar Construcción 1", "Cerrar"],
    )
    _write_message(
        "000A4F",
        "ElSecretoDeVasco_MsgA2SkillReq",
        "Habilidad requerida: Ingeniería de puestos",
        (
            "Para investigar 'Construcción 1' (que desbloquea Fabricante simple y Almacén: pequeño), necesitas Rango 1 de 'Ingeniería de puestos'.\n\n"
            "SISTEMA DE HABILIDADES DE STARFIELD:\n"
            "- Menú de personaje -> Habilidades ([Y] en mando): ganas 1 punto por nivel para 5 ramas (Físico, Social, Combate, Ciencia, Tecnología) en 4 filas: Principiante, Avanzado (4 pts), Experto (8 pts) y Maestro (12 pts).\n"
            "- Cada rango 2-4 exige completar antes el desafío de esa habilidad.\n\n"
            "CÓMO DESBLOQUEAR INGENIERÍA DE PUESTOS (Rango 1):\n"
            "- Pestaña CIENCIA, fila 3 (Experto): requiere 8 puntos previos invertidos en Ciencia + 1 punto para activarla.\n"
            "- Muy recomendables en Ciencia: Geología, Sondeo, Mét. de investigación, Astrodinámica, Medicina, Escaneo, Ingeniería de armas o Diseño de traje.\n"
            "- XP rápido: fabrica lotes de Marcos dinámicos en la mesa industrial con Fe+Al de Kurtz y Zamka, o escanea planetas."
        ),
        is_box=True,
        buttons=["Escuchar explicación completa de Vasco", "Activar objetivo: Ingeniería de puestos", "Cerrar"],
    )
    _write_message(
        "000A50",
        "ElSecretoDeVasco_MsgA2ResearchMatsMissing",
        "Faltan materiales: Construcción 1",
        (
            "Vasco ha pausado el paso del laboratorio y activado la submisión de aprovisionamiento hasta que reúnas los materiales en tu inventario o en la bodega de la nave.\n\n"
            "Materiales para investigar Construcción 1 (TIENES / NECESITAS):\n"
            "- Cable de ingravidez: %.0f / 2  | Marco dinámico: %.0f / 3\n"
            "- Hierro (Fe): %.0f / 3          | Sellador: %.0f / 3\n\n"
            "A estas alturas ya dominas cómo extraerlos, fabricarlos o comprarlos. Si tienes cualquier duda, consulta la guía de materiales en el Transceptor de Constelación."
        ),
        is_box=True,
        buttons=["Consultar guía de materiales", "Entendido (activar submisión)", "Cerrar"],
    )

    # 3c. Mensajes de Academia Pionero (000C00..000C08)
    _write_message(
        "000C00",
        "ElSecretoDeVasco_MsgAcadIntro",
        "Academia Pionero: Cualificación Científica",
        (
            "Para investigar 'Construcción 1' (Fabricante simple y Almacén: pequeño), necesitas 'Ingeniería de puestos' (Rango 1, Ciencia fila Experto).\n\n"
            "Vasco ha abierto la ruta guiada ACADEMIA PIONERO con destinos reales y marcados:\n"
            "- Práctica 1 (Gagarin, Alfa Centauri): escanea flora/fauna/vetas y mina recursos.\n"
            "- Práctica 2 (Sol y Narion): cartografía orbital en Sol y Narion.\n"
            "- Práctica 3 (Sótano de La Logia): modificaciones de armas y traje/farmacia.\n"
            "- Práctica 4 (Mesa industrial de La Logia): lote de 20 Marcos dinámicos.\n\n"
            "En Menú -> Habilidades -> Ciencia: invierte 8 pts previos (4 en Fila 1 + 4 en Fila 2) + 1 pt en Ingeniería de puestos. Al desbloquearla retomaremos Zamka automáticamente."
        ),
        is_box=True,
        buttons=["Comenzar Academia Pionero"],
    )
    _write_message(
        "000C01",
        "ElSecretoDeVasco_MsgAcadMenu",
        "Transceptor: Academia Pionero",
        (
            "Subrama activa: Cualificación Científica para 'Ingeniería de puestos' (Rango 1).\n"
            "En cuanto desbloquees esa habilidad, Vasco cerrará la Academia y reactivará el Acto II."
        ),
        is_box=True,
        buttons=[
            "Ver progreso de práctica actual",
            "Repetir explicación de Vasco",
            "Perfil de Habilidades (Ciencia)",
            "Dónde conseguir materiales",
            "Llamar a Vasco aquí",
            "Cerrar",
        ],
    )
    _write_message(
        "000C02",
        "ElSecretoDeVasco_MsgAcadProg1",
        "Práctica 1: Prospección en Gagarin",
        (
            "Destino marcado: Planeta GAGARIN (Sistema Alfa Centauri).\n"
            "- Muestras escaneadas en Gagarin ([LB] / [F] o recolección orgánica): %.0f / 6\n"
            "- Minerales recolectados en Gagarin con el cortador: %.0f / 10\n\n"
            "Datos de campo de Gagarin:\n"
            "- Atmósfera O2 respirable y clima templado (Desembarco de Gagarin o zona salvaje).\n"
            "- Flora (5 especies, incluye Adhesivo y Fibra) y Fauna (8 especies).\n"
            "- Minerales: Plomo (Pb), Cloro (Cl), Clorosilanos y Agua (H2O).\n"
            "- Plomo: con el cortador en vetas. Cloro/Agua: pulsa [A] en fumarolas o pozos (sirven 10 de Plomo o cualquier mezcla).\n"
            "Si ya completaste el 100%% de escaneo de Gagarin antes, recolectar plantas o restos de fauna allí también suma muestras."
        ),
        is_box=True,
        buttons=["Cerrar", "Volver"],
    )
    _write_message(
        "000C03",
        "ElSecretoDeVasco_MsgAcadProg2",
        "Práctica 2: Cartografía orbital en Sol y Narion",
        (
            "Ruta guiada de Astrodinámica y Escaneo (escaneo orbital [LB] en el Mapa Estelar):\n"
            "- Cuerpos escaneados en el sistema SOL (marcador en Marte): %.0f / 3\n"
            "  Destacados en Sol: Luna (Fe, He-3), Marte (Pb, Cl, Agua, Cydonia) y Titán (Ti, W).\n"
            "- Cuerpos escaneados en el sistema NARION (marcador en Kreet): %.0f / 2\n"
            "  Destacados en Narion: Andraphon (Al, Fe, He-3, Be, Eu) y Kreet (Ag, Fe, 3 flora, 3 fauna).\n\n"
            "Si ya escaneaste alguno de esos planetas antes, cualquier otro planeta o luna de Sol o Narion cuenta igualmente."
        ),
        is_box=True,
        buttons=["Cerrar", "Volver"],
    )
    _write_message(
        "000C04",
        "ElSecretoDeVasco_MsgAcadProg3",
        "Práctica 3: Talleres del sótano de La Logia",
        (
            "Recetas concretas (Nivel 0, sin perks previos) en el sótano de La Logia:\n"
            "- Mesa de armas (%.0f / 2) sobre tu pistola EON:\n"
            "  1) Cargador táctico (1 Plomo + 1 Sellador)\n"
            "  2) Compensador (1 Aluminio + 1 Níquel)\n"
            "- Laboratorio farmacéutico / Trajes (%.0f / 1):\n"
            "  3) Vendas (1 Fibra + 1 Sellador) o Blindaje balístico (2 Fibra + 1 Cosmético)\n\n"
            "Si te falta algún material, habla con Amoli (Jemison Mercantile) o Wen (Centro de dist. CU)."
        ),
        is_box=True,
        buttons=["Cerrar", "Volver"],
    )
    _write_message(
        "000C05",
        "ElSecretoDeVasco_MsgAcadProg4",
        "Práctica 4: Lote de Marcos dinámicos",
        (
            "Receta exacta en la Mesa de trabajo industrial (La Logia o tu puesto):\n"
            "- Marcos dinámicos fabricados: %.0f / 20\n\n"
            "Materiales necesarios en total: 20 Hierro (Fe) + 20 Aluminio (Al).\n"
            "Puedes traerlos de tus extractores en Zamka (Fe) y Kurtz (Al) o comprarlos a Amoli y Wen en Nueva Atlántida."
        ),
        is_box=True,
        buttons=["Cerrar", "Volver"],
    )
    _write_message(
        "000C06",
        "ElSecretoDeVasco_MsgAcadProg5",
        "Práctica 5: Encargos científicos con destino",
        (
            "Sigue sumando EXP hasta activar 'Ingeniería de puestos' (Rango 1, Ciencia fila 3):\n"
            "- Encargos completados: %.0f | Progreso actual: %.0f / %.0f\n\n"
            "Encargos rotativos marcados:\n"
            "A) Sistema CHEYENNE: escanea 3 cuerpos desde órbita (Akila, Montara Luna, Codos).\n"
            "B) Luna TITÁN (Sistema Sol, Nueva Finca): extrae 10 minerales (Ti, W, Pb, Agua) o escanea 4 vetas.\n"
            "C) Taller de La Logia: fabrica un lote de 15 Marcos dinámicos o mejoras."
        ),
        is_box=True,
        buttons=["Cerrar", "Volver"],
    )
    _write_message(
        "000C07",
        "ElSecretoDeVasco_MsgAcadSkills",
        "Perfil de Habilidades: Rama Ciencia",
        (
            "Estado actual de tu cualificación científica:\n"
            "- Nivel de personaje: %.0f\n"
            "- Habilidades de Ciencia Fila 1 (Principiante): %.0f / 5 desbloqueadas\n"
            "- Habilidades de Ciencia Fila 2 (Avanzado, requiere 4 pts en Ciencia): %.0f / 5 desbloqueadas\n"
            "- Ingeniería de puestos (Fila 3 Experto, requiere 8 pts en Ciencia): %.0f / 1\n\n"
            "Sube habilidades recomendadas como Geología, Sondeo, Mét. de investigación, Astrodinámica o Escaneo y completa su desafío si quieres subirlas a rango 2-4."
        ),
        is_box=True,
        buttons=["Cerrar", "Volver"],
    )
    _write_message(
        "000C08",
        "ElSecretoDeVasco_MsgAcadGraduated",
        "¡Academia Pionero completada!",
        (
            "Has desbloqueado 'Ingeniería de puestos' (Rango 1). Vasco ha certificado tu cualificación científica:\n\n"
            "- Recompensa final: +500 EXP y +2.000 créditos\n"
            "- Se cierra la subrama Academia Pionero y se retoma el Acto II en el punto exacto donde lo dejamos: investigar 'Construcción 1' para fabricar en Zamka."
        ),
        is_box=True,
        buttons=["Continuar con Acto II"],
    )
    _write_message(
        "000C09",
        "ElSecretoDeVasco_MsgAcadP3Mats",
        "Vasco: Faltan materiales para el Taller",
        (
            "Inventario (equipo + bodega de nave) para las recetas de la Práctica 3:\n"
            "- Plomo (Pb, Cargador táctico): %.0f / 1\n"
            "- Aluminio (Al, Compensador): %.0f / 1\n"
            "- Níquel (Ni, Compensador): %.0f / 1\n"
            "- Fibra (Vendas): %.0f / 1\n"
            "- Sellador (Cargador + Vendas): %.0f / 2\n\n"
            "He marcado a Amoli (Jemison Mercantile, Espaciopuerto) y a Wen (Centro de distribución CU, Distrito Comercial) como subtareas para comprarlos al instante."
        ),
        is_box=True,
        buttons=["Entendido"],
    )
    _write_message(
        "000C0A",
        "ElSecretoDeVasco_MsgAcadP4Mats",
        "Vasco: Materiales para 20 Marcos dinámicos",
        (
            "Para completar los Marcos dinámicos pendientes en la Mesa industrial necesitas:\n"
            "- Hierro (Fe): %.0f / %.0f (extrae en Zamka o compra a Amoli/Wen)\n"
            "- Aluminio (Al): %.0f / %.0f (extrae en Kurtz o compra a Amoli/Wen)\n\n"
            "He activado marcadores en Amoli (Espaciopuerto) y Wen (Distrito Comercial) por si prefieres comprarlos."
        ),
        is_box=True,
        buttons=["Entendido"],
    )

    # 4. Quest 000820 + Stages + Objectives + 8 Aliases + 25 CustomScene Topics
    q_dir = SPRIGGIT_SRC / "Quests" / f"ElSecretoDeVasco_Quest - 000820_{MOD_KEY}"
    _write_yaml(
        q_dir / "RecordData.yaml",
        f"""
FormKey: 000820:{MOD_KEY}
EditorID: ElSecretoDeVasco_Quest
FormVersion: 582
VirtualMachineAdapter:
  Scripts:
  - Name: ElSecretoDeVasco_QuestController
    Properties:
    - MutagenObjectType: ScriptObjectProperty
      Name: Alias_Vasco
      Object: 000820:{MOD_KEY}
      Alias: 0
    - MutagenObjectType: ScriptObjectProperty
      Name: Alias_Outpost
      Object: 000820:{MOD_KEY}
      Alias: 1
    - MutagenObjectType: ScriptObjectProperty
      Name: Alias_Amoli
      Object: 000820:{MOD_KEY}
      Alias: 2
    - MutagenObjectType: ScriptObjectProperty
      Name: Alias_Wen
      Object: 000820:{MOD_KEY}
      Alias: 3
    - MutagenObjectType: ScriptObjectProperty
      Name: Alias_LodgeBench
      Object: 000820:{MOD_KEY}
      Alias: 4
    - MutagenObjectType: ScriptObjectProperty
      Name: Alias_PlayerShip
      Object: 000820:{MOD_KEY}
      Alias: 7
    - MutagenObjectType: ScriptObjectProperty
      Name: Alias_VascoFollow
      Object: 000820:{MOD_KEY}
      Alias: 8
    - MutagenObjectType: ScriptObjectProperty
      Name: AmoliRef
      Object: 05FA9E:Starfield.esm
    - MutagenObjectType: ScriptObjectProperty
      Name: WenRef
      Object: 1874B4:Starfield.esm
    - MutagenObjectType: ScriptObjectProperty
      Name: LodgeBenchRef
      Object: 110FB4:Starfield.esm
    - MutagenObjectType: ScriptObjectProperty
      Name: MQ101Quest
      Object: 003448:Starfield.esm
    - MutagenObjectType: ScriptObjectProperty
      Name: CrewVascoQuest
      Object: 256F51:Starfield.esm
    - MutagenObjectType: ScriptObjectProperty
      Name: SQCompanions
      Object: 2A567C:Starfield.esm
    - MutagenObjectType: ScriptObjectProperty
      Name: SQCrew
      Object: 2A567D:Starfield.esm
    - MutagenObjectType: ScriptObjectProperty
      Name: AVLockedIn
      Object: 0963E6:Starfield.esm
    - MutagenObjectType: ScriptObjectProperty
      Name: AVCarryWeight
      Object: 0002DC:Starfield.esm
    - MutagenObjectType: ScriptObjectProperty
      Name: AVHarvesterRateMult
      Object: 008407:Starfield.esm
    - MutagenObjectType: ScriptObjectProperty
      Name: GlobLockedInCompanion
      Object: 0963E7:Starfield.esm
    - MutagenObjectType: ScriptObjectProperty
      Name: TransceiverItem
      Object: 000811:{MOD_KEY}
    - MutagenObjectType: ScriptObjectProperty
      Name: ItemCredits
      Object: 00000F:Starfield.esm
    - MutagenObjectType: ScriptObjectProperty
      Name: ResLead
      Object: 005568:Starfield.esm
    - MutagenObjectType: ScriptObjectProperty
      Name: ResIron
      Object: 00556E:Starfield.esm
    - MutagenObjectType: ScriptObjectProperty
      Name: ResAluminum
      Object: 00557D:Starfield.esm
    - MutagenObjectType: ScriptObjectProperty
      Name: ResCopper
      Object: 005576:Starfield.esm
    - MutagenObjectType: ScriptObjectProperty
      Name: ResBeryllium
      Object: 0057D9:Starfield.esm
    - MutagenObjectType: ScriptObjectProperty
      Name: ResTungsten
      Object: 00556B:Starfield.esm
    - MutagenObjectType: ScriptObjectProperty
      Name: ResSealant
      Object: 0055CC:Starfield.esm
    - MutagenObjectType: ScriptObjectProperty
      Name: ResAdaptiveFrame
      Object: 246B6A:Starfield.esm
    - MutagenObjectType: ScriptObjectProperty
      Name: LocJemisonPlanet
      Object: 01AB29:Starfield.esm
    - MutagenObjectType: ScriptObjectProperty
      Name: LocJemisonSurface
      Object: 01AB2B:Starfield.esm
    - MutagenObjectType: ScriptObjectProperty
      Name: LocJemisonOrbit
      Object: 01AB2C:Starfield.esm
    - MutagenObjectType: ScriptObjectProperty
      Name: LocNewAtlantis
      Object: 01295A:Starfield.esm
    - MutagenObjectType: ScriptObjectProperty
      Name: KwdHarvesters
      Object: 008406:Starfield.esm
    - MutagenObjectType: ScriptObjectProperty
      Name: KwdPower
      Object: 05A6DE:Starfield.esm
    - MutagenObjectType: ScriptObjectProperty
      Name: KwdStorage
      Object: 27319A:Starfield.esm
    - MutagenObjectType: ScriptObjectProperty
      Name: KwdStructures
      Object: 2A7578:Starfield.esm
    - MutagenObjectType: ScriptObjectProperty
      Name: KwdCrafting
      Object: 2CFDE6:Starfield.esm
    - MutagenObjectType: ScriptObjectProperty
      Name: KwdOutpostPreventPlacement
      Object: 06902E:Starfield.esm
    - MutagenObjectType: ScriptObjectProperty
      Name: KwdLocTypeSurface
      Object: 016503:Starfield.esm
    - MutagenObjectType: ScriptObjectProperty
      Name: KwdLocTypeSettlement
      Object: 022611:Starfield.esm
    - MutagenObjectType: ScriptObjectProperty
      Name: TopVascoIntro
      Object: 000851:{MOD_KEY}
    - MutagenObjectType: ScriptObjectProperty
      Name: TopVascoIntroB
      Object: 000861:{MOD_KEY}
    - MutagenObjectType: ScriptObjectProperty
      Name: TopVascoIntroC
      Object: 000862:{MOD_KEY}
    - MutagenObjectType: ScriptObjectProperty
      Name: TopVascoBloqueoOtro
      Object: 000852:{MOD_KEY}
    - MutagenObjectType: ScriptObjectProperty
      Name: TopVascoDespegar
      Object: 000853:{MOD_KEY}
    - MutagenObjectType: ScriptObjectProperty
      Name: TopVascoOrbita
      Object: 000854:{MOD_KEY}
    - MutagenObjectType: ScriptObjectProperty
      Name: TopVascoEscaneado
      Object: 000855:{MOD_KEY}
    - MutagenObjectType: ScriptObjectProperty
      Name: TopVascoAterrizado
      Object: 000856:{MOD_KEY}
    - MutagenObjectType: ScriptObjectProperty
      Name: TopVascoFaltaExt
      Object: 000857:{MOD_KEY}
    - MutagenObjectType: ScriptObjectProperty
      Name: TopVascoExtractor
      Object: 000858:{MOD_KEY}
    - MutagenObjectType: ScriptObjectProperty
      Name: TopVascoFaltaPow
      Object: 000859:{MOD_KEY}
    - MutagenObjectType: ScriptObjectProperty
      Name: TopVascoEnergia
      Object: 00085A:{MOD_KEY}
    - MutagenObjectType: ScriptObjectProperty
      Name: TopVascoAlmacenOk
      Object: 00085B:{MOD_KEY}
    - MutagenObjectType: ScriptObjectProperty
      Name: TopVascoAlmacenTipos
      Object: 000867:{MOD_KEY}
    - MutagenObjectType: ScriptObjectProperty
      Name: TopVascoAlmacenUbicacion
      Object: 000868:{MOD_KEY}
    - MutagenObjectType: ScriptObjectProperty
      Name: TopVascoFaltaMarcos
      Object: 00085C:{MOD_KEY}
    - MutagenObjectType: ScriptObjectProperty
      Name: TopVascoTallerResumen
      Object: 000863:{MOD_KEY}
    - MutagenObjectType: ScriptObjectProperty
      Name: TopVascoTallerMarcos
      Object: 000864:{MOD_KEY}
    - MutagenObjectType: ScriptObjectProperty
      Name: TopVascoTallerPractica
      Object: 000866:{MOD_KEY}
    - MutagenObjectType: ScriptObjectProperty
      Name: TopVascoMatsOk
      Object: 00085D:{MOD_KEY}
    - MutagenObjectType: ScriptObjectProperty
      Name: TopVascoAlmacenRegreso
      Object: 000869:{MOD_KEY}
    - MutagenObjectType: ScriptObjectProperty
      Name: TopVascoEnlace
      Object: 00085E:{MOD_KEY}
    - MutagenObjectType: ScriptObjectProperty
      Name: TopVascoRefugio
      Object: 00085F:{MOD_KEY}
    - MutagenObjectType: ScriptObjectProperty
      Name: TopVascoCompletado
      Object: 000860:{MOD_KEY}
    - MutagenObjectType: ScriptObjectProperty
      Name: TopVascoCompletadoB
      Object: 000865:{MOD_KEY}
    - MutagenObjectType: ScriptObjectProperty
      Name: TopPlayerAcepta
      Object: 000871:{MOD_KEY}
    - MutagenObjectType: ScriptObjectProperty
      Name: TopPlayerAterrizaje
      Object: 000872:{MOD_KEY}
    - MutagenObjectType: ScriptObjectProperty
      Name: TopPlayerFaltaExt
      Object: 000873:{MOD_KEY}
    - MutagenObjectType: ScriptObjectProperty
      Name: TopPlayerFaltaMarcos
      Object: 000874:{MOD_KEY}
    - MutagenObjectType: ScriptObjectProperty
      Name: TopPlayerCompletado
      Object: 000875:{MOD_KEY}
    - MutagenObjectType: ScriptObjectProperty
      Name: MsgVascoStartMenu
      Object: 000830:{MOD_KEY}
    - MutagenObjectType: ScriptObjectProperty
      Name: MsgOtherCompanionLocked
      Object: 000831:{MOD_KEY}
    - MutagenObjectType: ScriptObjectProperty
      Name: MsgTransceiverMenu
      Object: 000832:{MOD_KEY}
    - MutagenObjectType: ScriptObjectProperty
      Name: MsgStep10Detail
      Object: 000833:{MOD_KEY}
    - MutagenObjectType: ScriptObjectProperty
      Name: MsgStep20Detail
      Object: 000834:{MOD_KEY}
    - MutagenObjectType: ScriptObjectProperty
      Name: MsgStep30Detail
      Object: 000835:{MOD_KEY}
    - MutagenObjectType: ScriptObjectProperty
      Name: MsgStep35Detail
      Object: 000836:{MOD_KEY}
    - MutagenObjectType: ScriptObjectProperty
      Name: MsgStep40Detail
      Object: 000837:{MOD_KEY}
    - MutagenObjectType: ScriptObjectProperty
      Name: MsgStep50Detail
      Object: 000838:{MOD_KEY}
    - MutagenObjectType: ScriptObjectProperty
      Name: MsgStep60Detail
      Object: 000839:{MOD_KEY}
    - MutagenObjectType: ScriptObjectProperty
      Name: MsgStep70Detail
      Object: 00083A:{MOD_KEY}
    - MutagenObjectType: ScriptObjectProperty
      Name: MsgStep75Detail
      Object: 00083B:{MOD_KEY}
    - MutagenObjectType: ScriptObjectProperty
      Name: MsgStep80Detail
      Object: 00083C:{MOD_KEY}
    - MutagenObjectType: ScriptObjectProperty
      Name: MsgAct1Complete
      Object: 00083D:{MOD_KEY}
    - MutagenObjectType: ScriptObjectProperty
      Name: MsgSupplyCheck
      Object: 00083E:{MOD_KEY}
    - MutagenObjectType: ScriptObjectProperty
      Name: MsgRecipeMenu
      Object: 00083F:{MOD_KEY}
    - MutagenObjectType: ScriptObjectProperty
      Name: MsgRecipeMarcos
      Object: 000840:{MOD_KEY}
    - MutagenObjectType: ScriptObjectProperty
      Name: MsgRecipeExtractor
      Object: 000841:{MOD_KEY}
    - MutagenObjectType: ScriptObjectProperty
      Name: MsgRecipeEnergia
      Object: 000842:{MOD_KEY}
    - MutagenObjectType: ScriptObjectProperty
      Name: MsgRecipeRefugio
      Object: 000843:{MOD_KEY}
    - MutagenObjectType: ScriptObjectProperty
      Name: HelpFlycam
      Object: 000844:{MOD_KEY}
    - MutagenObjectType: ScriptObjectProperty
      Name: HelpOutputLink
      Object: 000845:{MOD_KEY}
    - MutagenObjectType: ScriptObjectProperty
      Name: MsgVascoCalled
      Object: 000846:{MOD_KEY}
    - MutagenObjectType: ScriptObjectProperty
      Name: MsgVascoTallerMenu
      Object: 000847:{MOD_KEY}
    - MutagenObjectType: ScriptObjectProperty
      Name: HelpTransceiverHotkey
      Object: 000848:{MOD_KEY}
  Aliases:
  - Property:
      Name: ''
      Object: 000820:{MOD_KEY}
      Alias: 0
    Scripts:
    - Name: ElSecretoDeVasco_VascoAlias
Name:
  TargetLanguage: English
  Value: 'El secreto de Vasco: Capa 01'
Data:
  Flags:
  - StartGameEnabled
  - StartsEnabled
  - RunOnce
  Priority: 99
  Unused: 0x000000
QuestType: 0475FD:Starfield.esm
QuestFaction: 000805:{MOD_KEY}
UnusedConditions: []
Stages:
- Index: 10
  Unknown: 171
  LogEntries:
  - Flags: []
    Entry:
      TargetLanguage: English
      Value: Habla con Vasco en La Logia para descifrar la directiva Protocolo Pionero.
- Index: 20
  Unknown: 171
  LogEntries:
  - Flags: []
    Entry:
      TargetLanguage: English
      Value: Sube a tu nave en el Espaciopuerto y despega hacia la órbita de Jemison.
- Index: 30
  Unknown: 171
  LogEntries:
  - Flags: []
    Entry:
      TargetLanguage: English
      Value: Escanea Jemison desde órbita pulsando [LB] en el Mapa Estelar.
- Index: 35
  Unknown: 171
  LogEntries:
  - Flags: []
    Entry:
      TargetLanguage: English
      Value: Elige una zona con Plomo (Pb) fuera de Nueva Atlántida y aterriza.
- Index: 40
  Unknown: 171
  LogEntries:
  - Flags: []
    Entry:
      TargetLanguage: English
      Value: Sal de la nave, busca una veta de Plomo con el escáner [LB] y planta la baliza [X] -> [A].
- Index: 50
  Unknown: 171
  LogEntries:
  - Flags: []
    Entry:
      TargetLanguage: English
      Value: Construye un Extractor de Plomo sobre la veta (5 Fe, 4 Al, 2 W).
- Index: 60
  Unknown: 171
  LogEntries:
  - Flags: []
    Entry:
      TargetLanguage: English
      Value: Construye un Panel Solar en Energía para alimentar el extractor (4 Al, 3 Cu, 2 Be).
- Index: 70
  Unknown: 171
  LogEntries:
  - Flags: []
    Entry:
      TargetLanguage: English
      Value: 'Construye un Almacén: sólido para guardar el Plomo (3 Marcos Dinámicos, 6 Fe, 5 Al).'
- Index: 75
  Unknown: 171
  LogEntries:
  - Flags: []
    Entry:
      TargetLanguage: English
      Value: 'Conecta el Extractor al Almacén: sólido con Crear enlace de salida [B] -> [RT] -> [A].'
- Index: 80
  Unknown: 171
  LogEntries:
  - Flags: []
    Entry:
      TargetLanguage: English
      Value: 'Coloca Esclusa + Cuarto pequeño y dentro una Mesa de trabajo industrial (15 Al, 8 Pb, 7 Sellador, 3 Fe).'
- Index: 100
  Unknown: 171
  LogEntries:
  - Flags: []
    Entry:
      TargetLanguage: English
      Value: Capa 01 (Nodo Alfa) descifrada y certificada por Vasco. Recompensa Protocolo de Vasco I desbloqueada.
Objectives:
- Index: 10
  Flags: []
  DisplayText:
    TargetLanguage: English
    Value: Habla con Vasco en La Logia (Protocolo Pionero)
  Targets:
  - AliasID: 0
- Index: 20
  Flags: []
  DisplayText:
    TargetLanguage: English
    Value: Sube a tu nave y despega a la órbita de Jemison [X]
  Targets:
  - AliasID: 7
- Index: 30
  Flags: []
  DisplayText:
    TargetLanguage: English
    Value: 'Abre el Mapa Estelar en órbita y escanea Jemison [LB] (si ya está escaneado, aterriza en Plomo)'
- Index: 35
  Flags: []
  DisplayText:
    TargetLanguage: English
    Value: Elige una zona con Plomo (Pb) en Jemison y aterriza [A -> X]
- Index: 40
  Flags: []
  DisplayText:
    TargetLanguage: English
    Value: Sal de la nave, busca una veta de Plomo [LB] y planta la Baliza [X -> A]
- Index: 50
  Flags: []
  DisplayText:
    TargetLanguage: English
    Value: Coloca un Extractor de Plomo sobre la veta (Vista aérea [Vista])
  Targets:
  - AliasID: 1
- Index: 60
  Flags: []
  DisplayText:
    TargetLanguage: English
    Value: Coloca una Matriz solar en Energía [LB]/[RB]
  Targets:
  - AliasID: 1
- Index: 70
  Flags: []
  DisplayText:
    TargetLanguage: English
    Value: 'Coloca un Almacén: sólido en Capacidad [LB]/[RB]'
  Targets:
  - AliasID: 1
- Index: 75
  Flags: []
  DisplayText:
    TargetLanguage: English
    Value: Crea Enlace de Salida desde el Extractor al Almacén [B -> RT -> A]
  Targets:
  - AliasID: 1
- Index: 80
  Flags: []
  DisplayText:
    TargetLanguage: English
    Value: Coloca Esclusa + Cuarto y dentro una Mesa de trabajo industrial
  Targets:
  - AliasID: 1
- Index: 201
  Flags: []
  DisplayText:
    TargetLanguage: English
    Value: '(Opcional) Compra piezas a Amoli en Jemison Mercantile (Espaciopuerto)'
  Targets:
  - AliasID: 2
- Index: 202
  Flags: []
  DisplayText:
    TargetLanguage: English
    Value: '(Opcional) Compra piezas a Wen en Centro de distribución de las CU (Distrito Comercial)'
  Targets:
  - AliasID: 3
- Index: 203
  Flags: []
  DisplayText:
    TargetLanguage: English
    Value: 'Ve al Taller de La Logia y fabrica 3 Marcos dinámicos (Mesa de trabajo industrial, 1 Fe + 1 Al)'
  Targets:
  - AliasID: 4
- Index: 204
  Flags: []
  DisplayText:
    TargetLanguage: English
    Value: '(Opcional) Mina Aluminio (Al) en la luna Kurtz (órbita Jemison)'
  Targets:
  - AliasID: 5
- Index: 205
  Flags: []
  DisplayText:
    TargetLanguage: English
    Value: '(Opcional) Mina Hierro (Fe) en la luna Zamka (sistema Alpha Centauri)'
  Targets:
  - AliasID: 6
Aliases:
- MutagenObjectType: QuestReferenceAlias
  ID: 0
  Name: Alias_Vasco
  Flags:
  - Optional
  - Essential
  - AllowDisabled
  - AllowReserved
  ALFG: 0
  UniqueActor: 0057BB:Starfield.esm
  VoiceTypes: Null
- MutagenObjectType: QuestReferenceAlias
  ID: 1
  Name: Alias_Outpost
  Flags:
  - Optional
  - AllowDisabled
  - AllowReserved
  ALFG: 0
  VoiceTypes: Null
- MutagenObjectType: QuestReferenceAlias
  ID: 2
  Name: Alias_Amoli
  Flags:
  - Optional
  - AllowDisabled
  ALFG: 0
  UniqueActor: 009FFB:Starfield.esm
  VoiceTypes: Null
- MutagenObjectType: QuestReferenceAlias
  ID: 3
  Name: Alias_Wen
  Flags:
  - Optional
  - AllowDisabled
  ALFG: 0
  UniqueActor: 012489:Starfield.esm
  VoiceTypes: Null
- MutagenObjectType: QuestReferenceAlias
  ID: 4
  Name: Alias_LodgeBench
  Flags:
  - Optional
  - AllowDisabled
  ALFG: 0
  ForcedReference: 110FB4:Starfield.esm
  VoiceTypes: Null
- MutagenObjectType: QuestLocationAlias
  ID: 5
  Name: Alias_KurtzLoc
  Flags:
  - Optional
  ALFG: 0
  SpecificLocation: 06090B:Starfield.esm
- MutagenObjectType: QuestLocationAlias
  ID: 6
  Name: Alias_ZamkaLoc
  Flags:
  - Optional
  ALFG: 0
  SpecificLocation: 06090E:Starfield.esm
- MutagenObjectType: QuestReferenceAlias
  ID: 7
  Name: Alias_PlayerShip
  Flags:
  - Optional
  - AllowDisabled
  - AllowReserved
  ALFG: 0
  VoiceTypes: Null
- MutagenObjectType: QuestReferenceAlias
  ID: 8
  Name: Alias_VascoFollow
  Flags:
  - Optional
  - AllowDisabled
  - AllowReserved
  ALFG: 0
  PackageData:
  - 000818:{MOD_KEY}
  VoiceTypes: Null
- MutagenObjectType: QuestReferenceAlias
  ID: 9
  Name: Alias_VascoSilentWait
  Flags:
  - Optional
  - AllowDisabled
  - AllowReserved
  ALFG: 0
  PackageData:
  - 000819:{MOD_KEY}
  VoiceTypes: Null
""",
    )

    # 5. 25 Vasco CustomScene Topics (000851..000869 -> 000911..000929)
    vasco_topics = [
        ("000851", "ElSecretoDeVasco_TopVascoIntro", "000911", "Capitán. Al completar la entrega del artefacto en La Logia se ha desbloqueado una directiva encriptada en mi núcleo de memoria. Barrett y Walter Stroud la programaron como Protocolo Pionero: organizar una red autónoma de producción y comercio galáctico para Constelación."),
        ("000861", "ElSecretoDeVasco_TopVascoIntroB", "000921", "Para descifrar el primer nivel de archivos debemos levantar un puesto avanzado operativo en Jemison."),
        ("000862", "ElSecretoDeVasco_TopVascoIntroC", "000922", "Si está de acuerdo, quedaré asignado como su único acompañante técnico hasta certificar la base. También añado mi transceptor de enlace a su inventario en Ayuda."),
        ("000852", "ElSecretoDeVasco_TopVascoBloqueoOtro", "000912", "Detecto que otro miembro de la tripulación tiene asignada una directiva prioritaria en curso. Por seguridad operativa no puedo asumir el enlace exclusivo hasta que concluya ese encargo con su acompañante actual."),
        ("000853", "ElSecretoDeVasco_TopVascoDespegar", "000913", "Muy bien, Capitán. Sus archivos permanecerán cifrados hasta que mis sensores verifiquen cada fase sobre el terreno. Primer paso: suba a nuestra nave en el espaciopuerto y despegue hacia la órbita de Jemison."),
        ("000854", "ElSecretoDeVasco_TopVascoOrbita", "000914", "Órbita de Jemison alcanzada. Abra el mapa estelar y pulse L B para realizar un escaneo orbital de recursos. Desde la ciudad a pie el juego no muestra los depósitos minerales, de modo que este paso es obligatorio antes de elegir zona de aterrizaje."),
        ("000855", "ElSecretoDeVasco_TopVascoEscaneado", "000915", "Escaneo orbital completado. Verá franjas coloreadas de plomo, cloro y agua sobre la superficie. Para nuestro primer nodo industrial el plomo es el recurso más práctico. Seleccione con A una zona de plomo fuera de Nueva Atlántida y pulse X para aterrizar."),
        ("000856", "ElSecretoDeVasco_TopVascoAterrizado", "000916", "Aterrizaje confirmado fuera del perímetro urbano. Salga de la nave, aléjese de la rampa y active el escáner con L B. Atención a este detalle clave: no hace falta buscar rocas sueltas en el suelo, ya que esas solo sirven para picar a mano. Los extractores funcionan sobre las grandes manchas de color subterráneas. Pulse X para llevar la baliza en la mano y camine mirando la lista de recursos disponibles en la esquina superior izquierda; en cuanto aparezca Plomo, pulse A para fundar el puesto."),
        ("000857", "ElSecretoDeVasco_TopVascoFaltaExt", "000917", "Un extractor de plomo requiere cinco de hierro, cuatro de aluminio y dos de tungsteno. He marcado en su mapa a Amoli en Jemison Mercantile y a Wen en U C Distribution, además de las lunas Kurtz y Zamka por si prefiere extraerlos manualmente."),
        ("000858", "ElSecretoDeVasco_TopVascoExtractor", "000918", "Baliza operativa y materiales verificados en inventario o bodega. Entre en el menú de construcción, seleccione la pestaña Extractores con L B o R B y coloque un extractor de plomo sobre la veta con A. Puede pulsar Vista para pasar a cámara aérea."),
        ("000859", "ElSecretoDeVasco_TopVascoFaltaPow", "000919", "El extractor está colocado, aunque sin flujo eléctrico su rendimiento actual es exactamente cero. Para construir un panel solar necesita cuatro de aluminio, tres de cobre y dos de berilio. Le dejo marcados los puntos de suministro."),
        ("00085A", "ElSecretoDeVasco_TopVascoEnergia", "00091A", "Extractor listo. Cambie ahora a la pestaña Energía y coloque un panel solar con A. No requiere cableado adicional: el generador alimenta automáticamente todo el perímetro del puesto."),
        ("00085B", "ElSecretoDeVasco_TopVascoAlmacenOk", "00091B", "Suministro eléctrico estable y materiales verificados. Siguiente fase: instalar un almacén de sólidos para recoger el plomo que genera el extractor."),
        ("000867", "ElSecretoDeVasco_TopVascoAlmacenTipos", "000927", "En Starfield existen cuatro tipos de almacenes según el estado del recurso: sólido para minerales como plomo, hierro o aluminio; líquido para agua; gas para helio o argón; y almacén de mercancías para piezas fabricadas como los marcos dinámicos."),
        ("000868", "ElSecretoDeVasco_TopVascoAlmacenUbicacion", "000928", "El extractor se detiene en cuanto se llena su depósito interno, pero conectado a un almacén seguirá extrayendo sin parar. Abra el menú de construcción, vaya a Capacidad con L B o R B y sitúe un almacén sólido en terreno llano, cerca del extractor o de la zona de aterrizaje, para conectarlo fácilmente y recoger material cómodo."),
        ("00085C", "ElSecretoDeVasco_TopVascoFaltaMarcos", "00091C", "Necesita tres marcos dinámicos, seis de hierro y cinco de aluminio. He marcado en su mapa a Amoli en Jemison Mercantile y a Wen en U C Distribution por si prefiere comprarlos, aunque le recomiendo bajar al taller en el sótano de La Logia para fabricarlos usted mismo y repasar las mesas de trabajo."),
        ("000863", "ElSecretoDeVasco_TopVascoTallerResumen", "000923", "Bienvenido al taller de Constelación, Capitán. Todas estas mesas utilizan automáticamente tanto los recursos de su inventario como los de la bodega de la nave. Aquí tiene banco de armas, banco de trajes espaciales, laboratorio farmacéutico, cocina y estación de investigación para desbloquear nuevos proyectos."),
        ("000864", "ElSecretoDeVasco_TopVascoTallerMarcos", "000924", "Para fabricar piezas de puestos avanzados usamos la mesa de trabajo industrial, situada junto a la pared detrás de la estación de investigación. Acérquese a ella y pulse A para abrir el panel de fabricación."),
        ("000866", "ElSecretoDeVasco_TopVascoTallerPractica", "000926", "Dentro de la mesa industrial, seleccione Marco Dinámico. Cada unidad cuesta uno de hierro y uno de aluminio. Fabrique tres unidades con A; en cuanto las tenga, mis sensores volverán a marcar su puesto en Jemison."),
        ("00085D", "ElSecretoDeVasco_TopVascoMatsOk", "00091D", "Recuento completo. Ya dispone de todos los materiales necesarios entre su inventario y la bodega de la nave. Cuando desee continuar, regrese a la baliza del puesto."),
        ("000869", "ElSecretoDeVasco_TopVascoAlmacenRegreso", "000929", "De vuelta en el puesto, Capitán. Ahora que ya dispone de los tres marcos dinámicos, el hierro y el aluminio, podemos construir el almacén de sólidos para guardar el plomo."),
        ("00085E", "ElSecretoDeVasco_TopVascoEnlace", "00091E", "Almacén sólido operativo. Ahora ejecutaremos el paso que con mayor frecuencia provoca fallos de producción. Pulse B en toque corto para entrar en modo Modificar, apunte al extractor, pulse R T para crear enlace de salida y confirme con A sobre el almacén sólido."),
        ("00085F", "ElSecretoDeVasco_TopVascoRefugio", "00091F", "Flujo de enlace confirmado. El nodo ya extrae y almacena plomo de forma autónoma. Última verificación de la Capa Uno: en Estructuras coloque una esclusa y acople un cuarto pequeño, e instale en su interior una mesa de trabajo industrial desde la pestaña Artesanía. Recuerde este hábito para toda la campaña: siempre que lleve aluminio y hierro encima, podrá montar una mesa industrial en cualquier puesto para fabricar piezas como marcos dinámicos o cables de ingravidez en el acto, sin tener que regresar a La Logia ni visitar tiendas."),
        ("000860", "ElSecretoDeVasco_TopVascoCompletado", "000920", "Sensores satisfechos, Capitán. La Capa Uno del Protocolo Pionero ha quedado descifrada. Transfiero el fondo cifrado de cuatro mil quinientos créditos y el registro de optimización logística a su perfil operativo."),
        ("000865", "ElSecretoDeVasco_TopVascoCompletadoB", "000925", "El puesto ya produce su propio plomo, pero la Capa Dos le enseñará a viajar a otras lunas, conectar puestos mediante enlaces de carga y fabricar marcos dinámicos automáticamente. Quedo relevado del enlace exclusivo, pero sigo a su disposición: hable conmigo o use el transceptor cuando quiera iniciar la Capa Dos."),
    ]
    for tfid, tedid, ifid, txt in vasco_topics:
        _write_custom_topic(q_dir, tfid, tedid, ifid, txt, speaker_npc_fid="0057BB:Starfield.esm")

    # 6. 5 Player CustomScene Topics (000871..000875 -> 000951..000955, PlayerVoiceMale01/Female01)
    player_topics = [
        ("000871", "ElSecretoDeVasco_TopPlayerAcepta", "000951", "Una directiva secreta de producción y comercio. No suena nada mal, Vasco. Dime qué pasos hay que seguir y empecemos."),
        ("000872", "ElSecretoDeVasco_TopPlayerAterrizaje", "000952", "Ya hemos tocado tierra. ¿Qué hacemos ahora, Vasco?"),
        ("000873", "ElSecretoDeVasco_TopPlayerFaltaExt", "000953", "Vasco, el sistema me indica que faltan materiales para el extractor de plomo. ¿Dónde podemos conseguirlos?"),
        ("000874", "ElSecretoDeVasco_TopPlayerFaltaMarcos", "000954", "Me faltan marcos dinámicos para montar el almacén sólido. ¿Cuál es la forma más rápida de obtenerlos?"),
        ("000875", "ElSecretoDeVasco_TopPlayerCompletado", "000955", "Base montada, extrayendo y con banco propio. ¿Qué ha desbloqueado exactamente esa directiva tuya, Vasco?"),
    ]
    for tfid, tedid, ifid, txt in player_topics:
        _write_custom_topic(q_dir, tfid, tedid, ifid, txt, speaker_npc_fid=None)

    # 7. Quest 000821 (Acto II: Capa 02 - La Linea de Suministro, StartGameEnabled)
    q2_dir = SPRIGGIT_SRC / "Quests" / f"ElSecretoDeVasco_Act2Quest - 000821_{MOD_KEY}"
    _write_yaml(
        q2_dir / "RecordData.yaml",
        f"""
FormKey: 000821:{MOD_KEY}
EditorID: ElSecretoDeVasco_Act2Quest
FormVersion: 582
VirtualMachineAdapter:
  Scripts:
  - Name: ElSecretoDeVasco_Act2Controller
    Properties:
    - MutagenObjectType: ScriptObjectProperty
      Name: Act1Quest
      Object: 000820:{MOD_KEY}
    - MutagenObjectType: ScriptObjectProperty
      Name: Alias_Vasco
      Object: 000821:{MOD_KEY}
      Alias: 0
    - MutagenObjectType: ScriptObjectProperty
      Name: Alias_PlayerShip
      Object: 000821:{MOD_KEY}
      Alias: 1
    - MutagenObjectType: ScriptObjectProperty
      Name: Alias_VascoFollow
      Object: 000821:{MOD_KEY}
      Alias: 2
    - MutagenObjectType: ScriptObjectProperty
      Name: Alias_KurtzOutpost
      Object: 000821:{MOD_KEY}
      Alias: 3
    - MutagenObjectType: ScriptObjectProperty
      Name: Alias_ZamkaOutpost
      Object: 000821:{MOD_KEY}
      Alias: 4
    - MutagenObjectType: ScriptObjectProperty
      Name: CrewVascoQuest
      Object: 256F51:Starfield.esm
    - MutagenObjectType: ScriptObjectProperty
      Name: SQCompanions
      Object: 2A567C:Starfield.esm
    - MutagenObjectType: ScriptObjectProperty
      Name: SQCrew
      Object: 2A567D:Starfield.esm
    - MutagenObjectType: ScriptObjectProperty
      Name: SQOutpostCargoLink
      Object: 2A6C44:Starfield.esm
    - MutagenObjectType: ScriptObjectProperty
      Name: AVLockedIn
      Object: 0963E6:Starfield.esm
    - MutagenObjectType: ScriptObjectProperty
      Name: AVCarryWeight
      Object: 0002DC:Starfield.esm
    - MutagenObjectType: ScriptObjectProperty
      Name: AVHarvesterRateMult
      Object: 008407:Starfield.esm
    - MutagenObjectType: ScriptObjectProperty
      Name: ItemCredits
      Object: 00000F:Starfield.esm
    - MutagenObjectType: ScriptObjectProperty
      Name: ResIron
      Object: 00556E:Starfield.esm
    - MutagenObjectType: ScriptObjectProperty
      Name: ResAluminum
      Object: 00557D:Starfield.esm
    - MutagenObjectType: ScriptObjectProperty
      Name: ResBeryllium
      Object: 0057D9:Starfield.esm
    - MutagenObjectType: ScriptObjectProperty
      Name: ResTungsten
      Object: 00556B:Starfield.esm
    - MutagenObjectType: ScriptObjectProperty
      Name: ResSealant
      Object: 0055CC:Starfield.esm
    - MutagenObjectType: ScriptObjectProperty
      Name: ResAdaptiveFrame
      Object: 246B6A:Starfield.esm
    - MutagenObjectType: ScriptObjectProperty
      Name: ResZeroWire
      Object: 246B65:Starfield.esm
    - MutagenObjectType: ScriptObjectProperty
      Name: ResTitanium
      Object: 00556D:Starfield.esm
    - MutagenObjectType: ScriptObjectProperty
      Name: LocKurtz
      Object: 06090B:Starfield.esm
    - MutagenObjectType: ScriptObjectProperty
      Name: LocKurtzSurface
      Object: 06090C:Starfield.esm
    - MutagenObjectType: ScriptObjectProperty
      Name: LocKurtzOrbit
      Object: 06090D:Starfield.esm
    - MutagenObjectType: ScriptObjectProperty
      Name: LocZamka
      Object: 06090E:Starfield.esm
    - MutagenObjectType: ScriptObjectProperty
      Name: LocZamkaSurface
      Object: 06090F:Starfield.esm
    - MutagenObjectType: ScriptObjectProperty
      Name: LocZamkaOrbit
      Object: 060910:Starfield.esm
    - MutagenObjectType: ScriptObjectProperty
      Name: TopVascoA2Intro
      Object: 000A51:{MOD_KEY}
    - MutagenObjectType: ScriptObjectProperty
      Name: TopVascoA2Plan
      Object: 000A52:{MOD_KEY}
    - MutagenObjectType: ScriptObjectProperty
      Name: TopVascoA2ViajeKurtz
      Object: 000A53:{MOD_KEY}
    - MutagenObjectType: ScriptObjectProperty
      Name: TopVascoA2KurtzOrbita
      Object: 000A54:{MOD_KEY}
    - MutagenObjectType: ScriptObjectProperty
      Name: TopVascoA2KurtzAterrizado
      Object: 000A55:{MOD_KEY}
    - MutagenObjectType: ScriptObjectProperty
      Name: TopVascoA2KurtzExtraccion
      Object: 000A56:{MOD_KEY}
    - MutagenObjectType: ScriptObjectProperty
      Name: TopVascoA2CargoLinkIntro
      Object: 000A57:{MOD_KEY}
    - MutagenObjectType: ScriptObjectProperty
      Name: TopVascoA2CargoLinkCajas
      Object: 000A58:{MOD_KEY}
    - MutagenObjectType: ScriptObjectProperty
      Name: TopVascoA2ViajeZamka
      Object: 000A59:{MOD_KEY}
    - MutagenObjectType: ScriptObjectProperty
      Name: TopVascoA2ZamkaOrbita
      Object: 000A5A:{MOD_KEY}
    - MutagenObjectType: ScriptObjectProperty
      Name: TopVascoA2ZamkaAterrizado
      Object: 000A5B:{MOD_KEY}
    - MutagenObjectType: ScriptObjectProperty
      Name: TopVascoA2ZamkaBase
      Object: 000A5C:{MOD_KEY}
    - MutagenObjectType: ScriptObjectProperty
      Name: TopVascoA2ConectarRuta
      Object: 000A5D:{MOD_KEY}
    - MutagenObjectType: ScriptObjectProperty
      Name: TopVascoA2FabricadorIntro
      Object: 000A5E:{MOD_KEY}
    - MutagenObjectType: ScriptObjectProperty
      Name: TopVascoA2FabricadorEnlaces
      Object: 000A5F:{MOD_KEY}
    - MutagenObjectType: ScriptObjectProperty
      Name: TopVascoA2ProduccionEspera
      Object: 000A60:{MOD_KEY}
    - MutagenObjectType: ScriptObjectProperty
      Name: TopVascoA2CompletadoA
      Object: 000A61:{MOD_KEY}
    - MutagenObjectType: ScriptObjectProperty
      Name: TopVascoA2AdelantoA3
      Object: 000A62:{MOD_KEY}
    - MutagenObjectType: ScriptObjectProperty
      Name: TopPlayerA2Acepta
      Object: 000A71:{MOD_KEY}
    - MutagenObjectType: ScriptObjectProperty
      Name: TopPlayerA2Completado
      Object: 000A72:{MOD_KEY}
    - MutagenObjectType: ScriptObjectProperty
      Name: MsgAct2OfferMenu
      Object: 000A30:{MOD_KEY}
    - MutagenObjectType: ScriptObjectProperty
      Name: MsgAct2TransceiverMenu
      Object: 000A32:{MOD_KEY}
    - MutagenObjectType: ScriptObjectProperty
      Name: MsgAct2Step20Detail
      Object: 000A33:{MOD_KEY}
    - MutagenObjectType: ScriptObjectProperty
      Name: MsgAct2Step30Detail
      Object: 000A34:{MOD_KEY}
    - MutagenObjectType: ScriptObjectProperty
      Name: MsgAct2Step40Detail
      Object: 000A35:{MOD_KEY}
    - MutagenObjectType: ScriptObjectProperty
      Name: MsgAct2Step50Detail
      Object: 000A36:{MOD_KEY}
    - MutagenObjectType: ScriptObjectProperty
      Name: MsgAct2Step60Detail
      Object: 000A37:{MOD_KEY}
    - MutagenObjectType: ScriptObjectProperty
      Name: MsgAct2Step70Detail
      Object: 000A38:{MOD_KEY}
    - MutagenObjectType: ScriptObjectProperty
      Name: MsgAct2Step80Detail
      Object: 000A39:{MOD_KEY}
    - MutagenObjectType: ScriptObjectProperty
      Name: MsgAct2Step90Detail
      Object: 000A3A:{MOD_KEY}
    - MutagenObjectType: ScriptObjectProperty
      Name: MsgAct2Step100Detail
      Object: 000A3B:{MOD_KEY}
    - MutagenObjectType: ScriptObjectProperty
      Name: MsgAct2Step110Detail
      Object: 000A3C:{MOD_KEY}
    - MutagenObjectType: ScriptObjectProperty
      Name: MsgAct2Step115Detail
      Object: 000A3D:{MOD_KEY}
    - MutagenObjectType: ScriptObjectProperty
      Name: MsgAct2Complete
      Object: 000A3E:{MOD_KEY}
    - MutagenObjectType: ScriptObjectProperty
      Name: MsgAct2SupplyCheck
      Object: 000A3F:{MOD_KEY}
    - MutagenObjectType: ScriptObjectProperty
      Name: MsgAct2RecipeMenu
      Object: 000A40:{MOD_KEY}
    - MutagenObjectType: ScriptObjectProperty
      Name: MsgAct2RecipeCargoLink
      Object: 000A41:{MOD_KEY}
    - MutagenObjectType: ScriptObjectProperty
      Name: MsgAct2RecipeBuilder
      Object: 000A42:{MOD_KEY}
    - MutagenObjectType: ScriptObjectProperty
      Name: MsgAct2RecipeWarehouse
      Object: 000A43:{MOD_KEY}
    - MutagenObjectType: ScriptObjectProperty
      Name: MsgAct2RecipeExotic
      Object: 000A44:{MOD_KEY}
    - MutagenObjectType: ScriptObjectProperty
      Name: MsgOtherCompanionLocked
      Object: 000831:{MOD_KEY}
    - MutagenObjectType: ScriptObjectProperty
      Name: MsgVascoCalled
      Object: 000846:{MOD_KEY}
    - MutagenObjectType: ScriptObjectProperty
      Name: TopVascoBloqueoOtro
      Object: 000852:{MOD_KEY}
Name:
  TargetLanguage: English
  Value: 'El secreto de Vasco: Capa 02'
Data:
  Flags:
  - StartGameEnabled
  - StartsEnabled
  - RunOnce
  Priority: 99
  Unused: 0x000000
QuestType: 0475FD:Starfield.esm
QuestFaction: 000805:{MOD_KEY}
UnusedConditions: []
Stages:
- Index: 10
  Unknown: 171
  LogEntries:
  - Flags: []
    Entry:
      TargetLanguage: English
      Value: Habla con Vasco o usa el Transceptor cuando desees iniciar la Capa 02 (La Línea de Suministro).
- Index: 20
  Unknown: 171
  LogEntries:
  - Flags: []
    Entry:
      TargetLanguage: English
      Value: Abre el Mapa Estelar, haz zoom sobre Jemison y viaja a la órbita de su luna Kurtz.
- Index: 30
  Unknown: 171
  LogEntries:
  - Flags: []
    Entry:
      TargetLanguage: English
      Value: Escanea Kurtz [LB], selecciona una franja de Aluminio (Al) y aterriza [X].
- Index: 40
  Unknown: 171
  LogEntries:
  - Flags: []
    Entry:
      TargetLanguage: English
      Value: Sal de la nave en Kurtz, busca una veta de Aluminio [LB] y funda el puesto [X -> A].
- Index: 50
  Unknown: 171
  LogEntries:
  - Flags: []
    Entry:
      TargetLanguage: English
      Value: 'En Kurtz, monta Extractor: aluminio, Matriz solar y Almacén: sólido enlazado.'
- Index: 60
  Unknown: 171
  LogEntries:
  - Flags: []
    Entry:
      TargetLanguage: English
      Value: 'Construye un Enlace de cargamento (Varios, sin Helio-3) en Kurtz y conecta el Almacén: sólido a Enlace carg. saliente.'
- Index: 70
  Unknown: 171
  LogEntries:
  - Flags: []
    Entry:
      TargetLanguage: English
      Value: Viaja a la luna Zamka (planeta Olivas), escanea con [LB] y aterriza en Hierro (Fe).
- Index: 80
  Unknown: 171
  LogEntries:
  - Flags: []
    Entry:
      TargetLanguage: English
      Value: Sal de la nave en Zamka, busca una veta de Hierro [LB] y planta la segunda baliza [X -> A].
- Index: 90
  Unknown: 171
  LogEntries:
  - Flags: []
    Entry:
      TargetLanguage: English
      Value: 'En Zamka, monta Extractor: hierro, Almacén: sólido enlazado y el segundo Enlace de cargamento.'
- Index: 100
  Unknown: 171
  LogEntries:
  - Flags: []
    Entry:
      TargetLanguage: English
      Value: Usa la consola del Enlace de cargamento en Zamka para conectar la ruta con Kurtz.
- Index: 110
  Unknown: 171
  LogEntries:
  - Flags: []
    Entry:
      TargetLanguage: English
      Value: 'Paso 1 en Zamka: coloca un Fabricante simple configurado en Marco dinámico (Constructores -> Constructor: básico).'
- Index: 112
  Unknown: 171
  LogEntries:
  - Flags: []
    Entry:
      TargetLanguage: English
      Value: 'Paso 2 en Zamka: coloca un Almacén: pequeño (Capacidad) junto al Fabricante simple.'
- Index: 114
  Unknown: 171
  LogEntries:
  - Flags: []
    Entry:
      TargetLanguage: English
      Value: 'Paso 3 en Zamka: conecta Almacén sólido (Fe) y Caja entrante (Al) al Fabricante simple, y su salida al Almacén: pequeño.'
- Index: 115
  Unknown: 171
  LogEntries:
  - Flags: []
    Entry:
      TargetLanguage: English
      Value: 'Espera a que llegue Aluminio de Kurtz y el Fabricante simple produzca el primer Marco dinámico en Almacén: pequeño.'
- Index: 120
  Unknown: 171
  LogEntries:
  - Flags: []
    Entry:
      TargetLanguage: English
      Value: Capa 02 (La Línea de Suministro) certificada. Recompensa Protocolo de Vasco II desbloqueada.
Objectives:
- Index: 20
  Flags: []
  DisplayText:
    TargetLanguage: English
    Value: Viaja en el Mapa Estelar a la órbita de la luna Kurtz (Jemison) [X]
  Targets:
  - AliasID: 5
- Index: 30
  Flags: []
  DisplayText:
    TargetLanguage: English
    Value: Escanea Kurtz [LB] y aterriza en una zona con Aluminio (Al) [A -> X]
  Targets:
  - AliasID: 5
- Index: 40
  Flags: []
  DisplayText:
    TargetLanguage: English
    Value: Sal de la nave, busca veta de Aluminio [LB] y planta la Baliza en Kurtz [X -> A]
  Targets:
  - AliasID: 5
- Index: 50
  Flags: []
  DisplayText:
    TargetLanguage: English
    Value: 'En Kurtz, monta Extractor: aluminio + Matriz solar + Almacén: sólido enlazado'
  Targets:
  - AliasID: 3
- Index: 60
  Flags: []
  DisplayText:
    TargetLanguage: English
    Value: "Construye 'Enlace de cargamento' (Varios, 2.º de la lista) y enlaza Almacén: sólido -> Enlace carg. saliente"
  Targets:
  - AliasID: 3
- Index: 70
  Flags: []
  DisplayText:
    TargetLanguage: English
    Value: Viaja a Zamka (Olivas), escanea [LB] y aterriza en Hierro (Fe) [A -> X]
  Targets:
  - AliasID: 6
- Index: 80
  Flags: []
  DisplayText:
    TargetLanguage: English
    Value: Sal de la nave, busca veta de Hierro [LB] y planta la Baliza en Zamka [X -> A]
  Targets:
  - AliasID: 6
- Index: 90
  Flags: []
  DisplayText:
    TargetLanguage: English
    Value: 'En Zamka, monta Extractor: hierro + Almacén: sólido enlazado + segundo Enlace de cargamento'
  Targets:
  - AliasID: 4
- Index: 100
  Flags: []
  DisplayText:
    TargetLanguage: English
    Value: Abre la consola del Enlace de cargamento en Zamka [A] y conecta la ruta con Kurtz
  Targets:
  - AliasID: 4
- Index: 110
  Flags: []
  DisplayText:
    TargetLanguage: English
    Value: 'En Zamka, coloca un Fabricante simple (Constructores -> Constructor: básico) configurado en Marco dinámico'
  Targets:
  - AliasID: 4
- Index: 112
  Flags: []
  DisplayText:
    TargetLanguage: English
    Value: 'En Zamka, coloca un Almacén: pequeño (Capacidad) junto al Fabricante simple'
  Targets:
  - AliasID: 4
- Index: 114
  Flags: []
  DisplayText:
    TargetLanguage: English
    Value: 'Enlaza [B -> RT -> A]: 1) Almacén sólido (Fe) -> Fabricante, 2) Caja entrante (Al) -> Fabricante, 3) Fabricante -> Almacén pequeño'
  Targets:
  - AliasID: 4
- Index: 115
  Flags: []
  DisplayText:
    TargetLanguage: English
    Value: 'Espera o revisa el Almacén: pequeño hasta producir el primer Marco dinámico'
  Targets:
  - AliasID: 4
Aliases:
- MutagenObjectType: QuestReferenceAlias
  ID: 0
  Name: Alias_Vasco
  Flags:
  - Optional
  - Essential
  - AllowDisabled
  - AllowReserved
  ALFG: 0
  UniqueActor: 0057BB:Starfield.esm
  VoiceTypes: Null
- MutagenObjectType: QuestReferenceAlias
  ID: 1
  Name: Alias_PlayerShip
  Flags:
  - Optional
  - AllowDisabled
  - AllowReserved
  ALFG: 0
  VoiceTypes: Null
- MutagenObjectType: QuestReferenceAlias
  ID: 2
  Name: Alias_VascoFollow
  Flags:
  - Optional
  - AllowDisabled
  - AllowReserved
  ALFG: 0
  PackageData:
  - 000818:{MOD_KEY}
  VoiceTypes: Null
- MutagenObjectType: QuestReferenceAlias
  ID: 3
  Name: Alias_KurtzOutpost
  Flags:
  - Optional
  - AllowDisabled
  - AllowReserved
  ALFG: 0
  VoiceTypes: Null
- MutagenObjectType: QuestReferenceAlias
  ID: 4
  Name: Alias_ZamkaOutpost
  Flags:
  - Optional
  - AllowDisabled
  - AllowReserved
  ALFG: 0
  VoiceTypes: Null
- MutagenObjectType: QuestLocationAlias
  ID: 5
  Name: Alias_KurtzLoc
  Flags:
  - Optional
  ALFG: 0
  SpecificLocation: 06090B:Starfield.esm
- MutagenObjectType: QuestLocationAlias
  ID: 6
  Name: Alias_ZamkaLoc
  Flags:
  - Optional
  ALFG: 0
  SpecificLocation: 06090E:Starfield.esm
""",
    )

    vasco_a2_topics = [
        ("000A51", "ElSecretoDeVasco_TopVascoA2Intro", "000B11", "Capa Dos del Protocolo Pionero desbloqueada: La Línea de Suministro. El objetivo es fabricar marcos dinámicos de forma totalmente automática en el sistema Alpha Centauri."),
        ("000A52", "ElSecretoDeVasco_TopVascoA2Plan", "000B12", "Ninguna luna cercana reúne hierro y aluminio juntos. Extraeremos aluminio en Kurtz, lo enviaremos por enlace de carga hasta Zamka donde hay hierro, y allí un fabricador producirá los marcos sin intervención manual."),
        ("000A53", "ElSecretoDeVasco_TopVascoA2ViajeKurtz", "000B13", "Primer paso: aprender a desplazarse entre planetas y lunas. Suba a la nave, abra el mapa estelar, haga zoom sobre Jemison para ver su luna Kurtz, fíjela como destino y pulse X para viajar a su órbita."),
        ("000A54", "ElSecretoDeVasco_TopVascoA2KurtzOrbita", "000B14", "Órbita de Kurtz alcanzada. Abra el mapa estelar, pulse L B para escanear los depósitos minerales, seleccione con A una franja de aluminio y pulse X para aterrizar."),
        ("000A55", "ElSecretoDeVasco_TopVascoA2KurtzAterrizado", "000B15", "Aterrizaje en Kurtz confirmado. Notará que aquí la gravedad es muy baja. Salga de la nave, active el escáner con L B, busque una veta de aluminio y plante la baliza del puesto con X y A."),
        ("000A56", "ElSecretoDeVasco_TopVascoA2KurtzExtraccion", "000B16", "Baliza de Kurtz operativa. Ahora repita el circuito básico de extracción: coloque un extractor de aluminio, un panel solar y un almacén sólido, y cree el enlace de salida del extractor al almacén con B, R T y A."),
        ("000A57", "ElSecretoDeVasco_TopVascoA2CargoLinkIntro", "000B17", "Aluminio almacenado. Ahora aprenderá la pieza clave de la logística galáctica: el Enlace de cargamento. En la pestaña Varios elija el segundo elemento, llamado simplemente Enlace de cargamento, que mueve recursos gratis dentro del mismo sistema. No lo confunda con Enlace de cargamento intersistema al final de la lista, que requiere helio tres."),
        ("000A58", "ElSecretoDeVasco_TopVascoA2CargoLinkCajas", "000B18", "El Enlace de cargamento cuesta veinte de hierro, doce de aluminio, dos de berilio y dos de cable de ingravidez. Fíjese bien en sus dos contenedores: la caja roja es el enlace saliente, para enviar recursos fuera de esta luna, y la caja verde es el enlace entrante, donde llegan envíos de otros puestos. En Starfield el botón siempre se llama Crear enlace de salida y siempre empieza donde está el material hacia donde viaja. Aquí en Kurtz, pulse B para modificar, apunte a su almacén sólido de aluminio con R T y conéctelo a la caja roja saliente con A. Yo verificaré que el enlace quede bien."),
        ("000A59", "ElSecretoDeVasco_TopVascoA2ViajeZamka", "000B19", "Nodo exportador de Kurtz listo. Ahora abra el mapa estelar, aléjese al sistema Alpha Centauri, seleccione el planeta Olivas y viaje hasta su luna Zamka, donde abunda el hierro."),
        ("000A5A", "ElSecretoDeVasco_TopVascoA2ZamkaOrbita", "000B1A", "Órbita de Zamka alcanzada. Pulse L B en el mapa estelar para escanear sus recursos, elija con A una zona con hierro y pulse X para aterrizar."),
        ("000A5B", "ElSecretoDeVasco_TopVascoA2ZamkaAterrizado", "000B1B", "Aterrizaje en Zamka confirmado. Salga de la nave, busque una veta de hierro con el escáner L B y funde nuestro segundo puesto con X y A."),
        ("000A5C", "ElSecretoDeVasco_TopVascoA2ZamkaBase", "000B1C", "Puesto de Zamka fundado. Monte el extractor de hierro, energía suficiente y un almacén sólido enlazado, y construya aquí el segundo Enlace de cargamento desde la pestaña Varios."),
        ("000A5D", "ElSecretoDeVasco_TopVascoA2ConectarRuta", "000B1D", "Segundo enlace de carga listo. Acérquese ahora a su consola de control, pulse A, seleccione el puesto de Kurtz y active la ruta. Una lanzadera empezará a traer aluminio de Kurtz a la caja entrante de Zamka."),
        ("000A5E", "ElSecretoDeVasco_TopVascoA2FabricadorIntro", "000B1E", "Ya tenemos la ruta con Kurtz y la investigación Construcción uno listas, así que vamos a montar la fábrica automática paso a paso. Empezaremos por el Fabricante simple: he comprobado que tiene todos los materiales. Entre en modo construcción con X, vaya a la pestaña Constructores, elija Constructor básico y coloque un Fabricante simple de Marco dinámico cerca de sus almacenes, asegurándose de tener energía."),
        ("000A5F", "ElSecretoDeVasco_TopVascoA2FabricadorEnlaces", "000B1F", "Fabricante simple colocado. Segundo paso: las piezas fabricadas como los marcos dinámicos no caben en un almacén de sólidos, necesitan un almacén de mercancías. He verificado que dispone de los materiales. Dentro del menú de construcción, cambie a la pestaña Capacidad y coloque un Almacén pequeño justo al lado del fabricante."),
        ("000A74", "ElSecretoDeVasco_TopVascoA2FabricadorConectar", "000B32", "Almacén pequeño listo. Último paso: vamos a conectar tres enlaces en la dirección exacta usando B, R T en el origen y A en el destino. Atención a la caja del enlace de cargamento: en Zamka no toque la caja roja saliente ni lance el enlace desde el fabricante hacia la plataforma, o enviará sus marcos de vuelta a Kurtz. Haga estos tres enlaces: primero, almacén sólido de hierro con R T hacia el fabricante simple; segundo, empiece en la caja verde de enlace entrante, donde llega el aluminio de Kurtz, pulse R T para crear enlace de salida y apunte al fabricante simple; y tercero, fabricante simple hacia el almacén pequeño. Yo comprobaré cada conexión en tiempo real."),
        ("000A60", "ElSecretoDeVasco_TopVascoA2ProduccionEspera", "000B20", "Cadena conectada. En cuanto la lanzadera descargue aluminio de Kurtz, el fabricante simple ensamblará marcos dinámicos automáticamente hacia su almacén pequeño. Espere unos instantes o revise el almacén para certificar el primer lote."),
        ("000A61", "ElSecretoDeVasco_TopVascoA2CompletadoA", "000B21", "Producción automatizada verificada, Capitán. La Capa Dos del Protocolo Pionero ha quedado descifrada. Transfiero nueve mil créditos, mil puntos de experiencia y el registro Protocolo de Vasco Dos a su perfil operativo."),
        ("000A62", "ElSecretoDeVasco_TopVascoA2AdelantoA3", "000B22", "Ya domina la logística dentro de un sistema estelar. La Capa Tres abrirá el comercio interestelar con combustible helio tres, estación de tripulación y defensa frente a piratas. Quedo relevado del enlace exclusivo y disponible cuando quiera continuar."),
        ("000A63", "ElSecretoDeVasco_TopVascoMatFeAl", "000B23", "Para hierro y aluminio sin extractor activo, acuda a Jemison Mercantile junto al espaciopuerto o al Centro de distribución de las CU en el distrito comercial de Nueva Atlántida. También puede excavar vetas en la luna Kurtz o en Zamka usando el cortador."),
        ("000A64", "ElSecretoDeVasco_TopVascoMatMfg", "000B24", "Los marcos dinámicos y el cable de ingravidez se fabrican sin coste en la mesa de trabajo industrial de La Logia o de su puesto. Si prefiere comprarlos, los venden Amoli en Jemison Mercantile, Wen en el Centro de distribución de las CU y Denis en Cydonia."),
        ("000A65", "ElSecretoDeVasco_TopVascoMatMetals", "000B25", "Para cobre, plata, níquel, cobalto o tungsteno, consulte primero el inventario de Jemison Mercantile, el Centro de distribución de las CU y Midtown Minerals en Akila. En las lunas de Alpha Centauri abundan depósitos listos para extraer."),
        ("000A66", "ElSecretoDeVasco_TopVascoMatRaros", "000B26", "El titanio, el sellador y los polímeros suelen aparecer en el Centro de distribución de las CU, en el Emporio Comercial de Neon o en Midtown Minerals. También puede obtener sellador y fibra analizando flora y fauna locales con el escáner."),
        ("000A67", "ElSecretoDeVasco_TopVascoSupplyPause", "000B27", "Atención, Capitán. He revisado su inventario, la bodega de la nave y los almacenes del puesto, y faltan materiales para esta construcción. Pauso temporalmente el objetivo actual y activo la misión de aprovisionamiento con opciones para comprar, fabricar en mesa industrial o extraer."),
        ("000A68", "ElSecretoDeVasco_TopVascoSupplyResume", "000B28", "Materiales completos, Capitán. Ya dispone de todos los recursos necesarios. Cierro la guía de aprovisionamiento y reactivo el objetivo de construcción en su puesto."),
        ("000A69", "ElSecretoDeVasco_TopVascoSupplyOk", "000B29", "Inventario verificado, Capitán. Dispone de todos los materiales necesarios entre su equipo, la nave y el puesto para construir la estructura."),
        ("000A6A", "ElSecretoDeVasco_TopVascoResearchPause", "000B2A", "Atención, Capitán. Para que aparezcan el Fabricante simple y el Almacén pequeño en el menú de construcción, primero debemos investigar Construcción uno en un laboratorio de investigación. Pauso el objetivo del puesto y activo la misión de investigación apuntando al taller de La Logia, aunque también puede usar el laboratorio de su nave."),
        ("000A6B", "ElSecretoDeVasco_TopVascoResearchLodgeTip", "000B2B", "Este es el laboratorio de investigación de Constelación. Al igual que las mesas de trabajo, toma automáticamente recursos de su inventario y de la bodega de la nave. Abra Desarrollo de puestos, seleccione Construcción uno y aporte dos cables de ingravidez, tres marcos dinámicos, tres de hierro y tres de sellador."),
        ("000A6C", "ElSecretoDeVasco_TopVascoResearchDone", "000B2C", "Investigación Construcción uno completada, Capitán. Ya tiene desbloqueados el Fabricante simple en la pestaña Constructores y el Almacén pequeño en la pestaña Capacidad. Verifico ahora si dispone de los materiales para construirlos en Zamka."),
        ("000A6D", "ElSecretoDeVasco_TopVascoSkillPause", "000B2D", "Atención, Capitán. Antes de investigar Construcción uno en el laboratorio, el sistema exige la habilidad Ingeniería de puestos en rango uno, que aún no figura en su perfil. Pauso el objetivo del puesto para explicarle cómo funcionan las habilidades: cada vez que sube de nivel obtiene un punto de habilidad para invertir en cinco ramas, desde Principiante hasta Maestro. Para desbloquear cada fila inferior debe acumular puntos previos en esa misma rama, y para subir una habilidad a rangos superiores primero hay que completar su desafío."),
        ("000A6E", "ElSecretoDeVasco_TopVascoSkillOutpostEng", "000B2E", "Ingeniería de puestos se encuentra en la pestaña Ciencia, en la tercera fila, nivel Experto. Necesita tener ocho puntos previos invertidos en Ciencia y un punto adicional para activarla. Le recomiendo invertir en habilidades muy útiles para nuestros puestos como Geología, Sondeo, Métodos de investigación, Astrodinámica o Escaneo. Si necesita subir niveles rápido, puede fabricar lotes de marcos dinámicos en la mesa industrial con el hierro y aluminio de nuestras lunas, o escanear planetas completos. En cuanto desbloquee Ingeniería de puestos reanudaremos la investigación."),
        ("000A6F", "ElSecretoDeVasco_TopVascoSkillDone", "000B2F", "Habilidad Ingeniería de puestos verificada en su perfil, Capitán. Excelente progreso. Ahora ya puede acceder a Desarrollo de puestos en el laboratorio de investigación. Actualizo el marcador hacia La Logia para completar Construcción uno."),
        ("000A70", "ElSecretoDeVasco_TopVascoResearchMatsPause", "000B30", "Atención, Capitán. Antes de ir al laboratorio de investigación, he comprobado su equipo y la bodega de la nave y faltan materiales para Construcción uno: necesita dos cables de ingravidez, tres marcos dinámicos, tres de hierro y tres de sellador. A estas alturas ya sabe cómo conseguirlos, fabricarlos o comprarlos. Pauso el paso del laboratorio y activo la submisión de aprovisionamiento hasta que los reúna; si tiene cualquier duda, consulte el transceptor de Constelación."),
        ("000A73", "ElSecretoDeVasco_TopVascoResearchMatsReady", "000B31", "Excelente, Capitán. Ya dispone de todos los materiales necesarios para Construcción uno entre su equipo y la bodega de la nave. Cierro la submisión de aprovisionamiento y reactivo el marcador del laboratorio de investigación en La Logia para completar el proyecto."),
        ("000A75", "ElSecretoDeVasco_TopVascoPowerDeficit", "000B33", "Atención, Capitán. He detectado un déficit eléctrico en el puesto: al menos una máquina, como el extractor o el fabricante simple, se ha quedado sin energía. A diferencia de otros sistemas, aquí no suena ninguna alarma; simplemente la máquina deja de producir en silencio. Entre en modo construcción con X, revise en la esquina inferior izquierda la energía total frente a la energía necesaria y coloque más matrices solares, turbinas eólicas o un generador hasta igualar o superar la demanda."),
        ("000A76", "ElSecretoDeVasco_TopVascoPowerRestored", "000B34", "Suministro eléctrico estabilizado, Capitán. Todas las máquinas del puesto tienen ya energía suficiente y han reanudado la producción."),
        ("000A77", "ElSecretoDeVasco_TopVascoA2CraftLocal", "000B35", "Un momento, Capitán. Mis sensores confirman que ya tiene todos los ingredientes necesarios para fabricar aquí mismo las piezas que faltan. No necesita viajar a Nueva Atlántida ni a La Logia: coloque una mesa de trabajo industrial desde la pestaña Artesanía en este mismo puesto si aún no tiene una, y fabrique las piezas sobre la marcha."),
        ("000A78", "ElSecretoDeVasco_TopVascoProdFault", "000B36", "Capitán, mi análisis de la línea de producción de Zamka ha detectado una anomalía que impide fabricar marcos dinámicos. Revise el informe de diagnóstico en pantalla para ver la causa exacta y la solución recomendada."),
        ("000A79", "ElSecretoDeVasco_TopVascoAssistDone", "000B37", "Asistencia completada, Capitán. He revisado las máquinas dañadas, corregido los enlaces de salida de Zamka y desbloqueado los contenedores. Compruebe ahora el terminal del fabricante simple para confirmar la receta de marco dinámico y observe si comienza la producción."),
        ("000A7A", "ElSecretoDeVasco_TopVascoLinkErrKurtzBox", "000B38", "Alto, Capitán. Ha conectado su almacén hacia la caja verde entrante de Kurtz. Para enviar aluminio hacia Zamka debe usar la caja roja saliente. Borre esa línea en modo modificar y conecte el almacén sólido con R T hacia la caja roja saliente."),
        ("000A7B", "ElSecretoDeVasco_TopVascoLinkErrReversed", "000B39", "Atención, Capitán. Ese enlace ha quedado en dirección invertida. Recuerde que Crear enlace de salida siempre empieza en el contenedor donde está el material y apunta hacia donde debe viajar. Borre esa línea y vuelva a lanzarla desde el origen hacia el destino."),
        ("000A7C", "ElSecretoDeVasco_TopVascoLinkErrZamkaOut", "000B3A", "Cuidado, Capitán. Ha usado la caja roja saliente del enlace de cargamento de Zamka. En esta luna la caja roja no se conecta, o la nave se llevará sus marcos dinámicos de vuelta a Kurtz. Borre esa línea y empiece en la caja verde de enlace entrante con R T hacia el fabricante simple."),
    ]
    for tfid, tedid, ifid, txt in vasco_a2_topics:
        _write_custom_topic(q2_dir, tfid, tedid, ifid, txt, speaker_npc_fid="0057BB:Starfield.esm", quest_fid="000821")

    player_a2_topics = [
        ("000A71", "ElSecretoDeVasco_TopPlayerA2Acepta", "000B51", "Vamos allá, Vasco. Enséñame a viajar a esas lunas y montar nuestra primera línea de suministro automática."),
        ("000A72", "ElSecretoDeVasco_TopPlayerA2Completado", "000B52", "Ver llegar la nave de carga y salir los marcos dinámicos solos es otra historia. ¿Qué desbloquea ahora la Capa Dos, Vasco?"),
    ]
    for tfid, tedid, ifid, txt in player_a2_topics:
        _write_custom_topic(q2_dir, tfid, tedid, ifid, txt, speaker_npc_fid=None, quest_fid="000821")

    # 8. Quest 000822 (Suministros de Vasco: Aprovisionamiento, StartGameEnabled, reusable)
    q3_dir = SPRIGGIT_SRC / "Quests" / f"ElSecretoDeVasco_SupplyQuest - 000822_{MOD_KEY}"
    _write_yaml(
        q3_dir / "RecordData.yaml",
        f"""
FormKey: 000822:{MOD_KEY}
EditorID: ElSecretoDeVasco_SupplyQuest
FormVersion: 582
Name:
  TargetLanguage: English
  Value: 'Suministros de Vasco: Aprovisionamiento'
Data:
  Flags:
  - StartGameEnabled
  - StartsEnabled
  Priority: 96
  Unused: 0x000000
QuestType: 047600:Starfield.esm
QuestFaction: 000805:{MOD_KEY}
UnusedConditions: []
Stages:
- Index: 10
  Unknown: 171
  LogEntries:
  - Flags: []
    Entry:
      TargetLanguage: English
      Value: Vasco ha pausado la construcción actual porque faltan materiales. Sigue cualquiera de las opciones marcadas (comprar, fabricar o extraer) o abre el Transceptor para ver el recuento.
Objectives:
- Index: 11
  Flags: []
  DisplayText:
    TargetLanguage: English
    Value: 'Reúne materiales para Kurtz: Extractor: aluminio + Matriz solar + Almacén: sólido'
- Index: 12
  Flags: []
  DisplayText:
    TargetLanguage: English
    Value: 'Reúne materiales para Enlace de cargamento (20 Fe, 12 Al, 2 Be, 2 Cable de ingravidez)'
- Index: 13
  Flags: []
  DisplayText:
    TargetLanguage: English
    Value: 'Reúne materiales para Zamka: Extractor: hierro + Almacén: sólido + Enlace de cargamento'
- Index: 14
  Flags: []
  DisplayText:
    TargetLanguage: English
    Value: 'Reúne materiales para el Fabricante simple (8 Aluminio, 3 Cable ingravidez, 4 Tungsteno, 2 Sellador)'
- Index: 15
  Flags: []
  DisplayText:
    TargetLanguage: English
    Value: 'Reúne materiales para investigar Construcción 1 (2 Cable ingravidez, 3 Marcos dinámicos, 3 Hierro, 3 Sellador) — usa el Transceptor si tienes dudas'
- Index: 16
  Flags: []
  DisplayText:
    TargetLanguage: English
    Value: 'Reúne materiales para el Almacén: pequeño (3 Marcos dinámicos, 6 Aluminio, 5 Titanio)'
- Index: 17
  Flags: []
  DisplayText:
    TargetLanguage: English
    Value: 'Reúne materiales para Extractor: helio-3 en Andraphon (5 Aluminio, 4 Níquel, 3 Cobre) — usa el Transceptor (Logística por radio)'
- Index: 18
  Flags: []
  DisplayText:
    TargetLanguage: English
    Value: 'Reúne materiales para Almacenamiento de gas y energía (3 Marcos dinámicos, 6 Cobre, 5 Tungsteno) — usa el Transceptor (Logística por radio)'
- Index: 19
  Flags: []
  DisplayText:
    TargetLanguage: English
    Value: 'Reúne materiales para Enlace intersistema (20 Hierro, 12 Aluminio, 1 Repetidor, 3 Medidores) — usa el Transceptor (Logística por radio)'
- Index: 22
  Flags: []
  DisplayText:
    TargetLanguage: English
    Value: 'Reúne materiales para Puesto de tripulación en Andraphon (5 Aluminio, 2 Hierro, 3 Níquel) — usa el Transceptor (Logística por radio)'
- Index: 23
  Flags: []
  DisplayText:
    TargetLanguage: English
    Value: 'Reúne materiales para Defensa de los puestos 1 (30 Al, 10 Ti, 8 Cable ingr., 5 Cu, 5 F, 3 Baterías) — usa el Transceptor (Logística por radio)'
- Index: 24
  Flags: []
  DisplayText:
    TargetLanguage: English
    Value: 'Reúne materiales para 2 Torretas Mk I y 1 Minibot de seguridad en Andraphon — usa el Transceptor (Logística por radio)'
- Index: 20
  Flags: []
  DisplayText:
    TargetLanguage: English
    Value: '(Opción Comprar) Amoli en Jemison Mercantile (Espaciopuerto, Nueva Atlántida)'
  Targets:
  - AliasID: 0
- Index: 21
  Flags: []
  DisplayText:
    TargetLanguage: English
    Value: '(Opción Comprar) Wen en Centro de distribución de las CU (Distrito Comercial)'
  Targets:
  - AliasID: 1
- Index: 30
  Flags: []
  DisplayText:
    TargetLanguage: English
    Value: '(Opción Fabricar gratis) Mesa de trabajo industrial en La Logia (Cable ingravidez: 1 Ag+1 Cu | Marco dinámico: 1 Fe+1 Al)'
  Targets:
  - AliasID: 2
- Index: 35
  Flags: []
  DisplayText:
    TargetLanguage: English
    Value: '(Mejor opción — Sin viajar) Construye una Mesa de trabajo industrial aquí (4 Al + 3 Fe) y fabrica las piezas que faltan'
- Index: 40
  Flags: []
  DisplayText:
    TargetLanguage: English
    Value: '(Opción Extraer) Mina o extrae Aluminio (Al) en la luna Kurtz'
  Targets:
  - AliasID: 3
- Index: 41
  Flags: []
  DisplayText:
    TargetLanguage: English
    Value: '(Opción Extraer) Mina o extrae Hierro (Fe) o Cobre (Cu) en la luna Zamka'
  Targets:
  - AliasID: 4
Aliases:
- MutagenObjectType: QuestReferenceAlias
  ID: 0
  Name: Alias_Amoli
  Flags:
  - Optional
  - AllowDisabled
  ALFG: 0
  UniqueActor: 009FFB:Starfield.esm
  VoiceTypes: Null
- MutagenObjectType: QuestReferenceAlias
  ID: 1
  Name: Alias_Wen
  Flags:
  - Optional
  - AllowDisabled
  ALFG: 0
  UniqueActor: 012489:Starfield.esm
  VoiceTypes: Null
- MutagenObjectType: QuestReferenceAlias
  ID: 2
  Name: Alias_LodgeBench
  Flags:
  - Optional
  - AllowDisabled
  ALFG: 0
  ForcedReference: 110FB4:Starfield.esm
  VoiceTypes: Null
- MutagenObjectType: QuestLocationAlias
  ID: 3
  Name: Alias_KurtzLoc
  Flags:
  - Optional
  ALFG: 0
  SpecificLocation: 06090B:Starfield.esm
- MutagenObjectType: QuestLocationAlias
  ID: 4
  Name: Alias_ZamkaLoc
  Flags:
  - Optional
  ALFG: 0
  SpecificLocation: 06090E:Starfield.esm
""",
    )

    # 9. Quest 000823 (Investigacion de Vasco: Construccion 1, StartGameEnabled, reusable)
    q4_dir = SPRIGGIT_SRC / "Quests" / f"ElSecretoDeVasco_ResearchQuest - 000823_{MOD_KEY}"
    _write_yaml(
        q4_dir / "RecordData.yaml",
        f"""
FormKey: 000823:{MOD_KEY}
EditorID: ElSecretoDeVasco_ResearchQuest
FormVersion: 582
Name:
  TargetLanguage: English
  Value: 'Investigación de Vasco: Tecnología de Puestos'
Data:
  Flags:
  - StartGameEnabled
  - StartsEnabled
  Priority: 97
  Unused: 0x000000
QuestType: 047600:Starfield.esm
QuestFaction: 000805:{MOD_KEY}
UnusedConditions: []
Stages:
- Index: 10
  Unknown: 171
  LogEntries:
  - Flags: []
    Entry:
      TargetLanguage: English
      Value: 'Vasco ha pausado la construcción porque falta un requisito tecnológico. Si aún no tienes Ingeniería de puestos (Rango 1), desbloquéala en Menú -> Habilidades -> Ciencia (requiere 8 puntos previos en Ciencia). Después usa el Laboratorio de investigación (La Logia o tu nave) y completa Desarrollo de puestos -> Construcción 1.'
Objectives:
- Index: 5
  Flags: []
  DisplayText:
    TargetLanguage: English
    Value: 'Desbloquea ''Ingeniería de puestos'' (Rango 1) en Menú -> Habilidades -> Ciencia (requiere 8 puntos previos en Ciencia)'
- Index: 10
  Flags: []
  DisplayText:
    TargetLanguage: English
    Value: 'Ve al Laboratorio de investigación (sótano de La Logia o tu nave) y completa Desarrollo de puestos -> Construcción 1'
  Targets:
  - AliasID: 0
- Index: 30
  Flags: []
  DisplayText:
    TargetLanguage: English
    Value: 'Desbloquea ''Ingeniería de puestos'' (Rango 2) en Menú -> Habilidades -> Ciencia (desafío: 5 módulos distintos en puestos + 1 punto)'
- Index: 40
  Flags: []
  DisplayText:
    TargetLanguage: English
    Value: 'Usa un Laboratorio de investigación (constrúyelo en Andraphon, pestaña Fabricación: 4 Al, 2 Cu, 2 Be; o usa tu nave / La Logia) y completa Desarrollo de puestos -> Defensa de los puestos 1'
- Index: 20
  Flags: []
  DisplayText:
    TargetLanguage: English
    Value: '(Si faltan materiales) Compra a Amoli en Jemison Mercantile (Espaciopuerto)'
  Targets:
  - AliasID: 1
- Index: 21
  Flags: []
  DisplayText:
    TargetLanguage: English
    Value: '(Si faltan materiales) Compra a Wen en Centro de distribución de las CU (Distrito Comercial)'
  Targets:
  - AliasID: 2
- Index: 22
  Flags: []
  DisplayText:
    TargetLanguage: English
    Value: '(Si faltan piezas) Fabrica en la Mesa de trabajo industrial de La Logia'
  Targets:
  - AliasID: 3
Aliases:
- MutagenObjectType: QuestReferenceAlias
  ID: 0
  Name: Alias_LodgeResearch
  Flags:
  - Optional
  - AllowDisabled
  ALFG: 0
  ForcedReference: 110FB4:Starfield.esm
  VoiceTypes: Null
- MutagenObjectType: QuestReferenceAlias
  ID: 1
  Name: Alias_Amoli
  Flags:
  - Optional
  - AllowDisabled
  ALFG: 0
  UniqueActor: 009FFB:Starfield.esm
  VoiceTypes: Null
- MutagenObjectType: QuestReferenceAlias
  ID: 2
  Name: Alias_Wen
  Flags:
  - Optional
  - AllowDisabled
  ALFG: 0
  UniqueActor: 012489:Starfield.esm
  VoiceTypes: Null
- MutagenObjectType: QuestReferenceAlias
  ID: 3
  Name: Alias_LodgeBench
  Flags:
  - Optional
  - AllowDisabled
  ALFG: 0
  ForcedReference: 110FB4:Starfield.esm
  VoiceTypes: Null
""",
    )

    # 10. Quest 000824 (Academia Pionero: Cualificacion Cientifica, subrama jugable de habilidades)
    q5_dir = SPRIGGIT_SRC / "Quests" / f"ElSecretoDeVasco_AcademyQuest - 000824_{MOD_KEY}"
    _write_yaml(
        q5_dir / "RecordData.yaml",
        f"""
FormKey: 000824:{MOD_KEY}
EditorID: ElSecretoDeVasco_AcademyQuest
FormVersion: 582
VirtualMachineAdapter:
  Scripts:
  - Name: ElSecretoDeVasco_AcademyController
    Properties:
    - MutagenObjectType: ScriptObjectProperty
      Name: Act2Quest
      Object: 000821:{MOD_KEY}
    - MutagenObjectType: ScriptObjectProperty
      Name: Alias_Vasco
      Object: 000824:{MOD_KEY}
      Alias: 0
    - MutagenObjectType: ScriptObjectProperty
      Name: Alias_LodgeBench
      Object: 000824:{MOD_KEY}
      Alias: 1
    - MutagenObjectType: ScriptObjectProperty
      Name: ItemCredits
      Object: 00000F:Starfield.esm
    - MutagenObjectType: ScriptObjectProperty
      Name: ResAdaptiveFrame
      Object: 246B6A:Starfield.esm
    - MutagenObjectType: ScriptObjectProperty
      Name: ResZeroWire
      Object: 246B65:Starfield.esm
  ScriptFragments:
    MutagenObjectType: QuestScriptFragments
    FileName: ''
Name:
  TargetLanguage: English
  Value: 'Academia Pionero: Cualificación Científica'
Data:
  Flags:
  - StartGameEnabled
  - StartsEnabled
  Priority: 98
  Unused: 0x000000
QuestType: 0475FD:Starfield.esm
QuestFaction: 000805:{MOD_KEY}
UnusedConditions: []
Stages:
- Index: 10
  Unknown: 171
  LogEntries:
  - Flags: []
    Entry:
      TargetLanguage: English
      Value: 'Práctica 1 (Sondeo y Geología en Gagarin). Viaja al planeta Gagarin (Alfa Centauri), escanea 6 muestras de flora (5 especies con Adhesivo y Fibra), fauna (8 especies) o vetas minerales con [LB], y extrae 10 minerales (Plomo, Cloro o Agua) con el cortador.'
- Index: 20
  Unknown: 171
  LogEntries:
  - Flags: []
    Entry:
      TargetLanguage: English
      Value: 'Práctica 2 (Astrodinámica y Escaneo). Salta al sistema Sol y escanea 3 cuerpos desde órbita (ej. Luna, Marte y Titán). Después salta a Narion y escanea 2 cuerpos (ej. Andraphon y Kreet) con [LB].'
- Index: 30
  Unknown: 171
  LogEntries:
  - Flags: []
    Entry:
      TargetLanguage: English
      Value: 'Práctica 3 (Talleres de La Logia). Baja al sótano de La Logia: crea 2 modificaciones en la Mesa de trabajo de armas y 1 mejora de traje espacial o compuesto farmacéutico.'
- Index: 40
  Unknown: 171
  LogEntries:
  - Flags: []
    Entry:
      TargetLanguage: English
      Value: 'Práctica 4 (Producción en serie). Usa el Hierro de Zamka y el Aluminio de Kurtz en la Mesa industrial de La Logia (o tu puesto) para fabricar 20 Marcos dinámicos (20 Fe + 20 Al).'
- Index: 50
  Unknown: 171
  LogEntries:
  - Flags: []
    Entry:
      TargetLanguage: English
      Value: 'Práctica 5 (Encargos de campo). Completa encargos científicos con destino asignado (Cheyenne, Titán y Taller de La Logia) hasta reunir 8 puntos previos en Ciencia + 1 punto para Ingeniería de puestos.'
- Index: 100
  Unknown: 171
  LogEntries:
  - Flags: []
    Entry:
      TargetLanguage: English
      Value: 'Cualificación científica completada: has desbloqueado Ingeniería de puestos (Rango 1). Vasco ha reanudado el Acto II para investigar Construcción 1.'
Objectives:
- Index: 10
  Flags: []
  DisplayText:
    TargetLanguage: English
    Value: '(Práctica 1 - Gagarin) Aterriza en Gagarin (Alfa Centauri) y escanea 6 muestras de flora, fauna o vetas [LB] / [F]'
  Targets:
  - AliasID: 2
- Index: 11
  Flags: []
  DisplayText:
    TargetLanguage: English
    Value: '(Práctica 1 - Gagarin) Recolecta 10 minerales con el cortador en Gagarin (Plomo, Cloro o Agua)'
  Targets:
  - AliasID: 2
- Index: 20
  Flags: []
  DisplayText:
    TargetLanguage: English
    Value: '(Práctica 2 - Sistema Sol) Salta a Sol y escanea desde órbita 3 cuerpos (ej. Luna, Marte y Titán) [LB]'
  Targets:
  - AliasID: 3
- Index: 21
  Flags: []
  DisplayText:
    TargetLanguage: English
    Value: '(Práctica 2 - Sistema Narion) Salta a Narion y escanea desde órbita 2 cuerpos (ej. Kreet y Andraphon) [LB]'
  Targets:
  - AliasID: 4
- Index: 30
  Flags: []
  DisplayText:
    TargetLanguage: English
    Value: '(Práctica 3 - Eon en Mesa de armas) Instala Cargador táctico (1 Pb + 1 Sellador) y Compensador (1 Al + 1 Ni) en La Logia'
  Targets:
  - AliasID: 5
- Index: 31
  Flags: []
  DisplayText:
    TargetLanguage: English
    Value: '(Práctica 3 - Farmacia en La Logia) Elabora 1x Vendas en Laboratorio farmacéutico (1 Fibra + 1 Sellador) o mejora un traje'
  Targets:
  - AliasID: 6
- Index: 35
  Flags: []
  DisplayText:
    TargetLanguage: English
    Value: '(Subtarea materiales Taller) Compra Plomo/Aluminio/Níquel/Fibra/Sellador a Amoli en Jemison Mercantile (Espaciopuerto)'
  Targets:
  - AliasID: 9
- Index: 36
  Flags: []
  DisplayText:
    TargetLanguage: English
    Value: '(Subtarea materiales Taller) O compra los materiales faltantes a Wen en Centro de distribución de las CU (Distrito Comercial)'
  Targets:
  - AliasID: 10
- Index: 40
  Flags: []
  DisplayText:
    TargetLanguage: English
    Value: '(Práctica 4 - Mesa industrial) Fabrica 20 Marcos dinámicos (20 Hierro + 20 Aluminio) en La Logia o tu puesto'
  Targets:
  - AliasID: 1
- Index: 45
  Flags: []
  DisplayText:
    TargetLanguage: English
    Value: '(Subtarea materiales Lote) Consigue Hierro/Aluminio en Zamka/Kurtz o cómpralos a Amoli (Espaciopuerto)'
  Targets:
  - AliasID: 9
- Index: 46
  Flags: []
  DisplayText:
    TargetLanguage: English
    Value: '(Subtarea materiales Lote) O compra Hierro/Aluminio a Wen en Centro de distribución de las CU (Distrito Comercial)'
  Targets:
  - AliasID: 10
- Index: 50
  Flags: []
  DisplayText:
    TargetLanguage: English
    Value: 'Desbloquea ''Ingeniería de puestos'' (Rango 1) en Menú -> Habilidades -> Ciencia (8 pts previos + 1)'
- Index: 51
  Flags: []
  DisplayText:
    TargetLanguage: English
    Value: '(Encargo A - Sistema Cheyenne) Salta a Cheyenne y escanea desde órbita 3 cuerpos (ej. Akila, Montara Luna y Codos) [LB]'
  Targets:
  - AliasID: 7
- Index: 52
  Flags: []
  DisplayText:
    TargetLanguage: English
    Value: '(Encargo B - Luna Titán) Aterriza en Titán (Sistema Sol, Nueva Finca) y extrae 10 minerales (Titanio, Tungsteno, Plomo o Agua) o escanea 4 vetas'
  Targets:
  - AliasID: 8
- Index: 53
  Flags: []
  DisplayText:
    TargetLanguage: English
    Value: '(Encargo C - Taller de La Logia) Fabrica un lote de 15 Marcos dinámicos (15 Fe + 15 Al) o 15 mejoras en La Logia'
  Targets:
  - AliasID: 1
Aliases:
- MutagenObjectType: QuestReferenceAlias
  ID: 0
  Name: Alias_Vasco
  Flags:
  - Optional
  - AllowDisabled
  ALFG: 0
  UniqueActor: 0057BB:Starfield.esm
  VoiceTypes: Null
- MutagenObjectType: QuestReferenceAlias
  ID: 1
  Name: Alias_LodgeBench
  Flags:
  - Optional
  - AllowDisabled
  ALFG: 0
  ForcedReference: 110FB4:Starfield.esm
  VoiceTypes: Null
- MutagenObjectType: QuestReferenceAlias
  ID: 2
  Name: Alias_GagarinMarker
  Flags:
  - Optional
  - AllowDisabled
  ALFG: 0
  ForcedReference: 1A1C3E:Starfield.esm
  VoiceTypes: Null
- MutagenObjectType: QuestReferenceAlias
  ID: 3
  Name: Alias_MarsMarker
  Flags:
  - Optional
  - AllowDisabled
  ALFG: 0
  ForcedReference: 24E1D7:Starfield.esm
  VoiceTypes: Null
- MutagenObjectType: QuestReferenceAlias
  ID: 4
  Name: Alias_KreetMarker
  Flags:
  - Optional
  - AllowDisabled
  ALFG: 0
  ForcedReference: 13D2E4:Starfield.esm
  VoiceTypes: Null
- MutagenObjectType: QuestReferenceAlias
  ID: 5
  Name: Alias_LodgeWeaponBench
  Flags:
  - Optional
  - AllowDisabled
  ALFG: 0
  ForcedReference: 110FB4:Starfield.esm
  VoiceTypes: Null
- MutagenObjectType: QuestReferenceAlias
  ID: 6
  Name: Alias_LodgeArmorBench
  Flags:
  - Optional
  - AllowDisabled
  ALFG: 0
  ForcedReference: 11B754:Starfield.esm
  VoiceTypes: Null
- MutagenObjectType: QuestReferenceAlias
  ID: 7
  Name: Alias_AkilaMarker
  Flags:
  - Optional
  - AllowDisabled
  ALFG: 0
  ForcedReference: 2BACFB:Starfield.esm
  VoiceTypes: Null
- MutagenObjectType: QuestReferenceAlias
  ID: 8
  Name: Alias_TitanMarker
  Flags:
  - Optional
  - AllowDisabled
  ALFG: 0
  ForcedReference: 2957BE:Starfield.esm
  VoiceTypes: Null
- MutagenObjectType: QuestReferenceAlias
  ID: 9
  Name: Alias_Amoli
  Flags:
  - Optional
  - AllowDisabled
  ALFG: 0
  UniqueActor: 009FFB:Starfield.esm
  VoiceTypes: Null
- MutagenObjectType: QuestReferenceAlias
  ID: 10
  Name: Alias_Wen
  Flags:
  - Optional
  - AllowDisabled
  ALFG: 0
  UniqueActor: 012489:Starfield.esm
  VoiceTypes: Null
""",
    )

    vasco_acad_topics = [
        ("000C31", "ElSecretoDeVasco_TopAcadIntro", "000C51", "Capitán, para investigar Construcción uno antes debemos cubrir el requisito Ingeniería de puestos en rango uno. Pauso temporalmente el proyecto en Zamka e inicio la subrama Academia Pionero: cuatro prácticas guiadas con destinos reales en Alfa Centauri, Sol, Narion y los talleres de La Logia. En cuanto desbloquee Ingeniería de puestos en su perfil, volveremos automáticamente a la línea de producción."),
        ("000C32", "ElSecretoDeVasco_TopAcadPrac1", "000C52", "Práctica uno: Sondeo y Geología en Gagarin, dentro del propio sistema Alfa Centauri. He marcado el planeta en su mapa estelar. Tiene atmósfera respirable, cinco especies de flora con adhesivo y fibra, ocho de fauna y vetas de plomo, cloro y agua. Aterrice, escanee seis muestras con el escáner manual y extraiga diez minerales con el cortador."),
        ("000C33", "ElSecretoDeVasco_TopAcadPrac2", "000C53", "Práctica uno superada en Gagarin, Capitán. Transfiero experiencia y créditos a su cuenta. Pasamos a la práctica dos: Astrodinámica y Escaneo orbital. Primero salte al sistema Sol y escanee desde órbita tres cuerpos, por ejemplo la Luna, Marte y Titán. Después salte a Narion y escanee dos más, como Andraphon y Kreet."),
        ("000C34", "ElSecretoDeVasco_TopAcadPrac3", "000C54", "Cartografía de Sol y Narion completada. Regrese ahora al taller en el sótano de La Logia, donde lo esperaré para guiarle paso a paso: instalaremos un cargador táctico y un compensador en una pistola Eon, y elaboraremos unas vendas en el laboratorio farmacéutico. Si falta algún material, activaré las tiendas de Nueva Atlántida."),
        ("000C35", "ElSecretoDeVasco_TopAcadPrac4", "000C55", "Excelente trabajo en los talleres de Constelación, Capitán. Llegamos a la práctica cuatro: producción industrial en serie. Acuda a la mesa de trabajo industrial marcada en el sótano de La Logia, o a la de su puesto, y fabrique veinte marcos dinámicos usando el hierro de Zamka y el aluminio de Kurtz."),
        ("000C36", "ElSecretoDeVasco_TopAcadPrac5", "000C56", "Ha completado las cuatro prácticas troncales de la Academia. Si ya dispone de puntos suficientes, abra Habilidades, pestaña Ciencia, y active Ingeniería de puestos en la tercera fila con ocho puntos previos en la rama. Si aún necesita experiencia, he activado encargos con destino marcado empezando por la cartografía orbital de Akila y Cheyenne."),
        ("000C37", "ElSecretoDeVasco_TopAcadContractNext", "000C57", "Encargo científico completado, Capitán. Bonificación de experiencia y créditos transferida. He actualizado el siguiente destino marcado entre el sistema Cheyenne, la luna minera Titán en el sistema Sol y el taller industrial de La Logia."),
        ("000C38", "ElSecretoDeVasco_TopAcadLodgeMats", "000C58", "Bienvenido al taller del sótano de La Logia, Capitán. Vamos a instalar un cargador táctico y un compensador en su pistola Eon y a elaborar unas vendas en el laboratorio farmacéutico. Sin embargo, detecto que faltan algunos materiales entre su inventario y la bodega de la nave. He activado subtareas marcando a Amoli en Jemison Mercantile y a Wen en el Centro de distribución para comprarlos rápidamente."),
        ("000C39", "ElSecretoDeVasco_TopAcadLodgeP3Go", "000C59", "Bienvenido al taller del sótano de La Logia, Capitán. He verificado su inventario y la bodega de la nave: dispone de todos los materiales necesarios. Acérquese primero a la mesa de trabajo de armas para instalar un cargador táctico y un compensador en su pistola Eon, y después elabore unas vendas en el laboratorio farmacéutico con fibra y sellador."),
        ("000C3A", "ElSecretoDeVasco_TopAcadLodgeP4Mats", "000C5A", "Atención, Capitán. Para completar el lote de veinte marcos dinámicos en la mesa industrial necesita más hierro y aluminio entre su inventario y la bodega de la nave. He marcado como subtarea a Amoli y a Wen en Nueva Atlántida por si desea comprarlos, aunque también puede recogerlos en sus extractores de Zamka y Kurtz."),
    ]
    for tfid, tedid, ifid, txt in vasco_acad_topics:
        _write_custom_topic(q5_dir, tfid, tedid, ifid, txt, speaker_npc_fid="0057BB:Starfield.esm", quest_fid="000824")

    # 11. BOOK 000D30 (Archivo Descifrado: Legado de Constelacion) + Messages 000D00..000D25 + Quest 000825 (Acto III)
    _write_yaml(
        SPRIGGIT_SRC / "Books" / f"ElSecretoDeVasco_FinalArchiveNote - 000D30_{MOD_KEY}.yaml",
        f"""FormKey: 000D30:{MOD_KEY}
EditorID: ElSecretoDeVasco_FinalArchiveNote
FormVersion: 582
Name:
  TargetLanguage: English
  Value: 'Archivo Descifrado: Legado de Constelación'
Model:
  File: Items\\DataSlate\\DataSlate01.nif
  LightLayer: 1
Weight: 0.0
Value: 0
Description:
  TargetLanguage: English
  Value: |
    REGISTRO CIFRADO DE CONSTELACIÓN — DIRECTIVA BARRETT / STROUD (CAPAS 01–03)

    Si has llegado a descifrar este bloque completo en Andraphon, el protocolo de contingencia ha funcionado exactamente como diseñamos Barrett y yo antes de su última misión en Vectera.

    La subrutina "Protocolo Pionero" alojada en el núcleo de Vasco no era únicamente un asistente técnico para nuevos capitanes. Su objetivo estratégico era entrenar al titular de la nave Frontera en la fundación de puestos autónomos, el establecimiento de rutas logísticas intra-sistema, la consolidación de enlaces interestelares alimentados por helio-3, la asignación de tripulación y la defensa automatizada de perímetros.

    Con Nodo Alfa (Jemison), la línea Kurtz-Zamka y la estación fronteriza de Andraphon operativas bajo la red de Constelación, la organización conserva capacidad industrial y energética propia incluso si Nueva Atlántida quedase aislada.

    Como autorización final del Protocolo Pionero, el enlace comercial cifrado de tu Transceptor queda ampliado permanentemente a nivel de suministro táctico, habilitando el abastecimiento por radio de munición y suministros médicos con reposición cada 24 horas UT.

    -- Walter Stroud & Barrett, Archivo de Contingencia de La Logia.
""",
    )

    # Messages 000D00..000D25 (Acto III)
    _write_message(
        "000D00",
        "ElSecretoDeVasco_MsgAct3OfferMenu",
        "Capa 03 Desbloqueada: Red Interestelar",
        (
            "Vasco ha descifrado la tercera y última capa de la directiva de Barrett y Walter Stroud:\n\n"
            "Objetivo: fundar la estación de Helio-3 en Andraphon (sistema Narion), conectar un Enlace intersistema con Zamka, asignar tripulación y defender la base frente a la Flota Carmesí.\n\n"
            "Lista completa Capa 03 (Andraphon + Zamka + Defensa 1 + 2 Torretas + Minibot):\n"
            "- 76 Al (46 con Defensa 1), 50 Fe, 20 Cu, 11 Be, 10 Cable ingravidez, 10 Ti\n"
            "- 7 Ni, 6 Pb, 6 Medidores reacción, 5 W, 5 Flúor, 3 Marcos dinám., 3 Baterías positr., 2 Repetidores com.\n"
            "Tip: al recoger la Galileo III, el Transceptor desbloquea compra/venta por radio sin viajar (y munición + botiquines tras acabar el Acto III).\n\n"
            "¿Quieres iniciar ahora la Capa 03: Red Interestelar?"
        ),
        is_box=True,
        buttons=[
            "Iniciar Capa 03: Red Interestelar",
            "Hablar normalmente con Vasco",
            "Ahora no",
        ],
    )
    _write_message(
        "000D01",
        "ElSecretoDeVasco_MsgAct3TransceiverReady",
        "Transceptor de Constelación — Capa 03 Lista",
        (
            "Has completado la Capa 02 (Kurtz + Zamka). La Capa 03: Red Interestelar (Andraphon, Narion) está lista cuando quieras.\n\n"
            "Lista completa Capa 03 (Andraphon + Defensa 1 + 2 Torretas + Minibot):\n"
            "- 76 Al (46 con Defensa 1), 50 Fe, 20 Cu, 11 Be, 10 Cable ingrav., 10 Ti, 7 Ni, 6 Pb, 6 Med. reacción, 5 W, 5 F, 3 Marcos, 3 Bat. positrones, 2 Repetidores.\n"
            "Tip: al recibir la Galileo III, este Transceptor abre tienda por radio sin viajar (y munición + botiquines al completar el Acto III)."
        ),
        is_box=True,
        buttons=[
            "Iniciar Capa 03: Red Interestelar (Vasco)",
            "Leer resumen del Acto II",
            "Volver a oír a Vasco (con voz)",
            "Materiales que llevo (+ bodega nave)",
            "¿Dónde consigo un material? (Vasco)",
            "Recetas del Acto II",
            "Llamar a Vasco junto a mí",
            "Cerrar",
        ],
    )
    _write_message(
        "000D02",
        "ElSecretoDeVasco_MsgAct3TransceiverMenu",
        "Transceptor de Constelación (Capa 03: Red Interestelar)",
        "Directiva final activa en Andraphon (Narion) <-> Alfa Centauri:",
        is_box=True,
        buttons=[
            "¿Qué toca ahora? (paso a paso)",
            "Volver a oír a Vasco (con voz)",
            "Comprobar suministros / requisitos",
            "Logística comercial por radio (Galileo III)",
            "¿Dónde consigo un material? (Vasco)",
            "Recetas de la Capa 03",
            "Llamar a Vasco junto a mí",
            "Cerrar",
        ],
    )
    _write_message(
        "000D03",
        "ElSecretoDeVasco_MsgAct3RecipeMenu",
        "Recetas — Capa 03: Red Interestelar",
        "Elige el módulo o requisito de la Capa 03 que quieres revisar:",
        is_box=True,
        buttons=[
            "Extractor: helio-3 y Almacenamiento de gas",
            "Enlace de cargamento: intersistema",
            "Puesto de tripulación",
            "Defensa de los puestos 1, Torretas y Minibot",
            "Volver",
            "Cerrar",
        ],
    )
    _write_message(
        "000D04",
        "ElSecretoDeVasco_MsgAct3RecipeHe3",
        "Receta: Extractor: helio-3 y Almacenamiento de gas",
        (
            "1. Extractor: helio-3 (pestaña Extractores):\n"
            "   - 5 Aluminio (Al)\n"
            "   - 4 Níquel (Ni)\n"
            "   - 3 Cobre (Cu)\n"
            "   (Requiere 5 unidades de energía).\n\n"
            "2. Almacenamiento de gas (pestaña Capacidad):\n"
            "   - 3 Marcos dinámicos\n"
            "   - 6 Cobre (Cu)\n"
            "   - 5 Tungsteno (W)\n\n"
            "Recuerda enlazar [B] -> [RT] -> [A] del Extractor al Almacenamiento de gas."
        ),
        is_box=True,
        buttons=["Cerrar", "Volver"],
    )
    _write_message(
        "000D05",
        "ElSecretoDeVasco_MsgAct3RecipeInterLink",
        "Receta: Enlace de cargamento: intersistema",
        (
            "Enlace de cargamento: intersistema (pestaña Varios, con depósito lateral de Helio-3):\n"
            "   - 20 Hierro (Fe) + 12 Aluminio (Al)\n"
            "   - 1 Repetidor de comunicaciones\n"
            "   - 3 Medidores de reacción\n\n"
            "Cómo fabricarlos en Mesa de trabajo industrial:\n"
            "   - Repetidor de comunicaciones = 1 Reóstato de grado tau (1 Be + 1 Cu) + 1 Imán isocéntrico (1 Ni + 1 Co)\n"
            "   - Medidor de reacción = 2 Aluminio (Al) + 1 Cobre (Cu)\n\n"
            "Tiendas (stock aleatorio): Apex Electronics y Autoridad Comercial (El Pozo), Outland y Centro de distribución CU (Nueva Atlántida), Midtown Minerals (Akila)."
        ),
        is_box=True,
        buttons=["Cerrar", "Volver"],
    )
    _write_message(
        "000D06",
        "ElSecretoDeVasco_MsgAct3RecipeCrew",
        "Receta: Puesto de tripulación",
        (
            "Puesto de tripulación (pestaña Varios):\n"
            "   - 5 Aluminio (Al)\n"
            "   - 2 Hierro (Fe)\n"
            "   - 3 Níquel (Ni)\n\n"
            "Habilita 2 plazas de tripulación en el puesto sin perks extra.\n"
            "Luego abre [Menú] -> Nave (abajo izquierda) -> [Y] Tripulación y asigna al menos 1 especialista a Andraphon."
        ),
        is_box=True,
        buttons=["Cerrar", "Volver"],
    )
    _write_message(
        "000D07",
        "ElSecretoDeVasco_MsgAct3RecipeDefense",
        "Recetas: Defensa de los puestos 1 y Defensas",
        (
            "Laboratorio de investigación en la base (pestaña Fabricación):\n"
            "   - 4 Aluminio + 2 Cobre + 2 Berilio\n\n"
            "Proyecto Defensa de los puestos 1 (Laboratorio de investigación):\n"
            "   Requisito: Ingeniería de puestos Rango 2\n"
            "   Materiales: 30 Aluminio + 10 Titanio + 8 Cables ingravidez + 5 Cobre + 5 Flúor + 3 Baterías de positrones\n"
            "   (Batería de positrones en Mesa industrial: 1 Reóstato de grado tau + 2 Antimonio + 2 Vanadio).\n\n"
            "Torreta balística Mk I (pestaña Defensas):\n"
            "   - 4 Hierro + 2 Berilio + 3 Plomo\n"
            "Torreta láser Mk I (pestaña Defensas):\n"
            "   - 4 Aluminio + 2 Berilio + 3 Flúor + 2 Cloro\n\n"
            "Minibot de seguridad (pestaña Robots, requiere Defensa de los puestos 1):\n"
            "   - 4 Aluminio + 2 Cables de ingravidez + 3 Berilio"
        ),
        is_box=True,
        buttons=["Cerrar", "Volver"],
    )
    _write_message("000D08", "ElSecretoDeVasco_MsgAct3Step20Detail", "Paso actual: Saltar a Andraphon (Narion)", "Abre el Mapa Estelar, selecciona el sistema Narion (1 salto desde Alfa Centauri), elige el planeta Sumati y viaja a la órbita de su luna Andraphon.", is_box=True, buttons=["Cerrar", "Volver"])
    _write_message("000D09", "ElSecretoDeVasco_MsgAct3Step30Detail", "Paso actual: Escanear y aterrizar en He-3", "En órbita de Andraphon, pulsa [LB] para escanear los recursos, elige una zona verde con Helio-3 (He-3) y pulsa [X] para aterrizar.", is_box=True, buttons=["Cerrar", "Volver"])
    _write_message("000D0A", "ElSecretoDeVasco_MsgAct3Step40Detail", "Paso actual: Fundar el puesto en Andraphon", "Sal de la nave, activa el escáner con [LB] y pulsa [X] para llevar la baliza en la mano.\nRecuerda: no busques rocas sueltas; camina sobre las manchas coloreadas del suelo mirando la lista arriba a la izquierda hasta que aparezca Helio-3 (He-3) y pulsa [A].", is_box=True, buttons=["Cerrar", "Volver"])
    _write_message("000D0B", "ElSecretoDeVasco_MsgAct3Step50Detail", "Paso 1: Extractor: helio-3", "Entra en Construcción [X], abre Extractores [LB]/[RB] y coloca un Extractor: helio-3 sobre la veta.\nCoste: 5 Aluminio + 4 Níquel + 3 Cobre.", is_box=True, buttons=["Cerrar", "Volver"])
    _write_message("000D0C", "ElSecretoDeVasco_MsgAct3Step55Detail", "Paso 2: Energía + Almacenamiento de gas + Enlace", "1. Asegúrate de tener al menos 5 de energía (Energía [LB]/[RB]).\n2. En Capacidad [LB]/[RB], coloca un Almacenamiento de gas (NO Almacén: pequeño ni Contenedor de transferencia).\n3. Pulsa [B], apunta al Extractor: helio-3 -> [RT] -> apunta al Almacenamiento de gas -> [A].", is_box=True, buttons=["Cerrar", "Volver"])
    _write_message("000D0D", "ElSecretoDeVasco_MsgAct3Step60Detail", "Paso 3: Enlace de cargamento: intersistema", "En Varios [LB]/[RB], construye un Enlace de cargamento: intersistema en Andraphon.\nCoste: 20 Hierro + 12 Aluminio + 1 Repetidor de comunicaciones + 3 Medidores de reacción.", is_box=True, buttons=["Cerrar", "Volver"])
    _write_message("000D0E", "ElSecretoDeVasco_MsgAct3Step65Detail", "Paso 4: Enlazar combustible Helio-3", "Pulsa [B] (Modificar), selecciona tu Almacenamiento de gas con Helio-3, pulsa [RT] (Crear enlace de salida) y llévalo al contenedor de combustible lateral de la plataforma intersistema [A].", is_box=True, buttons=["Cerrar", "Volver"])
    _write_message("000D0F", "ElSecretoDeVasco_MsgAct3Step70Detail", "Paso 5: Conectar Zamka <-> Andraphon", "Viaja a tu puesto de Zamka (Alfa Centauri), coloca allí un segundo Enlace de cargamento: intersistema y usa su consola de control [A] para emparejarlo con Andraphon.\nCoste: 20 Hierro + 12 Aluminio + 1 Repetidor de comunicaciones + 3 Medidores de reacción.", is_box=True, buttons=["Cerrar", "Volver"])
    _write_message("000D10", "ElSecretoDeVasco_MsgAct3Step80Detail", "Paso 6: Puesto de tripulación", "Regresa a Andraphon, entra en Construcción [X], ve a Varios [LB]/[RB] y construye un Puesto de tripulación.\nCoste: 5 Aluminio + 2 Hierro + 3 Níquel.", is_box=True, buttons=["Cerrar", "Volver"])
    _write_message("000D11", "ElSecretoDeVasco_MsgAct3Step85Detail", "Paso 7: Asignar tripulante a Andraphon", "1. Abre el menú general -> ficha de tu Nave (abajo izquierda) -> pulsa [Y] (Tripulación).\n2. Selecciona un especialista libre y pulsa [A] para asignarlo a Andraphon.\n3. Si no tienes tripulante disponible, ve a The Viewport (Espaciopuerto de Nueva Atlántida) o a La Logia.\n\nNota técnica: 'Gestión de puestos' (Social) amplía los límites de puestos/enlaces, y 'Asentamiento planetario' (Ciencia) permite construir en planetas extremos.", is_box=True, buttons=["Cerrar", "Volver"])
    _write_message("000D12", "ElSecretoDeVasco_MsgAct3Step90Detail", "Paso 8: Defensa de los puestos 1", "1. Asegúrate de tener 'Ingeniería de puestos' en Rango 2 (Menú -> Habilidades -> Ciencia).\n2. Construye un Laboratorio de investigación en tu hábitat de Andraphon (pestaña Fabricación: 4 Al + 2 Cu + 2 Be) — o usa el de tu nave / La Logia — y completa Desarrollo de puestos -> Defensa de los puestos 1.", is_box=True, buttons=["Cerrar", "Volver"])
    _write_message("000D13", "ElSecretoDeVasco_MsgAct3Step95Detail", "Paso 9: Construir perímetro defensivo", "En Andraphon:\n1. En Defensas [LB]/[RB], coloca al menos 2 Torretas (Mk I balísticas o láser) con energía suficiente.\n2. En Robots [LB]/[RB], coloca 1 Minibot de seguridad.\n\nCuando salgas del modo construcción, el perímetro entrará en guardia real.", is_box=True, buttons=["Cerrar", "Volver"])
    _write_message("000D14", "ElSecretoDeVasco_MsgAct3Step100Detail", "Paso actual: Rechazar incursión pirata", "Una patrulla de la Flota Carmesí está atacando el perímetro de Andraphon. Elimina a todos los piratas junto a tus torretas, el Minibot de seguridad, la tripulación y Vasco.", is_box=True, buttons=["Cerrar", "Volver"])
    _write_message("000D15", "ElSecretoDeVasco_MsgAct3Step110Detail", "Paso actual: Archivo final de Vasco", "Has defendido Andraphon. Habla o quédate junto a Vasco para escuchar el descifrado final del archivo de Barrett y Walter Stroud.", is_box=True, buttons=["Cerrar", "Volver"])
    _write_message("000D16", "ElSecretoDeVasco_MsgAct3StepDoneDetail", "Capa 03 completada", "Has completado las tres capas de El secreto de Vasco. Consulta el archivo 'Legado de Constelación' en tu inventario (Notas) y usa el enlace comercial por radio de este Transceptor para acceder a tu recompensa final: compra de recursos, munición (todos los calibres) y curación con reposición cada 24 h UT.", is_box=True, buttons=["Cerrar", "Volver"])
    _write_message(
        "000D18",
        "ElSecretoDeVasco_MsgAct3Missing50",
        "Vasco: Faltan materiales (Extractor: helio-3)",
        (
            "He calculado lo que falta entre inventario, nave y Andraphon para el Extractor: helio-3:\n"
            "- Aluminio (Al): faltan %.0f\n"
            "- Níquel (Ni): faltan %.0f\n"
            "- Cobre (Cu): faltan %.0f\n\n"
            "Usa el botón de abajo para pedirlos al instante por radio con la Galileo III o abre la tienda de compra y venta desde el Transceptor."
        ),
        is_box=True,
        buttons=["Pedir lo que falta por radio (Galileo III)", "Abrir tienda por radio (comprar / vender)", "Cerrar"],
    )
    _write_message(
        "000D19",
        "ElSecretoDeVasco_MsgAct3Missing55",
        "Vasco: Faltan materiales (Almacenamiento de gas)",
        (
            "Para construir el Almacenamiento de gas en Andraphon faltan:\n"
            "- Marcos dinámicos: faltan %.0f\n"
            "- Cobre (Cu): faltan %.0f\n"
            "- Tungsteno (W): faltan %.0f\n\n"
            "Usa el botón de abajo para pedirlos al instante por radio con la Galileo III o abre la tienda de compra y venta desde el Transceptor."
        ),
        is_box=True,
        buttons=["Pedir lo que falta por radio (Galileo III)", "Abrir tienda por radio (comprar / vender)", "Cerrar"],
    )
    _write_message(
        "000D1A",
        "ElSecretoDeVasco_MsgAct3Missing60",
        "Vasco: Faltan materiales (Enlace intersistema)",
        (
            "Para colocar un Enlace de cargamento: intersistema faltan:\n"
            "- Hierro (Fe): faltan %.0f\n"
            "- Aluminio (Al): faltan %.0f\n"
            "- Repetidor de comunicaciones: faltan %.0f\n"
            "- Medidores de reacción: faltan %.0f\n\n"
            "Usa el botón de abajo para pedirlos al instante por radio con la Galileo III o abre la tienda de compra y venta desde el Transceptor."
        ),
        is_box=True,
        buttons=["Pedir lo que falta por radio (Galileo III)", "Abrir tienda por radio (comprar / vender)", "Cerrar"],
    )
    _write_message(
        "000D1B",
        "ElSecretoDeVasco_MsgAct3Missing80",
        "Vasco: Faltan materiales (Puesto de tripulación)",
        (
            "Para construir el Puesto de tripulación faltan:\n"
            "- Aluminio (Al): faltan %.0f\n"
            "- Hierro (Fe): faltan %.0f\n"
            "- Níquel (Ni): faltan %.0f\n\n"
            "Usa el botón de abajo para pedirlos al instante por radio con la Galileo III o abre la tienda de compra y venta desde el Transceptor."
        ),
        is_box=True,
        buttons=["Pedir lo que falta por radio (Galileo III)", "Abrir tienda por radio (comprar / vender)", "Cerrar"],
    )
    _write_message(
        "000D1C",
        "ElSecretoDeVasco_MsgAct3Missing90Research",
        "Vasco: Faltan materiales (Defensa de los puestos 1)",
        (
            "Para investigar Defensa de los puestos 1 en el laboratorio faltan (inventario + nave):\n"
            "- Aluminio (Al): faltan %.0f  | Titanio (Ti): faltan %.0f\n"
            "- Cable ingravidez: faltan %.0f | Cobre (Cu): faltan %.0f\n"
            "- Flúor (F): faltan %.0f       | Baterías positrones: faltan %.0f\n\n"
            "Usa el botón de abajo para pedirlos al instante por radio con la Galileo III o abre la tienda de compra y venta desde el Transceptor."
        ),
        is_box=True,
        buttons=["Pedir lo que falta por radio (Galileo III)", "Abrir tienda por radio (comprar / vender)", "Cerrar"],
    )
    _write_message(
        "000D1D",
        "ElSecretoDeVasco_MsgAct3Missing95Defense",
        "Vasco: Faltan materiales (2 Torretas + Minibot)",
        (
            "Lo que aún necesitas para el perímetro defensivo restante en Andraphon:\n"
            "- Aluminio (Al): faltan %.0f | Hierro (Fe): faltan %.0f\n"
            "- Berilio (Be): faltan %.0f  | Plomo (Pb): faltan %.0f\n"
            "- Cable ingravidez: faltan %.0f\n\n"
            "Usa el botón de abajo para pedirlos al instante por radio con la Galileo III o abre la tienda de compra y venta desde el Transceptor."
        ),
        is_box=True,
        buttons=["Pedir lo que falta por radio (Galileo III)", "Abrir tienda por radio (comprar / vender)", "Cerrar"],
    )
    _write_message(
        "000D1E",
        "ElSecretoDeVasco_MsgAct3SkillRank2Gate",
        "Vasco: Requisito Ingeniería de puestos Rango 2",
        (
            "El proyecto 'Defensa de los puestos 1' requiere 'Ingeniería de puestos' en Rango 2 (Menú -> Habilidades -> Ciencia, 3.ª fila).\n\n"
            "¿Cómo funciona el Rango 2?\n"
            "- Completa su desafío natural (construir 5 módulos distintos en tus puestos — casi hecho entre Acto I, II y Andraphon) e invierte 1 punto de habilidad.\n\n"
            "Habilidades relacionadas para seguir creciendo después:\n"
            "- Gestión de puestos (Social, Nivel 3): amplía enlaces y capacidad máxima de tripulación.\n"
            "- Asentamiento planetario (Ciencia, Nivel 4): permite colonizar planetas con entornos extremos."
        ),
        is_box=True,
        buttons=["Entendido"],
    )
    _write_message(
        "000D1F",
        "ElSecretoDeVasco_MsgAct3CrewGuide",
        "Guía de Tripulación — Asignar a Andraphon",
        (
            "Cómo asignar tripulación al puesto de Andraphon:\n"
            "1. Abre el menú general -> selecciona tu Nave abajo a la izquierda -> pulsa [Y] (Tripulación).\n"
            "2. Elige un miembro libre y pulsa [A] -> selecciona 'Puesto de Andraphon'.\n\n"
            "Si no tienes tripulación disponible:\n"
            "- En La Logia puedes contar con compañeros de Constelación (como Heller o Lin si los reclutaste en la historia).\n"
            "- En el bar The Viewport (Espaciopuerto de Nueva Atlántida) encontrarás especialistas contratables por créditos (he marcado esa zona como objetivo opcional).\n\n"
            "Consejo: 'Gestión de puestos' (Social) sube el límite de tripulación y enlaces; 'Asentamiento planetario' (Ciencia) desbloquea climas extremos."
        ),
        is_box=True,
        buttons=["Cerrar", "Volver"],
    )
    _write_message(
        "000D20",
        "ElSecretoDeVasco_MsgAct3SupplyCheck",
        "Materiales Capa 03 (Inventario + Nave + Andraphon)",
        (
            "- Hierro (Fe): %.0f       | Aluminio (Al): %.0f\n"
            "- Níquel (Ni): %.0f       | Cobre (Cu): %.0f\n"
            "- Titanio (Ti): %.0f      | Repetidores com.: %.0f\n"
            "- Med. reacción: %.0f     | Baterías positr.: %.0f\n"
            "- Cables ingravidez: %.0f\n\n"
            "Total Capa 03: 76 Al (46 con Defensa 1), 50 Fe, 20 Cu, 11 Be, 10 Cable ingrav., 10 Ti, 7 Ni, 6 Pb, 6 Med. reacción, 5 W, 5 F, 3 Marcos, 3 Bat. positr., 2 Repetidores. (Usa 'Logística comercial por radio' en el Transceptor para comprar lo que falte sin viajar)."
        ),
        is_box=True,
        buttons=["Cerrar", "Volver"],
    )
    _write_message(
        "000D21",
        "ElSecretoDeVasco_MsgAct3RaidAlert",
        "¡ALERTA DE PERÍMETRO — FLOTA CARMESÍ!",
        (
            "Las emisiones de Helio-3 de tu enlace intersistema han sido interceptadas.\n"
            "Una patrulla hostil de la Flota Carmesí acaba de tomar posición alrededor del puesto de Andraphon.\n\n"
            "Rechaza el asalto junto a tus Torretas Mk I, el Minibot de seguridad, tu tripulante asignado y Vasco."
        ),
        is_box=True,
        buttons=["A defender la base"],
    )
    _write_message(
        "000D22",
        "ElSecretoDeVasco_MsgAct3Complete",
        "Capa 03 Descifrada — Red Interestelar Completa",
        (
            "Has defendido Andraphon y completado las tres capas de 'El secreto de Vasco'.\n\n"
            "Recompensas recibidas:\n"
            "- Perk permanente: Protocolo de Vasco III (+15 % extracción en Andraphon, +25 kg carga)\n"
            "- Suministro táctico por radio desbloqueado: la tienda del Transceptor ahora incluye munición (todos los calibres) y curación con reposición cada 24 h UT\n"
            "- 18.000 créditos y 2.000 EXP\n"
            "- Nota permanente en Inventario -> Notas: 'Archivo Descifrado: Legado de Constelación'\n\n"
            "Vasco libera su bloqueo exclusivo y la red completa Jemison <-> Kurtz <-> Zamka <-> Andraphon queda a tu servicio. Gracias por jugar al Protocolo Pionero."
        ),
        is_box=True,
        buttons=["Completado"],
    )
    _write_message(
        "000D23",
        "ElSecretoDeVasco_MsgAct3OtherCompanionLocked",
        "Acompañante Exclusivo en Curso",
        "Otro miembro de la tripulación está bloqueado por otra misión.\n\nTermina ese encargo primero para que Vasco pueda guiarte por el Acto III.",
        is_box=True,
        buttons=["Entendido"],
    )
    _write_message(
        "000D24",
        "ElSecretoDeVasco_MsgAct3FuelTip",
        "Paso 4: Enlace de combustible Helio-3",
        (
            "¿Por qué no arranca solo el Enlace intersistema?\n"
            "Necesita un aporte continuo de Helio-3:\n"
            "1. Pulsa [B] (toque corto) para entrar en Modo Modificar.\n"
            "2. Apunta al Almacenamiento de gas conectado a tu Extractor: helio-3 y pulsa [RT].\n"
            "3. Lleva el cable al contenedor cilíndrico de combustible en la esquina lateral de la plataforma de carga y pulsa [A]."
        ),
        is_box=True,
        buttons=["Cerrar", "Volver"],
    )
    _write_message(
        "000D25",
        "ElSecretoDeVasco_MsgMatAvanzados",
        "Dónde conseguir piezas de Capa 03",
        (
            "- Repetidor de comunicaciones: fabrícalo en Mesa industrial (1 Reóstato de grado tau [1 Be+1 Cu] + 1 Imán isocéntrico [1 Ni+1 Co]).\n"
            "- Medidor de reacción: fabrícalo en Mesa industrial (2 Aluminio + 1 Cobre).\n"
            "- Batería de positrones: fabrícala en Mesa industrial (1 Reóstato de grado tau + 2 Antimonio + 2 Vanadio).\n"
            "- Tiendas (stock aleatorio — Jemison Mercantile NO vende Repetidores ni Baterías): Apex Electronics y Autoridad Comercial (El Pozo), Outland y Centro de distribución CU (Nueva Atlántida), Midtown Minerals (Akila)."
        ),
        is_box=True,
        buttons=["Escuchar a Vasco", "Cerrar", "Volver"],
    )

    # Quest 000825 (Acto III: Capa 03 - Red Interestelar)
    q6_dir = SPRIGGIT_SRC / "Quests" / f"ElSecretoDeVasco_Act3Quest - 000825_{MOD_KEY}"
    _write_yaml(
        q6_dir / "RecordData.yaml",
        f"""FormKey: 000825:{MOD_KEY}
EditorID: ElSecretoDeVasco_Act3Quest
FormVersion: 582
VirtualMachineAdapter:
  Scripts:
  - Name: ElSecretoDeVasco_Act3Controller
    Properties:
    - MutagenObjectType: ScriptObjectProperty
      Name: Act2Quest
      Object: 000821:{MOD_KEY}
    - MutagenObjectType: ScriptObjectProperty
      Name: SupplyQuest
      Object: 000822:{MOD_KEY}
    - MutagenObjectType: ScriptObjectProperty
      Name: ResearchQuest
      Object: 000823:{MOD_KEY}
    - MutagenObjectType: ScriptObjectProperty
      Name: Alias_Vasco
      Object: 000825:{MOD_KEY}
      Alias: 0
    - MutagenObjectType: ScriptObjectProperty
      Name: Alias_VascoFollow
      Object: 000825:{MOD_KEY}
      Alias: 1
    - MutagenObjectType: ScriptObjectProperty
      Name: Alias_PlayerShip
      Object: 000825:{MOD_KEY}
      Alias: 2
    - MutagenObjectType: ScriptObjectProperty
      Name: Alias_AndraphonOutpost
      Object: 000825:{MOD_KEY}
      Alias: 3
    - MutagenObjectType: ScriptObjectProperty
      Name: Alias_PartnerOutpost
      Object: 000825:{MOD_KEY}
      Alias: 4
    - MutagenObjectType: ScriptObjectProperty
      Name: Alias_NarionMarker
      Object: 000825:{MOD_KEY}
      Alias: 5
    - MutagenObjectType: ScriptObjectProperty
      Name: Alias_ViewportArea
      Object: 000825:{MOD_KEY}
      Alias: 6
    - MutagenObjectType: ScriptObjectProperty
      Name: Alias_Raider1
      Object: 000825:{MOD_KEY}
      Alias: 7
    - MutagenObjectType: ScriptObjectProperty
      Name: Alias_Raider2
      Object: 000825:{MOD_KEY}
      Alias: 8
    - MutagenObjectType: ScriptObjectProperty
      Name: Alias_Raider3
      Object: 000825:{MOD_KEY}
      Alias: 9
    - MutagenObjectType: ScriptObjectProperty
      Name: SQCompanions
      Object: 2A567C:Starfield.esm
    - MutagenObjectType: ScriptObjectProperty
      Name: SQCrew
      Object: 2A567D:Starfield.esm
    - MutagenObjectType: ScriptObjectProperty
      Name: SQOutpostCargoLink
      Object: 2A6C44:Starfield.esm
    - MutagenObjectType: ScriptObjectProperty
      Name: PlayerSkillsQuest
      Object: 2C59E4:Starfield.esm
    - MutagenObjectType: ScriptObjectProperty
      Name: AVLockedIn
      Object: 0963E6:Starfield.esm
    - MutagenObjectType: ScriptObjectProperty
      Name: AVCarryWeight
      Object: 0002DC:Starfield.esm
    - MutagenObjectType: ScriptObjectProperty
      Name: AVHarvesterRateMult
      Object: 008407:Starfield.esm
    - MutagenObjectType: ScriptObjectProperty
      Name: ItemCredits
      Object: 00000F:Starfield.esm
    - MutagenObjectType: ScriptObjectProperty
      Name: FinalArchiveNote
      Object: 000D30:{MOD_KEY}
    - MutagenObjectType: ScriptObjectProperty
      Name: LocNarion
      Object: 0615B0:Starfield.esm
    - MutagenObjectType: ScriptObjectProperty
      Name: LocAndraphon
      Object: 01B1B1:Starfield.esm
    - MutagenObjectType: ScriptObjectProperty
      Name: LocAndraphonSurface
      Object: 01B1B2:Starfield.esm
    - MutagenObjectType: ScriptObjectProperty
      Name: LocAndraphonOrbit
      Object: 01B1B3:Starfield.esm
    - MutagenObjectType: ScriptObjectProperty
      Name: LocZamka
      Object: 06090E:Starfield.esm
    - MutagenObjectType: ScriptObjectProperty
      Name: MsgAct3OfferMenu
      Object: 000D00:{MOD_KEY}
    - MutagenObjectType: ScriptObjectProperty
      Name: MsgAct3TransceiverMenu
      Object: 000D02:{MOD_KEY}
    - MutagenObjectType: ScriptObjectProperty
      Name: MsgAct3RecipeMenu
      Object: 000D03:{MOD_KEY}
    - MutagenObjectType: ScriptObjectProperty
      Name: MsgAct3Complete
      Object: 000D22:{MOD_KEY}
    - MutagenObjectType: ScriptObjectProperty
      Name: MsgAct3SupplyCheck
      Object: 000D20:{MOD_KEY}
    - MutagenObjectType: ScriptObjectProperty
      Name: MsgVascoCalled
      Object: 000846:{MOD_KEY}
    - MutagenObjectType: ScriptObjectProperty
      Name: TopVascoBloqueoOtro
      Object: 000852:{MOD_KEY}
Name:
  TargetLanguage: English
  Value: 'El secreto de Vasco — Capa 03: Red Interestelar'
Data:
  Flags:
  - StartGameEnabled
  - StartsEnabled
  Priority: 99
  Unused: 0x000000
QuestType: 0475FD:Starfield.esm
QuestFaction: 000805:{MOD_KEY}
UnusedConditions: []
Stages:
- Index: 0
  Unknown: 171
  LogEntries:
  - Flags: []
    Entry:
      TargetLanguage: English
      Value: Completa la Capa 02 para descifrar el protocolo final de Vasco.
- Index: 20
  Unknown: 171
  LogEntries:
  - Flags: []
    Entry:
      TargetLanguage: English
      Value: Salto hacia el sistema Narion (planeta Sumati) hasta entrar en órbita de Andraphon.
- Index: 30
  Unknown: 171
  LogEntries:
  - Flags: []
    Entry:
      TargetLanguage: English
      Value: Escanea Andraphon desde órbita con [LB] y aterriza en una zona verde con Helio-3 (He-3).
- Index: 40
  Unknown: 171
  LogEntries:
  - Flags: []
    Entry:
      TargetLanguage: English
      Value: Localiza una veta de Helio-3 con el escáner manual [LB] y planta la baliza del puesto [X] -> [A].
- Index: 50
  Unknown: 171
  LogEntries:
  - Flags: []
    Entry:
      TargetLanguage: English
      Value: 'Paso 1: Construye un Extractor: helio-3 en el puesto de Andraphon.'
- Index: 55
  Unknown: 171
  LogEntries:
  - Flags: []
    Entry:
      TargetLanguage: English
      Value: 'Paso 2: Garantiza energía suficiente (>= 5), coloca un Almacenamiento de gas y enlaza el Extractor: helio-3 hacia ese Almacenamiento de gas.'
- Index: 60
  Unknown: 171
  LogEntries:
  - Flags: []
    Entry:
      TargetLanguage: English
      Value: 'Paso 3: Coloca un Enlace de cargamento: intersistema en Andraphon (pestaña Varios).'
- Index: 65
  Unknown: 171
  LogEntries:
  - Flags: []
    Entry:
      TargetLanguage: English
      Value: 'Paso 4: Enlaza el Almacenamiento de gas con Helio-3 hacia el depósito de combustible lateral de la plataforma intersistema.'
- Index: 70
  Unknown: 171
  LogEntries:
  - Flags: []
    Entry:
      TargetLanguage: English
      Value: 'Paso 5: Viaja a tu puesto de Zamka (Alfa Centauri), coloca otro Enlace de cargamento: intersistema y conéctalo con Andraphon en su consola.'
- Index: 80
  Unknown: 171
  LogEntries:
  - Flags: []
    Entry:
      TargetLanguage: English
      Value: 'Paso 6: Regresa a Andraphon y construye un Puesto de tripulación (pestaña Varios).'
- Index: 85
  Unknown: 171
  LogEntries:
  - Flags: []
    Entry:
      TargetLanguage: English
      Value: 'Paso 7: Asigna al menos 1 tripulante al puesto de Andraphon desde el menú de Nave -> [Y] Tripulación.'
- Index: 90
  Unknown: 171
  LogEntries:
  - Flags: []
    Entry:
      TargetLanguage: English
      Value: 'Paso 8: Alcanza Ingeniería de puestos Rango 2 e investiga Defensa de los puestos 1 en el Laboratorio.'
- Index: 95
  Unknown: 171
  LogEntries:
  - Flags: []
    Entry:
      TargetLanguage: English
      Value: 'Paso 9: Coloca 2 Torretas Mk I con energía suficiente y 1 Minibot de seguridad en Andraphon.'
- Index: 100
  Unknown: 171
  LogEntries:
  - Flags: []
    Entry:
      TargetLanguage: English
      Value: '¡Alerta en el perímetro! Defiende Andraphon frente a la incursión de la Flota Carmesí.'
- Index: 110
  Unknown: 171
  LogEntries:
  - Flags: []
    Entry:
      TargetLanguage: English
      Value: Incursión neutralizada. Escucha el archivo final descifrado de Vasco.
- Index: 120
  Unknown: 171
  LogEntries:
  - Flags: []
    Entry:
      TargetLanguage: English
      Value: Red Interestelar completa. Has descifrado el secreto final de Barrett y Walter Stroud en Vasco.
Objectives:
- Index: 20
  Flags: []
  DisplayText:
    TargetLanguage: English
    Value: Viaja a la órbita de Andraphon (Planeta Sumati, Sistema Narion)
  Targets:
  - AliasID: 10
- Index: 30
  Flags: []
  DisplayText:
    TargetLanguage: English
    Value: 'Escanea Andraphon [LB] y aterriza en una zona con Helio-3 (He-3)'
  Targets:
  - AliasID: 10
- Index: 40
  Flags: []
  DisplayText:
    TargetLanguage: English
    Value: 'Busca una veta de Helio-3 [LB] y planta la baliza del puesto [X] -> [A]'
  Targets:
  - AliasID: 10
- Index: 50
  Flags: []
  DisplayText:
    TargetLanguage: English
    Value: 'Andraphon (1/4): Coloca un Extractor: helio-3 sobre la veta'
  Targets:
  - AliasID: 3
- Index: 55
  Flags: []
  DisplayText:
    TargetLanguage: English
    Value: 'Andraphon (2/4): Pon energía + Almacenamiento de gas y enlaza el Extractor al Almacenamiento'
  Targets:
  - AliasID: 3
- Index: 60
  Flags: []
  DisplayText:
    TargetLanguage: English
    Value: 'Andraphon (3/4): Coloca un Enlace de cargamento: intersistema (Varios)'
  Targets:
  - AliasID: 3
- Index: 65
  Flags: []
  DisplayText:
    TargetLanguage: English
    Value: 'Andraphon (4/4): Enlaza el Almacenamiento de gas al depósito de combustible'
  Targets:
  - AliasID: 3
- Index: 70
  Flags: []
  DisplayText:
    TargetLanguage: English
    Value: 'Zamka: Coloca otro Enlace: intersistema y conéctalo con Andraphon en su consola'
  Targets:
  - AliasID: 4
- Index: 80
  Flags: []
  DisplayText:
    TargetLanguage: English
    Value: 'Andraphon: Construye un Puesto de tripulación (pestaña Varios)'
  Targets:
  - AliasID: 3
- Index: 85
  Flags: []
  DisplayText:
    TargetLanguage: English
    Value: 'Menú -> Nave -> [Y] Tripulación: Asigna al menos 1 tripulante a Andraphon'
  Targets:
  - AliasID: 3
- Index: 86
  Flags: []
  DisplayText:
    TargetLanguage: English
    Value: '(Opcional) Contrata un especialista en The Viewport (Espaciopuerto de Nueva Atlántida)'
  Targets:
  - AliasID: 6
- Index: 90
  Flags: []
  DisplayText:
    TargetLanguage: English
    Value: 'Desbloquea Ingeniería de puestos Rango 2 e investiga Defensa de los puestos 1'
- Index: 95
  Flags: []
  DisplayText:
    TargetLanguage: English
    Value: 'Andraphon: Coloca 2 Torretas Mk I con energía y 1 Minibot de seguridad'
  Targets:
  - AliasID: 3
- Index: 100
  Flags: []
  DisplayText:
    TargetLanguage: English
    Value: '¡Defiende Andraphon! Elimina a los piratas de la Flota Carmesí'
  Targets:
  - AliasID: 7
  - AliasID: 8
  - AliasID: 9
- Index: 110
  Flags: []
  DisplayText:
    TargetLanguage: English
    Value: Escucha el archivo final descifrado por Vasco
  Targets:
  - AliasID: 0
Aliases:
- MutagenObjectType: QuestReferenceAlias
  ID: 0
  Name: Alias_Vasco
  Flags:
  - Optional
  - AllowDisabled
  - AllowReserved
  ALFG: 0
  UniqueActor: 0057BB:Starfield.esm
  VoiceTypes: Null
- MutagenObjectType: QuestReferenceAlias
  ID: 1
  Name: Alias_VascoFollow
  Flags:
  - Optional
  - AllowDisabled
  - AllowReserved
  ALFG: 0
  PackageData:
  - 000818:{MOD_KEY}
  VoiceTypes: Null
- MutagenObjectType: QuestReferenceAlias
  ID: 2
  Name: Alias_PlayerShip
  Flags:
  - Optional
  - AllowDisabled
  - AllowReserved
  ALFG: 0
  VoiceTypes: Null
- MutagenObjectType: QuestReferenceAlias
  ID: 3
  Name: Alias_AndraphonOutpost
  Flags:
  - Optional
  - AllowDisabled
  - AllowReserved
  ALFG: 0
  VoiceTypes: Null
- MutagenObjectType: QuestReferenceAlias
  ID: 4
  Name: Alias_PartnerOutpost
  Flags:
  - Optional
  - AllowDisabled
  - AllowReserved
  ALFG: 0
  VoiceTypes: Null
- MutagenObjectType: QuestReferenceAlias
  ID: 5
  Name: Alias_NarionMarker
  Flags:
  - Optional
  - AllowDisabled
  ALFG: 0
  VoiceTypes: Null
- MutagenObjectType: QuestReferenceAlias
  ID: 6
  Name: Alias_ViewportArea
  Flags:
  - Optional
  - AllowDisabled
  - AllowReserved
  ALFG: 0
  UniqueActor: 01E44A:Starfield.esm
  VoiceTypes: Null
- MutagenObjectType: QuestReferenceAlias
  ID: 7
  Name: Alias_Raider1
  Flags:
  - Optional
  - AllowDisabled
  - AllowReserved
  ALFG: 0
  VoiceTypes: Null
- MutagenObjectType: QuestReferenceAlias
  ID: 8
  Name: Alias_Raider2
  Flags:
  - Optional
  - AllowDisabled
  - AllowReserved
  ALFG: 0
  VoiceTypes: Null
- MutagenObjectType: QuestReferenceAlias
  ID: 9
  Name: Alias_Raider3
  Flags:
  - Optional
  - AllowDisabled
  - AllowReserved
  ALFG: 0
  VoiceTypes: Null
- MutagenObjectType: QuestLocationAlias
  ID: 10
  Name: Alias_AndraphonLoc
  Flags:
  - Optional
  ALFG: 0
  SpecificLocation: 01B1B1:Starfield.esm
""",
    )

    vasco_a3_topics = [
        ("000E00", "ElSecretoDeVasco_TopVascoA3Intro", "000E50", "Capa tres del protocolo desbloqueada, Capitán. El archivo de Barrett indica que nuestra red en Alfa Centauri está lista para dar el salto interestelar. Nuestro objetivo es Andraphon, luna de Sumati en el sistema Narion. Allí extraeremos helio tres para alimentar un enlace intersistema, asignaremos tripulación real y montaremos defensas activas contra la Flota Carmesí. ¿Desea iniciar la Capa tres ahora?"),
        ("000E02", "ElSecretoDeVasco_TopVascoA3NarionOrbita", "000E52", "Hemos entrado en órbita de Andraphon, Capitán. Presione LB para escanear la luna desde el mapa planetario, localice un depósito de helio tres en color verde y aterrice dentro de esa zona."),
        ("000E03", "ElSecretoDeVasco_TopVascoA3AndraphonAterrizado", "000E53", "Aterrizaje confirmado en Andraphon. Salga de la nave, active el escáner manual con LB, busque una veta subterránea de helio tres y pulse X para plantar la baliza del puesto."),
        ("000E04", "ElSecretoDeVasco_TopVascoA3ExtractorHe3", "000E54", "Baliza establecida en Andraphon. Paso uno: entre en modo construcción con X, vaya a la pestaña Extractores y coloque un extractor de helio tres sobre la veta."),
        ("000E05", "ElSecretoDeVasco_TopVascoA3AlmacenGas", "000E55", "Extractor de helio tres instalado. Paso dos: asegure al menos cinco unidades de energía, abra la pestaña Capacidad, coloque un Almacenamiento de gas y cree un enlace de salida desde el extractor hacia ese almacén."),
        ("000E06", "ElSecretoDeVasco_TopVascoA3EnlaceInterColocar", "000E56", "Gas almacenándose correctamente. Paso tres: entre en construcción, abra la pestaña Varios y coloque un enlace de cargamento intersistema. Recuerde que es la plataforma con depósito lateral de helio tres."),
        ("000E07", "ElSecretoDeVasco_TopVascoA3EnlaceCombustible", "000E57", "Enlace intersistema construido. Antes de conectar la ruta, necesita combustible. Entre en modo modificar con B, seleccione su Almacenamiento de gas, pulse RT para crear enlace de salida y llévelo al contenedor de combustible situado en la esquina lateral de la plataforma."),
        ("000E08", "ElSecretoDeVasco_TopVascoA3ViajeACEnlace", "000E58", "Combustible conectado. Ahora viaje a su puesto de Zamka en Alfa Centauri, construya allí otro enlace de cargamento intersistema y utilice su consola de control para vincularlo con Andraphon."),
        ("000E09", "ElSecretoDeVasco_TopVascoA3PuestoTripulacion", "000E59", "Ruta interestelar activa entre Narion y Alfa Centauri. Regrese a Andraphon, abra la pestaña Varios y construya un puesto de tripulación para habilitar la plantilla de la base."),
        ("000E0A", "ElSecretoDeVasco_TopVascoA3AsignarTripulante", "000E5A", "Puesto de tripulación operativo. Abra el menú de la nave y pulse Y para abrir Tripulación y asignar al menos un especialista a Andraphon. Si no tiene ninguno libre, visite The Viewport o La Logia en Nueva Atlántida para contratar uno. Nota técnica: la habilidad Gestión de puestos permite ampliar puestos y enlaces, mientras que Asentamiento planetario desbloquea planetas extremos."),
        ("000E0B", "ElSecretoDeVasco_TopVascoA3SkillRank2Gate", "000E5B", "Tripulación asignada, Capitán. Antes de preparar el perímetro defensivo, el proyecto Defensa de los puestos uno requiere el rango dos de Ingeniería de puestos en la rama Ciencia. Si ya completó su desafío de construir cinco módulos de puesto distintos, solo necesita invertir un punto de habilidad."),
        ("000E0C", "ElSecretoDeVasco_TopVascoA3ResearchDefensa", "000E5C", "Rango dos de Ingeniería de puestos verificado y materiales completos, Capitán. Construya un Laboratorio de investigación en la pestaña Fabricación dentro de su hábitat de Andraphon, o use el de su nave o La Logia, y complete Defensa de los puestos uno en Desarrollo de puestos."),
        ("000E0D", "ElSecretoDeVasco_TopVascoA3ConstruirDefensas", "000E5D", "Investigación Defensa de los puestos uno completada. Ahora monte el perímetro defensivo en Andraphon: coloque dos torretas con energía suficiente y un Minibot de seguridad de la pestaña Robots."),
        ("000E0E", "ElSecretoDeVasco_TopVascoA3AlertaIncursion", "000E5E", "Alerta de sensores, Capitán. La señal de nuestro enlace intersistema ha atraído a una patrulla hostil de la Flota Carmesí en el perímetro de Andraphon. Defienda la base junto a las torretas, el Minibot de seguridad y la tripulación."),
        ("000E0F", "ElSecretoDeVasco_TopVascoA3IncursionSuperada", "000E5F", "Amenaza neutralizada, Capitán. El perímetro defensivo ha resistido sin bajas críticas y el núcleo completo de la directiva de Constelación acaba de descifrarse."),
        ("000E11", "ElSecretoDeVasco_TopVascoA3SecretoFinalA", "000E61", "Archivo final descifrado: esta directiva fue programada en secreto por Barrett y Walter Stroud antes de mi última asignación. No era solo un tutorial de puestos, sino un protocolo de contingencia para garantizar que Constelación nunca vuelva a depender de suministros externos si sus bases principales caen."),
        ("000E12", "ElSecretoDeVasco_TopVascoA3SecretoFinalB", "000E62", "He transferido el Protocolo de Vasco tres a su cuenta de Constelación, incluyendo la bonificación permanente de extracción en Andraphon, veinticinco kilos adicionales de carga, dieciocho mil créditos y el archivo histórico completo en su inventario. Además, como recompensa final, he ampliado el comercio por radio de su Transceptor con suministro táctico de munición y curación, con reposición cada veinticuatro horas. Libero mi bloqueo exclusivo y quedo a su entera disposición."),
        ("000E13", "ElSecretoDeVasco_TopVascoA3MatAvanzados", "000E63", "Para la Capa tres necesitará repetidor de comunicaciones, medidor de reacción y batería de positrones. En la mesa de trabajo industrial puede fabricarlos al instante: un repetidor cuesta un reóstato de grado tau y un imán isocéntrico, y cada medidor cuesta dos de aluminio y uno de cobre. Si prefiere comprarlos, revise Apex Electronics o la Autoridad Comercial en El Pozo, además de Outland y el Centro de distribución en Nueva Atlántida o Midtown Minerals en Akila."),
        ("000E14", "ElSecretoDeVasco_TopVascoA3FaltanRecursosRadio", "000E64", "Faltan materiales para esta fase, Capitán. Pauso temporalmente el objetivo principal y activo la lista de suministros. Con la Galileo tres ya no necesita volver a Alfa Centauri: abra su Transceptor de Constelación y use la Logística comercial por radio para pedir exactamente lo que falta o abrir la tienda de compra y venta."),
    ]
    for tfid, tedid, ifid, txt in vasco_a3_topics:
        _write_custom_topic(q6_dir, tfid, tedid, ifid, txt, speaker_npc_fid="0057BB:Starfield.esm", quest_fid="000825")

    player_a3_topics = [
        ("000E01", "ElSecretoDeVasco_TopPlayerA3Acepta", "000E51", "Es hora de conectar nuestra red entre sistemas, Vasco. Pon rumbo al sistema Narion y empecemos."),
        ("000E10", "ElSecretoDeVasco_TopPlayerA3Epilogo", "000E60", "La red interestelar es completamente funcional y segura, Vasco. Muéstrame el archivo final."),
    ]
    for tfid, tedid, ifid, txt in player_a3_topics:
        _write_custom_topic(q6_dir, tfid, tedid, ifid, txt, speaker_npc_fid=None, quest_fid="000825")

    # 12. Messages 000F00..000F05 + Quest 000826 (Tripulacion de Vasco: Reclutamiento)
    _write_message(
        "000F05",
        "ElSecretoDeVasco_MsgVascoMissionMenu",
        "Vasco — Protocolo Pionero (En misión)",
        "Vasco está operando en modo exclusivo de misión para El secreto de Vasco.\nSus diálogos genéricos de Constelación están silenciados para evitar interferencias hasta completar este acto.",
        is_box=True,
        buttons=[
            "Repetir instrucción actual (Voz de Vasco)",
            "Abrir Transceptor (Estado, Materiales y Guías)",
            "Intercambiar equipo con Vasco (Inventario)",
            "Reunir a Vasco aquí",
            "Cerrar",
        ],
    )
    _write_message(
        "000F00",
        "ElSecretoDeVasco_MsgCrewBriefing",
        "Subrama: Reclutar y Asignar Tripulación",
        (
            "Vasco es actualmente tu único tripulante.\n\n"
            "Cómo funciona la tripulación en Starfield:\n"
            "- Pago único al contratar (sin sueldo recurrente).\n"
            "- Compañeros de élite (con nombre y perks de hasta rango 3) vs especialistas genéricos.\n"
            "- Puedes asignarlos a la Nave o a Puestos con Puesto de tripulación.\n\n"
            "Subrama activa: recluta 1 o 2 tripulantes y asígnalos."
        ),
        is_box=True,
        buttons=["Ver guía de reclutas y bares", "Entendido"],
    )
    _write_message(
        "000F01",
        "ElSecretoDeVasco_MsgCrewRosterGuide",
        "Guía de Reclutas y Bares (Starfield)",
        (
            "Dónde contratar o reclutar tripulación:\n"
            "- Bar Viewport (Espaciopuerto, Nueva Atlántida): Gideon Aker (nave/balística), Marika Boros (combate), Simeon Bankowski (francotirador) + especialistas genéricos.\n"
            "- La Logia (Nueva Atlántida, gratis): Sarah Morgan, Barrett, Sam Coe, Andreja; y tras 'De vuelta a Vectera', Supervisora Lin (Gestión de puestos) y Heller (Ingeniería de puestos).\n"
            "- Otros bares: Broken Spear (Cydonia: Andromeda Kepler), Hitching Post / Aggie's (Akila: Omari Hassan, Ezekiel, Lyle Brewer), Astral Lounge / Euphorika (Neón: Mickey Caviar, Dani Garcia)."
        ),
        is_box=True,
        buttons=["Cerrar", "Volver"],
    )
    _write_message(
        "000F02",
        "ElSecretoDeVasco_MsgCrewAssignHowTo",
        "Cómo Asignar Tripulación a Puesto o Nave",
        (
            "Ya tienes al menos un nuevo tripulante en tu plantilla.\n\n"
            "Para incorporarlo:\n"
            "1. Abre [Menú] -> ficha de tu Nave (abajo izquierda) -> pulsa [Y] (Tripulación).\n"
            "2. Elige al especialista y pulsa [A] -> selecciona 'Puesto de Andraphon' (potencia el puesto y defiende la base en incursiones).\n"
            "3. Si reclutaste un 2.º miembro, puedes asignarlo a tu Nave en la misma pantalla para activar sus bonificaciones de vuelo y armas."
        ),
        is_box=True,
        buttons=["Cerrar", "Volver"],
    )
    _write_message(
        "000F03",
        "ElSecretoDeVasco_MsgCrewTransceiverSub",
        "Tripulación de Vasco — Guía y Estado",
        "Consulta las mecánicas de contratación y asignación:",
        is_box=True,
        buttons=[
            "Guía de reclutas y bares",
            "Cómo asignar a nave o puesto",
            "Ver recuento de mi tripulación",
            "Cerrar",
            "Volver",
        ],
    )
    _write_message(
        "000F04",
        "ElSecretoDeVasco_MsgCrewStatusCounts",
        "Estado Actual de tu Tripulación",
        (
            "- Tripulantes reclutados (sin contar a Vasco): %.0f\n"
            "- Tripulantes asignados actualmente a tu Nave: %.0f\n"
            "- Tripulantes asignados al puesto de Andraphon: %.0f\n\n"
            "Objetivo actual: asigna al menos 1 tripulante al puesto de Andraphon."
        ),
        is_box=True,
        buttons=["Cerrar", "Volver"],
    )

    q7_dir = SPRIGGIT_SRC / "Quests" / f"ElSecretoDeVasco_CrewQuest - 000826_{MOD_KEY}"
    _write_yaml(
        q7_dir / "RecordData.yaml",
        f"""FormKey: 000826:{MOD_KEY}
EditorID: ElSecretoDeVasco_CrewQuest
FormVersion: 582
Name:
  TargetLanguage: English
  Value: 'Tripulación de Vasco: Reclutamiento'
Data:
  Flags:
  - StartGameEnabled
  - StartsEnabled
  Priority: 96
  Unused: 0x000000
QuestType: 047600:Starfield.esm
QuestFaction: 000805:{MOD_KEY}
UnusedConditions: []
Stages:
- Index: 10
  Unknown: 171
  LogEntries:
  - Flags: []
    Entry:
      TargetLanguage: English
      Value: 'Fase 1: Contrata al menos 1 tripulante en un bar (como Viewport en el Espaciopuerto de Nueva Atlántida) o recluta gratis a un compañero en La Logia. Si quieres probar la asignación doble (puesto + nave), contrata 2.'
- Index: 20
  Unknown: 171
  LogEntries:
  - Flags: []
    Entry:
      TargetLanguage: English
      Value: 'Fase 2: Abre [Menú] -> Nave -> [Y] Tripulación y asigna al menos 1 tripulante al puesto de Andraphon (y opcionalmente otro a tu nave).'
- Index: 30
  Unknown: 171
  LogEntries:
  - Flags: []
    Entry:
      TargetLanguage: English
      Value: Reclutamiento y asignación completados. Subrama cerrada (+1.500 créditos y +250 EXP).
Objectives:
- Index: 10
  Flags: []
  DisplayText:
    TargetLanguage: English
    Value: Recluta al menos 1 tripulante en el bar Viewport (Nueva Atlántida) o cualquier bar
  Targets:
  - AliasID: 0
- Index: 11
  Flags: []
  DisplayText:
    TargetLanguage: English
    Value: '(Opcional) Recluta gratis a compañeros de Constelación en La Logia'
  Targets:
  - AliasID: 1
- Index: 12
  Flags: []
  DisplayText:
    TargetLanguage: English
    Value: '(Opcional) Recluta un segundo tripulante para probar a asignarlo a tu nave'
- Index: 20
  Flags: []
  DisplayText:
    TargetLanguage: English
    Value: 'Abre [Menú] -> Nave -> [Y] Tripulación y asigna al menos 1 tripulante al puesto de Andraphon'
- Index: 21
  Flags: []
  DisplayText:
    TargetLanguage: English
    Value: '(Opcional) Asigna otro tripulante a tu Nave desde la misma pantalla de Tripulación'
Aliases:
- MutagenObjectType: QuestReferenceAlias
  ID: 0
  Name: Alias_ViewportArea
  Flags:
  - Optional
  - AllowDisabled
  - AllowReserved
  ALFG: 0
  UniqueActor: 01E44A:Starfield.esm
  VoiceTypes: Null
- MutagenObjectType: QuestReferenceAlias
  ID: 1
  Name: Alias_LodgeArea
  Flags:
  - Optional
  - AllowDisabled
  ALFG: 0
  ForcedReference: 110FB4:Starfield.esm
  VoiceTypes: Null
""",
    )

    crew_topics = [
        ("000F20", "ElSecretoDeVasco_TopCrewIntro", "000F50", "Puesto de tripulación operativo, Capitán. Sin embargo, detecto que actualmente soy el único miembro de su plantilla. Pauso la etapa de Andraphon y abro la subrama de reclutamiento. En Starfield existen compañeros de élite con nombre y habilidades propias, y especialistas genéricos sin coste de mantenimiento tras el pago inicial. En Nueva Atlántida puede acudir gratis a La Logia por compañeros de Constelación, incluyendo a la Supervisora Lin con Gestión de puestos y a Heller con Ingeniería de puestos tras Vectera; o contratar especialistas en el bar Viewport del espaciopuerto como Gideon Aker, Marika Boros y Simeon Bankowski. También encontrará reclutas en Broken Spear en Cydonia, Hitching Post en Akila y Astral Lounge en Neón. Reclute uno o dos tripulantes."),
        ("000F21", "ElSecretoDeVasco_TopCrewHired", "000F51", "Nuevo tripulante detectado en su plantilla, Capitán. Le indico cómo incorporarlo: abra el menú general, seleccione la ficha de su nave abajo a la izquierda y pulse Y para abrir Tripulación. Allí seleccione al especialista con A y asígnelo al puesto de Andraphon para mejorar la estación y reforzar su defensa. Si ha contratado un segundo miembro, puede asignarlo a su nave desde esa misma pantalla para activar sus bonificaciones de vuelo y combate."),
        ("000F22", "ElSecretoDeVasco_TopCrewAssigned", "000F52", "Tripulación asignada en Andraphon verificada, Capitán. Cierro la subrama de reclutamiento y transfiero mil quinientos créditos de compensación y doscientos cincuenta de experiencia. Reanudamos el Acto tres para preparar las defensas de la base."),
    ]
    for tfid, tedid, ifid, txt in crew_topics:
        _write_custom_topic(q7_dir, tfid, tedid, ifid, txt, speaker_npc_fid="0057BB:Starfield.esm", quest_fid="000826")

    cndf_dir = SPRIGGIT_SRC / "ConditionRecords"
    _write_yaml(
        cndf_dir / f"ElSecretoDeVasco_CondOutpostEngRank2 - 000F80_{MOD_KEY}.yaml",
        f"""FormKey: 000F80:{MOD_KEY}
EditorID: ElSecretoDeVasco_CondOutpostEngRank2
FormVersion: 582
Conditions:
- MutagenObjectType: ConditionFloat
  CompareOperator: GreaterThanOrEqualTo
  Data:
    MutagenObjectType: GetPerkRankConditionData
    FirstParameter: 2C59E0:Starfield.esm
  ComparisonValue: 2
""",
    )

    # 12B. Messages 000F81..000F86 + Quest 000828 (Academia Pionero II: Habitat y Rango 2)
    _write_message(
        "000F81",
        "ElSecretoDeVasco_MsgRank2TransceiverMenu",
        "Transceptor — Academia Pionero II (Rango 2)",
        "Subrama guiada para desbloquear Ingeniería de puestos Rango 2 (Hábitat + EXP):",
        is_box=True,
        buttons=[
            "Ver progreso (Estructuras y encargos EXP)",
            "Pedir kit de Hábitat por radio (Galileo III)",
            "Abrir tienda por radio (comprar / vender)",
            "Guía: qué estructuras cuentan y bono +10 % EXP",
            "Volver a oír a Vasco (con voz)",
            "Ya completé el desafío 5/5 -> Ir a Fase 2 (EXP)",
            "Reunir a Vasco aquí",
            "Cerrar",
        ],
    )
    _write_message(
        "000F82",
        "ElSecretoDeVasco_MsgRank2Status",
        "Academia Pionero II — Estado Actual",
        (
            "- Fase activa (1=Hábitat 5 estructuras, 2=EXP y Rango 2): %.0f\n"
            "- Estructuras distintas detectadas en Andraphon: %.0f / 5\n"
            "- Encargo EXP actual (1=Industria, 2=Escaneo, 3=Minería/Combate): %.0f\n"
            "- Progreso del encargo actual: %.0f / %.0f\n"
            "- Nivel del personaje: %.0f (encargos EXP completados: %.0f)\n\n"
            "Cuando tengas Ingeniería de puestos (Rango 2), Vasco reanudará automáticamente el Acto III."
        ),
        is_box=True,
        buttons=["Cerrar", "Volver"],
    )
    _write_message(
        "000F83",
        "ElSecretoDeVasco_MsgRank2Guide",
        "Guía: Desafío Rango 2 + Hábitat + Bono EXP",
        (
            "1. Desafío de Ingeniería de puestos (Rango 1 -> 2):\n"
            "Debes construir 5 módulos DIFERENTES de la pestaña 'Estructuras' (extractores, energía o almacenes NO cuentan).\n"
            "Ejemplos baratos desbloqueados desde el inicio:\n"
            "- Esclusa de puesto (3 Al, 2 Pb, 3 Sellador)\n"
            "- Pasillo (2 Al, 1 Pb, 2 Sellador)\n"
            "- Módulo habitacional de 4 paredes (6 Al, 4 Pb, 3 Sellador)\n"
            "- Módulo habitacional científico (6 Al, 4 Pb, 3 Sellador)\n"
            "- Módulo habitacional redondo (8 Al, 6 Pb, 4 Sellador) o hidropónico (6 Al, 4 Fe, 3 Sellador)\n\n"
            "2. Cómo subir de nivel rápido para el punto de habilidad:\n"
            "- Coloca una Cama dentro de tu hábitat y duerme 1 hora -> bono 'Bien descansado' (+10 % EXP).\n"
            "- Completa los encargos rotativos de esta subrama (+500 EXP cada uno) o misiones del Panel de misiones (The Viewport / La Logia)."
        ),
        is_box=True,
        buttons=["Cerrar", "Volver"],
    )
    _write_message(
        "000F84",
        "ElSecretoDeVasco_MsgRank2KitConfirm",
        "Galileo III — Pedir Kit de Hábitat (5 Estructuras)",
        (
            "Faltan %.0f unidades para el kit básico de 5 estructuras (25 Aluminio, 17 Plomo, 15 Sellador, 4 Hierro).\n"
            "Coste con envío interestelar (+20 %%): %.0f créditos (tienes %.0f cr).\n\n"
            "Se entregará directamente en la bodega de la Galileo III."
        ),
        is_box=True,
        buttons=["Confirmar pedido por radio", "Cancelar"],
    )
    _write_message(
        "000F85",
        "ElSecretoDeVasco_MsgRank2KitAlreadyHave",
        "Galileo III — Kit de Hábitat Completo",
        "Ya dispones de todos los materiales del kit básico de 5 estructuras (25 Aluminio, 17 Plomo, 15 Sellador y 4 Hierro) entre tu inventario, la Galileo III y Andraphon.",
        is_box=True,
        buttons=["Entendido"],
    )
    _write_message(
        "000F86",
        "ElSecretoDeVasco_MsgRank2SkipConfirm",
        "Saltar a Fase 2 (Prácticas de EXP)",
        "Si ya completaste el desafío de 5 estructuras distintas en otro puesto (comprueba Menú -> Habilidades -> Ciencia -> Ingeniería de puestos), puedes saltar la fase del hábitat y pasar directamente a los encargos rotativos de experiencia.",
        is_box=True,
        buttons=["Sí, pasar a Fase 2 (EXP)", "Seguir en Fase 1 (Hábitat)"],
    )
    _write_message(
        "000F87",
        "ElSecretoDeVasco_MsgRank2AndraphonPlan",
        "Andraphon — Plan del Hábitat (5 Estructuras)",
        (
            "Construye 5 módulos DIFERENTES de la pestaña 'Estructuras' (en el orden que prefieras; orden recomendado para acoplarlos bien):\n\n"
            "1. Módulo habitacional de cuatro paredes (en terreno llano)\n"
            "2. Esclusa de puesto (acóplala a una pared del módulo)\n"
            "3. Pasillo (acóplalo a otro lateral del módulo)\n"
            "4. Módulo habitacional científico (acóplalo al pasillo)\n"
            "5. Módulo habitacional redondo, hidropónico, hexagonal o Torre de vigilancia\n\n"
            "Vasco confirmará en pantalla cada módulo válido (1/5 a 5/5). Los extractores, energía o almacenes NO cuentan para el desafío."
        ),
        is_box=True,
        buttons=["Empezar a construir", "Pedir materiales que falten por radio (Galileo III)"],
    )

    q9_dir = SPRIGGIT_SRC / "Quests" / f"ElSecretoDeVasco_Rank2Quest - 000828_{MOD_KEY}"
    _write_yaml(
        q9_dir / "RecordData.yaml",
        f"""FormKey: 000828:{MOD_KEY}
EditorID: ElSecretoDeVasco_Rank2Quest
FormVersion: 582
VirtualMachineAdapter:
  Scripts:
  - Name: ElSecretoDeVasco_Rank2Controller
    Properties:
    - MutagenObjectType: ScriptObjectProperty
      Name: Act3Quest
      Object: 000825:{MOD_KEY}
    - MutagenObjectType: ScriptObjectProperty
      Name: Alias_Vasco
      Object: 000828:{MOD_KEY}
      Alias: 0
    - MutagenObjectType: ScriptObjectProperty
      Name: Alias_AndraphonOutpost
      Object: 000828:{MOD_KEY}
      Alias: 1
    - MutagenObjectType: ScriptObjectProperty
      Name: ItemCredits
      Object: 00000F:Starfield.esm
  ScriptFragments:
    MutagenObjectType: QuestScriptFragments
    FileName: ''
Name:
  TargetLanguage: English
  Value: 'Academia Pionero II: Hábitat y Rango 2'
Data:
  Flags:
  - StartGameEnabled
  - StartsEnabled
  Priority: 96
  Unused: 0x000000
QuestType: 0475FD:Starfield.esm
QuestFaction: 000805:{MOD_KEY}
UnusedConditions: []
Stages:
- Index: 10
  Unknown: 171
  LogEntries:
  - Flags: []
    Entry:
      TargetLanguage: English
      Value: 'Fase 1 (Desafío Rango 2): Construye 5 módulos diferentes de la pestaña Estructuras en Andraphon (Esclusa, Pasillo y Módulos habitacionales). Puedes pedir el kit de materiales por radio desde el Transceptor.'
- Index: 20
  Unknown: 171
  LogEntries:
  - Flags: []
    Entry:
      TargetLanguage: English
      Value: 'Fase 2 (Rango 2): Desbloquea Ingeniería de puestos Rango 2 en Menú -> Habilidades -> Ciencia con 1 punto de habilidad. Completa los encargos rotativos de experiencia si necesitas subir de nivel.'
- Index: 30
  Unknown: 171
  LogEntries:
  - Flags: []
    Entry:
      TargetLanguage: English
      Value: 'Academia Pionero II completada: Ingeniería de puestos Rango 2 verificado (+500 EXP y +1.500 créditos). Acto III reanudado.'
Objectives:
- Index: 10
  Flags: []
  DisplayText:
    TargetLanguage: English
    Value: 'Andraphon (Desafío Rango 2): Construye 5 módulos distintos de la pestaña Estructuras (Esclusa, Pasillo, Módulos habitacionales)'
  Targets:
  - AliasID: 1
- Index: 11
  Flags: []
  DisplayText:
    TargetLanguage: English
    Value: '(Consejo) Abre el Transceptor para pedir por radio el kit de materiales del hábitat (Al, Pb, Sellador) con la Galileo III'
- Index: 12
  Flags: []
  DisplayText:
    TargetLanguage: English
    Value: 'Andraphon (1/5): Pestaña Estructuras -> coloca un Módulo habitacional de 4 paredes en terreno llano'
  Targets:
  - AliasID: 1
- Index: 13
  Flags: []
  DisplayText:
    TargetLanguage: English
    Value: 'Andraphon (2/5): Pestaña Estructuras -> acopla una Esclusa de puesto a una pared del módulo'
  Targets:
  - AliasID: 1
- Index: 14
  Flags: []
  DisplayText:
    TargetLanguage: English
    Value: 'Andraphon (3/5): Pestaña Estructuras -> acopla un Pasillo a otro lateral del módulo'
  Targets:
  - AliasID: 1
- Index: 15
  Flags: []
  DisplayText:
    TargetLanguage: English
    Value: 'Andraphon (4/5): Pestaña Estructuras -> acopla un Módulo habitacional científico al pasillo'
  Targets:
  - AliasID: 1
- Index: 16
  Flags: []
  DisplayText:
    TargetLanguage: English
    Value: 'Andraphon (5/5): Pestaña Estructuras -> coloca una 5.ª estructura distinta (Redondo, Hidropónico, Hexagonal o Torre)'
  Targets:
  - AliasID: 1
- Index: 20
  Flags: []
  DisplayText:
    TargetLanguage: English
    Value: 'Desbloquea ''Ingeniería de puestos'' (Rango 2) en Menú -> Habilidades -> Ciencia (1 punto de habilidad)'
- Index: 21
  Flags: []
  DisplayText:
    TargetLanguage: English
    Value: '(Encargo EXP 1/3) Fabrica 10 componentes en una Mesa de trabajo industrial o modifica equipo en un taller'
- Index: 22
  Flags: []
  DisplayText:
    TargetLanguage: English
    Value: '(Encargo EXP 2/3) Escanea 4 cuerpos celestes o muestras de flora/fauna/minerales con [LB]'
- Index: 23
  Flags: []
  DisplayText:
    TargetLanguage: English
    Value: '(Encargo EXP 3/3) Extrae 12 recursos con el cortador o derrota 3 enemigos / naves hostiles'
- Index: 24
  Flags: []
  DisplayText:
    TargetLanguage: English
    Value: '(Truco +10 % EXP) Coloca una Cama dentro de tu hábitat en Andraphon y duerme 1 hora para obtener ''Bien descansado'''
Aliases:
- MutagenObjectType: QuestReferenceAlias
  ID: 0
  Name: Alias_Vasco
  Flags:
  - Optional
  - AllowDisabled
  - AllowReserved
  ALFG: 0
  UniqueActor: 0057BB:Starfield.esm
  VoiceTypes: Null
- MutagenObjectType: QuestReferenceAlias
  ID: 1
  Name: Alias_AndraphonOutpost
  Flags:
  - Optional
  - AllowDisabled
  - AllowReserved
  ALFG: 0
  VoiceTypes: Null
""",
    )

    rank2_topics = [
        ("000F23", "ElSecretoDeVasco_TopRank2Intro", "000F53", "Tripulación operativa, Capitán, pero todavía nos falta el rango dos de Ingeniería de puestos para investigar Defensa de los puestos uno. Su desafío exige construir cinco módulos diferentes de la pestaña Estructuras, como esclusas, pasillos y módulos habitacionales. Abro la Academia Pionero dos: vamos a levantar un hábitat presurizado de cinco estructuras distintas en Andraphon para su tripulación, y después le guiaré con prácticas de experiencia si necesita subir de nivel para obtener el punto de habilidad. Puede pedir el kit de materiales del hábitat desde el Transceptor."),
        ("000F24", "ElSecretoDeVasco_TopRank2HabitatDone", "000F54", "Excelente trabajo, Capitán. El hábitat de Andraphon ya cuenta con cinco estructuras distintas y el desafío de Ingeniería de puestos debería estar completo. Transfiero seiscientos de experiencia y dos mil créditos. Si ya dispone de un punto de habilidad libre, abra Habilidades en la rama Ciencia y active el rango dos ahora mismo. Si necesita subir un nivel, he activado encargos rotativos de manufactura, sondeo y extracción; además, puede colocar una cama dentro del hábitat y dormir una hora para ganar un diez por ciento adicional de experiencia."),
        ("000F25", "ElSecretoDeVasco_TopRank2ContractDone", "000F55", "Encargo de campo completado, Capitán. Transfiero quinientos de experiencia y mil créditos adicionales. Compruebe si ya dispone de un punto de habilidad para activar Ingeniería de puestos rango dos; mientras tanto, preparo el siguiente encargo rotativo."),
        ("000F26", "ElSecretoDeVasco_TopRank2Complete", "000F56", "Ingeniería de puestos rango dos verificado, Capitán. Cierro la Academia Pionero dos con una bonificación final de experiencia y créditos. Reanudamos de inmediato el Acto tres para investigar Defensa de los puestos uno."),
        ("000F27", "ElSecretoDeVasco_TopRank2AndraphonGuide", "000F57", "Bienvenido de vuelta a Andraphon, Capitán. Empecemos el hábitat paso a paso en modo construcción, dentro de la pestaña Estructuras. Primero coloque un módulo habitacional de cuatro paredes en terreno llano. Segundo, acople una Esclusa de puesto en una de sus paredes para poder entrar. Tercero, conecte un Pasillo en otro lado. Cuarto, añada un módulo habitacional científico al pasillo. Y quinto, coloque cualquier otra estructura distinta, como un módulo redondo, hidropónico o una torre de vigilancia. Le iré confirmando en pantalla cada una de las cinco estructuras según las coloque."),
        ("000F28", "ElSecretoDeVasco_TopRank2Midway", "000F58", "Tres de cinco estructuras registradas, Capitán. El hábitat va tomando forma: solo faltan dos módulos diferentes de la pestaña Estructuras para completar el desafío."),
    ]
    for tfid, tedid, ifid, txt in rank2_topics:
        _write_custom_topic(q9_dir, tfid, tedid, ifid, txt, speaker_npc_fid="0057BB:Starfield.esm", quest_fid="000828")

    # 13. Messages 000F10..000F18 + Quest 000827 (Protocolo Naval: La Galileo de Stroud)
    _write_message(
        "000F10",
        "ElSecretoDeVasco_MsgShipTransceiverMenu",
        "Transceptor — Protocolo Naval (Galileo III)",
        "Preparación previa al salto interestelar (Gagarin Landing -> Órbita):",
        is_box=True,
        buttons=[
            "Ver objetivo y guía del paso actual",
            "Volver a oír a Vasco (con voz)",
            "Acción: Reclamar Galileo III / Iniciar o reiniciar práctica",
            "Guía completa de combate espacial (controles)",
            "Omitir prácticas e ir ya a Narion (tras recibir nave)",
            "Cerrar",
        ],
    )
    _write_message(
        "000F11",
        "ElSecretoDeVasco_MsgShipHandoverPrompt",
        "Hangar Stroud-Eklund (Gagarin) — Traspaso de Galileo III",
        (
            "Walter Stroud y Barrett dejaron reservada en Gagarin Landing una corbeta comercial blindada Galileo III (Clase A, sin requisito de Pilotaje) para las rutas interestelares.\n\n"
            "Incluye el Refuerzo Táctico de Constelación:\n"
            "- Escudos reforzados (+50 % capacidad)\n"
            "- Armamento potenciado (+35 % daño)\n"
            "- 10 Piezas de nave cargadas en bodega\n\n"
            "Tu nave actual quedará guardada intacta en tu flota. ¿Confirmar la entrega en la plataforma ahora?"
        ),
        is_box=True,
        buttons=[
            "Recibir Galileo III en la plataforma ahora",
            "Esperar un momento",
            "Cerrar",
        ],
    )
    _write_message(
        "000F12",
        "ElSecretoDeVasco_MsgShipDelivered",
        "¡Galileo III de Stroud-Eklund operativa!",
        (
            "Traspaso completado en la plataforma de Gagarin Landing:\n"
            "- Nave activa: Galileo III (Clase A, blindaje y armas reforzados)\n"
            "- Bodega: 10 Piezas de nave cargadas (tu nave anterior sigue guardada en tu flota)\n"
            "- Enlace comercial por radio Stroud-Eklund activado en tu Transceptor (pedido automático de lo que falte y tienda de compra/venta con límite diario)\n\n"
            "Sube a la Galileo III y viaja a la órbita despoblada de Olivas (Alfa Centauri, sin patrullas de la CU) para completar las 3 prácticas de combate guiadas por Vasco."
        ),
        is_box=True,
        buttons=[
            "Entendido (subir a la nave)",
            "Cerrar",
        ],
    )
    _write_message(
        "000F13",
        "ElSecretoDeVasco_MsgShipCombatGuide",
        "Guía Táctica de Combate Espacial (Vasco)",
        (
            "Claves rápidas para sobrevivir y ganar cualquier combate espacial:\n"
            "- Energía (Cruceta): pon ESC (Escudos) al MÁXIMO siempre; baja MOTG (Motor gravitacional) a 0 en combate y reparte el resto entre armas y MOT.\n"
            "- Giro óptimo: mantén el acelerador en la franja blanca central para girar mucho más rápido.\n"
            "- Romper misiles: al sonar la alerta de fijación enemiga, pulsa [LS] (Impulsores) para cortar su bloqueo.\n"
            "- Reparar casco en vuelo: pulsa [RS] para consumir 1 Pieza de nave de tu bodega.\n"
            "- Fijar blanco y Modo de objetivos: apunta y pulsa [A]; si tienes la habilidad 'Sistemas de control de objetivos' (Tecnología), pulsa [X] al bloquear para dañar escudos o motores enemigos.\n"
            "- Consejo extra: en el edificio TAMS de Nueva Atlántida (Vanguardia) tienes un simulador de vuelo gratuito para practicar sin riesgo y subir el desafío de Pilotaje."
        ),
        is_box=True,
        buttons=["Cerrar", "Volver"],
    )
    _write_message(
        "000F14",
        "ElSecretoDeVasco_MsgShipReadyWave",
        "Órbita Despejada — Práctica de Combate %.0f / 3",
        (
            "Galileo III lista en órbita despejada (sin patrullas de la CU) para la práctica %.0f de 3.\n\n"
            "Antes de empezar, recuerda:\n"
            "- Cruceta: lleva ESC al máximo y deja MOTG a 0.\n"
            "- Velocidad en la franja blanca central para girar mejor.\n"
            "- Pulsa [LS] (Impulsores) si fijan un misil y [RS] si necesitas reparar el casco con Piezas de nave."
        ),
        is_box=True,
        buttons=[
            "Iniciar práctica ahora",
            "Ver guía de controles",
            "Esperar (iniciar luego desde el Transceptor)",
        ],
    )
    _write_message(
        "000F15",
        "ElSecretoDeVasco_MsgShipStepGagarin",
        "Protocolo Naval — Recoger Galileo III en Gagarin",
        (
            "Antes de saltar a Narion debes recoger la corbeta Galileo III reservada por Walter Stroud en Alfa Centauri:\n"
            "1. Abre el Mapa Estelar y viaja a Gagarin Landing (planeta Gagarin, en Alfa Centauri).\n"
            "2. Sal de tu nave a la plataforma exterior y confirma la entrega con Vasco (o desde el Transceptor -> 'Acción: Reclamar Galileo III').\n"
            "3. Sube a la nueva Galileo III y viaja a la órbita despoblada de Olivas (o Bondar/Zamka, en Alfa Centauri, sin patrullas de la CU) para hacer las 3 prácticas de combate."
        ),
        is_box=True,
        buttons=["Cerrar", "Volver"],
    )
    _write_message(
        "000F16",
        "ElSecretoDeVasco_MsgShipNeedExterior",
        "Sal a la plataforma de Gagarin Landing",
        "Para transferir la Galileo III en la plataforma sin incidencias, aterriza primero en Gagarin Landing (planeta Gagarin, Alfa Centauri) y sal al exterior de tu nave antes de confirmar la entrega.",
        is_box=True,
        buttons=["Entendido"],
    )
    _write_message(
        "000F17",
        "ElSecretoDeVasco_MsgShipComplete",
        "Protocolo Naval Completado — Galileo III Certificada",
        (
            "Vasco ha certificado tu manejo de la Galileo III en combate espacial.\n\n"
            "Preparación completada:\n"
            "- Galileo III (Clase A) con escudos +50 % y armas +35 %\n"
            "- Enlace comercial por radio activo en tu Transceptor (compra y venta con límite diario)\n"
            "- Casco y escudos al 100 % + 5 Piezas de nave repuestas\n"
            "- +500 XP y +3.000 créditos de entrenamiento\n\n"
            "Ya puedes emprender la ruta hacia Andraphon (Sistema Narion)."
        ),
        is_box=True,
        buttons=["Rumbo a Narion"],
    )
    _write_message(
        "000F18",
        "ElSecretoDeVasco_MsgShipMustClaimFirst",
        "Recoge primero la Galileo III",
        "Primero debes viajar a Gagarin Landing y recoger tu Galileo III. Después podrás completar u omitir las prácticas de combate desde el Transceptor.",
        is_box=True,
        buttons=["Entendido"],
    )
    _write_message(
        "000F19",
        "ElSecretoDeVasco_MsgShipLeaveUCOrbit",
        "Órbita patrullada por la CU — Viaja a Olivas",
        "Las órbitas de Gagarin y Jemison están patrulladas por naves de las Colonias Unidas (CU), que intervienen en el combate y estropean las prácticas.\n\nAbre el Mapa Estelar y viaja a la órbita despoblada de Olivas (o Bondar / Zamka, en este mismo sistema Alfa Centauri, sin salto gravitacional). En cuanto llegues a una órbita despejada, Vasco iniciará la práctica automáticamente.",
        is_box=True,
        buttons=["Entendido"],
    )
    _write_message(
        "000F70",
        "ElSecretoDeVasco_MsgRadioTradeMenu",
        "Logística Comercial por Radio — Galileo III",
        (
            "Enlace comercial cifrado Stroud-Eklund (compra y venta desde cualquier planeta u órbita con entrega en la bodega de tu nave).\n\n"
            "Fondos disponibles del comerciante hoy: %.0f / 11.000 cr. (límite diario; reposición cada 24 h UT).\n\n"
            "- Pedido automático: compra solo las unidades exactas que te faltan para esta fase (recargo logístico del 20 por ciento).\n"
            "- Tienda por radio — COMPRAR: abre el catálogo diario de materiales y kits de reparación.\n"
            "- Tienda por radio — VENDER: abre directamente en modo Venta (tu inventario personal y la bodega de la nave con [LB], hasta agotar los créditos diarios)."
        ),
        is_box=True,
        buttons=[
            "Pedir exactamente lo que falta para esta fase",
            "Tienda por radio — COMPRAR materiales",
            "Tienda por radio — VENDER (inventario / nave)",
            "Volver",
            "Cerrar",
        ],
    )
    _write_message(
        "000F71",
        "ElSecretoDeVasco_MsgRadioOrderConfirm",
        "Confirmar pedido logístico (Galileo III)",
        (
            "Suministros faltantes para la fase actual: %.0f unidad(es).\n\n"
            "Coste total (incl. recargo logístico del 20 por ciento): %.0f créditos.\n"
            "Tus créditos disponibles: %.0f créditos.\n\n"
            "Los materiales se entregarán directamente en la bodega de tu nave."
        ),
        is_box=True,
        buttons=["Confirmar y pagar", "Cancelar"],
    )
    _write_message(
        "000F72",
        "ElSecretoDeVasco_MsgRadioOrderSuccess",
        "Entrega completada en la Galileo III",
        (
            "Transferencia de %.0f créditos confirmada.\n\n"
            "Se han entregado %.0f unidad(es) de suministros directamente en la bodega de tu nave.\n"
            "La fase de misión se ha reactivado automáticamente."
        ),
        is_box=True,
        buttons=["Cerrar"],
    )
    _write_message(
        "000F73",
        "ElSecretoDeVasco_MsgRadioOrderNoCredits",
        "Créditos insuficientes",
        (
            "Necesitas %.0f créditos para este pedido logístico y actualmente tienes %.0f créditos.\n\n"
            "Puedes abrir la tienda por radio para vender excedentes de tu bodega antes de realizar el pedido."
        ),
        is_box=True,
        buttons=["Entendido"],
    )
    _write_message(
        "000F74",
        "ElSecretoDeVasco_MsgRadioOrderNothingNeeded",
        "Sin materiales pendientes",
        (
            "Ya cuentas con todos los materiales necesarios para la fase actual (o esta etapa no requiere compra de materiales).\n\n"
            "Puedes abrir igualmente la tienda por radio para comprar recursos sueltos o vender excedentes."
        ),
        is_box=True,
        buttons=["Cerrar", "Volver"],
    )
    _write_message(
        "000F75",
        "ElSecretoDeVasco_MsgRadioTradeUnavailable",
        "Enlace comercial no disponible todavía",
        "El enlace logístico por radio forma parte del equipamiento de la corbeta Galileo III. Recoge primero tu nave en Gagarin Landing.",
        is_box=True,
        buttons=["Entendido"],
    )
    _write_message(
        "000F76",
        "ElSecretoDeVasco_MsgRadioTradeMenuUnlocked",
        "Logística Comercial por Radio — Galileo III (Suministro Táctico)",
        (
            "Enlace comercial cifrado Stroud-Eklund — Nivel Pionero Completo (compra y venta desde cualquier planeta u órbita).\n\n"
            "Fondos disponibles del comerciante hoy: %.0f / 11.000 cr. (límite diario; reposición cada 24 h UT).\n\n"
            "- Tienda por radio — COMPRAR: catálogo diario ampliado con materiales, kits de reparación, munición (todos los calibres) y curación (botiquines, kits de trauma y curas), con reposición cada 24 h UT.\n"
            "- Tienda por radio — VENDER: abre directamente en modo Venta (tu inventario personal y la bodega de la nave con [LB], hasta agotar los créditos diarios)."
        ),
        is_box=True,
        buttons=[
            "Tienda por radio — COMPRAR (recursos, munición y curación)",
            "Tienda por radio — VENDER (inventario / nave)",
            "Volver",
            "Cerrar",
        ],
    )

    q8_dir = SPRIGGIT_SRC / "Quests" / f"ElSecretoDeVasco_ShipQuest - 000827_{MOD_KEY}"
    _write_yaml(
        q8_dir / "RecordData.yaml",
        f"""FormKey: 000827:{MOD_KEY}
EditorID: ElSecretoDeVasco_ShipQuest
FormVersion: 582
VirtualMachineAdapter:
  Scripts:
  - Name: ElSecretoDeVasco_ShipController
    Properties:
    - MutagenObjectType: ScriptObjectProperty
      Name: Act1Quest
      Object: 000820:{MOD_KEY}
    - MutagenObjectType: ScriptObjectProperty
      Name: Act3Quest
      Object: 000825:{MOD_KEY}
    - MutagenObjectType: ScriptObjectProperty
      Name: Alias_Vasco
      Object: 000827:{MOD_KEY}
      Alias: 0
    - MutagenObjectType: ScriptObjectProperty
      Name: Alias_GalileoShip
      Object: 000827:{MOD_KEY}
      Alias: 1
    - MutagenObjectType: ScriptObjectProperty
      Name: Alias_EnemyShip1
      Object: 000827:{MOD_KEY}
      Alias: 2
    - MutagenObjectType: ScriptObjectProperty
      Name: Alias_EnemyShip2
      Object: 000827:{MOD_KEY}
      Alias: 3
    - MutagenObjectType: ScriptObjectProperty
      Name: Alias_EnemyShip3
      Object: 000827:{MOD_KEY}
      Alias: 4
    - MutagenObjectType: ScriptObjectProperty
      Name: LocGagarin
      Object: 01AB25:Starfield.esm
    - MutagenObjectType: ScriptObjectProperty
      Name: LocGagarinSurface
      Object: 01AB26:Starfield.esm
    - MutagenObjectType: ScriptObjectProperty
      Name: LocGagarinOrbit
      Object: 01AB27:Starfield.esm
    - MutagenObjectType: ScriptObjectProperty
      Name: LocGagarinLanding
      Object: 265018:Starfield.esm
    - MutagenObjectType: ScriptObjectProperty
      Name: ItemCredits
      Object: 00000F:Starfield.esm
  ScriptFragments:
    MutagenObjectType: QuestScriptFragments
    FileName: ''
Name:
  TargetLanguage: English
  Value: 'Protocolo Naval: La Galileo de Stroud'
Data:
  Flags:
  - StartGameEnabled
  - StartsEnabled
  Priority: 60
  Unused: 0x000000
QuestType: 0475FD:Starfield.esm
QuestFaction: 000805:{MOD_KEY}
UnusedConditions: []
Stages:
- Index: 10
  Unknown: 171
  LogEntries:
  - Flags: []
    Entry:
      TargetLanguage: English
      Value: 'Fase 1: Viaja a Gagarin Landing (Alfa Centauri) para recoger la corbeta comercial Galileo III reservada por Walter Stroud.'
- Index: 20
  Unknown: 171
  LogEntries:
  - Flags: []
    Entry:
      TargetLanguage: English
      Value: 'Fase 1: Sal a la plataforma exterior de Gagarin Landing y confirma con Vasco (o desde el Transceptor) la entrega de la Galileo III.'
- Index: 30
  Unknown: 171
  LogEntries:
  - Flags: []
    Entry:
      TargetLanguage: English
      Value: 'Fase 2: Sube a tu nueva Galileo III y viaja a la órbita despoblada de Olivas (Alfa Centauri, sin patrullas de la CU) para realizar las prácticas guiadas de combate.'
- Index: 40
  Unknown: 171
  LogEntries:
  - Flags: []
    Entry:
      TargetLanguage: English
      Value: 'Práctica 1/3 en órbita: ajusta ESC al máximo y MOTG a 0, gira en la franja blanca y derriba al explorador enemigo (1 nave).'
- Index: 50
  Unknown: 171
  LogEntries:
  - Flags: []
    Entry:
      TargetLanguage: English
      Value: 'Práctica 2/3 en órbita: fija blanco [A] y coordina escudos y casco contra dos cazas hostiles (2 naves).'
- Index: 60
  Unknown: 171
  LogEntries:
  - Flags: []
    Entry:
      TargetLanguage: English
      Value: 'Práctica 3/3 en órbita: supera la emboscada comercial final (3 naves) usando impulsores [LS] y reparación [RS].'
- Index: 100
  Unknown: 171
  LogEntries:
  - Flags: []
    Entry:
      TargetLanguage: English
      Value: 'Galileo III certificada y prácticas de combate espacial completadas. Ruta del Acto III hacia Narion / Andraphon desbloqueada.'
Objectives:
- Index: 10
  Flags: []
  DisplayText:
    TargetLanguage: English
    Value: 'Viaja a Gagarin Landing (Alfa Centauri) para recoger la Galileo III de Walter Stroud'
- Index: 20
  Flags: []
  DisplayText:
    TargetLanguage: English
    Value: 'Sal a la plataforma de Gagarin y confirma con Vasco (o el Transceptor) la entrega de la Galileo III'
  Targets:
  - AliasID: 0
- Index: 30
  Flags: []
  DisplayText:
    TargetLanguage: English
    Value: 'Sube a tu nueva Galileo III y viaja a la órbita de Olivas (Alfa Centauri, sin patrullas de la CU)'
  Targets:
  - AliasID: 1
- Index: 40
  Flags: []
  DisplayText:
    TargetLanguage: English
    Value: 'Práctica 1/3 (órbita de Olivas): ajusta escudos al máximo y derriba al explorador enemigo (1 nave)'
  Targets:
  - AliasID: 2
- Index: 50
  Flags: []
  DisplayText:
    TargetLanguage: English
    Value: 'Práctica 2/3 (órbita de Olivas): fija blanco [A] y derriba a la pareja de cazas (2 naves)'
  Targets:
  - AliasID: 2
  - AliasID: 3
- Index: 60
  Flags: []
  DisplayText:
    TargetLanguage: English
    Value: 'Práctica 3/3 (órbita de Olivas): supera la emboscada comercial final (3 naves)'
  Targets:
  - AliasID: 2
  - AliasID: 3
  - AliasID: 4
Aliases:
- MutagenObjectType: QuestReferenceAlias
  ID: 0
  Name: Alias_Vasco
  Flags:
  - Optional
  - AllowDisabled
  - AllowReserved
  ALFG: 0
  UniqueActor: 0057BB:Starfield.esm
  VoiceTypes: Null
- MutagenObjectType: QuestReferenceAlias
  ID: 1
  Name: Alias_GalileoShip
  Flags:
  - Optional
  - AllowDisabled
  - AllowReuseInQuest
  ALFG: 0
  VoiceTypes: Null
- MutagenObjectType: QuestReferenceAlias
  ID: 2
  Name: Alias_EnemyShip1
  Flags:
  - Optional
  - AllowDisabled
  - AllowReuseInQuest
  ALFG: 0
  VoiceTypes: Null
- MutagenObjectType: QuestReferenceAlias
  ID: 3
  Name: Alias_EnemyShip2
  Flags:
  - Optional
  - AllowDisabled
  - AllowReuseInQuest
  ALFG: 0
  VoiceTypes: Null
- MutagenObjectType: QuestReferenceAlias
  ID: 4
  Name: Alias_EnemyShip3
  Flags:
  - Optional
  - AllowDisabled
  - AllowReuseInQuest
  ALFG: 0
  VoiceTypes: Null
""",
    )

    ship_topics = [
        ("000F30", "ElSecretoDeVasco_TopShipIntro", "000F60", "Antes de saltar hacia Narion, Capitán, he descifrado una cláusula táctica de Walter Stroud y Barrett. Sabían que nuestra nave inicial es vulnerable frente a las patrullas piratas entre sistemas, así que Stroud-Eklund reservó discretamente una corbeta comercial blindada Galileo tres de clase A a su nombre en Gagarin Landing, aquí mismo en Alfa Centauri. Viaje a Gagarin Landing para tramitar el traspaso de propiedad."),
        ("000F31", "ElSecretoDeVasco_TopShipGagarin", "000F61", "Aterrizaje en Gagarin confirmado, Capitán. El hangar privado de Stroud-Eklund responde a nuestra clave cifrada de Constelación. La Galileo tres está lista para ser transferida a esta plataforma con escudos reforzados en un cincuenta por ciento, armamento potenciado y diez piezas de nave en bodega. Su Frontier quedará a salvo en su flota. Confirme la entrega cuando quiera recibir las llaves."),
        ("000F32", "ElSecretoDeVasco_TopShipDelivered", "000F62", "Traspaso completado, Capitán. La Galileo tres ya es su nave principal en la plataforma. Además del blindaje y armamento reforzados, incorpora un enlace comercial por radio de Stroud-Eklund integrado en su Transceptor: a partir de ahora podrá comprar suministros o vender excedentes desde cualquier planeta u órbita sin tener que volver a Alfa Centauri. Suba a bordo y viaje a la órbita despejada de Olivas para realizar tres ejercicios progresivos de combate espacial antes de saltar hacia Narion."),
        ("000F33", "ElSecretoDeVasco_TopShipWave1", "000F63", "Ejercicio uno: gestión de energía, escudos y supervivencia. Antes de abrir fuego, use la cruceta para llevar los escudos al máximo y deje el motor gravitacional a cero durante el combate. Mantenga la velocidad en la franja blanca central para girar mucho más rápido. Cuando suene la alerta de misil enemigo, pulse el stick izquierdo para activar impulsores y romper su fijación. Y si el casco sufre daños, pulse el stick derecho para reparar con piezas de nave. Desplegando un explorador espacial ligero."),
        ("000F34", "ElSecretoDeVasco_TopShipWave2", "000F64", "Buen derribo, Capitán. Ejercicio dos: fijación de blanco y coordinación de armas. Apunte al objetivo y pulse A para fijarlo; descargue primero armas de energía o partículas para tumbar sus escudos y remate después el casco con balística o misiles. Si desbloquea Sistemas de control de objetivos en la rama Tecnología, al completar el bloqueo podrá pulsar X para apuntar a sus escudos o motores. Desplegando dos cazas hostiles."),
        ("000F35", "ElSecretoDeVasco_TopShipWave3", "000F65", "Excelente maniobra, Capitán. Prueba final: una emboscada realista de tres naves espaciales como las que encontrará al saltar entre sistemas. Concéntrese en derribar una nave cada vez, rompa los misiles con impulsores y repare el casco con el stick derecho si los escudos ceden. Iniciando prueba final."),
        ("000F36", "ElSecretoDeVasco_TopShipComplete", "000F66", "Certificación naval completada, Capitán. Ha demostrado que la Galileo tres y su pilotaje pueden rechazar emboscadas piratas sin dificultad. He repuesto cinco piezas de nave en su bodega y transfiero experiencia y créditos de entrenamiento. Ya estamos listos para el salto interestelar: reactivo la ruta hacia Andraphon, en el sistema Narion."),
    ]
    for tfid, tedid, ifid, txt in ship_topics:
        _write_custom_topic(q8_dir, tfid, tedid, ifid, txt, speaker_npc_fid="0057BB:Starfield.esm", quest_fid="000827")


STRING_SUBS_BY_REC: dict[bytes, set[bytes]] = {
    b"TES4": {b"SNAM"},
    b"KYWD": {b"FULL"},
    b"ALCH": {b"FULL", b"DESC"},
    b"BOOK": {b"FULL", b"CNAM"},
    b"MGEF": {b"FULL", b"DNAM"},
    b"SPEL": {b"FULL", b"DESC"},
    b"MESG": {b"FULL", b"DESC", b"ITXT"},
    b"QUST": {b"FULL", b"CNAM", b"NNAM"},
    b"INFO": {b"NAM1"},
}


def reencode_esm_strings_to_utf8(esm_path: Path) -> int:
    """Re-encode non-localized cp1252 text subrecords emitted by Mutagen into pure UTF-8."""
    data = esm_path.read_bytes()
    n = len(data)
    converted = 0

    def unpack_subs(buf: bytes) -> list[tuple[bytes, bytes]]:
        out: list[tuple[bytes, bytes]] = []
        i, L = 0, len(buf)
        while i + 6 <= L:
            st = buf[i : i + 4]
            sz = struct.unpack_from("<H", buf, i + 4)[0]
            i += 6
            if st == b"XXXX":
                sz = struct.unpack_from("<I", buf, i)[0]
                i += 4
                st = buf[i : i + 4]
                i += 6
            out.append((st, buf[i : i + sz]))
            i += sz
        if i != L:
            raise RuntimeError(f"Subrecord framing mismatch: {i} != {L}")
        return out

    def pack_subs(subs: list[tuple[bytes, bytes]]) -> bytes:
        parts = bytearray()
        for st, sb in subs:
            if len(sb) > 0xFFFF:
                parts.extend(b"XXXX")
                parts.extend(struct.pack("<HI", 4, len(sb)))
                parts.extend(st)
                parts.extend(struct.pack("<H", 0))
            else:
                parts.extend(st)
                parts.extend(struct.pack("<H", len(sb)))
            parts.extend(sb)
        return bytes(parts)

    def rewrite_range(s: int, e: int) -> bytes:
        nonlocal converted
        out = bytearray()
        pos = s
        while pos < e:
            if pos + 24 > e:
                raise RuntimeError(f"Truncated ESM header at {pos}")
            hdr = bytearray(data[pos : pos + 24])
            sig = bytes(hdr[0:4])
            if sig == b"GRUP":
                gsz = struct.unpack_from("<I", hdr, 4)[0]
                children = rewrite_range(pos + 24, pos + gsz)
                struct.pack_into("<I", hdr, 4, 24 + len(children))
                out.extend(hdr)
                out.extend(children)
                pos += gsz
            else:
                sz = struct.unpack_from("<I", hdr, 4)[0]
                flags = struct.unpack_from("<I", hdr, 8)[0]
                body = data[pos + 24 : pos + 24 + sz]
                pos += 24 + sz
                target_tags = STRING_SUBS_BY_REC.get(sig)
                if not target_tags:
                    out.extend(hdr)
                    out.extend(body)
                    continue
                is_comp = bool(flags & 0x00040000)
                raw = zlib.decompress(body[4:]) if is_comp else body
                subs = unpack_subs(raw)
                changed = False
                new_subs: list[tuple[bytes, bytes]] = []
                for st, sb in subs:
                    if st in target_tags:
                        has_nul = sb.endswith(b"\x00")
                        core = sb[:-1] if has_nul else sb
                        if sig == b"INFO" and st == b"NAM1":
                            core = core.replace(b"\r\n", b" ").replace(b"\r", b"").replace(b"\n", b" ").strip()
                        if any(b >= 0x80 for b in core):
                            txt = core.decode("cp1252", "strict")
                            new_core = txt.encode("utf-8")
                        else:
                            new_core = core
                        new_sb = new_core + (b"\x00" if has_nul else b"")
                        if new_sb != sb:
                            converted += 1
                            changed = True
                            sb = new_sb
                    new_subs.append((st, sb))
                if changed:
                    new_raw = pack_subs(new_subs)
                    new_body = (struct.pack("<I", len(new_raw)) + zlib.compress(new_raw)) if is_comp else new_raw
                    struct.pack_into("<I", hdr, 4, len(new_body))
                    out.extend(hdr)
                    out.extend(new_body)
                else:
                    out.extend(hdr)
                    out.extend(body)
        if pos != e:
            raise RuntimeError(f"GRUP/record boundary mismatch: {pos} != {e}")
        return bytes(out)

    patched = rewrite_range(0, n)
    esm_path.write_bytes(patched)
    print(f"[UTF8 PATCH OK] {converted} subregistros re-codificados cp1252 -> UTF-8 ({len(patched)} bytes).")
    return converted


def audit_esm_strings(esm_path: Path) -> None:
    """Verify binary subrecords in TES4/KYWD/ALCH/MGEF/QUST/INFO/MESG are valid UTF-8 with accents & custom icon."""
    data = esm_path.read_bytes()
    n = len(data)
    empty_hits: list[str] = []
    samples: list[str] = []
    seen_diacritics: set[str] = set()
    kw_0805: dict[str, bytes] = {}
    qust_meta: dict[int, tuple[int | None, int | None]] = {}

    def read_subs(buf: bytes):
        i, L = 0, len(buf)
        while i + 6 <= L:
            st = buf[i : i + 4]
            sz = struct.unpack_from("<H", buf, i + 4)[0]
            i += 6
            if st == b"XXXX":
                sz = struct.unpack_from("<I", buf, i)[0]
                i += 4
                st = buf[i : i + 4]
                i += 6
            yield st, buf[i : i + sz]
            i += sz
        if i != L:
            raise RuntimeError(f"Subrecord framing error during audit: {i} != {L}")

    def walk(s: int, e: int) -> int:
        cur = s
        while cur < e:
            if data[cur : cur + 4] == b"GRUP":
                gsz = struct.unpack_from("<I", data, cur + 4)[0]
                end_pos = walk(cur + 24, cur + gsz)
                if end_pos != cur + gsz:
                    raise RuntimeError(f"GRUP length mismatch at {cur}: {end_pos} != {cur + gsz}")
                cur += gsz
            else:
                sig = data[cur : cur + 4]
                sz, flags, fid = struct.unpack_from("<III", data, cur + 4)
                bs, be = cur + 24, cur + 24 + sz
                raw = zlib.decompress(data[bs + 4 : be]) if (flags & 0x00040000) else data[bs:be]
                cur = be
                local_fid = fid & 0xFFFFFF
                if sig == b"KYWD" and local_fid == 0x000805:
                    for st, sb in read_subs(raw):
                        kw_0805[st.decode("latin1")] = sb
                if sig == b"QUST" and local_fid in (0x000820, 0x000821, 0x000822, 0x000823, 0x000824, 0x000825, 0x000826, 0x000827, 0x000828):
                    qtyp = ftyp = None
                    for st, sb in read_subs(raw):
                        if st == b"QTYP" and len(sb) == 4:
                            qtyp = struct.unpack_from("<I", sb, 0)[0]
                        elif st == b"FTYP" and len(sb) == 4:
                            ftyp = struct.unpack_from("<I", sb, 0)[0]
                    qust_meta[local_fid] = (qtyp, ftyp)
                check_tags = STRING_SUBS_BY_REC.get(sig)
                if check_tags:
                    edid = ""
                    subs = list(read_subs(raw))
                    for st, sb in subs:
                        if st == b"EDID":
                            edid = sb.rstrip(b"\x00").decode("utf-8", "strict")
                    for st, sb in subs:
                        if st in check_tags:
                            raw_txt = sb.rstrip(b"\x00").decode("utf-8", "strict")
                            if sig == b"INFO" and st == b"NAM1" and (
                                raw_txt.endswith(("\r", "\n")) or "\r" in raw_txt or "\n" in raw_txt
                            ):
                                empty_hits.append(f"{sig.decode()} {fid:06X} ({edid}) NAM1 trailing/newline: {sb!r}")
                            txt = raw_txt.strip()
                            if not txt:
                                empty_hits.append(f"{sig.decode()} {fid:06X} ({edid}) {st.decode()} empty: {sb!r}")
                            else:
                                for ch in "áéíóúüñÁÉÍÓÚÜÑ¿¡":
                                    if ch in txt:
                                        seen_diacritics.add(ch)
                                if len(samples) < 12 and st in (b"FULL", b"DESC", b"ITXT", b"NAM1"):
                                    samples.append(f"{sig.decode()} {fid:06X} {st.decode()}={txt[:60]!r}")
        return cur

    final_pos = walk(0, n)
    if final_pos != n:
        raise RuntimeError(f"ESM boundary mismatch: {final_pos} != {n}")
    if empty_hits:
        raise RuntimeError("Auditoria binaria de cadenas fallida:\n  " + "\n  ".join(empty_hits))
    for req_ch in ("ñ", "á", "é", "í", "ó", "ú", "¿"):
        if req_ch not in seen_diacritics:
            raise RuntimeError(f"Auditoria UTF-8 fallida: falta caracter '{req_ch}' en el ESM binario.")
    if not kw_0805 or kw_0805.get("ENAM") != b"VascoPioneerIcon\x00":
        raise RuntimeError(f"KYWD 000805 invalida: {kw_0805!r}")
    if struct.unpack_from("<I", kw_0805.get("TNAM", b"\x00\x00\x00\x00"), 0)[0] != 27:
        raise RuntimeError(f"KYWD 000805 TNAM != 27 (Faction): {kw_0805!r}")
    expected_qtyp = {0x000820: 0x0475FD, 0x000821: 0x0475FD, 0x000822: 0x047600, 0x000823: 0x047600, 0x000824: 0x0475FD, 0x000825: 0x0475FD, 0x000826: 0x047600, 0x000827: 0x0475FD, 0x000828: 0x0475FD}
    for qfid, exp_qt in expected_qtyp.items():
        qt, ft = qust_meta.get(qfid, (None, None))
        if qt != exp_qt or ft is None or (ft & 0xFFFFFF) != 0x000805:
            raise RuntimeError(f"QUST {qfid:06X} QTYP/FTYP invalido: got ({qt}, {ft}), expected ({exp_qt}, 0x01000805)")
    print(f"[STRING AUDIT OK] UTF-8 estricto con tildes/ñ verificadas: {''.join(sorted(seen_diacritics))}")
    print(f"[ICON HOOK OK] KYWD 000805 ENAM=VascoPioneerIcon -> QUST 000820..000828 FTYP=0x000805")
    for sp in samples:
        print("  ", sp)


def compile_and_verify() -> None:
    info = cfg.discover_starfield()
    sp = info["external_tools"]["spriggit"]
    if not sp["installed"] or sp.get("kind") != "dotnet_package":
        raise RuntimeError("No se encontro Spriggit.Yaml.Starfield.dll en tools/sdk/spriggit_yaml_sf/.")

    data_dir = str(Path(info["game_dir"]) / "Data")
    OUT_ESM.parent.mkdir(parents=True, exist_ok=True)
    if OUT_ESM.exists():
        OUT_ESM.unlink()

    cmd_des = [
        "dotnet",
        sp["path"],
        "deserialize",
        "-i",
        str(SPRIGGIT_SRC),
        "-o",
        str(OUT_ESM),
        "-d",
        data_dir,
    ]
    print(f"[DESERIALIZE] Compilando {MOD_KEY} Acto I...")
    res = subprocess.run(cmd_des, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if res.stdout.strip():
        print(res.stdout.strip())
    if res.stderr.strip():
        print(res.stderr.strip(), file=sys.stderr)
    if res.returncode != 0 or not OUT_ESM.is_file():
        raise RuntimeError(f"Spriggit deserialize fallo (code={res.returncode}).")

    _rmtree_long(ROUNDTRIP_DIR)
    cmd_ser = [
        "dotnet",
        sp["path"],
        "serialize",
        "-i",
        str(OUT_ESM),
        "-o",
        str(ROUNDTRIP_DIR),
        "-g",
        "Starfield",
        "-p",
        "Spriggit.Yaml.Starfield",
        "-v",
        "0.41.0",
        "-d",
        data_dir,
    ]
    print("[ROUNDTRIP] Verificando serializacion de vuelta...")
    res_rt = subprocess.run(cmd_ser, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if res_rt.returncode != 0:
        raise RuntimeError(f"Round-trip serialize fallo:\n{res_rt.stdout}\n{res_rt.stderr}")

    header_yaml = (ROUNDTRIP_DIR / "RecordData.yaml").read_text(encoding="utf-8")
    print("[HEADER ROUNDTRIP]\n" + header_yaml.strip())
    reencode_esm_strings_to_utf8(OUT_ESM)
    audit_esm_strings(OUT_ESM)
    print(f"[OK] {MOD_KEY} Acto I generado y verificado: {OUT_ESM} ({OUT_ESM.stat().st_size} bytes)")


if __name__ == "__main__":
    generate_spriggit_tree()
    compile_and_verify()
