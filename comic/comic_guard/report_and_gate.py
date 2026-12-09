# -*- coding: utf-8 -*-
"""
report_and_gate.py
==================
Generates:
  - consistency_report.json
  - 00_CHARACTER_SHEETS/qa_character_bible.jpg
  - qa_audit_<char_state>.jpg (with traffic-light scores)
  - qa_consistency_report.html (interactive local dashboard with SVG curves)
And enforces a hard pre-publication gate blocking PDF/CBZ compilation
whenever any panel remains RED (or AMBER in strict mode).
"""

from __future__ import annotations

import argparse
import html
import json
import math
import os
import sys
from pathlib import Path
from typing import Any

from PIL import Image, ImageDraw, ImageFont

from .character_bible_schema import CharacterState

STATUS_COLORS_RGB = {
    "GREEN": (56, 217, 137),
    "AMBER": (245, 184, 65),
    "RED": (240, 82, 82),
}


def _load_fonts() -> tuple[Any, Any]:
    try:
        return (
            ImageFont.truetype(r"C:\Windows\Fonts\bahnschrift.ttf", 20),
            ImageFont.truetype(r"C:\Windows\Fonts\consolab.ttf", 14),
        )
    except Exception:
        d = ImageFont.load_default()
        return d, d


def _fit_box(im: Image.Image, w: int, h: int, bg_rgb: tuple[int, int, int] = (14, 18, 26)) -> Image.Image:
    sc = min(w / im.width, h / im.height)
    nw, nh = max(1, int(im.width * sc)), max(1, int(im.height * sc))
    res = im.resize((nw, nh), Image.Resampling.LANCZOS)
    bg = Image.new("RGB", (w, h), bg_rgb)
    bg.paste(res, ((w - nw) // 2, (h - nh) // 2))
    return bg


def build_character_bible_sheet(char_bible: dict[str, CharacterState], sheets_dir: Path) -> Path:
    """Side-by-side QA contact sheet: Raw 4K Reference vs Locked Canonical Sheet."""
    font_lg, font_sm = _load_fonts()
    tile, cols, hdr_h = 512, 2, 56
    items = [cs for cs in char_bible.values() if cs.raw_ref_path and cs.sheet_path]
    rows = max(1, len(items))
    grid = Image.new("RGB", (cols * tile, rows * (tile + hdr_h)), (10, 14, 22))
    draw = ImageDraw.Draw(grid)

    for r, cs in enumerate(items):
        y0 = r * (tile + hdr_h)
        draw.rectangle([0, y0, cols * tile, y0 + hdr_h], fill=(17, 25, 38))
        draw.text((16, y0 + 8), f"{cs.display_name.upper()}  [{cs.full_key}]", fill=(229, 169, 59), font=font_lg)
        draw.text((16, y0 + 34), "RAW 4K CROP   vs   CANONICAL LOCKED SHEET (1024x1024)", fill=(40, 227, 255), font=font_sm)
        with Image.open(cs.raw_ref_path) as rim:
            grid.paste(rim.convert("RGB").resize((tile, tile), Image.Resampling.LANCZOS), (0, y0 + hdr_h))
        with Image.open(cs.sheet_path) as sim:
            grid.paste(sim.convert("RGB").resize((tile, tile), Image.Resampling.LANCZOS), (tile, y0 + hdr_h))

    out_path = sheets_dir / "qa_character_bible.jpg"
    grid.save(out_path, format="JPEG", quality=92)
    return out_path


def build_character_audit_grids(
    report: dict[str, Any],
    char_bible: dict[str, CharacterState],
    out_dir: Path,
) -> dict[str, Path]:
    """Build per-character visual continuity contact sheets stamped with Gate status."""
    font_lg, font_sm = _load_fonts()
    saved: dict[str, Path] = {}

    for key, cs in char_bible.items():
        matching = [p for p in report["panels"] if key in p.get("characters", [])]
        if not matching:
            continue

        tiles: list[dict[str, Any]] = []
        if cs.sheet_path and Path(cs.sheet_path).is_file():
            tiles.append({
                "label": f"CANONICAL: {key}",
                "sub": "Locked Sheet",
                "path": Path(cs.sheet_path),
                "badge_col": (40, 227, 255),
            })

        for p in matching:
            st = p["final_status"]
            l2 = p["final_layer2"]
            l3 = p.get("final_layer3") or {}
            dc = l2.get("dino_canon")
            dc_s = f"{dc:.2f}" if dc is not None else "--"
            sub = f"{st} {p['best_score']} | D={dc_s} V={l3.get('vlm_avg', '--')} att={p['best_attempt']}"
            tiles.append({
                "label": p["panel_id"],
                "sub": sub,
                "path": Path(p["panel_path"]),
                "badge_col": STATUS_COLORS_RGB.get(st, (200, 200, 200)),
            })

        cols, tw, th, hdr_h = min(4, len(tiles)), 420, 420, 52
        rows = math.ceil(len(tiles) / cols)
        grid = Image.new("RGB", (cols * tw, hdr_h + rows * th), (12, 16, 24))
        draw = ImageDraw.Draw(grid)
        draw.rectangle([0, 0, cols * tw, hdr_h], fill=(18, 26, 40))
        draw.text(
            (16, 14),
            f"COMICGUARD CONTINUITY AUDIT — {cs.display_name.upper()} ({key}) [{len(matching)} panels]",
            fill=(229, 169, 59),
            font=font_lg,
        )

        for i, item in enumerate(tiles):
            r, c = divmod(i, cols)
            x0, y0 = c * tw, hdr_h + r * th
            with Image.open(item["path"]) as im:
                grid.paste(_fit_box(im.convert("RGB"), tw - 10, th - 58), (x0 + 5, y0 + 50))
            draw.rectangle([x0 + 5, y0 + 5, x0 + tw - 6, y0 + 48], fill=(18, 24, 34))
            draw.rectangle([x0 + 5, y0 + 5, x0 + 13, y0 + 48], fill=item["badge_col"])
            draw.text((x0 + 20, y0 + 8), item["label"][:32], fill=(242, 239, 232), font=font_sm)
            draw.text((x0 + 20, y0 + 27), item["sub"][:44], fill=item["badge_col"], font=font_sm)

        out_p = out_dir / f"qa_audit_{cs.file_slug}.jpg"
        grid.save(out_p, format="JPEG", quality=92)
        saved[key] = out_p
    return saved


def _rel(target: str | Path | None, base_dir: Path) -> str:
    if not target:
        return ""
    return Path(os.path.relpath(str(target), str(base_dir))).as_posix()


def _build_html_dashboard(
    report: dict[str, Any],
    char_bible: dict[str, CharacterState],
    out_dir: Path,
) -> Path:
    s = report["summary"]
    rows_html: list[str] = []
    for p in report["panels"]:
        st = p["final_status"]
        l2 = p["final_layer2"]
        l3 = p.get("final_layer3") or {}
        chars = p.get("characters", [])
        primary = char_bible.get(chars[0]) if chars else None
        sheet_rel = _rel(primary.sheet_path, out_dir) if (primary and primary.sheet_path) else ""
        raw_rel = _rel(p.get("raw_crop_path"), out_dir)
        pan_rel = _rel(p.get("panel_path"), out_dir)
        tri_rel = _rel(p.get("final_triptych_path"), out_dir)

        defects = l3.get("defects", [])
        defects_html = "".join(f"<span class='chip defect'>{html.escape(d)}</span>" for d in defects) or "<span class='chip ok'>No defects</span>"
        att_trail = " → ".join(
            f"Att {a['attempt']} ({a['status']} {a['composite_score']})" for a in p.get("attempts", [])
        )
        dc = f"{l2['dino_canon']:.3f}" if l2.get("dino_canon") is not None else "--"

        canon_img = f"<img src='{html.escape(sheet_rel)}' alt='canon'/>" if sheet_rel else "<div class='na'>N/A</div>"
        tri_link = f"<a href='{html.escape(tri_rel)}' target='_blank'>View Triptych</a>" if tri_rel else ""

        rows_html.append(
            f"<tr data-status='{st}' data-chars='{html.escape(','.join(chars))}'>"
            f"<td><b>{html.escape(p['panel_id'])}</b><br><small>{html.escape(p['label'])}</small><br>"
            f"<span class='badge {st.lower()}'>{st} · {p['best_score']}</span><br>"
            f"<small class='muted'>{html.escape(', '.join(chars) or 'ENV')}</small></td>"
            f"<td class='thumbs'><div class='tpair'>{canon_img}<img src='{html.escape(raw_rel)}' alt='raw'/>"
            f"<img src='{html.escape(pan_rel)}' alt='panel'/></div><div class='tlink'>{tri_link}</div></td>"
            f"<td class='mono'>DINO_c: <b>{dc}</b><br>DINO_r: <b>{l2['dino_raw']:.3f}</b><br>"
            f"SSIM: {l2['ssim']:.3f}<br>Color: {l2['color_corr']:.3f}<br>Canny: {l2['canny_iou']:.3f}</td>"
            f"<td class='mono'>Avg: <b>{l3.get('vlm_avg', '--')}</b>/10<br>"
            f"ID:{l3.get('identity','-')}/10 Col:{l3.get('wardrobe_color','-')}/10<br>"
            f"Anat:{l3.get('anatomy_geometry','-')}/10 HUD:{l3.get('clean_no_hud','-')}/10<br>"
            f"Style:{l3.get('comic_style','-')}/10<br><small>{html.escape(l3.get('summary',''))}</small></td>"
            f"<td>{defects_html}<div class='trail'>{html.escape(att_trail)}</div></td>"
            f"</tr>"
        )

    char_cards = []
    for key, cs in char_bible.items():
        st = report["by_character"].get(key)
        if not st:
            continue
        char_cards.append(
            f"<div class='ccard' style='border-top:3px solid {cs.accent_hex}'>"
            f"<div class='ctitle'>{html.escape(cs.display_name)} <small>({html.escape(key)})</small></div>"
            f"<div class='cstats'>Panels: <b>{st['count']}</b> | Avg Score: <b>{st['avg_score']}</b> | "
            f"Min DINO_c: <b>{st['min_dino_canon']}</b> | Min VLM: <b>{st['min_vlm']}</b></div></div>"
        )

    html_doc = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"/>
<title>ComicGuard Consistency Report</title>
<style>
  body {{ background:#0b111b; color:#eef2f7; font-family:Segoe UI,system-ui,sans-serif; margin:0; padding:24px; }}
  h1 {{ margin:0 0 6px; color:#e5a93b; letter-spacing:.03em; }}
  .sub {{ color:#9fb2c7; margin-bottom:20px; font-size:14px; }}
  .kpis {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(150px,1fr)); gap:12px; margin-bottom:20px; }}
  .kpi {{ background:#131d2d; border:1px solid #24334a; border-radius:8px; padding:12px 14px; }}
  .kpi .v {{ font-size:24px; font-weight:700; margin-top:4px; }}
  .cgrid {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(270px,1fr)); gap:12px; margin-bottom:20px; }}
  .ccard {{ background:#131d2d; border:1px solid #24334a; border-radius:8px; padding:12px 14px; }}
  .ctitle {{ font-weight:700; margin-bottom:6px; }}
  .cstats {{ font-size:13px; color:#b7c7d9; }}
  .filters {{ margin-bottom:14px; display:flex; gap:8px; flex-wrap:wrap; }}
  button {{ background:#182438; color:#dce6f2; border:1px solid #304564; border-radius:6px; padding:6px 12px; cursor:pointer; }}
  button.active {{ border-color:#28e3ff; color:#28e3ff; }}
  table {{ width:100%; border-collapse:collapse; background:#101826; border-radius:8px; overflow:hidden; }}
  th, td {{ border-bottom:1px solid #1e2c40; padding:10px; vertical-align:top; text-align:left; font-size:13px; }}
  th {{ background:#162234; color:#9cc4e4; font-size:12px; text-transform:uppercase; }}
  .thumbs .tpair {{ display:flex; gap:6px; align-items:center; }}
  .thumbs img {{ height:105px; width:auto; border-radius:4px; border:1px solid #2c3e58; }}
  .na {{ width:80px; height:105px; display:flex; align-items:center; justify-content:center; background:#182334; color:#6d8098; border-radius:4px; }}
  .tlink {{ margin-top:4px; font-size:11px; }}
  a {{ color:#28e3ff; }}
  .badge {{ display:inline-block; padding:2px 8px; border-radius:4px; font-weight:700; font-size:12px; margin:4px 0; }}
  .badge.green {{ background:#143d2c; color:#38d989; }}
  .badge.amber {{ background:#423113; color:#f5b841; }}
  .badge.red {{ background:#44181c; color:#f05252; }}
  .chip {{ display:inline-block; font-size:11px; padding:2px 6px; border-radius:4px; margin:2px 4px 2px 0; }}
  .chip.ok {{ background:#143d2c; color:#38d989; }}
  .chip.defect {{ background:#3b1a1f; color:#ff9090; }}
  .trail {{ margin-top:6px; font-size:11px; color:#96abc2; }}
  .mono {{ font-family:Consolas,monospace; font-size:12px; line-height:1.45; }}
  .muted {{ color:#89a0b8; }}
</style></head><body>
<h1>ComicGuard v1 — Character Consistency &amp; Quality Report</h1>
<div class="sub">SDXL + ControlNet Canny + Graphic Novel LoRA + IP-Adapter Plus SDXL | Sensors: DINOv2-base + OpenCV | VLM Judge: {html.escape(report.get('vlm_model','gemma3:12b'))} | Runtime: {report.get('elapsed_sec',0)}s</div>
<div class="kpis">
  <div class="kpi"><div>Panels</div><div class="v">{s['total']}</div></div>
  <div class="kpi"><div>GREEN</div><div class="v" style="color:#38d989">{s['green']}</div></div>
  <div class="kpi"><div>AMBER</div><div class="v" style="color:#f5b841">{s['amber']}</div></div>
  <div class="kpi"><div>RED (Blocked)</div><div class="v" style="color:#f05252">{s['red']}</div></div>
  <div class="kpi"><div>Avg Score</div><div class="v">{s['avg_score']}</div></div>
  <div class="kpi"><div>Avg DINO_canon</div><div class="v">{s['avg_dino_canon']}</div></div>
  <div class="kpi"><div>Avg VLM</div><div class="v">{s['avg_vlm']}/10</div></div>
  <div class="kpi"><div>Auto Retries</div><div class="v">{s['retries_used']}</div></div>
</div>
<div class="cgrid">{''.join(char_cards)}</div>
<div class="filters">
  <button class="active" onclick="filt('ALL', this)">All ({s['total']})</button>
  <button onclick="filt('GREEN', this)">GREEN ({s['green']})</button>
  <button onclick="filt('AMBER', this)">AMBER ({s['amber']})</button>
  <button onclick="filt('RED', this)">RED ({s['red']})</button>
</div>
<table><thead><tr>
  <th>Panel</th><th>Canon Sheet | Raw 4K | Stylized</th><th>Layer 2 (DINOv2 / OpenCV)</th><th>Layer 3 VLM Judge</th><th>Defects &amp; Retry Ladder</th>
</tr></thead><tbody>{''.join(rows_html)}</tbody></table>
<script>
function filt(st, btn) {{
  document.querySelectorAll('.filters button').forEach(b => b.classList.remove('active'));
  btn.classList.add('active');
  document.querySelectorAll('tbody tr').forEach(tr => {{
    tr.style.display = (st === 'ALL' || tr.dataset.status === st) ? '' : 'none';
  }});
}}
</script></body></html>"""
    out_html = out_dir / "qa_consistency_report.html"
    out_html.write_text(html_doc, encoding="utf-8")
    return out_html


def generate_consistency_outputs(
    run_result: dict[str, Any],
    char_bible: dict[str, CharacterState],
    out_dir: Path,
) -> dict[str, Any]:
    """Summarize telemetry, emit JSON/HTML/Audit Grids, and return output paths."""
    panels = run_result["panels"]
    green = sum(1 for p in panels if p["final_status"] == "GREEN")
    amber = sum(1 for p in panels if p["final_status"] == "AMBER")
    red = sum(1 for p in panels if p["final_status"] == "RED")
    retries_used = sum(max(0, len(p["attempts"]) - 1) for p in panels)

    dino_c_vals = [p["final_layer2"]["dino_canon"] for p in panels if p["final_layer2"].get("dino_canon") is not None]
    vlm_vals = [p["final_layer3"]["vlm_avg"] for p in panels if p.get("final_layer3") and not p["final_layer3"].get("error")]

    by_char: dict[str, Any] = {}
    for key in char_bible:
        cp = [p for p in panels if key in p.get("characters", [])]
        if not cp:
            continue
        dc = [p["final_layer2"]["dino_canon"] for p in cp if p["final_layer2"].get("dino_canon") is not None]
        vl = [p["final_layer3"]["vlm_avg"] for p in cp if p.get("final_layer3")]
        by_char[key] = {
            "count": len(cp),
            "avg_score": round(sum(p["best_score"] for p in cp) / len(cp), 1),
            "min_dino_canon": round(min(dc), 3) if dc else None,
            "min_vlm": round(min(vl), 2) if vl else None,
            "green": sum(1 for p in cp if p["final_status"] == "GREEN"),
            "amber": sum(1 for p in cp if p["final_status"] == "AMBER"),
            "red": sum(1 for p in cp if p["final_status"] == "RED"),
        }

    report = {
        **run_result,
        "summary": {
            "total": len(panels),
            "green": green,
            "amber": amber,
            "red": red,
            "retries_used": retries_used,
            "avg_score": round(sum(p["best_score"] for p in panels) / max(1, len(panels)), 1),
            "avg_dino_canon": round(sum(dino_c_vals) / max(1, len(dino_c_vals)), 3) if dino_c_vals else None,
            "avg_vlm": round(sum(vlm_vals) / max(1, len(vlm_vals)), 2) if vlm_vals else None,
        },
        "by_character": by_char,
        "character_bible": {k: v.to_summary_dict() for k, v in char_bible.items()},
    }

    report_json = out_dir / "consistency_report.json"
    report_json.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")

    bible_jpg = build_character_bible_sheet(char_bible, out_dir / "00_CHARACTER_SHEETS")
    audit_grids = build_character_audit_grids(report, char_bible, out_dir)
    report_html = _build_html_dashboard(report, char_bible, out_dir)

    return {
        "report": report,
        "report_json": report_json,
        "report_html": report_html,
        "bible_jpg": bible_jpg,
        "audit_grids": audit_grids,
    }


def enforce_publication_gate(report_json_path: Path, allow_amber: bool = True) -> bool:
    """Hard gate: returns True ONLY if zero RED panels exist (and zero AMBER if strict)."""
    data = json.loads(Path(report_json_path).read_text(encoding="utf-8"))
    s = data["summary"]
    blocked = [
        p for p in data["panels"]
        if p["final_status"] == "RED" or (not allow_amber and p["final_status"] == "AMBER")
    ]
    if blocked:
        print(f"\n[GATE BLOCKED] {len(blocked)} panel(s) failed ComicGuard publication gate:")
        for b in blocked:
            l3 = b.get("final_layer3") or {}
            print(
                f"  - {b['panel_id']} ({b['final_status']} score={b['best_score']}): "
                f"L2={b['final_layer2']['fails']} | VLM defects={l3.get('defects')}"
            )
        return False
    print(
        f"\n[GATE PASSED] {s['total']} panels verified "
        f"(GREEN={s['green']}, AMBER={s['amber']}, RED={s['red']}, avg_score={s['avg_score']}). "
        "Cleared for PDF/CBZ assembly."
    )
    return True


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("report_json", type=Path)
    ap.add_argument("--strict", action="store_true", help="Also block AMBER panels")
    args = ap.parse_args()
    ok = enforce_publication_gate(args.report_json, allow_amber=not args.strict)
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
