---
name: shader-breakdown-reels
description: >-
  End-to-end production workflow for 9:16 vertical 3D WebGL2 explainer reels
  using Three.js inside HyperFrames with Indonesian Gemini Puck VO, procedural
  SFX/synth music, glassmorphic HUD cards, animated SVG annotations, and
  deterministic GPU rendering. Covers both (A) "before/after 11 prompt" 3D
  realism shader breakdown reels and (B) hybrid 2D animated mascot + 3D
  object-led diorama YouTube Shorts / Reels with zero-gap seamless loops.
---

# 3D Shader Breakdown & Hybrid 3D Explainer Reels Workflow

Builds self-contained, frame-accurate 9:16 (`1080x1920`, `30fps`) vertical explainer videos powered by **Three.js WebGL2 inside HyperFrames**:

- **Mode A — 11-Prompt 3D Realism Shader Breakdown (~48–55s):** A single 3D hero model transforms step-by-step from flat clay into golden-hour photorealism via 11 cumulative toggleable WebGL2 shader passes, live `before | after` split wipes, glassmorphic prompt cards, and hand-drawn callout annotations.
- **Mode B — Hybrid 2D Mascot + 3D WebGL2 Object-Led Explainer Shorts (~29–35s):** Animated 2D vector mascot bookends paired with stylized, dark-outlined 3D WebGL2 object-led middle scenes (dioramas of maps, servers, satellites, gadgets, mechanisms), lemon-yellow karaoke subtitles, and optional **zero-gap seamless loop** endings.

Read the matching companion references before authoring:
- [visual-spec.md](./references/visual-spec.md) — `1080x1920` typography pairing, glassmorphic card tokens, 11-segment progress bar, typewriter prompt pills, hand-drawn SVG circles/arrows, split-wipe bar, and HyperFrames safe-zone compliance.
- [eleven-shader-recipes.md](./references/eleven-shader-recipes.md) — WebGL2 / Three.js implementation of all 11 toggleable realism passes (`Procedural Noise` through `ACES Tone Mapping` + volumetric god-rays), dual-pass split-wipe compositor, planar reflection, HDR bloom, and deterministic `hf-seek` architecture.
- [audio-pacing-spec.md](./references/audio-pacing-spec.md) — 16-beat narrative pacing, conversational Indonesian VO script pattern, SFX taxonomy, ascending montage chimes, and climax chord swell mixing.
- [hybrid-3d-diorama-spec.md](./references/hybrid-3d-diorama-spec.md) — Mode B architecture: hybrid 2D mascot + 3D WebGL2 object-led dioramas, dark ink outlines, `tl.time()` sub-composition seek sync, `<hf-audio-group>` FX/automation JSON schema, phonetic `ttsText` vs baku subtitle separation, and zero-gap seamless loops.

> **Portable Plugin Script Root:** Helper scripts live in `scripts/` inside this skill directory (when installed as an Antigravity plugin: `~/.gemini/config/plugins/shader-breakdown-reels/skills/shader-breakdown-reels/scripts/`).

---

## Step 1: Choose Mode & Plan Beat Script (`scripts.json`)

- **If Mode A (11-Prompt Shader Breakdown, ~48–55s):**
  1. Pick one unmistakable 3D hero subject grounded in a rich physical environment (e.g., Vespa scooter in a courtyard, espresso machine on a rain-lit counter, classic camera on a studio desk, sneaker on wet asphalt).
  2. Structure **16 tight Indonesian beats** in `scripts.json`:
     - **Beat 1 (Hook Split-Screen, ~3.4s):** Live `before | after` split-screen slider wipes across the hero.
     - **Beat 2 (Bad-Prompt Rejection, ~3.8s):** Prompt input types `"bikin realistis"`, slashed by a red strikethrough.
     - **Beats 3–13 (11 Cumulative Effects, ~2.2–3.8s each):** `01 Procedural Noise` → `02 Bump Mapping` → `03 Roughness Map` → `04 Ambient Occlusion` (pattern-break zoom: `"Eh, kok ngambang?"` → toggle AO → `"nah, baru nempel."`) → `05 Directional Shadow` → `06 Subsurface Scattering` → `07 Planar Reflection` → `08 Fresnel Rim` → `09 Distance Fog` → `10 Emissive Bloom` → `11 ACES Tone Mapping`.
     - **Beat 14 (Reset & Rapid Stack Montage, ~4.8s):** Flash → all 11 OFF → rapid ~0.25s cumulative toggle `01 -> 11` with ascending 11-note chimes.
     - **Beat 15 (Hero Orbit Payoff, ~4.5s):** HUD clears; slow low-angle orbit + golden sunbeams + climax Rhodes/pad swell.
     - **Beat 16 (Summary & Save CTA, ~3.2s):** Two-column checklist (`01..11`) + `"Simpan dulu"` glass pill.
- **If Mode B (Hybrid 2D Mascot + 3D Object-Led Shorts, ~29–35s):**
  1. Inspect any user-uploaded character reference via `read_file` (`MediaResolution: "high"`) and lock proportions/details verbatim.
  2. Split script into 2D character bookend scenes (hook + calm/loop resolution) and pure object-led 3D WebGL2 explanation scenes (zero characters).
  3. Put phonetic pronunciation hints in `"ttsText"` (e.g., `"draiver"`, `"hape"`, `"ji-pi-es"`) while preserving exact baku spelling in `"text"` (`"driver"`, `"HP"`, `"GPS"`).

---

## Step 2: Scaffold Project & Bundle Offline Vendor Assets

Create the project directory, then fetch offline Three.js + `Kalam` fonts so `hyperframes check` and renders make **zero runtime network fetches**:

```bash
python "<skill-dir>/scripts/fetch_vendor_assets.py" --project "<project-dir>"
```

Populates `assets/lib/three.module.min.js`, `assets/fonts/Kalam-Regular.woff2`, and `assets/fonts/Kalam-Bold.woff2`.

---

## Step 3: Synthesize Indonesian VO, Procedural SFX & Music

Run `generate_breakdown_audio.py` with `scripts.json` (uses Gemini `Puck` via `gemini-3.8-flash-tts` with automatic daily-quota switch to `gemini-3.8-flash-lite-tts` + `gemini-3.5-transcribe` word timestamps, falling back to `edge-tts` if `GEMINI_API_KEY` is absent):

```bash
python "<skill-dir>/scripts/generate_breakdown_audio.py" \
  --project "<project-dir>" \
  --scripts-json "<project-dir>/scripts.json"
```

- For tight duration budgets (`29–32s`) or zero-gap looping Shorts, pass `--atempo 1.035 --seamless-loop`.
- Always audition synthesized VO files before final render to verify pronunciation and zero-gap loop flow.

---

## Step 4: Build the Modular HyperFrames + Three.js Composition

Follow [visual-spec.md](./references/visual-spec.md), [eleven-shader-recipes.md](./references/eleven-shader-recipes.md), and (for Mode B) [hybrid-3d-diorama-spec.md](./references/hybrid-3d-diorama-spec.md):

1. **Root `index.html` (`1080x1920`, `30fps`):**
   - Include `<script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>`.
   - Match `data-duration` exactly to `assets/audio/vo_timeline.json` `totalDuration`.
   - Use `<hf-audio-group id="..." data-fx-chain='{"version":1,"nodes":[...]}'>` and `<audio data-audio-group="..." data-automation='{"version":1,"lanes":[{"target":"volume","points":[...]}]}'>`.
2. **Deterministic Seek Invariants:**
   - Never use `requestAnimationFrame`, `Date.now()`, or unseeded `Math.random()`.
   - In root-spanning single scenes, drive `renderAt(t)` from `hf-seek`.
   - In sequential sub-compositions (`scene1..sceneN`), ALWAYS read **`tl.time()`** inside `window.addEventListener("hf-seek", () => renderAt(tl.time()))` (never raw `e.detail.time`, which is global root time).
   - Await font load + WebGL shader compilation inside `window.__hf.buildReady` so Frame 0 never renders blank.
3. Write `SPEC.md` recording exact camera presets, shader uniforms / 3D geometry specs, palette tokens, and beat timing table.

---

## Step 5: Local QA & Visual Review

Run from `<project-dir>` (with FFmpeg on `PATH`):

1. Full static + visual check:
   ```bash
   hyperframes check --json --snapshots --samples 15
   ```
   Confirm `0` errors across `runtime`, `layout`, `contrast`, `craft`, and `audio`.
2. Inspect beat & seam contact sheets (`hyperframes snapshot --review`) and fix any 3D occlusion, bloom blow-out, reflection flip, or caption overlap.
3. Write `REVIEW.md` recording check metrics and verified visual diffs.

---

## Step 6: Delivery Render (Hardware WebGL2 Local vs Cloud Linux)

> **WebGL2 Performance Note:** Headless Linux Chrome without X11/Vulkan falls back to **SwiftShader CPU** for WebGL2 Three.js rasterization (40+ min at full `1080x1920 30fps`). On desktop machines with hardware WebGL2 (`browserGpuMode -> hardware`), local rendering with `--low-memory-mode` completes a `31s` hybrid 2D+3D reel in **~2 minutes** and a `53s` full-3D 11-shader reel in **~4.5 minutes**.

- **Option A — Local Hardware WebGL2 Render:**
  ```bash
  hyperframes render . \
    --quality delivery --fps 30 --low-memory-mode \
    --output "<output-dir>/output_<slug>.mp4"
  ```
- **Option B — Headless Linux / Cloud GPU Optimization:** Scale internal 3D render targets to `720x1280` + `1024px` shadows + `--fps 24 --workers 1` while keeping HTML/SVG HUD at native `1080x1920`.

After MP4 completion, verify streams (`ffprobe`), non-silent balanced audio (`volumedetect`), key extracted MP4 frames, and (for looping Shorts) audition a concatenated tail+head loop seam clip.
