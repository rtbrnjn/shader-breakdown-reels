# Audio, Pacing & SFX Architecture

## 1. Narrative Pacing Blueprint (~50–52s Total)

Keep spoken lines punchy, conversational Jakarta Indonesian (`gue`/`gua`, `lu`, `nggak`, `nah`) — short clauses, zero academic stiffness, ~130–145 words total across 16 rapid beats:

| Beat | Target Dur | Voiceover Pattern | Visual Action & Audio Cue |
| --- | --- | --- | --- |
| 01 Hook | `3.4s` | *"Dua [objek] ini modelnya sama. Bedanya cuma sebelas prompt."* | Split-screen `before` \| `after` sweep + `sfx_whoosh` |
| 02 Problem | `3.8s` | *"Jadi, stop nulis 'bikin realistis'. AI-nya bingung."* | Flat scene; typing `"bikin realistis"` (`sfx_type_burst`) -> red slash (`sfx_crossout`) |
| 03 (`01/11`) | `2.8s` | *"Satu, procedural noise, batunya jadi bertekstur."* | Camera swoops to stone/wood (`sfx_whoosh`) -> wipe (`sfx_wipe_shimmer`) -> red oval + arrow |
| 04 (`02/11`) | `2.6s` | *"Bump mapping, nat batunya jadi dalam."* | Close-up on paver joints -> wipe + callout |
| 05 (`03/11`) | `2.6s` | *"Roughness map, sebagian basah, sebagian kering."* | Wider floor angle -> wet/dry wipe + callout |
| 06 (`04/11`) | `4.0s` | *"Eh, kok ngambang? Ambient occlusion... nah, baru nempel."* | **Pattern Break:** Close-up on floating tire (`kok ngambang?`) -> 1.4s beat -> toggle AO ON -> `nah, nempel` |
| 07 (`05/11`) | `2.6s` | *"Directional shadow, bayangannya jatuh."* | Golden sunlight sweeps in from behind casting crisp shadows |
| 08 (`06/11`) | `2.6s` | *"Subsurface scattering, daunnya tembus cahaya."* | Close-up backlit fern leaves -> translucent green glow |
| 09 (`07/11`) | `2.7s` | *"Planar reflection, [objek]-nya jadi dua."* | Low angle on wet puddle -> mirrored scooter appears |
| 10 (`08/11`) | `2.6s` | *"Fresnel rim, tepi bodinya nyala."* | Close-up on curved front shield -> golden edge highlight |
| 11 (`09/11`) | `2.6s` | *"Distance fog, yang jauh jadi samar."* | Pull back to full courtyard -> atmospheric warm haze |
| 12 (`10/11`) | `2.6s` | *"Emissive bloom, lampunya nyala beneran."* | Close-up on headlight -> warm HDR bloom halo |
| 13 (`11/11`) | `2.8s` | *"Terakhir, ACES tone mapping, terang gelapnya nyatu."* | Wide hero framing -> filmic contrast snap |
| 14 Montage | `4.8s` | *"Coba matiin semua. Nyalain lagi satu-satu. Kerasa kan bedanya?"* | Flash + `sfx_power_off` (all OFF) -> rapid 11-step stack ON (`sfx_stack_01..11` ascending scale!) |
| 15 Orbit | `4.4s` | *"Modelnya nggak gua ubah sama sekali. Yang berubah cuma cara gua ngasih prompt."* | HUD clears; slow hero orbit + golden sunbeams + `climax_swell.mp3` blooms warmly! |
| 16 CTA | `3.2s` | *"Simpan dulu biar nggak lupa sebelas prompt-nya."* | 2-column checklist card + `"Simpan dulu"` pill; warm chord holds cleanly to end |

## 2. Voiceover Synthesis (`Gemini Puck`)

- **Model & Voice:** `gemini-3.8-flash-tts` (`Puck`) + `gemini-3.5-transcribe` word timestamps (`edge-tts` `id-ID-ArdiNeural` only as offline fallback).
- **Style Prompt:**
  `"Natural conversational Indonesian tech creator explaining 3D rendering on Reels, crisp clear diction, confident relaxed Jakarta tone, brisk engaging pacing, slight playful inflection on surprises"`
- **Tight Pacing:** Default inter-beat gap `0.10s–0.14s`; trim dead leading/trailing silence (`~20ms`) so camera moves feel snappy and rhythmic.
- **Note on English 3D Terms:** Spell technical names naturally in Indonesian TTS text if needed (e.g., `"Fresnel rim"` -> `"Frenel rim"`, `"ACES"` -> `"Aces"`) while keeping exact technical spelling in the HUD HTML!

## 3. Procedural Sound Design & Music Mixing

Use `scripts/generate_breakdown_audio.py` to generate clean, zero-copyright audio assets:

1. **Voiceover Bus (`track-index="2"`):** `highpass 85 Hz`, `peaking 3000 Hz +2.0 dB`, `limiter -1 dB`, clip `data-volume="1.0"`.
2. **SFX Bus (`track-index="3"`):** `data-volume="0.72"`, `lowpass 4800 Hz`, `limiter -6 dB`.
   - `sfx_whoosh.mp3` (`0.16–0.20`): camera dives & split-screen sweeps
   - `sfx_wipe_shimmer.mp3` (`0.14–0.18`): bright delicate glass-air shimmer when shader wipe activates
   - `sfx_type_burst.mp3` (`0.22`): soft mechanical key-ticks while `"bikin realistis"` types
   - `sfx_crossout.mp3` (`0.28`): punchy low scratch/reject on red strikethrough
   - `sfx_power_off.mp3` (`0.28`): crisp pitch-drop power-down on `"Matiin semua"`
   - `sfx_stack_01.mp3` .. `sfx_stack_11.mp3` (`0.26`): 11 warm harmonic bell/marimba notes ascending up a D-major pentatonic / Lydian scale (`D4 -> E4 -> F#4 -> A4 -> B4 -> D5 -> E5 -> F#5 -> A5 -> B5 -> D6`) timed exactly to each rapid shader toggle!
3. **Music Bus (`track-index="4"`, `data-timeline-role="music"`):**
   - `highpass 100 Hz`, `peaking 2600 Hz -3.5 dB` (vocal pocket), `limiter -6 dB`.
   - **`subtle_bed.mp3`:** Very gentle low-level atmospheric pulse (`data-volume="0.08"` under Beats 1–13) that drops cleanly to silence at `"Matiin semua"` for maximum dramatic contrast!
   - **`climax_swell.mp3`:** Warm cinematic golden-hour Rhodes + soft analog pad chord progression (`Dmaj9 -> Bm9 -> Gmaj7 -> A6/9`) entering right on the 11th montage chime (`data-fade-in="0.6"`, swelling to `0.24` during the Hero Orbit visual pause, ducking smoothly to `0.15` under final VO, and resolving softly at the final frame).
