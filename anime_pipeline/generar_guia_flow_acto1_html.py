# -*- coding: utf-8 -*-
"""
generar_guia_flow_acto1_html.py — Consola Interactiva HTML de Producción para Google Flow (Veo 3.1)
del Acto I de «EL SECRETO DE VASCO / VASCO'S SECRET» (4K):
  corto_animado_vascos_secret/GUIA_PRODUCCION_FLOW_ACTO1.html

Incluye botones de copia rápida de rutas en Windows, las 6 fichas canónicas 1024x1024,
los 15 keyframes 16:9 (1920x1080), prompts copiables con 1 clic, cue de narración
bilingüe de Vasco (ES/EN), referencia de inserción gameplay 4K de Bandicam y
control interactivo por checkboxes de las 20 tomas (S01a.mp4 .. S10b.mp4).
"""

from __future__ import annotations

import html
import json
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")

PROJECT_DIR = Path(__file__).resolve().parent
STORYBOARD_PATH = PROJECT_DIR / "storyboard_corto_vasco_acto1.json"
OUT_HTML = PROJECT_DIR / "GUIA_PRODUCCION_FLOW_ACTO1.html"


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
        abs_img = str((PROJECT_DIR / rel_img).resolve())
        exists = (PROJECT_DIR / rel_img).is_file()
        img_tag = (
            f'<img src="{rel_img}" alt="{html.escape(ch["name"])}" />'
            if exists
            else '<div class="missing">Pendiente de render GPU</div>'
        )
        char_cards.append(
            f"""
            <article class="char-card">
              <div class="char-thumb">{img_tag}</div>
              <div class="char-meta">
                <h4>{html.escape(ch['name'])}</h4>
                <div class="path-copy-row">
                  <code>{html.escape(rel_img)}</code>
                  <button type="button" class="mini-copy" data-copy="{html.escape(abs_img)}">Copiar ruta</button>
                </div>
                <p>{html.escape(ch['desc'])}</p>
              </div>
            </article>
            """
        )

    shot_cards: list[str] = []
    for sh in shots:
        sid = sh["shot_id"]
        start_rel = f"01_KEYFRAMES_16x9/{sid}.png"
        end_rel = f"01_KEYFRAMES_16x9/{sid}_end.png" if sh.get("end_source") else ""
        has_start = (PROJECT_DIR / start_rel).is_file()
        has_end = bool(end_rel and (PROJECT_DIR / end_rel).is_file())

        start_img = (
            f'<img src="{start_rel}" alt="{sid}" />'
            if has_start
            else f'<div class="missing-16x9">Keyframe {sid}.png pendiente</div>'
        )
        end_block = ""
        if sh.get("end_source"):
            end_img = (
                f'<img src="{end_rel}" alt="{sid} end" />'
                if has_end
                else f'<div class="missing-16x9">End Frame {sid}_end.png pendiente</div>'
            )
            end_block = (
                f'<div class="kf-col">'
                f'<span class="kf-lbl">END FRAME &rarr; {html.escape(end_rel)}</span>'
                f'{end_img}'
                f'</div>'
            )

        upload_list = [f'<code>{html.escape(start_rel)}</code>']
        if sh.get("end_source"):
            upload_list.append(f'<code>{html.escape(end_rel)}</code> (End Frame)')
        for ing in sh["ingredients"]:
            upload_list.append(f'<code>00_CHARACTER_INGREDIENTS/{html.escape(ing)}</code>')

        mode_cls = "pink" if sh["flow_mode"] == "Frames to Video" else "cyan"
        lip_badge = (
            '<span class="badge lip">LIP-SYNC HABLADO</span>'
            if sh.get("lip_sync")
            else '<span class="badge quiet">AMBIENTE + NARRADOR VASCO OFF</span>'
        )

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
        clip_a = f"A1_{low_sid}a.mp4"
        clip_b = f"A1_{low_sid}b.mp4"
        has_a = (PROJECT_DIR / "03_CLIPS_FLOW" / clip_a).is_file() or (
            sid == "S01" and (PROJECT_DIR / "03_CLIPS_FLOW" / "Robot_and_pilot_in_lodge_d5cb27fe.mp4").is_file()
        )
        has_b = (PROJECT_DIR / "03_CLIPS_FLOW" / clip_b).is_file()

        shot_cards.append(
            f"""
            <article class="shot-card {'is-done' if (has_a and has_b) else ''}" data-shot="{sid}">
              <div class="shot-head">
                <div class="shot-title-grp">
                  <span class="badge id">{sid}</span>
                  <span class="badge">{html.escape(sh['act'])}</span>
                  {lip_badge}
                  <h3>{html.escape(sh['title_es'])}</h3>
                </div>
                <div class="shot-meta-grp">
                  <span class="badge {mode_cls}">{html.escape(sh['flow_mode'])}</span>
                  <span class="badge amber">15s &middot; 2 tomas ({sh['credits']} cr.)</span>
                </div>
              </div>

              <div class="kf-grid {'two-col' if sh.get('end_source') else ''}">
                <div class="kf-col">
                  <span class="kf-lbl">{'START FRAME &rarr; ' if sh.get('end_source') else 'KEYFRAME 16:9 &rarr; '}{html.escape(start_rel)}</span>
                  {start_img}
                </div>
                {end_block}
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
                  <button type="button" class="copy-btn" data-copy="{html.escape(sh['prompt'])}">&#128203; Copiar Prompt</button>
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
  <title>Acto I — Consola Google Flow | El Secreto de Vasco 4K</title>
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
      --pink: #f43f5e;
    }}
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    body {{
      font-family: "Segoe UI", system-ui, -apple-system, sans-serif;
      background: radial-gradient(circle at top right, #16233b 0%, var(--bg) 58%);
      color: var(--text);
      line-height: 1.5;
      padding: 24px 18px 64px;
    }}
    .container {{ max-width: 1260px; margin: 0 auto; }}
    header {{
      background: linear-gradient(135deg, rgba(16, 28, 46, 0.97), rgba(8, 13, 22, 0.97));
      border: 1px solid var(--border);
      border-left: 5px solid var(--gold);
      border-radius: 14px;
      padding: 22px 26px;
      margin-bottom: 20px;
    }}
    h1 {{ font-size: 26px; color: #f8fafc; margin-bottom: 8px; }}
    .sub {{ color: var(--muted); font-size: 14.5px; margin-bottom: 14px; }}
    .kpis {{ display: flex; flex-wrap: wrap; gap: 10px; }}
    .kpi {{
      padding: 6px 12px; border-radius: 999px; font-size: 12.5px; font-weight: 700;
      background: rgba(40, 227, 255, 0.12); border: 1px solid rgba(40, 227, 255, 0.36); color: #7ceeff;
    }}
    .kpi.amber {{ background: rgba(229, 169, 59, 0.14); border-color: rgba(229, 169, 59, 0.44); color: #fde047; }}
    .kpi.green {{ background: rgba(34, 197, 94, 0.12); border-color: rgba(34, 197, 94, 0.44); color: #86efac; }}

    .dirs-box {{
      background: var(--panel); border: 1px solid var(--border); border-radius: 14px;
      padding: 18px 20px; margin-bottom: 24px;
    }}
    .dirs-box h2 {{ margin: 0 0 10px; font-size: 17px; color: var(--gold); }}
    .dir-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(340px, 1fr)); gap: 10px; }}
    .dir-item {{
      background: #080d16; border: 1px solid #1e2d48; border-radius: 10px; padding: 11px 13px;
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

    h2 {{ font-size: 19px; color: #f8fafc; margin: 24px 0 12px; }}
    .chars-grid {{
      display: grid; grid-template-columns: repeat(auto-fit, minmax(330px, 1fr)); gap: 14px; margin-bottom: 24px;
    }}
    .char-card {{
      background: var(--panel); border: 1px solid var(--border); border-radius: 12px; overflow: hidden;
    }}
    .char-thumb {{ height: 270px; background: #06090f; border-bottom: 1px solid var(--border); }}
    .char-thumb img {{ width: 100%; height: 100%; object-fit: cover; object-position: top center; display: block; }}
    .char-meta {{ padding: 12px 14px; }}
    .char-meta h4 {{ font-size: 15px; margin-bottom: 6px; color: #f8fafc; }}
    .path-copy-row {{ display: flex; align-items: center; justify-content: space-between; gap: 8px; margin-bottom: 7px; }}
    .path-copy-row code {{ font-size: 11.5px; color: var(--cyan); word-break: break-all; }}
    .char-meta p {{ font-size: 12.5px; color: var(--muted); }}

    .shots-col {{ display: flex; flex-direction: column; gap: 18px; }}
    .shot-card {{
      background: var(--panel); border: 1px solid var(--border); border-radius: 14px; padding: 18px 20px;
    }}
    .shot-card.is-done {{ border-color: rgba(34, 197, 94, 0.65); background: rgba(14, 30, 24, 0.88); }}
    .shot-head {{
      display: flex; justify-content: space-between; align-items: flex-start; flex-wrap: wrap; gap: 10px; margin-bottom: 12px;
    }}
    .shot-title-grp {{ display: flex; align-items: center; gap: 8px; flex-wrap: wrap; }}
    .shot-title-grp h3 {{ font-size: 17px; color: #f8fafc; }}
    .shot-meta-grp {{ display: flex; align-items: center; gap: 8px; flex-wrap: wrap; }}
    .badge {{
      padding: 3px 9px; border-radius: 999px; font-size: 11.5px; font-weight: 700;
      background: #162236; border: 1px solid var(--border); color: var(--text);
    }}
    .badge.id {{ background: var(--gold); border-color: #fde047; color: #09101d; }}
    .badge.cyan {{ background: rgba(40, 227, 255, 0.16); border-color: rgba(40, 227, 255, 0.45); color: #7ceeff; }}
    .badge.pink {{ background: rgba(244, 63, 94, 0.16); border-color: rgba(244, 63, 94, 0.48); color: #fda4af; }}
    .badge.amber {{ background: rgba(245, 184, 65, 0.14); border-color: rgba(245, 184, 65, 0.45); color: #fde047; }}
    .badge.lip {{ background: rgba(34, 197, 94, 0.14); border-color: rgba(34, 197, 94, 0.45); color: #86efac; }}
    .badge.quiet {{ background: rgba(148, 163, 184, 0.14); border-color: rgba(148, 163, 184, 0.36); color: #cbd5e1; }}

    .kf-grid {{ display: grid; grid-template-columns: 1fr; gap: 12px; margin-bottom: 12px; }}
    .kf-grid.two-col {{ grid-template-columns: repeat(auto-fit, minmax(340px, 1fr)); }}
    .kf-col {{ background: #070b11; border: 1px solid #1d2b44; border-radius: 10px; overflow: hidden; }}
    .kf-col img {{ width: 100%; max-height: 410px; object-fit: cover; display: block; }}
    .kf-lbl {{ display: block; padding: 6px 10px; font-size: 11.5px; font-family: Consolas, monospace; color: var(--cyan); border-bottom: 1px solid #1d2b44; }}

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
      <h1>&#128640; Consola Google Flow — Acto I: «El Secreto de Vasco» (4K)</h1>
      <p class="sub">
        Estilo visual unificado <strong>Anime Espacial Hard-Sci-Fi (Planetes &times; NASA-punk cel-shading)</strong>.
        Todas las <strong>10 escenas (<code>S01</code>&ndash;<code>S10</code>)</strong> usan ahora exclusivamente <strong><code>Ingredients to Video</code></strong> con keyframe único (cero cambios bruscos Start&rarr;End; si en montaje hace falta ampliar duración se usará la función <em>Extend</em> de Flow).
        Genera <strong>2 versiones (<code>a</code> y <code>b</code>)</strong> en Google Flow (Veo 3.1, 16:9, 15s),
        guárdalas en <code>03_CLIPS_FLOW/</code> y avísame al completar las <strong>{summary['total_flow_takes']} tomas</strong> para auditarlas y ensamblar el montaje híbrido 4K (animación + narración de Vasco + gameplay Bandicam).
      </p>
      <div class="kpis">
        <span class="kpi">{summary['total_characters']} Fichas Canónicas</span>
        <span class="kpi">{summary['total_shots']} Escenas Acto I (S01&ndash;S10)</span>
        <span class="kpi amber">{summary['total_flow_takes']} Tomas (2 por plano &middot; {summary['total_credits']} cr.)</span>
        <span class="kpi green">Duración animación Acto I: ~{summary['target_edit_sec']} s</span>
        <span class="kpi" id="doneCounter">Progreso: 0 / {summary['total_flow_takes']} tomas guardadas</span>
      </div>
    </header>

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
          <div class="dir-label">2. Keyframes 16:9 Únicos S01..S10 (1920&times;1080)</div>
          <div class="dir-row">
            <code>{html.escape(dir_kf)}</code>
            <button type="button" class="mini-copy" data-copy="{html.escape(dir_kf)}">Copiar ruta</button>
          </div>
        </div>
        <div class="dir-item">
          <div class="dir-label">3. Carpeta destino de tus MP4 (A1_s01a.mp4 .. A1_s10b.mp4)</div>
          <div class="dir-row">
            <code>{html.escape(dir_out)}</code>
            <button type="button" class="mini-copy" data-copy="{html.escape(dir_out)}">Copiar ruta</button>
          </div>
        </div>
      </div>
    </section>

    <h2>1. Banco Canónico de Personajes y Naves — Toda la Serie (<code>00_CHARACTER_INGREDIENTS/</code>)</h2>
    <section class="chars-grid">
      {"".join(char_cards)}
    </section>

    <h2>2. Diez Primeras Escenas para Google Flow — Acto I (<code>S01</code> &ndash; <code>S10</code>)</h2>
    <section class="shots-col">
      {"".join(shot_cards)}
    </section>
  </div>

  <script>
    const totalTakes = {summary['total_flow_takes']};
    const STORAGE_KEY = "vascos_secret_acto1_v1";
    const saved = JSON.parse(localStorage.getItem(STORAGE_KEY) || "{{}}");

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
        localStorage.setItem(STORAGE_KEY, JSON.stringify(saved));
        updateProgress();
      }});
    }});
    updateProgress();

    document.querySelectorAll("[data-copy]").forEach((btn) => {{
      btn.addEventListener("click", async () => {{
        const txt = btn.getAttribute("data-copy");
        await navigator.clipboard.writeText(txt);
        const orig = btn.textContent;
        btn.classList.add("copied");
        btn.textContent = "Copiado";
        setTimeout(() => {{
          btn.classList.remove("copied");
          btn.textContent = orig;
        }}, 1400);
      }});
    }});
  </script>
</body>
</html>
"""
    OUT_HTML.write_text(doc, encoding="utf-8")
    print(f"[OK] Guia interactiva Acto I -> {OUT_HTML} ({OUT_HTML.stat().st_size / 1024:.1f} KB)")


if __name__ == "__main__":
    main()
