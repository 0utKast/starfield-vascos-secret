"""
Extracts a complete, 100%-coverage ES source catalog from:
  1. build/el_secreto_de_vasco/spriggit_src/**/*.yaml (all TargetLanguage/Value fields)
  2. voice_src/voice_manifest.json (all spoken INFO lines + ElevenLabs metadata)
  3. papyrus_src/Scripts/Source/*.psc (all Debug.Notification calls)

Output:
  mods/el_secreto_de_vasco/localization/source_catalog_es.json
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path
from typing import Any

import yaml

sys.stdout.reconfigure(encoding="utf-8")

LOC_DIR = Path(__file__).resolve().parent
MOD_ROOT = LOC_DIR.parent
REPO_ROOT = MOD_ROOT.parent.parent
SPRIGGIT_SRC = REPO_ROOT / "build" / "el_secreto_de_vasco" / "spriggit_src"
VOICE_MANIFEST = MOD_ROOT / "voice_src" / "voice_manifest.json"
PSC_DIR = MOD_ROOT / "papyrus_src" / "Scripts" / "Source"
OUT_JSON = LOC_DIR / "source_catalog_es.json"


def _walk_localized_nodes(node: Any, path: str, out: list[dict[str, str]]) -> None:
    if isinstance(node, dict):
        if "TargetLanguage" in node and "Value" in node:
            val = node.get("Value")
            if isinstance(val, str) and val != "":
                out.append(
                    {
                        "yaml_path": path,
                        "target_language": str(node.get("TargetLanguage", "")),
                        "text": val,
                    }
                )
            return
        for k, v in node.items():
            sub_path = f"{path}.{k}" if path else str(k)
            _walk_localized_nodes(v, sub_path, out)
    elif isinstance(node, list):
        for idx, item in enumerate(node):
            _walk_localized_nodes(item, f"{path}[{idx}]", out)


def extract_spriggit_strings() -> list[dict[str, Any]]:
    if not SPRIGGIT_SRC.is_dir():
        raise FileNotFoundError(f"No existe {SPRIGGIT_SRC}. Ejecuta build_el_secreto_de_vasco.py primero.")

    records: list[dict[str, Any]] = []
    for ypath in sorted(SPRIGGIT_SRC.rglob("*.yaml")):
        rel = ypath.relative_to(SPRIGGIT_SRC).as_posix()
        data = yaml.safe_load(ypath.read_text(encoding="utf-8"))
        if not isinstance(data, dict):
            continue
        fields: list[dict[str, str]] = []
        _walk_localized_nodes(data, "", fields)
        if not fields:
            continue
        records.append(
            {
                "file": rel,
                "category": rel.split("/", 1)[0] if "/" in rel else "Header",
                "form_key": str(data.get("FormKey", "")),
                "editor_id": str(data.get("EditorID", "")),
                "fields": fields,
            }
        )
    return records


def extract_papyrus_notifications() -> list[dict[str, Any]]:
    items: list[dict[str, Any]] = []
    notif_re = re.compile(r"Debug\.Notification\((.+)\)\s*$")
    for psc in sorted(PSC_DIR.glob("*.psc")):
        for lineno, line in enumerate(psc.read_text(encoding="utf-8").splitlines(), 1):
            stripped = line.strip()
            if stripped.startswith(";"):
                continue
            m = notif_re.search(stripped)
            if m:
                items.append(
                    {
                        "file": psc.name,
                        "line": lineno,
                        "expression": m.group(1).strip(),
                    }
                )
    return items


def main() -> None:
    spriggit_records = extract_spriggit_strings()
    vm = json.loads(VOICE_MANIFEST.read_text(encoding="utf-8"))
    voice_lines = vm.get("lines", [])
    papyrus_notifs = extract_papyrus_notifications()

    by_category: dict[str, int] = {}
    total_spriggit_fields = 0
    for rec in spriggit_records:
        cat = rec["category"]
        by_category[cat] = by_category.get(cat, 0) + 1
        total_spriggit_fields += len(rec["fields"])

    total_voice_chars = sum(len(str(x.get("text", ""))) for x in voice_lines)
    by_voice_type: dict[str, int] = {}
    for x in voice_lines:
        vt = str(x.get("voice_type", "?"))
        by_voice_type[vt] = by_voice_type.get(vt, 0) + 1

    catalog = {
        "source_version": json.loads((MOD_ROOT / "mod.json").read_text(encoding="utf-8")).get("version"),
        "source_lang": "es",
        "stats": {
            "spriggit_records_with_text": len(spriggit_records),
            "spriggit_text_fields": total_spriggit_fields,
            "spriggit_by_category": by_category,
            "voice_lines": len(voice_lines),
            "voice_chars_es": total_voice_chars,
            "voice_by_type": by_voice_type,
            "papyrus_notifications": len(papyrus_notifs),
        },
        "spriggit_records": spriggit_records,
        "voice_lines": voice_lines,
        "papyrus_notifications": papyrus_notifs,
    }

    OUT_JSON.write_text(json.dumps(catalog, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"[CATALOG OK] {OUT_JSON}")
    print(json.dumps(catalog["stats"], indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
