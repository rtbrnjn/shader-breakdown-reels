# Visual & Typography Design Specification (`1080×1920`, 9:16)

All coordinates below are calibrated for a `1080×1920` vertical canvas (`1.5×` scale of the `720×1280` reference) while staying cleanly inside HyperFrames title-safe margins (`x: 108..972`, `y: 192..1728`).

## 1. Typography System (4-Voice Hierarchy)

| Role | Font Family | Weight & Style | Size (`1080w`) | Color | Notes |
| --- | --- | --- | --- | --- | --- |
| Primary Headline / Effect Noun | `Inter` | `800` Regular | `54–62px` | `#FFFFFF` | Tight tracking `-0.02em`, line-height `1.06` |
| Editorial Emphasis / Effect Modifier | `Playfair Display` | `700` **Italic** | `60–68px` | `#E8C55A` | Warm editorial gold; creates luxury contrast against white geometric sans |
| Step Counter & Prompt Pill | `JetBrains Mono` | `500` Regular | `26–28px` | `#F3F4F6` / `rgba(255,255,255,0.85)` | Prefixed with `+ `, revealed with deterministic typewriter + `|` cursor |
| Hand-Drawn Callout Label | `Kalam` (bundled `.woff2`) | `700` Regular | `44–48px` | `#FFFFFF` | Soft heavy drop shadow `0 3px 12px rgba(0,0,0,0.88)` for instant legibility over 3D textures |

> **Offline Font Rule:** Bundle `Kalam-Regular.woff2` and `Kalam-Bold.woff2` in `assets/fonts/` with explicit `@font-face` rules. `Inter`, `Playfair Display`, and `JetBrains Mono` are bundled natively by HyperFrames.

## 2. Glassmorphic Card Tokens

```css
.glass-card {
  background: rgba(26, 20, 18, 0.76);
  backdrop-filter: blur(18px) saturate(125%);
  -webkit-backdrop-filter: blur(18px) saturate(125%);
  border: 1.5px solid rgba(255, 238, 210, 0.16);
  border-radius: 30px;
  box-shadow: 0 20px 48px rgba(0, 0, 0, 0.42);
}
```

### Card Archetypes
1. **Hook Hero Card (Beat 1):**
   - Centered top: `left: 112px; width: 856px; top: 196px; padding: 34px 40px; text-align: center;`
   - Two states cross-fading cleanly at the midpoint of Beat 1:
     - Part A: `Dua Vespa ini` (white Inter) / *`modelnya sama`* (gold Playfair Italic)
     - Part B: `Bedanya cuma 11` (white Inter) / *`prompt`* (gold Playfair Italic)
2. **Bad-Prompt Card (Beat 2):**
   - Centered top: `left: 112px; width: 856px; top: 196px; padding: 34px 42px; text-align: center;`
   - Title: `Stop nulis` (`Inter 800 54px #FFFFFF`)
   - Input Pill: `background: rgba(12, 10, 15, 0.80); border-radius: 999px; padding: 18px 36px; margin: 18px auto 0;`
     - Types `"bikin realistis"` in gold `Playfair Display Italic 54px`, then animates a crisp red horizontal/slight-diagonal slash (`#EF4444`, `height: 7px`) left-to-right across the text!
   - Sub-caption underneath (`fade in` right after slash): `AI nggak tahu apa yang diubah` (`Inter 500 32px rgba(255,255,255,0.84)`).
3. **11-Step Effect Card (Beats 3–13):**
   - Top-left aligned inside title-safe zone: `left: 110px; top: 200px; width: 650px; padding: 28px 34px;`
   - **Header Row:** Monospace counter `01 / 11` (`26px`) + **11 dash segments** (`width: 22px; height: 5px; border-radius: 3px; gap: 7px;`). Segments `<= currentStep` use `#E8B949`, remaining use `rgba(255,255,255,0.26)`.
   - **Two-Line Effect Title:** White bold sans (`58px`) on line 1, gold italic serif (`62px`) on line 2.
   - **Prompt Pill:** `background: rgba(8, 8, 10, 0.84); border-radius: 12px; padding: 12px 20px; margin-top: 18px; display: inline-block;` — monospace `+ <indonesian prompt>` (`28px`, WCAG contrast > `14:1`), typed character-by-character over `0.45s` with a crisp `|` cursor while typing.
4. **Montage Toggle Banner (Beat 14):**
   - Compact centered pill at top (`left: 170px; width: 740px; top: 204px; padding: 26px 40px; text-align: center;`).
   - Phase A (`Matiin semua`): single line `Matiin` (white sans) + *`semua`* (gold italic serif).
   - Phase B (`Nyalain lagi`): Line 1 `Nyalain lagi` (`Inter 700 44px #FFFFFF`), Line 2 `<Effect Name>` (`Playfair Display Italic 52px #E8C55A`), snapping cleanly every `~0.24–0.26s` through all 11 layers!
5. **Summary Checklist Card + Bottom CTA Pill (Beat 16):**
   - Top 2-column card: `left: 108px; width: 864px; top: 200px; padding: 30px 36px; display: grid; grid-template-columns: 1fr 1fr; gap: 14px 28px;`
   - Each item: `<span class="num">01</span> <span class="lbl">Procedural Noise</span>` (`num`: `JetBrains Mono 28px #E8C55A`; `lbl`: `Inter 700 28px #FFFFFF`). Keep all text `>= 28px` to guarantee `0` small-text lint warnings!
   - Bottom CTA Pill: `left: 265px; width: 550px; top: 1560px; padding: 26px 40px; text-align: center;` — `Simpan` (`Inter 800 54px #FFFFFF`) + *`dulu`* (`Playfair Display Italic 60px #E8C55A`).

## 3. Split-Screen Wipe Bar & Badges

- **Glowing Vertical Divider Line:** `3.5px` solid `#FFFFFF` running full canvas height (`0..1920`), flanked by soft white/warm halo (`box-shadow: 0 0 18px rgba(255,255,255,0.85), 0 0 38px rgba(255,215,150,0.4)`).
- **Hook `before` / `after` Labels (Beat 1 only):**
  - Positioned near `y = 1580px`, tracking the horizontal wipe coordinate `xWipe`:
  - `before` badge anchored `24px` left of `xWipe`, `after` badge anchored `24px` right of `xWipe`.
  - Style: `background: rgba(12, 12, 14, 0.86); color: #FFFFFF; font-family: "JetBrains Mono"; font-size: 28px; padding: 8px 18px; border-radius: 10px;`
  - Clamped horizontally to `[112, 968]` and faded smoothly when `xWipe` nears edges.

## 4. Hand-Drawn SVG Callout Annotations

Each effect beat (`01`..`11`) highlights the exact pixel region transformed by that shader using a 3-part animated SVG + label cue:
1. **Organic Red Oval (`#EA382E`, `stroke-width: 7`, `stroke-linecap: round`):** Slightly asymmetric hand-drawn closed/nearly-closed cubic Bezier oval (`pathLength="100"`). Animates `stroke-dashoffset: 100 -> 0` over `0.30s` immediately after the wipe crosses the target region.
2. **Curved White Arrow (`#FFFFFF`, `stroke-width: 5.5`, subtle dark SVG `<feDropShadow>`):** Sweeps from near the text callout toward the oval edge (`pathLength="100"`), followed by a crisp 2-stroke hand-drawn V arrowhead (`0.22s`).
3. **Handwritten Callout Label (`Kalam`, `46px`, `#FFFFFF`, `text-shadow: 0 4px 12px rgba(0,0,0,0.9)`):** Appears with a quick upward micro-slide (`y: 12 -> 0`, `opacity: 0 -> 1` over `0.20s`), positioned strictly inside `x: 120..920`, `y: 380..1620` without colliding with the top step card.

## 5. HyperFrames Check & Safe-Zone Hygiene

- Keep all non-decorative readable text `>= 28px` and all cards inside `x: 108..972`, `y: 192..1728`.
- Tag purely decorative fullscreen wipe lines, flash scrims, and off-canvas SVG paths with `data-layout-ignore="true"`.
- Keep hidden cards at `opacity: 0; pointer-events: none;` (never toggle `display` on `.clip` elements) or use `.clip` with exact `data-start` / `data-duration` windows so `hyperframes check` only audits cards visible at each sampled timestamp!
- Ensure card fills (`rgba(26, 20, 18, 0.80)`) guarantee WCAG contrast `>= 7:1` for white text and `>= 6:1` for `#E8C55A` gold serif text regardless of bright highlights behind the card.
