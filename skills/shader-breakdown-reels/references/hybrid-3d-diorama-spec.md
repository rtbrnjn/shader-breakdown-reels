# Mode B — Hybrid 2D Mascot + 3D WebGL2 Object-Led Explainer Spec

Use this blueprint whenever a vertical `1080x1920` (`30fps`, `29–35s`) YouTube Shorts / Reels script combines:
- **2D Animated Vector Character / Mascot Bookends** (opening hook & closing resolution / match-cut loop) with
- **3D WebGL2 Object-Led Middle Scenes** (maps, phones, servers, satellites, architectural urban canyons, mechanical parts) containing **zero characters** and tactile dark-outlined 3D motion.

---

## 1. Hybrid Track Architecture (`index.html`)

Always include GSAP 3.15+ in root `index.html` and follow strict HyperFrames audio schema:

```html
<script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
```

- **Track 0 (`graphics`):** Sequential full-frame scene compositions (`scene1.html`, `scene2.html`, `scene3.html`, `scene4.html`, `scene5.html`), each snapped cleanly to frame boundaries (`round(s * 30) / 30`).
- **Track 1 (`graphics`):** Global `compositions/captions.html` spanning `0..totalDuration` inside the `9:16` title-safe corridor (`x=120..780`, `y=1090..1240`), dark opaque pill (`#141822` / `rgba(20,24,34,0.95)`), crisp white text (`>= 36px`), active karaoke word highlighted in lemon-yellow (`#FFF066`).
- **Audio Groups (`<hf-audio-group>`):**
  - **NEVER** put non-JSON strings in `data-fx-chain`. Always use versioned JSON:
    ```html
    <hf-audio-group id="vo" data-fx-chain='{"version":1,"nodes":[{"type":"highpass","frequency":85},{"type":"peaking","frequency":3000,"gain":2,"q":1.2},{"type":"limiter","threshold":-1}]}'></hf-audio-group>
    <hf-audio-group id="sfx" data-fx-chain='{"version":1,"nodes":[{"type":"lowpass","frequency":2400},{"type":"limiter","threshold":-6}]}'></hf-audio-group>
    <hf-audio-group id="bgm" data-fx-chain='{"version":1,"nodes":[{"type":"highpass","frequency":100},{"type":"peaking","frequency":2600,"gain":-3.5,"q":1.4},{"type":"limiter","threshold":-6}]}'></hf-audio-group>
    ```
  - Volume ducking uses `<audio data-audio-group="bgm" data-automation='{"version":1,"lanes":[{"target":"volume","points":[{"time":0,"value":0.10},...]}]}'>`.

---

## 2. Critical Sub-Composition Seek Invariant (`tl.time()` vs `e.detail.time`)

In HyperFrames, `window.addEventListener("hf-seek", (e) => ...)` inside a child `<section data-src="compositions/sceneX.html">` receives the **global root timeline timestamp** in `e.detail.time`, while `tl.time()` holds the **local scene time (`0..sceneDuration`)**.

- **ALWAYS** bind both GSAP `onUpdate` and `hf-seek` to **`tl.time()`** inside sub-compositions:
  ```js
  const tl = gsap.timeline({
    paused: true,
    onUpdate: () => renderAt(tl.time()),
  });
  tl.to({ p: 0 }, { p: 1, duration: SCENE_DUR, ease: "none" }, 0);
  window.addEventListener("hf-seek", () => renderAt(tl.time()));
  ```
- **NEVER** pass `e.detail.time` directly to a local `renderAt(localT)` function unless you subtract `SCENE_START`, otherwise transitions and camera beats double-shift by `SCENE_START` during `hyperframes check` and `render`.

---

## 3. Stylized 3D Object-Led Dioramas (Three.js WebGL2)

To blend smoothly between 2D vector scenes and 3D WebGL2 explainers without jarring style whiplash:
1. **Dark Ink Outlines (`60–75%` of mascot line weight):** Add a slightly inflated inverted-hull mesh (`THREE.BackSide`, dark navy/charcoal `#171C28`, `scale(1.035–1.06)`) or crisp `THREE.EdgesGeometry` line overlay around key 3D hero props (phones, server racks, magnets, satellites, buildings, road markers).
2. **Lighting & Tone Mapping:** `THREE.ACESFilmicToneMapping`, `toneMappingExposure = 1.08`, soft directional key light (`PCFSoftShadowMap`, `2048px`), hemisphere fill, and subtle rim light so every object reads cleanly at mobile scale.
3. **Squash-and-Stretch + Micro-Motion Every `1.5–2.0s`:**
   - Never leave a static/dead frame. Drive gentle deterministic camera drift (`sin/cos` of `t`), pulsing emissives, subtle squash-and-stretch (`scale.y = 1 + k, scale.xz = 1 / sqrt(1 + k)`) on impact/snap beats, and staggered object reveals.
4. **Camera Framing & Safe-Zone Clearance:**
   - Keep HUD header cards in `x=120..780, y=290..480` and captions at `y=1090..1240`.
   - Frame the 3D focal interaction in the open middle viewport (`y=500..1080`) and extend rich 3D foreground geometry (road intersections, desks, curbs, buildings, data cables) down to `y=1920` so the lower canvas is never empty.
   - Visually inspect every 3D beat via `snapshot --review` to catch building/prop occlusion (e.g., magnets, arcs, or satellites clipped by neighboring geometry).

---

## 4. Mascot & Brand-Safety Fidelity (2D Bookend Scenes)

When the user supplies a character reference sheet:
- Inspect the reference image directly via `read_file` (`MediaResolution: "high"`) before authoring SVG coordinates.
- Lock exact head-to-body ratio (e.g., adult slim `1:2.5` to `1:3`, never chibi/capsule), separated limbs, consistent accessories (hair hook, scarf tail count/side), and grounded hands visibly gripping props (never floating phones).
- Keep third-party roles/UI strictly generic (neutral jackets/helmets/vehicles, generic maps and star cards — zero real brand colors or logos).
- Ground the lower canvas (`y=1240..1920`) with detailed foreground street/sidewalk/curb/drain/road or interior elements tagged `data-layout-ignore="true"`.

---

## 5. Phonetic TTS vs Baku Subtitles & Zero-Gap Seamless Loop

1. **Phonetic Separation (`scripts.json`):** Provide `"ttsText"` for natural Indonesian pronunciation (e.g., `"draiver"`, `"hape"`, `"ji-pi-es"`) while keeping `"text"` in standard Indonesian spelling (`"driver"`, `"HP"`, `"GPS"`) for karaoke subtitles.
2. **Always Audition Synthesized VO:** Listen to generated MP3 clips via `read_file` (`AudioOptions`) before final render to catch occasional TTS slips and regenerate only the affected beat.
3. **Zero-Gap Seamless Loop (`--seamless-loop`):**
   - Author the final beat with open, mid-sentence continuation style so intonation does not drop to a full stop.
   - Cut trailing silence aggressively (`-36dB`, `0.004s`) with `pause = 0.0` on the final scene.
   - Keep BGM continuous at steady level right up to the final frame (**no** fade-out).
   - Match the final frame's 2D background, mascot pose, and layout directly to Scene 1 `t = 0.00s` (no wipe-out or fade-to-black).
   - Verify the rendered MP4 loop by concatenating the last `~2.2s` + first `~1.5s` via FFmpeg and auditioning the seam via `read_file`.
