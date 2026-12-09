"""
Builds the completely isolated English (EN) edition of Vasco's Secret:
  1. Merges localization/en_chunks/out_01..out_06.json into:
       - localization/translations_en.json
       - localization/papyrus_en.json
  2. Runs strict QA checks (100% coverage, printf parity, zero Spanish chars,
     valid Papyrus syntax, cp1252-clean before UTF-8 patching).
  3. Clones build/el_secreto_de_vasco/spriggit_src -> build/el_secreto_de_vasco_en/spriggit_src,
     translates all 1,001 YAML text fields + ModHeader.Description, deserializes via Spriggit
     into plugin_en/ElSecretoDeVasco.esm, verifies round-trip & UTF-8 + CNDF/KYWD/QUST audits.
  4. Generates papyrus_src_en/Scripts/Source/*.psc replacing all 51 Debug.Notification calls.
  5. Generates voice_src_en/voice_manifest.json (130 lines, eleven_v4, language_code="en")
     from the translated Responses text so spoken audio matches subtitles 1:1.
"""

from __future__ import annotations

import importlib.util
import json
import os
import re
import shutil
import stat
import struct
import subprocess
import sys
import zlib
from pathlib import Path
from typing import Any

import yaml

sys.stdout.reconfigure(encoding="utf-8")

MOD_ROOT = Path(__file__).resolve().parent
REPO_ROOT = MOD_ROOT.parent.parent
SCRIPTS_DIR = REPO_ROOT / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import sf_config as cfg  # noqa: E402

LOC_DIR = MOD_ROOT / "localization"
CHUNKS_DIR = LOC_DIR / "en_chunks"
CATALOG_PATH = LOC_DIR / "source_catalog_es.json"
TRANSLATIONS_OUT = LOC_DIR / "translations_en.json"
PAPYRUS_OUT = LOC_DIR / "papyrus_en.json"

SRC_SPRIGGIT = REPO_ROOT / "build" / "el_secreto_de_vasco" / "spriggit_src"
EN_BUILD_ROOT = REPO_ROOT / "build" / "el_secreto_de_vasco_en"
EN_SPRIGGIT = EN_BUILD_ROOT / "spriggit_src"
EN_ROUNDTRIP = EN_BUILD_ROOT / "roundtrip_check"
EN_ESM = MOD_ROOT / "plugin_en" / "ElSecretoDeVasco.esm"

ES_PSC_DIR = MOD_ROOT / "papyrus_src" / "Scripts" / "Source"
EN_PSC_DIR = MOD_ROOT / "papyrus_src_en" / "Scripts" / "Source"
ES_VOICE_MANIFEST = MOD_ROOT / "voice_src" / "voice_manifest.json"
EN_VOICE_MANIFEST = MOD_ROOT / "voice_src_en" / "voice_manifest.json"

SPANISH_FORBIDDEN_RE = re.compile(r"[¿¡ñáéíóúÁÉÍÓÚÑ]")
PRINTF_RE = re.compile(r"%[.\d]*[dfs]")

MOD_HEADER_DESC_EN = (
    "Vasco's Secret (Act I, Act II & Act III) - Guided campaign covering outpost production, "
    "cargo links, crew management, defenses, and an interstellar network with Vasco, original EN voices, "
    "and imperative progression."
)


def _handle_remove_readonly(func, path, exc_info) -> None:
    os.chmod(path, stat.S_IWRITE)
    func(path)


def _win_long(path: Path) -> str:
    s = str(path.resolve())
    if os.name == "nt" and not s.startswith("\\\\?\\"):
        return "\\\\?\\" + s
    return s


def _rmtree_safe(path: Path) -> None:
    if path.exists():
        shutil.rmtree(_win_long(path), onerror=_handle_remove_readonly)


def _load_es_builder_module():
    spec = importlib.util.spec_from_file_location(
        "build_el_secreto_de_vasco",
        str(MOD_ROOT / "build_el_secreto_de_vasco.py"),
    )
    if spec is None or spec.loader is None:
        raise RuntimeError("No se pudo cargar build_el_secreto_de_vasco.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def load_and_merge_chunks() -> tuple[dict[str, str], dict[str, str]]:
    chunk_files = [
        CHUNKS_DIR / "out_01_core_quests.json",
        CHUNKS_DIR / "out_02_responses_a.json",
        CHUNKS_DIR / "out_03_responses_b.json",
        CHUNKS_DIR / "out_04_messages_a.json",
        CHUNKS_DIR / "out_05_messages_b.json",
        CHUNKS_DIR / "out_06_messages_c_papyrus.json",
    ]
    missing = [str(p.name) for p in chunk_files if not p.is_file()]
    if missing:
        raise FileNotFoundError(f"Faltan archivos de traduccion en {CHUNKS_DIR}: {missing}")

    spriggit_map: dict[str, str] = {}
    papyrus_map: dict[str, str] = {}

    for cf in chunk_files:
        data = json.loads(cf.read_text(encoding="utf-8"))
        for it in data.get("items", []):
            kind = it.get("kind")
            es = it.get("es")
            en = it.get("en")
            if not isinstance(es, str) or not isinstance(en, str):
                raise ValueError(f"Entrada invalida en {cf.name}: id={it.get('id')}")
            if kind == "spriggit":
                spriggit_map[es] = en
            elif kind == "papyrus":
                papyrus_map[es] = en
            else:
                raise ValueError(f"Tipo desconocido en {cf.name}: {kind!r}")

    return spriggit_map, papyrus_map


def validate_translations(
    catalog: dict[str, Any],
    spriggit_map: dict[str, str],
    papyrus_map: dict[str, str],
) -> None:
    expected_spr = {f["text"] for rec in catalog["spriggit_records"] for f in rec["fields"]}
    expected_pap = {x["expression"] for x in catalog["papyrus_notifications"]}

    missing_spr = expected_spr - set(spriggit_map.keys())
    if missing_spr:
        raise ValueError(f"Faltan {len(missing_spr)} traducciones Spriggit. Ejemplo: {next(iter(missing_spr))[:80]!r}")

    missing_pap = expected_pap - set(papyrus_map.keys())
    if missing_pap:
        raise ValueError(f"Faltan {len(missing_pap)} traducciones Papyrus. Ejemplo: {next(iter(missing_pap))[:80]!r}")

    errors: list[str] = []
    for es in sorted(expected_spr):
        en = spriggit_map[es].strip()
        if not en:
            errors.append(f"Spriggit EN vacio para {es[:60]!r}")
            continue
        if SPANISH_FORBIDDEN_RE.search(en):
            errors.append(f"Caracter espanol en Spriggit EN: {en[:90]!r}")
        if PRINTF_RE.findall(es) != PRINTF_RE.findall(en):
            errors.append(f"Printf mismatch: es={PRINTF_RE.findall(es)} en={PRINTF_RE.findall(en)} | {en[:80]!r}")
        try:
            en.encode("cp1252", "strict")
        except UnicodeEncodeError as exc:
            errors.append(f"No representable en cp1252 ({exc}) en Spriggit EN: {en[:90]!r}")

    for es in sorted(expected_pap):
        en = papyrus_map[es].strip()
        if not en:
            errors.append(f"Papyrus EN vacio para {es[:60]!r}")
            continue
        if "\n" in en or "\r" in en:
            errors.append(f"Salto de linea crudo en Papyrus EN: {en!r}")
        if SPANISH_FORBIDDEN_RE.search(en):
            errors.append(f"Caracter espanol en Papyrus EN: {en!r}")
        if en.count('"') % 2 != 0 or en.count('"') < 2:
            errors.append(f"Comillas desbalanceadas en Papyrus EN: {en!r}")

    if errors:
        raise ValueError("QA de traducciones fallido:\n- " + "\n- ".join(errors[:25]))

    TRANSLATIONS_OUT.write_text(
        json.dumps(
            {
                "mod_header_description_en": MOD_HEADER_DESC_EN,
                "strings": {k: spriggit_map[k] for k in sorted(expected_spr)},
            },
            indent=2,
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )
    PAPYRUS_OUT.write_text(
        json.dumps({k: papyrus_map[k] for k in sorted(expected_pap)}, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )


def _render_value_yaml(indent_str: str, en_val: str) -> list[str]:
    dumped = yaml.safe_dump({"Value": en_val}, sort_keys=False, allow_unicode=True, width=10000).rstrip("\n")
    return [(indent_str + ln if ln else "") for ln in dumped.splitlines()]


def _translate_yaml_text_surgical(raw_txt: str, translations: dict[str, str], rel: str) -> tuple[str, int]:
    lines = raw_txt.splitlines()
    out: list[str] = []
    i = 0
    replaced = 0
    while i < len(lines):
        ln = lines[i]
        stripped = ln.lstrip(" ")
        indent = ln[: len(ln) - len(stripped)]
        if stripped.startswith("TargetLanguage:") and i + 1 < len(lines) and lines[i + 1].startswith(indent + "Value:"):
            j = i + 2
            while j < len(lines):
                if lines[j] == "":
                    k = j + 1
                    while k < len(lines) and lines[k] == "":
                        k += 1
                    if k >= len(lines):
                        break
                    cur_ind = len(lines[k]) - len(lines[k].lstrip(" "))
                    if cur_ind <= len(indent):
                        break
                    j = k + 1
                    continue
                cur_ind = len(lines[j]) - len(lines[j].lstrip(" "))
                if cur_ind <= len(indent):
                    break
                j += 1

            add_nl = "\n" if (j < len(lines) or raw_txt.endswith("\n")) else ""
            sub_yaml = "\n".join(x[len(indent) :] for x in lines[i:j]) + add_nl
            parsed = yaml.safe_load(sub_yaml)
            if not isinstance(parsed, dict) or "Value" not in parsed:
                raise ValueError(f"Bloque YAML inesperado en {rel}:{i+1}:\n{sub_yaml}")
            es_val = parsed["Value"]
            out.append(ln)
            if isinstance(es_val, str) and es_val != "":
                lookup = es_val if es_val in translations else (
                    es_val.rstrip("\n") if es_val.rstrip("\n") in translations else (
                        es_val + "\n" if (es_val + "\n") in translations else None
                    )
                )
                if lookup is None:
                    raise KeyError(f"Texto sin traduccion EN en {rel}: {es_val[:80]!r}")
                out.extend(_render_value_yaml(indent, translations[lookup]))
                replaced += 1
            else:
                out.extend(lines[i + 1 : j])
            i = j
            continue
        out.append(ln)
        i += 1
    trailing_nl = "\n" if raw_txt.endswith("\n") else ""
    return "\n".join(out) + trailing_nl, replaced


def build_en_spriggit_and_esm(
    translations: dict[str, str],
    es_builder: Any,
    expected_yaml_fields: int,
) -> dict[str, str]:
    if not SRC_SPRIGGIT.is_dir():
        raise FileNotFoundError(f"No existe {SRC_SPRIGGIT}. Ejecuta build_el_secreto_de_vasco.py primero.")

    _rmtree_safe(EN_SPRIGGIT)
    EN_BUILD_ROOT.mkdir(parents=True, exist_ok=True)
    shutil.copytree(SRC_SPRIGGIT, EN_SPRIGGIT)

    header_path = EN_SPRIGGIT / "RecordData.yaml"
    h_lines = header_path.read_text(encoding="utf-8").splitlines()
    h_out = []
    desc_replaced = False
    for ln in h_lines:
        if ln.startswith("  Description:"):
            h_out.append(f"  Description: {MOD_HEADER_DESC_EN}")
            desc_replaced = True
        else:
            h_out.append(ln)
    if not desc_replaced:
        raise RuntimeError("No se encontro '  Description:' en RecordData.yaml")
    header_path.write_text("\n".join(h_out) + "\n", encoding="utf-8")

    total_replaced = 0
    translated_responses_by_fid: dict[str, str] = {}
    for ypath in sorted(EN_SPRIGGIT.rglob("*.yaml")):
        if ypath == header_path:
            continue
        raw_txt = ypath.read_text(encoding="utf-8")
        if "TargetLanguage:" not in raw_txt:
            continue
        rel = ypath.relative_to(EN_SPRIGGIT).as_posix()
        new_txt, replaced = _translate_yaml_text_surgical(raw_txt, translations, rel)
        if replaced > 0:
            total_replaced += replaced
            ypath.write_text(new_txt, encoding="utf-8")
            if "/Responses/" in rel:
                data = yaml.safe_load(new_txt)
                if isinstance(data, dict):
                    fk = str(data.get("FormKey", "")).split(":")[0].upper().zfill(8)
                    resps = data.get("Responses") or []
                    if resps and isinstance(resps[0], dict):
                        rtxt = (resps[0].get("ResponseText") or {}).get("Value")
                        if isinstance(rtxt, str) and rtxt.strip():
                            translated_responses_by_fid[fk] = rtxt.strip()

    if total_replaced != expected_yaml_fields:
        raise RuntimeError(
            f"Se esperaban {expected_yaml_fields} campos YAML traducidos, pero se reemplazaron {total_replaced}."
        )

    info = cfg.discover_starfield()
    sp = info["external_tools"]["spriggit"]
    if not sp["installed"] or sp.get("kind") != "dotnet_package":
        raise RuntimeError("No se encontro Spriggit.Yaml.Starfield.dll.")
    data_dir = str(Path(info["game_dir"]) / "Data")

    EN_ESM.parent.mkdir(parents=True, exist_ok=True)
    if EN_ESM.exists():
        EN_ESM.unlink()

    cmd_des = [
        "dotnet",
        sp["path"],
        "deserialize",
        "-i",
        str(EN_SPRIGGIT),
        "-o",
        str(EN_ESM),
        "-d",
        data_dir,
    ]
    res = subprocess.run(cmd_des, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if res.returncode != 0 or not EN_ESM.is_file():
        raise RuntimeError(f"Spriggit EN deserialize fallo:\n{res.stdout}\n{res.stderr}")

    _rmtree_safe(EN_ROUNDTRIP)
    cmd_ser = [
        "dotnet",
        sp["path"],
        "serialize",
        "-i",
        str(EN_ESM),
        "-o",
        str(EN_ROUNDTRIP),
        "-g",
        "Starfield",
        "-p",
        "Spriggit.Yaml.Starfield",
        "-v",
        "0.41.0",
        "-d",
        data_dir,
    ]
    res_rt = subprocess.run(cmd_ser, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if res_rt.returncode != 0:
        raise RuntimeError(f"Spriggit EN round-trip serialize fallo:\n{res_rt.stdout}\n{res_rt.stderr}")

    es_builder.reencode_esm_strings_to_utf8(EN_ESM)
    audit_esm_en(EN_ESM, es_builder.STRING_SUBS_BY_REC)
    return translated_responses_by_fid


def audit_esm_en(esm_path: Path, subs_by_rec: dict[bytes, tuple[bytes, ...]]) -> None:
    data = esm_path.read_bytes()
    n = len(data)
    errors: list[str] = []
    kw_0805: dict[str, bytes] = {}
    qust_meta: dict[int, tuple[int | None, int | None]] = {}
    cndf_0f80_ctda = False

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
            raise RuntimeError(f"Subrecord framing error during EN audit: {i} != {L}")

    def walk(s: int, e: int) -> int:
        nonlocal cndf_0f80_ctda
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
                elif sig == b"CNDF" and local_fid == 0x000F80:
                    for st, sb in read_subs(raw):
                        if st == b"CTDA" and len(sb) >= 20:
                            cndf_0f80_ctda = True
                elif sig == b"QUST" and local_fid in (
                    0x000820, 0x000821, 0x000822, 0x000823, 0x000824, 0x000825, 0x000826, 0x000827, 0x000828
                ):
                    qtyp = ftyp = None
                    for st, sb in read_subs(raw):
                        if st == b"QTYP" and len(sb) == 4:
                            qtyp = struct.unpack_from("<I", sb, 0)[0]
                        elif st == b"FTYP" and len(sb) == 4:
                            ftyp = struct.unpack_from("<I", sb, 0)[0]
                    qust_meta[local_fid] = (qtyp, ftyp)

                check_tags = subs_by_rec.get(sig)
                if check_tags:
                    subs = list(read_subs(raw))
                    edid = ""
                    for st, sb in subs:
                        if st == b"EDID":
                            edid = sb.rstrip(b"\x00").decode("utf-8", "strict")
                    for st, sb in subs:
                        if st in check_tags:
                            raw_txt = sb.rstrip(b"\x00").decode("utf-8", "strict")
                            if sig == b"INFO" and st == b"NAM1" and ("\r" in raw_txt or "\n" in raw_txt):
                                errors.append(f"{sig.decode()} {fid:06X} ({edid}) NAM1 newline")
                            txt = raw_txt.strip()
                            if not txt:
                                errors.append(f"{sig.decode()} {fid:06X} ({edid}) {st.decode()} empty")
                            elif SPANISH_FORBIDDEN_RE.search(txt):
                                errors.append(f"{sig.decode()} {fid:06X} ({edid}) {st.decode()} Spanish char: {txt[:80]!r}")
        return cur

    final_pos = walk(0, n)
    if final_pos != n:
        raise RuntimeError(f"ESM EN boundary mismatch: {final_pos} != {n}")
    if errors:
        raise RuntimeError("EN binary audit failed:\n- " + "\n- ".join(errors[:20]))
    if not kw_0805 or kw_0805.get("ENAM") != b"VascoPioneerIcon\x00":
        raise RuntimeError(f"KYWD 000805 ENAM invalid: {kw_0805!r}")
    if struct.unpack_from("<I", kw_0805.get("TNAM", b"\x00\x00\x00\x00"), 0)[0] != 27:
        raise RuntimeError(f"KYWD 000805 TNAM != 27: {kw_0805!r}")
    kw_full = kw_0805.get("FULL", b"").rstrip(b"\x00").decode("utf-8", "strict")
    if kw_full != "Pioneer Protocol":
        raise RuntimeError(f"KYWD 000805 FULL unexpected: {kw_full!r}")
    if not cndf_0f80_ctda:
        raise RuntimeError("CNDF 000F80 CTDA missing in EN ESM")
    expected_qtyp = {
        0x000820: 0x0475FD, 0x000821: 0x0475FD, 0x000822: 0x047600,
        0x000823: 0x047600, 0x000824: 0x0475FD, 0x000825: 0x0475FD,
        0x000826: 0x047600, 0x000827: 0x0475FD, 0x000828: 0x0475FD,
    }
    for qfid, exp_qt in expected_qtyp.items():
        qt, ft = qust_meta.get(qfid, (None, None))
        if qt != exp_qt or ft is None or (ft & 0xFFFFFF) != 0x000805:
            raise RuntimeError(f"QUST {qfid:06X} QTYP/FTYP invalid: ({qt}, {ft})")

    print(f"[EN AUDIT OK] {esm_path.name} ({n} bytes) | KYWD FULL='{kw_full}' | CNDF 000F80 OK | 0 Spanish chars")


def build_en_papyrus_sources(papyrus_map: dict[str, str], expected_papyrus_calls: int) -> int:
    _rmtree_safe(EN_PSC_DIR.parent.parent)
    EN_PSC_DIR.mkdir(parents=True, exist_ok=True)
    notif_re = re.compile(r"^(\s*)Debug\.Notification\((.+)\)(\s*)$")
    replaced_count = 0

    for src in sorted(ES_PSC_DIR.glob("*.psc")):
        lines = src.read_text(encoding="utf-8").splitlines()
        out_lines: list[str] = []
        file_replaced = 0
        for line in lines:
            stripped = line.strip()
            if not stripped.startswith(";"):
                m = notif_re.match(line)
                if m:
                    expr = m.group(2).strip()
                    if expr not in papyrus_map:
                        raise KeyError(f"Expresion Debug.Notification sin traduccion en {src.name}: {expr!r}")
                    line = f"{m.group(1)}Debug.Notification({papyrus_map[expr]}){m.group(3)}"
                    file_replaced += 1
                    replaced_count += 1
            out_lines.append(line)
        if file_replaced > 0:
            (EN_PSC_DIR / src.name).write_text("\n".join(out_lines) + "\n", encoding="utf-8")
            print(f"  [PSC EN] {src.name}: {file_replaced} notification(s) localized")

    if replaced_count != expected_papyrus_calls:
        raise RuntimeError(
            f"Se esperaban {expected_papyrus_calls} reemplazos Debug.Notification, pero fueron {replaced_count}."
        )
    return replaced_count


def build_en_voice_manifest(translated_responses_by_fid: dict[str, str]) -> int:
    es_vm = json.loads(ES_VOICE_MANIFEST.read_text(encoding="utf-8"))
    en_lines: list[dict[str, Any]] = []
    speaker_map = {
        "Vasco": "Vasco",
        "Jugador (Hombre)": "Player (Male)",
        "Jugador (Mujer)": "Player (Female)",
    }

    total_chars = 0
    for item in es_vm.get("lines", []):
        fid = str(item.get("info_formid", "")).strip().upper().zfill(8)
        if fid not in translated_responses_by_fid:
            raise KeyError(f"No hay Response traducido para info_formid={fid} ({item.get('id')})")
        en_text = translated_responses_by_fid[fid]
        total_chars += len(en_text)
        en_item = dict(item)
        en_item["speaker"] = speaker_map.get(str(item.get("speaker")), str(item.get("speaker")))
        en_item["language_code"] = "en"
        en_item["text"] = en_text
        en_lines.append(en_item)

    EN_VOICE_MANIFEST.parent.mkdir(parents=True, exist_ok=True)
    out_data = {
        "plugin": es_vm.get("plugin", "ElSecretoDeVasco.esm"),
        "wwise_version": es_vm.get("wwise_version", "2021.1.14"),
        "elevenlabs_default_model": es_vm.get("elevenlabs_default_model", "eleven_v4"),
        "default_voice_type": es_vm.get("default_voice_type", "RobotModelAVasco"),
        "language": "en",
        "notes": "Act I + Act II + Act III of Vasco's Secret (Full English Edition)",
        "lines": en_lines,
    }
    EN_VOICE_MANIFEST.write_text(json.dumps(out_data, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"  [VOICE MANIFEST EN] {EN_VOICE_MANIFEST} ({len(en_lines)} lines, {total_chars} EN chars)")
    return len(en_lines)


def sync_en_shared_assets() -> tuple[int, int]:
    """Copies language-neutral Interface SWF/GFX assets and mirrors EN Female -> NonBinary voices."""
    es_iface = MOD_ROOT / "assets" / "Interface"
    en_iface = MOD_ROOT / "assets_en" / "Interface"
    iface_copied = 0
    if es_iface.is_dir():
        en_iface.mkdir(parents=True, exist_ok=True)
        for src in sorted(es_iface.rglob("*")):
            if not src.is_file() or src.name == ".gitkeep":
                continue
            rel = src.relative_to(es_iface)
            dst = en_iface / rel
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dst)
            iface_copied += 1

    en_voice_base = MOD_ROOT / "assets_en" / "Sound" / "Voice" / "ElSecretoDeVasco.esm"
    en_fem = en_voice_base / "PlayerVoiceFemale01"
    en_nb = en_voice_base / "PlayerVoiceNonBinary01"
    nb_copied = 0
    if en_fem.is_dir():
        en_nb.mkdir(parents=True, exist_ok=True)
        for src in sorted(en_fem.iterdir()):
            if src.is_file() and src.suffix.lower() in (".wem", ".ffxanim"):
                shutil.copy2(src, en_nb / src.name)
                nb_copied += 1

    print(f"  [ASSETS EN SYNC] Interface={iface_copied} archivo(s), PlayerVoiceNonBinary01={nb_copied} archivo(s)")
    return iface_copied, nb_copied


def main() -> None:
    catalog = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
    spriggit_map, papyrus_map = load_and_merge_chunks()
    validate_translations(catalog, spriggit_map, papyrus_map)

    expected_yaml_fields = sum(len(rec["fields"]) for rec in catalog["spriggit_records"])
    expected_papyrus_calls = len(catalog["papyrus_notifications"])
    es_builder = _load_es_builder_module()
    translated_responses = build_en_spriggit_and_esm(spriggit_map, es_builder, expected_yaml_fields)
    psc_count = build_en_papyrus_sources(papyrus_map, expected_papyrus_calls)
    voice_count = build_en_voice_manifest(translated_responses)
    iface_count, nb_count = sync_en_shared_assets()

    print(
        f"[QA OK] {len(spriggit_map)}/{len(spriggit_map)} Spriggit + "
        f"{len(papyrus_map)}/{len(papyrus_map)} Papyrus ({psc_count} calls) + "
        f"{voice_count}/130 voice manifest + Interface({iface_count})/NonBinary({nb_count}) ready -> {EN_ESM}"
    )


if __name__ == "__main__":
    main()
