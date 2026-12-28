# 11-Layer Real-Time WebGL2 / Three.js Shader Architecture

This reference defines the deterministic Three.js WebGL2 rendering pipeline that powers live toggleable 11-prompt realism breakdowns inside HyperFrames (`compositions/stage3d.html`).

## 1. Shader Bitmask / State Vector (`ShaderState`)

Represent the 11 effects as continuous `[0..1]` floats (allowing either crisp instant toggles during the montage or smooth transitions):

| Index | Key | Uniform / Effect | Visual Delta (OFF -> ON) |
| --- | --- | --- | --- |
| 1 | `noise` | `uNoise` | Flat uniform paver/brick/wood albedo -> multi-octave fBM color variation, tile weathering, organic moss crevices & wood grain streaks |
| 2 | `bump` | `uBump` | Smooth flat normals -> procedural derivative normal-perturbation carving deep mortar joints (`nat`), brick recesses, and wood plank grooves |
| 3 | `roughness` | `uRoughness` | Uniform matte floor (`0.86`) -> low-frequency puddle mask splitting glossy wet stones (`0.06`, darkened damp albedo) from dry matte pavers (`0.88`) |
| 4 | `ao` | `uAO` | Even ambient light (object looks floating!) -> soft deep contact-shadow ellipses + crevice darkening under tires, kickstand, fender wells, and planter walls |
| 5 | `shadow` | `uDirShadow` | Neutral flat daylight ambient -> warm golden-hour directional sun (`#FFAE5E`) from back-left casting crisp `2048Ã—2048` `PCFSoftShadowMap` shadows |
| 6 | `sss` | `uSSS` | Opaque dark green leaves -> view-and-sun-dependent backlit subsurface scattering (`pow(clamp(dot(V, -L + N*0.4), 0, 1), 3.0)`) glowing warm yellow-lime through plant blades |
| 7 | `reflection` | `uReflection` | Wet puddles reflect only generic sky specular -> live mirrored-camera `PlanarReflector` `WebGLRenderTarget` masked by the puddle wetness field with subtle normal distortion |
| 8 | `fresnel` | `uFresnel` | Standard glossy paint -> Schlick grazing-angle Fresnel rim (`pow(1 - max(dot(N, V), 0), 3.1)`) tinted by golden sunlight along curved body panels, legshield edges, and rims |
| 9 | `fog` | `uFog` | Crisp un-veiled background -> warm golden atmospheric distance haze (`exp(-dist^2 * density)`) softly fading distant porch walls, windows, and canopy |
| 10 | `bloom` | `uBloom` | Dim/off headlight & lamps -> HDR emissive (`> 2.5`) headlight, LED DRL bars, porch windows, and hanging lamps fed through a 2-pass separable HDR Gaussian bloom compositor |
| 11 | `aces` | `uACES` | Un-graded linear/sRGB clamp (blown highlights, flat shadows) -> Narkowicz ACES Filmic Tone Mapping + warm cinematic highlight/shadow balance + subtle vignette + optional volumetric god-rays in the hero orbit |

## 2. Deterministic Rendering Pipeline (Dual-Pass Split Wipe + Bloom + ACES)

To support seamless live vertical split-screen wipes (`before` | `after` in Beat 1 AND per-effect sweeps in Beats 3â€“13) **including post-processing differences like Bloom and ACES**, render into offscreen HalfFloat/RGBA `WebGLRenderTarget`s and composite in a fullscreen post pass:

```text
renderAt(t):
  1. Compute deterministic camera pose (pos, target, fov) from t via piecewise cubic ease.
  2. Compute stateA (prev bitmask), stateB (next bitmask), wipeX in [0..1], wipeDir, godRayStrength, flashAlpha.
  3. Function renderState(state, targetRT):
     a. Apply lighting/shadow/fog/emissive uniforms for `state`.
     b. If state.reflection > 0.01:
        - Hide ground plane; temporarily disable fog and set a dark warm fallback background.
        - Mirror camera across ground plane y = 0: `mirrorCam.position.set(cam.x, -cam.y, cam.z)`, keep `mirrorCam.up.set(0, 1, 0)` (avoids horizontal X inversion!), and `mirrorCam.lookAt(tx, -ty, tz)`.
        - Render reflected scene into `rtReflect` (512Ã—910); sample in ground fragment shader at `(screenUv.x, 1.0 - screenUv.y)` blended over darkened wet stone (`0.46â€“0.74`).
        - Restore background, fog, and ground visibility.
     c. Render main scene into `rtScene` (HalfFloatType).
     d. If state.bloom > 0.01:
        - Bright-pass threshold (`luma > 0.92`) -> Horizontal 9-tap Gaussian blur (`rtBlurH`) -> Vertical 9-tap Gaussian blur (`rtBlurV`).
     e. Composite `rtScene` + (`state.bloom * rtBlurV`) + (`state.aces ? ACES(col) : clamp(col)`) + optional `godRayStrength` into `targetRT`.
  4. If wipeX <= 0.001: renderState(stateB, screen)   // Single pass (fast!)
     Else if wipeX >= 0.999: renderState(stateA, screen)
     Else:
       renderState(stateA, rtLeft)
       renderState(stateB, rtRight)
       Fullscreen SplitCompositeQuad:
         mix(texLeft, texRight, step(wipeX, uv.x)) + anti-aliased glowing white divider line at abs(uv.x - wipeX) + optional flashAlpha.
```

> **Performance & Memory Note:** Allocate all `WebGLRenderTarget`s **once at init** (never inside `renderAt(t)`). Use `THREE.UnsignedByteType` or `THREE.HalfFloatType` (verify `renderer.capabilities.isWebGL2` and `EXT_color_buffer_float`; fall back gracefully to `UnsignedByteType` with soft HDR encoding if a headless driver lacks float render targets so headless Chromium & Colab T4 NEVER produce black frames!).

## 3. Procedural Material & Shader Injection Patterns

- **Avoid external image textures** where procedural canvas/GLSL textures give sharper close-ups and zero missing-asset risk:
  - Generate crisp **Canvas2D procedural textures once at startup** (seeded PRNG only!) for:
    - Paver & brick base mortar masks, fBM stone noise maps, bevel height/normal maps, puddle wetness maps
    - Horizontal wooden wall slats & grain normal maps
    - Curated hero decals (e.g., cursive `"Vespa"` badge, navy/cyan shield triangle, headlight prism ribs, LED DRL strip ticks, perforated brake disc)
  - Inject `uNoise`, `uBump`, `uRoughness`, `uAO`, `uSSS`, `uFresnel`, `uFog` cleanly via `material.onBeforeCompile` (or dedicated custom `ShaderMaterial` for the ground courtyard & leaves) so toggling any single uniform immediately alters the rendered image without recompiling shaders!
- **Precompile Shaders Before Ready:** Call `renderer.compile(scene, camera)` during initialization, run `renderAt(0)` once, and resolve `window.__hf.buildReady["stage3d"]` only after setup completes.

## 4. Ground Contact AO Trick (Why Beat `04 Ambient Occlusion` Pops!)

To make the `"Eh, kok ngambang?"` -> `"nah, nempel"` comedic beat unmistakable even in a real-time rasterizer:
1. Build analytic contact-shadow darkening directly in the courtyard ground shader (smooth rotated Gaussian/elliptical distance fields placed beneath the front tire contact patch, rear tire contact patch, chassis belly, kickstand feet, and planter base wall), multiplied by `uAO`.
2. Add subtle vertex/mesh AO darkening inside the wheel arches, fender underside, and seat crevices driven by `uAO`.
3. When `uAO = 0` and `uDirShadow = 0`, the bright uniform pavers run right up to the black tire rubber with zero darkening â€” making the scooter visibly float! Toggling `uAO = 1` snaps deep velvety contact shadows beneath the tire instantly!

## 5. Volumetric God Rays (Hero Orbit Payoff)

During the slow cinematic finale orbit (`Beat 15`), overlay an additive depth-aware or screen-space diagonal sunbeam pass (3â€“5 soft procedural ray shafts slanting from upper-left canopy gaps, modulated by slow orbital parallax `t`) only when `uACES > 0.5 && uDirShadow > 0.5`. Keep alpha subtle (`0.14â€“0.22`) so it enriches golden-hour warmth without washing out shadows.

## 6. Headless Chromium / Colab T4 WebGL Safety Checklist

1. Create `WebGLRenderer({ canvas, antialias: true, powerPreference: "high-performance", preserveDrawingBuffer: true })`.
2. Set `renderer.setPixelRatio(1)` and explicit `renderer.setSize(1080, 1920, false)` so canvas resolution matches HyperFrames `1080x1920` regardless of host DPI.
3. Guard every GLSL division with `max(..., 1e-4)` â€” a single `NaN` pixel propagates across Gaussian bloom and turns frames black.
4. Keep `window.addEventListener("hf-seek", (e) => renderAt(e.detail.time))` synchronous (no `requestAnimationFrame`), and also bind `window.__timelines["stage3d"] = tl` with a lightweight dummy GSAP timeline of `data-duration` whose `onUpdate` calls `renderAt(tl.time())` so both Studio scrubbing and headless `hf-seek` stay 100% locked!
5. **Headless Linux / Colab T4 SwiftShader Render Speed:** When headless Chromium runs on a Linux VM without an X11/Vulkan display, WebGL2 may rasterize via SwiftShader CPU while FFmpeg uses NVENC. To keep 50s renders fast (~3â€“5 min instead of ~20 min) without losing HUD sharpness: use `1024Ã—1024` shadow maps, `360Ã—640` planar reflection target, `720Ã—1280` internal 3D scene RT upscaled cleanly into the `1080Ã—1920` canvas (HTML/SVG cards & text remain native `1080Ã—1920`), and consider `--fps 24` (matching native 24fps filmic breakdown reels) with `--timeout 1800` on remote cloud GPU workers.
