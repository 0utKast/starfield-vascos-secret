# -*- coding: utf-8 -*-
"""
generar_guia_flow_acto4_html.py — Consola Interactiva HTML ligera para Google Flow (Veo 3.1)
del Acto IV («Asedio en Narion y El Legado de Constelación — GRAN FINAL», S31..S40)
de «EL SECRETO DE VASCO / VASCO'S SECRET» (4K):
  corto_animado_vascos_secret/GUIA_PRODUCCION_FLOW_ACTO4.html

Usa miniaturas JPEG ligeras en 02_QA_SHEETS/thumbs_act4/ con lazy-loading,
CSS ligero sin gradientes pesados, lectura segura de localStorage, portapapeles
con fallback inmediato para file:/// y modo opcional de 1 escena por pantalla.
"""

from __future__ import annotations

import html
import json
import sys
from pathlib import Path

from PIL import Image

sys.stdout.reconfigure(encoding="utf-8")

PROJECT_DIR = Path(__file__).resolve().parent
STORYBOARD_PATH = PROJECT_DIR / "storyboard_corto_vasco_acto4.json"
OUT_HTML = PROJECT_DIR / "GUIA_PRODUCCION_FLOW_ACTO4.html"
THUMBS_DIR = PROJECT_DIR / "02_QA_SHEETS" / "thumbs_act4"


def _make_thumb(src_png: Path, dst_jpg: Path, max_w: int, max_h: int) -> Path:
    dst_jpg.parent.mkdir(parents=True, exist_ok=True)
    if dst_jpg.is_file() and dst_jpg.stat().st_mtime >= src_png.stat().st_mtime:
        return dst_jpg
    with Image.open(src_png) as im:
        im_rgb = im.convert("RGB")
        im_rgb.thumbnail((max_w, max_h), Image.Resampling.LANCZOS)
        im_rgb.save(dst_jpg, format="JPEG", quality=82, optimize=True)
    return dst_jpg


def main() -> None:
    sb = json.loads(STORYBOARD_PATH.read_text(encoding="utf-8"))
    shots = sb["shots"]
    chars = sb["characters"]
    summary = sb["summary"]

    dir_chars = str((PROJECT_DIR / "00_CHARACTER_INGREDIENTS").resolve())
    dir_kf = str((PROJECT_DIR / "01_KEYFRAMES_16x9").resolve())
    dir_out = str((PROJECT_DIR / "03_CLIPS_FLOW").resolve())

    char_cards: list[str] = []
    for ch in chars:
        rel_img = f"00_CHARACTER_INGREDIENTS/{ch['filename']}"
        src_img = PROJECT_DIR / rel_img
        abs_img = str(src_img.resolve())
        exists = src_img.is_file()
        if exists:
            thumb_name = f"{src_img.stem}_thumb.jpg"
            _make_thumb(src_img, THUMBS_DIR / thumb_name, 360, 360)
            rel_thumb = f"02_QA_SHEETS/thumbs_act4/{thumb_name}"
            img_tag = (
                f'<img src="{html.escape(rel_thumb)}" alt="{html.escape(ch["name"])}" '
                f'loading="lazy" decoding="async" width="360" height="360" />'
            )
        else:
            img_tag = '<div class="missing">Pendiente en 00_CHARACTER_INGREDIENTS</div>'

        char_cards.append(
            f"""
            <article class="char-card">
              <div class="char-thumb">{img_tag}</div>
              <div class="char-meta">
                <h4>{html.escape(ch['name'])}</h4>
                <div class="path-copy-row">
                  <code>{html.escape(rel_img)}</code>
                  <button type="button" class="mini-copy" data-copy="{html.escape(abs_img)}">Copiar ruta PNG</button>
                </div>
                <p>{html.escape(ch['desc'])}</p>
              </div>
            </article>
            """
        )

    nav_pills: list[str] = []
    shot_cards: list[str] = []
    for idx, sh in enumerate(shots):
        sid = sh["shot_id"]
        start_rel = f"01_KEYFRAMES_16x9/{sid}.png"
        src_kf = PROJECT_DIR / start_rel
        abs_kf = str(src_kf.resolve())
        has_start = src_kf.is_file()
        if has_start:
            thumb_name = f"{sid}_thumb.jpg"
            _make_thumb(src_kf, THUMBS_DIR / thumb_name, 640, 360)
            rel_thumb = f"02_QA_SHEETS/thumbs_act4/{thumb_name}"
            start_img = (
                f'<a href="{html.escape(start_rel)}" target="_blank" title="Abrir PNG completo 1920x1080">'
                f'<img src="{html.escape(rel_thumb)}" alt="{sid}" loading="lazy" decoding="async" width="640" height="360" />'
                f'</a>'
            )
        else:
            start_img = f'<div class="missing-16x9">Keyframe {sid}.png pendiente</div>'

        upload_list = [f'<code>{html.escape(start_rel)}</code>']
        for ing in sh["ingredients"]:
            upload_list.append(f'<code>00_CHARACTER_INGREDIENTS/{html.escape(ing)}</code>')

        narr_es = sh.get("narrator_cue_es", "")
        narr_en = sh.get("narrator_cue_en", "")
        narr_html = (
            f'<div class="narr-box">'
            f'<strong>&#127897;&#65039; Voz Narrador VASCO (Modelo A):</strong><br>'
            f'<span class="lang-tag">ES:</span> {html.escape(narr_es)}<br>'
            f'<span class="lang-tag">EN:</span> <em>{html.escape(narr_en)}</em>'
            f'</div>'
            if narr_es
            else ""
        )
        notes_html = (
            f'<div class="note-box">&#128161; {html.escape(sh["notes_es"])}</div>'
            if sh.get("notes_es")
            else ""
        )
        gp_html = (
            f'<div class="voices-row"><strong>&#127918; Inserción Gameplay 4K (Bandicam):</strong> '
            f'<code>{html.escape(sh["gameplay_cue_es"])}</code></div>'
            if sh.get("gameplay_cue_es")
            else ""
        )

        low_sid = sid.lower()
        clip_a = f"A4_{low_sid}a.mp4"
        clip_b = f"A4_{low_sid}b.mp4"
        has_a = (PROJECT_DIR / "03_CLIPS_FLOW" / clip_a).is_file()
        has_b = (PROJECT_DIR / "03_CLIPS_FLOW" / clip_b).is_file()

        nav_pills.append(
            f'<button type="button" class="nav-pill" data-target="{sid}" data-idx="{idx}">{sid}</button>'
        )

        shot_cards.append(
            f"""
            <article id="shot-{sid}" class="shot-card {'is-done' if (has_a and has_b) else ''}" data-shot="{sid}" data-idx="{idx}">
              <div class="shot-head">
                <div class="shot-title-grp">
                  <span class="badge id">{sid}</span>
                  <span class="badge">{html.escape(sh['act'])}</span>
                  <span class="badge quiet">AMBIENTE + NARRADOR VASCO OFF</span>
                  <h3>{html.escape(sh['title_es'])}</h3>
                </div>
                <div class="shot-meta-grp">
                  <span class="badge cyan">{html.escape(sh['flow_mode'])}</span>
                  <span class="badge amber">15s &middot; 2 tomas ({sh['credits']} cr.)</span>
                </div>
              </div>

              <div class="kf-grid">
                <div class="kf-col">
                  <div class="kf-bar">
                    <span class="kf-lbl">KEYFRAME 16:9 &rarr; <code>{html.escape(start_rel)}</code></span>
                    <button type="button" class="mini-copy" data-copy="{html.escape(abs_kf)}">Copiar ruta PNG</button>
                  </div>
                  {start_img}
                </div>
              </div>

              <div class="upload-row">
                <strong>&#128228; Subir a Google Flow:</strong> {' &nbsp;+&nbsp; '.join(upload_list)}
              </div>

              <div class="save-row">
                <strong>&#128190; Guardar descargas en <code>03_CLIPS_FLOW/</code>:</strong>
                <label class="done-chk"><input type="checkbox" class="chk-shot" data-shot="{sid}_a" {'checked data-disk="1"' if has_a else ''} /> <code>{clip_a}</code></label>
                <label class="done-chk"><input type="checkbox" class="chk-shot" data-shot="{sid}_b" {'checked data-disk="1"' if has_b else ''} /> <code>{clip_b}</code></label>
              </div>

              <div class="prompt-wrap">
                <div class="prompt-bar">
                  <span>Prompt exacto para Google Flow (Veo 3.1 &middot; 15s &middot; 2 versiones)</span>
                  <button type="button" class="copy-btn">&#128203; Copiar Prompt</button>
                </div>
                <pre class="prompt-txt">{html.escape(sh['prompt'])}</pre>
              </div>

              {narr_html}
              {notes_html}
              {gp_html}
            </article>
            """
        )

    doc = f"""<!DOCTYPE html>
<html lang="es">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Acto IV — Consola Google Flow | El Secreto de Vasco 4K (GRAN FINAL)</title>
  <style>
    :root {{
      --bg: #070c14;
      --panel: #0f1724;
      --border: #23334f;
      --text: #e6eef9;
      --muted: #93a7c3;
      --cyan: #28e3ff;
      --gold: #e5a93b;
      --green: #22c55e;
      --crimson: #c83e37;
    }}
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    body {{
      font-family: "Segoe UI", system-ui, -apple-system, sans-serif;
      background: var(--bg);
      color: var(--text);
      line-height: 1.5;
      padding: 20px 18px 64px;
    }}
    .container {{ max-width: 1180px; margin: 0 auto; }}
    header {{
      background: #0d1523;
      border: 1px solid var(--border);
      border-left: 5px solid var(--gold);
      border-radius: 12px;
      padding: 20px 24px;
      margin-bottom: 18px;
    }}
    h1 {{ font-size: 24px; color: #f8fafc; margin-bottom: 8px; }}
    .sub {{ color: var(--muted); font-size: 14px; margin-bottom: 14px; }}
    .kpis {{ display: flex; flex-wrap: wrap; gap: 10px; }}
    .kpi {{
      padding: 5px 12px; border-radius: 999px; font-size: 12.5px; font-weight: 700;
      background: rgba(40, 227, 255, 0.12); border: 1px solid rgba(40, 227, 255, 0.36); color: #7ceeff;
    }}
    .kpi.amber {{ background: rgba(229, 169, 59, 0.14); border-color: rgba(229, 169, 59, 0.44); color: #fde047; }}
    .kpi.green {{ background: rgba(34, 197, 94, 0.12); border-color: rgba(34, 197, 94, 0.44); color: #86efac; }}

    .quick-nav {{
      position: sticky; top: 8px; z-index: 20;
      display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 10px;
      background: #0b121e; border: 1px solid var(--border); border-radius: 10px;
      padding: 10px 14px; margin-bottom: 18px;
    }}
    .nav-pills {{ display: flex; flex-wrap: wrap; gap: 6px; }}
    .nav-pill {{
      padding: 5px 10px; border-radius: 7px; border: 1px solid #263957;
      background: #101b2d; color: #cbd5e1; font-size: 12px; font-weight: 700; cursor: pointer;
    }}
    .nav-pill.is-done {{ border-color: rgba(34, 197, 94, 0.6); color: #86efac; background: #0f2419; }}
    .nav-pill.active {{ border-color: var(--cyan); background: rgba(40, 227, 255, 0.2); color: #ffffff; }}
    .mode-controls {{ display: flex; align-items: center; gap: 8px; flex-wrap: wrap; }}
    .mode-btn {{
      padding: 6px 12px; border-radius: 7px; border: 1px solid rgba(229, 169, 59, 0.5);
      background: rgba(229, 169, 59, 0.14); color: #fde047; font-size: 12px; font-weight: 700; cursor: pointer;
    }}
    .mode-btn.is-single {{ border-color: rgba(40, 227, 255, 0.6); background: rgba(40, 227, 255, 0.16); color: #7ceeff; }}

    .dirs-box {{
      background: var(--panel); border: 1px solid var(--border); border-radius: 12px;
      padding: 16px 18px; margin-bottom: 20px;
    }}
    .dirs-box h2 {{ margin: 0 0 10px; font-size: 16px; color: var(--gold); }}
    .dir-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(320px, 1fr)); gap: 10px; }}
    .dir-item {{
      background: #080d16; border: 1px solid #1e2d48; border-radius: 9px; padding: 10px 12px;
      display: flex; flex-direction: column; gap: 6px;
    }}
    .dir-label {{ font-size: 12px; font-weight: 700; color: #93c5fd; }}
    .dir-row {{ display: flex; align-items: center; justify-content: space-between; gap: 8px; }}
    .dir-row code {{ font-size: 11.5px; color: var(--cyan); word-break: break-all; }}
    .mini-copy {{
      padding: 4px 10px; border-radius: 6px; border: 1px solid rgba(40, 227, 255, 0.45);
      background: rgba(40, 227, 255, 0.14); color: #7ceeff; font-size: 11.5px; font-weight: 700;
      cursor: pointer; white-space: nowrap;
    }}
    .mini-copy.copied {{ background: rgba(34, 197, 94, 0.25); border-color: var(--green); color: #bbf7d0; }}

    h2 {{ font-size: 18px; color: #f8fafc; margin: 20px 0 12px; }}
    .chars-grid {{
      display: grid; grid-template-columns: repeat(auto-fit, minmax(320px, 1fr)); gap: 14px; margin-bottom: 22px;
    }}
    .char-card {{
      background: var(--panel); border: 1px solid var(--border); border-radius: 12px; overflow: hidden;
    }}
    .char-thumb {{ height: 220px; background: #06090f; border-bottom: 1px solid var(--border); }}
    .char-thumb img {{ width: 100%; height: 100%; object-fit: cover; object-position: top center; display: block; }}
    .char-meta {{ padding: 12px 14px; }}
    .char-meta h4 {{ font-size: 15px; margin-bottom: 6px; color: #f8fafc; }}
    .path-copy-row {{ display: flex; align-items: center; justify-content: space-between; gap: 8px; margin-bottom: 7px; }}
    .path-copy-row code {{ font-size: 11.5px; color: var(--cyan); word-break: break-all; }}
    .char-meta p {{ font-size: 12.5px; color: var(--muted); }}

    .shots-col {{ display: flex; flex-direction: column; gap: 16px; }}
    .shot-card {{
      background: var(--panel); border: 1px solid var(--border); border-radius: 12px; padding: 16px 18px;
      content-visibility: auto;
      contain-intrinsic-size: 1px 560px;
    }}
    .shot-card.is-done {{ border-color: rgba(34, 197, 94, 0.65); background: #0e1e18; }}
    .shot-card.is-hidden {{ display: none; }}
    .shot-head {{
      display: flex; justify-content: space-between; align-items: flex-start; flex-wrap: wrap; gap: 10px; margin-bottom: 12px;
    }}
    .shot-title-grp {{ display: flex; align-items: center; gap: 8px; flex-wrap: wrap; }}
    .shot-title-grp h3 {{ font-size: 16.5px; color: #f8fafc; }}
    .shot-meta-grp {{ display: flex; align-items: center; gap: 8px; flex-wrap: wrap; }}
    .badge {{
      padding: 3px 9px; border-radius: 999px; font-size: 11.5px; font-weight: 700;
      background: #162236; border: 1px solid var(--border); color: var(--text);
    }}
    .badge.id {{ background: var(--gold); border-color: #fde047; color: #09101d; }}
    .badge.cyan {{ background: rgba(40, 227, 255, 0.16); border-color: rgba(40, 227, 255, 0.45); color: #7ceeff; }}
    .badge.amber {{ background: rgba(245, 184, 65, 0.14); border-color: rgba(245, 184, 65, 0.45); color: #fde047; }}
    .badge.quiet {{ background: rgba(148, 163, 184, 0.14); border-color: rgba(148, 163, 184, 0.36); color: #cbd5e1; }}

    .kf-grid {{ display: grid; grid-template-columns: 1fr; gap: 12px; margin-bottom: 12px; }}
    .kf-col {{ background: #070b11; border: 1px solid #1d2b44; border-radius: 10px; overflow: hidden; }}
    .kf-bar {{
      display: flex; align-items: center; justify-content: space-between; gap: 8px; flex-wrap: wrap;
      padding: 6px 10px; border-bottom: 1px solid #1d2b44; background: #0a101b;
    }}
    .kf-col img {{ width: 100%; max-width: 640px; height: auto; aspect-ratio: 16 / 9; object-fit: cover; display: block; margin: 0 auto; }}
    .kf-lbl {{ font-size: 11.5px; font-family: Consolas, monospace; color: var(--cyan); }}

    .upload-row, .save-row, .voices-row {{ font-size: 13px; color: var(--muted); margin-bottom: 9px; }}
    .save-row {{ display: flex; align-items: center; gap: 14px; flex-wrap: wrap; }}
    .done-chk {{ font-size: 12.5px; color: #e2e8f0; display: inline-flex; align-items: center; gap: 6px; cursor: pointer; }}
    code {{ color: #7ceeff; background: #09101d; padding: 2px 6px; border-radius: 5px; font-family: Consolas, monospace; }}

    .prompt-wrap {{ background: #070c14; border: 1px solid #223552; border-radius: 10px; margin-bottom: 10px; overflow: hidden; }}
    .prompt-bar {{
      display: flex; justify-content: space-between; align-items: center; padding: 7px 12px;
      background: #0d1624; border-bottom: 1px solid #223552; font-size: 12px; font-weight: 700; color: #93c5fd;
    }}
    .copy-btn {{
      padding: 5px 12px; border-radius: 7px; border: 1px solid rgba(40, 227, 255, 0.5);
      background: rgba(40, 227, 255, 0.16); color: #7ceeff; font-weight: 700; font-size: 12px; cursor: pointer;
    }}
    .copy-btn.copied {{ background: rgba(34, 197, 94, 0.25); border-color: var(--green); color: #bbf7d0; }}
    .prompt-txt {{
      padding: 12px 14px; font-family: "Segoe UI", system-ui, sans-serif; font-size: 13.5px;
      color: #e2e8f0; white-space: pre-wrap; word-break: break-word; line-height: 1.5;
    }}
    .narr-box {{
      background: rgba(229, 169, 59, 0.10); border-left: 3px solid var(--gold);
      padding: 9px 13px; font-size: 12.5px; color: #fef08a; margin-bottom: 8px; border-radius: 6px;
    }}
    .lang-tag {{ font-weight: 700; color: var(--gold); }}
    .note-box {{
      background: rgba(40, 227, 255, 0.08); border-left: 3px solid var(--cyan);
      padding: 8px 12px; font-size: 12.5px; color: #bae6fd; margin-bottom: 8px; border-radius: 6px;
    }}
    .missing, .missing-16x9 {{ padding: 42px 16px; text-align: center; color: #94a3b8; font-size: 13px; background: #0a101a; }}
  </style>
</head>
<body>
  <div class="container">
    <header>
      <h1>&#127775; Consola Google Flow — Acto IV (GRAN FINAL): «Asedio en Narion y El Legado» (4K)</h1>
      <p class="sub">
        Clímax defensivo ante la Flota Carmesí y epílogo de Constelación en estilo <strong>Planetes &times; NASA-punk cel-shading</strong>.
        Todas las <strong>10 escenas finales (<code>S31</code>&ndash;<code>S40</code>)</strong> utilizan exclusivamente
        <strong><code>Ingredients to Video</code></strong> con keyframe único (cero transiciones Start&rarr;End).
        Las vistas previas usan miniaturas JPEG ligeras; usa <em>Copiar ruta PNG</em> para subir los PNG 1920&times;1080 originales en Google Flow.
      </p>
      <div class="kpis">
        <span class="kpi">{summary['total_characters']} Fichas Canónicas Activas</span>
        <span class="kpi">{summary['total_shots']} Escenas Acto IV Finale (S31&ndash;S40)</span>
        <span class="kpi amber">{summary['total_flow_takes']} Tomas (2 por plano &middot; {summary['total_credits']} cr.)</span>
        <span class="kpi green">Duración base animación Acto IV: ~{summary['target_edit_sec']} s</span>
        <span class="kpi" id="doneCounter">Progreso: 0 / {summary['total_flow_takes']} tomas guardadas</span>
      </div>
    </header>

    <nav class="quick-nav" aria-label="Navegación rápida de escenas">
      <div class="nav-pills">
        {"".join(nav_pills)}
      </div>
      <div class="mode-controls">
        <button type="button" class="mode-btn" id="toggleViewMode">Modo 1 escena</button>
      </div>
    </nav>

    <section class="dirs-box">
      <h2>&#128193; Directorios exactos de trabajo (Windows)</h2>
      <div class="dir-grid">
        <div class="dir-item">
          <div class="dir-label">1. Fichas Canónicas (1024&times;1024 · subir como Ingredients)</div>
          <div class="dir-row">
            <code>{html.escape(dir_chars)}</code>
            <button type="button" class="mini-copy" data-copy="{html.escape(dir_chars)}">Copiar ruta</button>
          </div>
        </div>
        <div class="dir-item">
          <div class="dir-label">2. Keyframes 16:9 Únicos S31..S40 (1920&times;1080 PNG)</div>
          <div class="dir-row">
            <code>{html.escape(dir_kf)}</code>
            <button type="button" class="mini-copy" data-copy="{html.escape(dir_kf)}">Copiar ruta</button>
          </div>
        </div>
        <div class="dir-item">
          <div class="dir-label">3. Carpeta destino de tus MP4 (A4_s31a.mp4 .. A4_s40b.mp4)</div>
          <div class="dir-row">
            <code>{html.escape(dir_out)}</code>
            <button type="button" class="mini-copy" data-copy="{html.escape(dir_out)}">Copiar ruta</button>
          </div>
        </div>
      </div>
    </section>

    <h2>1. Fichas Canónicas Activas en el Acto IV (<code>00_CHARACTER_INGREDIENTS/</code>)</h2>
    <section class="chars-grid">
      {"".join(char_cards)}
    </section>

    <h2>2. Diez Escenas para Google Flow — Acto IV Finale (<code>S31</code> &ndash; <code>S40</code>)</h2>
    <section class="shots-col">
      {"".join(shot_cards)}
    </section>
  </div>

  <script>
    const totalTakes = {summary['total_flow_takes']};
    const STORAGE_KEY = "vasco_flow_act4_done_v1";
    let saved = {{}};
    try {{
      saved = JSON.parse(localStorage.getItem(STORAGE_KEY) || "{{}}") || {{}};
    }} catch (_) {{
      saved = {{}};
    }}

    function saveState() {{
      try {{
        localStorage.setItem(STORAGE_KEY, JSON.stringify(saved));
      }} catch (_) {{}}
    }}

    async function copyTextSafe(txt) {{
      if (!txt) return false;
      try {{
        if (navigator.clipboard && window.isSecureContext) {{
          await navigator.clipboard.writeText(txt);
          return true;
        }}
      }} catch (_) {{}}
      try {{
        const ta = document.createElement("textarea");
        ta.value = txt;
        ta.setAttribute("readonly", "");
        ta.style.position = "fixed";
        ta.style.top = "-9999px";
        ta.style.left = "-9999px";
        document.body.appendChild(ta);
        ta.select();
        const ok = document.execCommand("copy");
        document.body.removeChild(ta);
        return Boolean(ok);
      }} catch (_) {{
        return false;
      }}
    }}

    let singleMode = false;
    let activeIdx = 0;

    function applyViewMode() {{
      const cards = [...document.querySelectorAll(".shot-card")];
      const pills = [...document.querySelectorAll(".nav-pill")];
      const btn = document.getElementById("toggleViewMode");
      cards.forEach((card, i) => {{
        card.classList.toggle("is-hidden", singleMode && i !== activeIdx);
      }});
      pills.forEach((pill, i) => {{
        pill.classList.toggle("active", singleMode && i === activeIdx);
      }});
      btn.classList.toggle("is-single", singleMode);
      btn.textContent = singleMode ? "Ver todas" : "Modo 1 escena";
    }}

    function updateProgress() {{
      const chks = [...document.querySelectorAll(".chk-shot")];
      let done = 0;
      for (const c of chks) {{
        if (c.checked) done++;
      }}
      document.getElementById("doneCounter").textContent = `Progreso: ${{done}} / ${{totalTakes}} tomas guardadas`;
      for (const card of document.querySelectorAll(".shot-card")) {{
        const cbs = [...card.querySelectorAll(".chk-shot")];
        const allDone = cbs.length > 0 && cbs.every((x) => x.checked);
        card.classList.toggle("is-done", allDone);
        const pill = document.querySelector(`.nav-pill[data-target="${{card.dataset.shot}}"]`);
        if (pill) pill.classList.toggle("is-done", allDone);
      }}
    }}

    document.querySelectorAll(".chk-shot").forEach((chk) => {{
      const id = chk.dataset.shot;
      if (chk.dataset.disk === "1") {{
        saved[id] = true;
      }} else {{
        chk.checked = Boolean(saved[id]);
      }}
      chk.addEventListener("change", () => {{
        saved[id] = chk.checked;
        saveState();
        updateProgress();
      }});
    }});
    updateProgress();

    document.getElementById("toggleViewMode").addEventListener("click", () => {{
      singleMode = !singleMode;
      applyViewMode();
    }});

    document.querySelectorAll(".nav-pill").forEach((pill) => {{
      pill.addEventListener("click", () => {{
        activeIdx = Number(pill.dataset.idx || 0);
        if (singleMode) {{
          applyViewMode();
          window.scrollTo({{ top: 0, behavior: "smooth" }});
        }} else {{
          const el = document.getElementById("shot-" + pill.dataset.target);
          if (el) el.scrollIntoView({{ behavior: "smooth", block: "start" }});
        }}
      }});
    }});

    function flashBtn(btn, ok) {{
      const orig = btn.dataset.origText || btn.textContent;
      btn.dataset.origText = orig;
      btn.classList.add("copied");
      btn.textContent = ok ? "Copiado" : "Error";
      setTimeout(() => {{
        btn.classList.remove("copied");
        btn.textContent = orig;
      }}, 1400);
    }}

    document.querySelectorAll("[data-copy]").forEach((btn) => {{
      btn.addEventListener("click", async () => {{
        const ok = await copyTextSafe(btn.getAttribute("data-copy") || "");
        flashBtn(btn, ok);
      }});
    }});

    document.querySelectorAll(".copy-btn").forEach((btn) => {{
      btn.addEventListener("click", async () => {{
        const pre = btn.closest(".prompt-wrap")?.querySelector(".prompt-txt");
        const ok = await copyTextSafe(pre ? pre.textContent : "");
        flashBtn(btn, ok);
      }});
    }});
  </script>
</body>
</html>
"""
    OUT_HTML.write_text(doc, encoding="utf-8")
    print(f"[OK] Guia interactiva Acto IV -> {OUT_HTML} ({OUT_HTML.stat().st_size / 1024:.1f} KB)")


if __name__ == "__main__":
    main()
