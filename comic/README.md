# Companion Graphic Novel — *Vasco's Secret / El Secreto de Vasco* (36 Pages)

This directory contains the complete **36-page full-color companion Graphic Novel** (*Novela Gráfica*) adapting Barrett & Walter Stroud's encrypted **Pioneer Protocol** from **The Lodge (`MQ101`)** and **Jemison Node Alpha** through **Kurtz & Zamka**, **Pioneer Academy I & II**, the **Galileo III Corvette**, **Andraphon's Helium-3 corridor**, and the **Crimson Fleet night raid**, available free in **English & Spanish** (`Online Reader`, `PDF`, and `CBZ`).

- **Central Hub:** [https://videotutoriales.com/](https://videotutoriales.com/)

## All Editions & Formats (`v1.0.0`)

| Language / Idioma | Format | Size | Access / Download |
| :--- | :---: | :---: | :--- |
| **English** | **Online Reader** | Instant Web | [Read Online on 0utKast Comics (EN)](https://0utkast.github.io/comics/#read/vascos-secret/en/1) |
| **English** | **PDF** | `36.6 MB` | [View / Download in Repo (`Vascos_Secret_Full_Comic_EN.pdf`)](Vascos_Secret_Full_Comic_EN.pdf) · [Direct Release Download](https://github.com/0utKast/starfield-vascos-secret/releases/download/v1.0.0/Vascos_Secret_Full_Comic_EN.pdf) |
| **English** | **CBZ** | `111.7 MB` | [Direct Release Download (`Vascos_Secret_Full_Comic_EN.cbz`)](https://github.com/0utKast/starfield-vascos-secret/releases/download/v1.0.0/Vascos_Secret_Full_Comic_EN.cbz) *(hosted in Release `v1.0.0` due to GitHub's 100 MB Git file limit)* |
| **Español** | **Online Reader** | Instant Web | [Leer Online en 0utKast Comics (ES)](https://0utkast.github.io/comics/#read/vascos-secret/es/1) |
| **Español** | **PDF** | `36.7 MB` | [Ver / Descargar en Repo (`El_Secreto_de_Vasco_Comic_Completo_ES.pdf`)](El_Secreto_de_Vasco_Comic_Completo_ES.pdf) · [Descarga Directa Release](https://github.com/0utKast/starfield-vascos-secret/releases/download/v1.0.0/El_Secreto_de_Vasco_Comic_Completo_ES.pdf) |
| **Español** | **CBZ** | `111.5 MB` | [Descarga Directa Release (`El_Secreto_de_Vasco_Comic_Completo_ES.cbz`)](https://github.com/0utKast/starfield-vascos-secret/releases/download/v1.0.0/El_Secreto_de_Vasco_Comic_Completo_ES.cbz) *(alojado en Release `v1.0.0` por el límite de 100 MB en Git)* |

## Sample Pages (`previews/`)

| English Contact Sheets | Español Hojas de Muestra |
| :---: | :---: |
| ![EN Pages 01-12](previews/qa_en_p01_12.jpg) | ![ES Páginas 01-12](previews/qa_es_p01_12.jpg) |
| ![EN Pages 13-24](previews/qa_en_p13_24.jpg) | ![ES Páginas 13-24](previews/qa_es_p13_24.jpg) |
| ![EN Pages 25-36](previews/qa_en_p25_36.jpg) | ![ES Páginas 25-36](previews/qa_es_p25_36.jpg) |

## Reproducible Pipeline (`pipeline/` & `comic_guard/`)

All Python scripts, storyboards, and ComicGuard v1 visual consistency verification modules are open-source and included here:
- [`pipeline/storyboard_vascos_secret.json`](pipeline/storyboard_vascos_secret.json) & [`pipeline/GUION_Y_STORYBOARD_VASCOS_SECRET.md`](pipeline/GUION_Y_STORYBOARD_VASCOS_SECRET.md) — Complete bilingual 36-page script and panel layout
- [`pipeline/character_bible_vascos_secret.py`](pipeline/character_bible_vascos_secret.py) — Canonical visual Bible for Vasco, Constellation Captain, Gideon Aker & Galileo III
- [`pipeline/render_full_comic_guarded.py`](pipeline/render_full_comic_guarded.py) & [`comic_guard/`](comic_guard/) — Guarded SDXL + ControlNet + IP-Adapter + DINOv2 stylization pipeline
- [`pipeline/compile_comic_es_en.py`](pipeline/compile_comic_es_en.py) — Dual-language HTML/Playwright composer + `PDF` & `CBZ` exporter
