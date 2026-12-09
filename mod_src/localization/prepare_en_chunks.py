"""
Splits source_catalog_es.json into 6 deterministic translation input chunks under
localization/en_chunks/:
  in_01_core_quests.json
  in_02_responses_a.json
  in_03_responses_b.json
  in_04_messages_a.json
  in_05_messages_b.json
  in_06_messages_c_papyrus.json
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

sys.stdout.reconfigure(encoding="utf-8")

LOC_DIR = Path(__file__).resolve().parent
CATALOG_PATH = LOC_DIR / "source_catalog_es.json"
CHUNKS_DIR = LOC_DIR / "en_chunks"


def main() -> None:
    cat = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
    CHUNKS_DIR.mkdir(parents=True, exist_ok=True)

    # Deduplicate globally while preserving stable category grouping
    seen_texts: dict[str, dict[str, Any]] = {}
    ordered_by_bucket: dict[str, list[dict[str, Any]]] = {
        "core_quests": [],
        "responses": [],
        "messages": [],
    }

    vm_by_fid = {}
    for vl in cat["voice_lines"]:
        fk = str(vl.get("info_formid", "")).upper().lstrip("0")
        vm_by_fid[fk] = vl.get("speaker", "")

    for rec in cat["spriggit_records"]:
        rcat = rec["category"]
        fpath = rec["file"]
        form_key = rec["form_key"]
        edid = rec["editor_id"]
        fid_short = form_key.split(":")[0].upper().lstrip("0")

        if rcat == "Quests" and "/Responses/" in fpath:
            bucket = "responses"
            speaker = vm_by_fid.get(fid_short, "Vasco/Player")
            ctx = f"{edid or form_key} | speaker={speaker}"
        elif rcat == "Messages":
            bucket = "messages"
            ctx = f"{edid or form_key}"
        else:
            bucket = "core_quests"
            ctx = f"{rcat}: {edid or form_key}"

        for f in rec["fields"]:
            txt = f["text"]
            ypath = f["yaml_path"]
            if txt not in seen_texts:
                entry = {
                    "es": txt,
                    "context": f"{ctx} ({ypath})",
                }
                seen_texts[txt] = entry
                ordered_by_bucket[bucket].append(entry)

    core_quests = ordered_by_bucket["core_quests"]
    responses = ordered_by_bucket["responses"]
    messages = ordered_by_bucket["messages"]

    # Unique Papyrus expressions
    seen_papyrus: set[str] = set()
    papyrus_items: list[dict[str, Any]] = []
    for idx, pn in enumerate(cat["papyrus_notifications"]):
        expr = pn["expression"]
        if expr not in seen_papyrus:
            seen_papyrus.add(expr)
            papyrus_items.append(
                {
                    "id": f"pap_{len(papyrus_items)+1:03d}",
                    "kind": "papyrus",
                    "es": expr,
                    "context": f"{pn['file']}:{pn['line']}",
                }
            )

    def _tag(items: list[dict[str, Any]], prefix: str) -> list[dict[str, Any]]:
        out = []
        for i, it in enumerate(items, 1):
            out.append(
                {
                    "id": f"{prefix}_{i:03d}",
                    "kind": "spriggit",
                    "es": it["es"],
                    "context": it["context"],
                }
            )
        return out

    mid_resp = (len(responses) + 1) // 2
    chunk1 = _tag(core_quests, "cq")
    chunk2 = _tag(responses[:mid_resp], "respA")
    chunk3 = _tag(responses[mid_resp:], "respB")
    chunk4 = _tag(messages[:140], "msgA")
    chunk5 = _tag(messages[140:280], "msgB")
    chunk6 = _tag(messages[280:], "msgC") + papyrus_items

    outputs = [
        ("in_01_core_quests.json", chunk1),
        ("in_02_responses_a.json", chunk2),
        ("in_03_responses_b.json", chunk3),
        ("in_04_messages_a.json", chunk4),
        ("in_05_messages_b.json", chunk5),
        ("in_06_messages_c_papyrus.json", chunk6),
    ]

    total_spr = 0
    total_pap = 0
    for fname, data in outputs:
        p = CHUNKS_DIR / fname
        p.write_text(json.dumps({"items": data}, indent=2, ensure_ascii=False), encoding="utf-8")
        spr_n = sum(1 for x in data if x["kind"] == "spriggit")
        pap_n = sum(1 for x in data if x["kind"] == "papyrus")
        total_spr += spr_n
        total_pap += pap_n
        print(f"  [CHUNK] {fname}: {spr_n} spriggit + {pap_n} papyrus = {len(data)} items")

    print(f"[OK] Total: {total_spr} unique spriggit strings, {total_pap} unique papyrus expressions")


if __name__ == "__main__":
    main()
