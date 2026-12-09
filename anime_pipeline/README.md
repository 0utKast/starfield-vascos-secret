# Companion 4K UHD Animated Short Film & Shorts Pipeline (`anime_pipeline/`)

Complete production scripts, four-act bilingual storyboards, chapter timings, metadata, and QA contact sheets for the **12-Minute 4K UHD (`3840×2160`) Animated Short Film** and **3 Vertical 4K YouTube Shorts (`2160×3840`)** adapting *Vasco's Secret / El Secreto de Vasco*.

- **Central Hub:** [https://videotutoriales.com/](https://videotutoriales.com/)
- **Watch Full 4K Short Film (English, `12:01`):** [YouTube 4K](https://youtu.be/ILAREshz_t0) · [La Central 4K Room](https://0utkast.github.io/shorts/#watch/vascos-secret/en)
- **Ver Corto Animado Completo 4K (Español, `12:01`):** [YouTube 4K](https://youtu.be/xG0sz-8B3Vg) · [Sala 4K de La Central](https://0utkast.github.io/shorts/#watch/vascos-secret/es)
- **Official 4K Mod Trailer (English):** [YouTube 4K](https://youtu.be/xjc0WCQw45U)

## Visual QA Sheets (`previews/`)

| 4K Full Animated Short QA (EN) | 3 Vertical 4K YouTube Shorts QA (EN) |
| :---: | :---: |
| ![4K Animated Short EN QA](previews/qa_corto_completo_en_4k.jpg) | ![4K YouTube Shorts EN QA](previews/qa_shorts_vasco_en_4k.jpg) |

## Pipeline Structure

- `storyboard_corto_vasco_acto1..4.py` / `.json`: Bilingual scene breakdowns, narration, camera directions & SFX cues across all 4 acts (`S01`–`S40`).
- `generar_keyframes_vasco_acto1..4_16x9.py` & `generar_guia_flow_acto1..4_html.py`: 16:9 keyframe extraction and production guides for Google Flow animation.
- `generar_audio_vasco_acto1..4.py`: Original bilingual ElevenLabs voice tracks + ambient telemetry synthesis.
- `montar_acto1..4_vasco_4k.py` & `montar_corto_completo_vasco_4k.py`: Act-by-act 4K NVENC assembly and seamless 4-chapter master concatenation (`721s`).
- `generar_shorts_vasco_en_4k.py`: Native 9:16 4K vertical Shorts builder (`2160×3840`).
- [`metadata/`](metadata/): YouTube descriptions, titles, tags, and chapter markers (`FFMETADATA1`).
