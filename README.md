<p align="center">
  <img src="assets/logo.svg" alt="3D Shader & Breakdown Reels Logo" width="112" height="112" />
</p>

# 3D Shader & Breakdown Reels (`shader-breakdown-reels`)

Plugin & Agent Skill end-to-end untuk **Google Antigravity** (dan paket skill siap-upload untuk **Gemini AI**) dalam memproduksi video vertikal **9:16 (`1080×1920`, `30 fps`)** berbasis **Three.js WebGL2 + HyperFrames**.

## Dua Mode Produksi Utama

1. **Mode A — 11-Prompt 3D Realism Shader Breakdown (~48–55 detik)**
   - Satu objek 3D hero yang bertransformasi bertahap lewat 11 pass shader kumulatif (`Procedural Noise` → `Bump Mapping` → `Roughness Map` → `Ambient Occlusion` → `Directional Shadow` → `Subsurface Scattering` → `Planar Reflection` → `Fresnel Rim` → `Distance Fog` → `Emissive Bloom` → `ACES Tone Mapping` + volumetric god-rays).
   - Dilengkapi live `before | after` split-screen wipe, kartu HUD glassmorphic, typewriter `+ prompt` pill, anotasi SVG bergaya tulisan tangan (`Kalam`), montage cepat 11 nada naik, dan climax Rhodes/pad swell.
2. **Mode B — Hybrid 2D Mascot + 3D WebGL2 Object-Led Explainer Shorts (~29–35 detik)**
   - Pembuka & penutup 2D vektor (maskot/karakter + latar lingkungan detail) berpadu dengan scene inti **3D WebGL2 object-led** (diorama peta, server, satelit, perangkat, mekanisme dengan outline gelap & squash-and-stretch).
   - Mendukung **zero-gap seamless loop** (hard-cut audio + visual match-cut ke frame `00:00`) dan subtitle karaoke kata aktif kuning-lemon dengan pemisahan ejaan fonetik TTS (`ttsText`) vs ejaan baku layar (`text`).

## Instalasi

### 1. Google Antigravity Plugin (Disarankan)

Clone repo lalu pasang sebagai plugin Antigravity:

```bash
git clone https://github.com/rtbrnjn/shader-breakdown-reels.git
agy plugin install ./shader-breakdown-reels
```

Atau salin folder repo langsung ke `~/.gemini/config/plugins/shader-breakdown-reels/`.

### 2. Gemini AI Web (`gemini.google.com`)

Unduh paket **`shader-breakdown-reels-gemini-skill.zip`** dari halaman [Releases](https://github.com/rtbrnjn/shader-breakdown-reels/releases), lalu di `gemini.google.com` buka **Customize → Skills → Add skill → Upload skill** dan pilih file `.zip` tersebut.

## Prasyarat (Untuk Render Lokal Antigravity)

- Plugin **HyperFrames** terpasang di Antigravity.
- **Python 3.10+** dengan `numpy` (opsional `edge-tts` untuk fallback offline).
- **FFmpeg & FFprobe** tersedia di `PATH` (atau set `FFMPEG_PATH` / `FFPROBE_PATH`).
- Variabel lingkungan `GEMINI_API_KEY` untuk suara **Gemini `Puck`** (`gemini-3.8-flash-tts` dengan fallback otomatis ke `gemini-3.8-flash-lite-tts` + timestamp kata via `gemini-3.5-transcribe`).

## Struktur Repositori

```text
shader-breakdown-reels/
├── plugin.json
├── README.md
├── LICENSE
├── assets/
│   └── logo.svg
└── skills/
    └── shader-breakdown-reels/
        ├── SKILL.md
        ├── references/
        │   ├── visual-spec.md
        │   ├── eleven-shader-recipes.md
        │   ├── audio-pacing-spec.md
        │   └── hybrid-3d-diorama-spec.md
        └── scripts/
            ├── fetch_vendor_assets.py
            └── generate_breakdown_audio.py
```

## Lisensi

[MIT](LICENSE)
