r"""Synthesize Indonesian Gemini Puck VO (with word timestamps) plus studio-clean
procedural SFX and golden-hour climax Rhodes/pad synth music for 3D shader breakdown
and hybrid 2D+3D explainer reels.

Usage:
  python generate_breakdown_audio.py --project ./my-reel ^
    --scripts-json ./my-reel\scripts.json

Optional flags:
  --atempo 1.035       Pitch-preserved FFmpeg tempo multiplier (useful to hit exact 29-32s target)
  --seamless-loop      Aggressive tail silence trim (-36dB) & zero trailing pause on the final beat
  --skip-existing      Reuse existing vo_beatXX.mp3 + .words.json files
  --sfx-only           Synthesize procedural SFX & BGM tracks only
  --vo-only            Synthesize voiceover & vo_timeline.json only

Input JSON (`scripts.json`):
  List of objects:
  [
    {
      "id": "scene1",
      "text": "Titik driver loncat ke gang sebelah...",
      "ttsText": "Titik draiver loncat ke gang sebelah...",
      "pause": 0.12,
      "leadIn": 0.04,
      "style": "Optional per-beat delivery style override"
    }
  ]
"""

from __future__ import annotations

import argparse
import asyncio
import base64
import json
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request
import wave
from pathlib import Path
from typing import Any

import numpy as np

FALLBACK_FFMPEG = os.environ.get("FFMPEG_PATH", "ffmpeg")
FALLBACK_FFPROBE = os.environ.get("FFPROBE_PATH", "ffprobe")
GEMINI_INTERACTIONS_URL = "https://generativelanguage.googleapis.com/v1beta/interactions"
GEMINI_TTS_MODEL = "gemini-3.8-flash-tts"
GEMINI_TTS_LITE_MODEL = "gemini-3.8-flash-lite-tts"
GEMINI_TRANSCRIBE_MODEL = "gemini-3.5-transcribe"
GEMINI_API_REVISION = "2026-05-20"
DEFAULT_STYLE = (
    "Natural conversational Indonesian tech creator explaining 3D rendering on Reels, "
    "crisp clear diction, confident relaxed Jakarta tone, brisk engaging pacing, "
    "slight playful inflection on surprises"
)
SR = 48000


def resolve_binary(name: str, fallback_path: str) -> str:
    found = shutil.which(name)
    if found:
        return found
    if Path(fallback_path).exists():
        return fallback_path
    return name


def probe_duration(path: Path, ffprobe_bin: str) -> float:
    out = subprocess.check_output(
        [
            ffprobe_bin,
            "-v",
            "error",
            "-show_entries",
            "format=duration",
            "-of",
            "default=noprint_wrappers=1:nokey=1",
            str(path),
        ],
        text=True,
    ).strip()
    return float(out)


def snap_frame(seconds: float, fps: int = 30) -> float:
    return round(max(1, round(seconds * fps)) / fps, 4)


def save_stereo_mp3(samples: np.ndarray, out_mp3: Path, ffmpeg_bin: str) -> None:
    """Write float32 [-1..1] stereo array (N, 2) via WAV -> 48kHz 192kbps MP3."""
    out_mp3.parent.mkdir(parents=True, exist_ok=True)
    clipped = np.clip(samples, -0.98, 0.98)
    pcm = (clipped * 32767.0).astype("<i2")
    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp:
        tmp_wav = Path(tmp.name)
    try:
        with wave.open(str(tmp_wav), "wb") as wf:
            wf.setnchannels(2)
            wf.setsampwidth(2)
            wf.setframerate(SR)
            wf.writeframes(pcm.tobytes())
        subprocess.run(
            [
                ffmpeg_bin,
                "-y",
                "-v",
                "error",
                "-i",
                str(tmp_wav),
                "-ac",
                "2",
                "-ar",
                str(SR),
                "-b:a",
                "192k",
                str(out_mp3),
            ],
            check=True,
        )
    finally:
        tmp_wav.unlink(missing_ok=True)


def _one_pole_lowpass(x: np.ndarray, cutoff_hz: float) -> np.ndarray:
    rc = 1.0 / (2.0 * math.pi * cutoff_hz)
    dt = 1.0 / SR
    alpha = dt / (rc + dt)
    y = np.empty_like(x)
    acc = 0.0
    for i in range(len(x)):
        acc += alpha * (x[i] - acc)
        y[i] = acc
    return y


def _band_noise(rng: np.random.Generator, n: int, lo_hz: float, hi_hz: float) -> np.ndarray:
    white = rng.standard_normal(n).astype(np.float64)
    freqs = np.fft.rfftfreq(n, d=1.0 / SR)
    spec = np.fft.rfft(white)
    mask = np.clip((freqs - lo_hz * 0.6) / max(1.0, lo_hz * 0.4), 0.0, 1.0) * np.clip(
        (hi_hz * 1.4 - freqs) / max(1.0, hi_hz * 0.4), 0.0, 1.0
    )
    out = np.fft.irfft(spec * mask, n=n)
    mx = np.max(np.abs(out)) + 1e-9
    return out / mx


def generate_sfx_and_music(project_dir: Path, ffmpeg_bin: str) -> None:
    """Synthesize deterministic procedural SFX pack and golden-hour climax Rhodes/pad music."""
    sfx_dir = project_dir / "assets" / "sfx"
    bgm_dir = project_dir / "assets" / "bgm"
    sfx_dir.mkdir(parents=True, exist_ok=True)
    bgm_dir.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(20261228)

    # 1) Smooth camera / wipe air whoosh (0.42s)
    dur = 0.42
    t = np.linspace(0.0, dur, int(SR * dur), endpoint=False)
    env = np.sin(math.pi * (t / dur)) ** 1.6
    n_lo = _band_noise(rng, len(t), 120, 620)
    n_hi = _band_noise(rng, len(t), 550, 2100) * np.sin(math.pi * np.clip(t / dur, 0, 1)) ** 2.4
    tone = 0.16 * np.sin(2 * math.pi * (150 + 210 * np.sin(math.pi * t / dur)) * t)
    sig = (0.55 * n_lo + 0.35 * n_hi + tone) * env * 0.65
    pan = np.linspace(0.75, 1.0, len(t))
    save_stereo_mp3(np.stack([sig * pan, sig * pan[::-1]], axis=1), sfx_dir / "sfx_whoosh.mp3", ffmpeg_bin)

    # 2) Crisp wipe shimmer (0.55s) â€” airy sweep + soft glassy harmonic
    dur = 0.55
    t = np.linspace(0.0, dur, int(SR * dur), endpoint=False)
    env_air = np.sin(math.pi * (t / dur)) ** 1.4 * np.exp(-2.2 * t)
    air = _band_noise(rng, len(t), 800, 3200) * env_air * 0.35
    chime_env = np.exp(-6.5 * np.maximum(0.0, t - 0.05)) * (t >= 0.05)
    chime = (
        0.24 * np.sin(2 * math.pi * 880 * t)
        + 0.14 * np.sin(2 * math.pi * 1318.5 * t)
        + 0.07 * np.sin(2 * math.pi * 1760 * t)
    ) * chime_env
    sig = (air + chime) * 0.72
    save_stereo_mp3(np.stack([sig, sig * 0.96], axis=1), sfx_dir / "sfx_wipe_shimmer.mp3", ffmpeg_bin)

    # 3) Mechanical keyboard typing burst (1.15s)
    dur = 1.15
    n = int(SR * dur)
    buf = np.zeros(n, dtype=np.float64)
    click_times = [0.04, 0.11, 0.17, 0.24, 0.30, 0.38, 0.46, 0.53, 0.59, 0.66, 0.73, 0.80, 0.86, 0.93, 1.00]
    for idx, ct in enumerate(click_times):
        i0 = int(ct * SR)
        cl = int(0.028 * SR)
        if i0 + cl >= n:
            break
        tc = np.linspace(0.0, 0.028, cl, endpoint=False)
        f0 = 1450 + (idx % 4) * 190
        click = (
            0.55 * np.sin(2 * math.pi * f0 * tc) * np.exp(-160 * tc)
            + 0.45 * _band_noise(rng, cl, 1800, 5200) * np.exp(-220 * tc)
            + 0.25 * np.sin(2 * math.pi * 240 * tc) * np.exp(-120 * tc)
        )
        buf[i0 : i0 + cl] += click * (0.55 + 0.12 * (idx % 3))
    save_stereo_mp3(np.stack([buf * 0.75, buf * 0.72], axis=1), sfx_dir / "sfx_type_burst.mp3", ffmpeg_bin)

    # 4) Red strikethrough cross-out scratch/reject (0.36s)
    dur = 0.36
    t = np.linspace(0.0, dur, int(SR * dur), endpoint=False)
    env = np.exp(-8.5 * t) * np.minimum(1.0, t / 0.012)
    scratch = _band_noise(rng, len(t), 400, 2600) * env * 0.45
    thump = np.sin(2 * math.pi * (210 * np.exp(-4.5 * t) + 75) * t) * np.exp(-9.5 * t) * 0.6
    sig = (scratch + thump) * 0.78
    save_stereo_mp3(np.stack([sig, sig], axis=1), sfx_dir / "sfx_crossout.mp3", ffmpeg_bin)

    # 5) Power-down snap (0.40s)
    dur = 0.40
    t = np.linspace(0.0, dur, int(SR * dur), endpoint=False)
    freq = 540 * np.exp(-6.2 * t) + 65
    phase = 2 * math.pi * np.cumsum(freq) / SR
    sig = (0.58 * np.sin(phase) + 0.22 * np.sin(2 * phase)) * np.exp(-7.0 * t) * np.minimum(1.0, t / 0.008)
    save_stereo_mp3(np.stack([sig, sig], axis=1), sfx_dir / "sfx_power_off.mp3", ffmpeg_bin)

    # 6) Soft physical tick (0.14s) â€” great for hybrid 3D UI/pulse beats
    dur = 0.14
    t = np.linspace(0.0, dur, int(SR * dur), endpoint=False)
    tick = (
        0.52 * np.sin(2 * math.pi * 620 * t) * np.exp(-48 * t)
        + 0.28 * np.sin(2 * math.pi * 1180 * t) * np.exp(-72 * t)
    ) * np.minimum(1.0, t / 0.003)
    save_stereo_mp3(np.stack([tick, tick], axis=1), sfx_dir / "sfx_soft_tick.mp3", ffmpeg_bin)

    # 7) 11 Ascending warm kalimba/marimba chimes for rapid montage stack (D major pentatonic/Lydian)
    scale_hz = [
        293.66, 329.63, 369.99, 440.00, 493.88,
        587.33, 659.25, 739.99, 880.00, 987.77, 1174.66,
    ]
    for idx, f0 in enumerate(scale_hz, start=1):
        dur = 0.45 if idx < 11 else 0.95
        t = np.linspace(0.0, dur, int(SR * dur), endpoint=False)
        atk = np.minimum(1.0, t / 0.005)
        dec = np.exp(-(6.8 if idx < 11 else 3.2) * t)
        sig = (
            0.55 * np.sin(2 * math.pi * f0 * t)
            + 0.22 * np.sin(2 * math.pi * (f0 * 2.0) * t) * np.exp(-12.0 * t)
            + 0.12 * np.sin(2 * math.pi * (f0 * 3.0) * t) * np.exp(-18.0 * t)
        ) * atk * dec * 0.72
        pan_l = 0.85 + 0.15 * math.sin(idx * 0.6)
        pan_r = 0.85 - 0.15 * math.sin(idx * 0.6)
        save_stereo_mp3(np.stack([sig * pan_l, sig * pan_r], axis=1), sfx_dir / f"sfx_stack_{idx:02d}.mp3", ffmpeg_bin)

    # 8) Climax Golden-Hour Warm Rhodes / Analog Pad Swell (14.0s)
    dur = 14.0
    n = int(SR * dur)
    t = np.linspace(0.0, dur, n, endpoint=False)
    left = np.zeros(n, dtype=np.float64)
    right = np.zeros(n, dtype=np.float64)
    chords = [
        (0.0, 3.6, [146.83, 220.00, 277.18, 329.63, 369.99]),
        (3.4, 7.0, [123.47, 220.00, 277.18, 293.66, 369.99]),
        (6.8, 10.4, [196.00, 246.94, 293.66, 369.99, 440.00]),
        (10.2, 14.0, [146.83, 220.00, 293.66, 369.99, 587.33]),
    ]
    for c_start, c_end, freqs in chords:
        i0 = int(c_start * SR)
        i1 = min(n, int(c_end * SR))
        tc = np.linspace(0.0, (i1 - i0) / SR, i1 - i0, endpoint=False)
        env_c = np.minimum(1.0, tc / 0.65) * np.minimum(1.0, (tc[-1] - tc) / 0.85)
        for fi, f in enumerate(freqs):
            detune = 1.0 + (fi - 2) * 0.0018
            vib = 1.0 + 0.0015 * np.sin(2 * math.pi * 0.45 * tc + fi)
            p_l = (
                0.55 * np.sin(2 * math.pi * f * vib * tc)
                + 0.22 * np.sin(2 * math.pi * f * 2.0 * tc) * np.exp(-0.55 * tc)
                + 0.09 * np.sin(2 * math.pi * f * 3.0 * tc) * np.exp(-1.1 * tc)
            )
            p_r = (
                0.55 * np.sin(2 * math.pi * f * detune * vib * tc + 0.4)
                + 0.22 * np.sin(2 * math.pi * f * 2.0 * detune * tc) * np.exp(-0.55 * tc)
                + 0.09 * np.sin(2 * math.pi * f * 3.0 * tc) * np.exp(-1.1 * tc)
            )
            w = 0.14 if fi == 0 else 0.10
            left[i0:i1] += p_l * env_c * w
            right[i0:i1] += p_r * env_c * w
    master_env = np.minimum(1.0, t / 0.45) * np.minimum(1.0, (dur - t) / 1.2)
    left = _one_pole_lowpass(left * master_env, 3200.0) * 0.85
    right = _one_pole_lowpass(right * master_env, 3200.0) * 0.85
    save_stereo_mp3(np.stack([left, right], axis=1), bgm_dir / "climax_swell.mp3", ffmpeg_bin)

    # 9) Subtle warm lo-fi ambient underscore (42.0s, steady seamless energy)
    dur = 42.0
    n = int(SR * dur)
    t = np.linspace(0.0, dur, n, endpoint=False)
    bed_l = np.zeros(n, dtype=np.float64)
    bed_r = np.zeros(n, dtype=np.float64)
    loop_chords = [
        [146.83, 220.00, 293.66, 369.99],
        [164.81, 246.94, 329.63, 392.00],
        [196.00, 246.94, 293.66, 369.99],
        [146.83, 220.00, 277.18, 329.63],
    ]
    seg_s = 3.5
    for k in range(int(math.ceil(dur / seg_s))):
        i0 = int(k * seg_s * SR)
        i1 = min(n, int((k + 1) * seg_s * SR))
        tc = np.linspace(0.0, (i1 - i0) / SR, i1 - i0, endpoint=False)
        env_s = np.minimum(1.0, tc / 0.5) * np.minimum(1.0, (tc[-1] - tc) / 0.5)
        for fi, f in enumerate(loop_chords[k % len(loop_chords)]):
            bed_l[i0:i1] += np.sin(2 * math.pi * f * tc) * env_s * 0.08
            bed_r[i0:i1] += np.sin(2 * math.pi * f * (1.002 if fi % 2 else 0.998) * tc + 0.3) * env_s * 0.08
    pulse = 0.82 + 0.18 * np.sin(2 * math.pi * 1.15 * t)
    bed_l = _one_pole_lowpass(bed_l * pulse, 1200.0)
    bed_r = _one_pole_lowpass(bed_r * pulse, 1200.0)
    save_stereo_mp3(np.stack([bed_l, bed_r], axis=1), bgm_dir / "subtle_bed.mp3", ffmpeg_bin)
    print(f"[ok] Synthesized 17 SFX clips in {sfx_dir} and 2 BGM tracks in {bgm_dir}")


def _gemini_post(payload: dict[str, Any], api_key: str) -> dict[str, Any]:
    headers = {
        "Content-Type": "application/json",
        "x-goog-api-key": api_key,
        "Api-Revision": GEMINI_API_REVISION,
    }
    body = json.dumps(payload).encode("utf-8")
    for attempt in range(7):
        req = urllib.request.Request(GEMINI_INTERACTIONS_URL, data=body, headers=headers, method="POST")
        try:
            with urllib.request.urlopen(req, timeout=90) as resp:
                return json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as exc:
            detail = exc.read().decode("utf-8", errors="replace")[:400]
            if exc.code == 429 and attempt < 6:
                if "per day" in detail.lower() or re.search(r"retry in \d+h", detail, re.IGNORECASE):
                    raise RuntimeError(f"Gemini daily quota exhausted: {detail}") from exc
                m = re.search(r"retry in (\d+(?:\.\d+)?)s", detail, re.IGNORECASE)
                wait_s = min(65.0, float(m.group(1)) + 3.0) if m else 20.0
                print(f"[rate-limit] Waiting {wait_s:.0f}s...", file=sys.stderr, flush=True)
                time.sleep(wait_s)
                continue
            if exc.code in (500, 502, 503, 504) and attempt < 6:
                time.sleep(5.0 * (attempt + 1))
                continue
            raise RuntimeError(f"Gemini HTTP {exc.code}: {detail}") from exc
        except (urllib.error.URLError, ConnectionError, TimeoutError, OSError) as exc:
            if attempt < 6:
                wait_s = min(20.0, 3.0 * (attempt + 1))
                print(f"[net-retry] {type(exc).__name__}: {exc}; waiting {wait_s:.0f}s...", file=sys.stderr, flush=True)
                time.sleep(wait_s)
                continue
            raise RuntimeError(f"Gemini network error: {exc}") from exc
    raise RuntimeError("Gemini API failed after retries.")


def _parse_sec(raw: Any) -> float:
    if isinstance(raw, (int, float)):
        return float(raw)
    return float(str(raw).rstrip("sS").strip() or 0.0)


def _build_af_chain(atempo: float, tight_tail: bool) -> str:
    tail_thresh = "-36dB" if tight_tail else "-42dB"
    tail_dur = "0.004" if tight_tail else "0.01"
    filters = [
        "silenceremove=start_periods=1:start_silence=0.01:start_threshold=-45dB",
        f"areverse,silenceremove=start_periods=1:start_silence={tail_dur}:start_threshold={tail_thresh},areverse",
    ]
    if abs(atempo - 1.0) > 1e-4:
        filters.append(f"atempo={atempo:.4f}")
    return ",".join(filters)


def synth_beat_gemini(
    beat_idx: int,
    tts_text: str,
    out_mp3: Path,
    voice: str,
    style: str,
    ffmpeg_bin: str,
    ffprobe_bin: str,
    api_key: str,
    skip_existing: bool,
    tts_model: str,
    atempo: float,
    tight_tail: bool,
) -> tuple[list[dict[str, Any]], float]:
    words_cache = out_mp3.with_suffix(".words.json")
    if skip_existing and out_mp3.exists() and words_cache.exists():
        return json.loads(words_cache.read_text(encoding="utf-8")), round(probe_duration(out_mp3, ffprobe_bin), 4)

    if not (skip_existing and out_mp3.exists()):
        payload = {
            "model": tts_model,
            "input": [
                {
                    "type": "user_input",
                    "content": [
                        {
                            "type": "text",
                            "text": tts_text,
                            "annotations": [{"type": "speech_metadata", "style": style}],
                        }
                    ],
                }
            ],
            "response_format": {"type": "audio"},
            "generation_config": {"speech_config": [{"voice": voice}]},
        }
        res = _gemini_post(payload, api_key)
        raw_b64 = None
        for step in res.get("steps", []):
            if step.get("type") == "model_output":
                for c in step.get("content", []):
                    if c.get("type") == "audio" and c.get("data"):
                        raw_b64 = c["data"]
        if not raw_b64:
            raise RuntimeError(f"Beat {beat_idx}: Gemini returned no audio.")
        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp:
            tmp_in = Path(tmp.name)
        try:
            tmp_in.write_bytes(base64.b64decode(raw_b64))
            subprocess.run(
                [
                    ffmpeg_bin,
                    "-y",
                    "-v",
                    "error",
                    "-i",
                    str(tmp_in),
                    "-af",
                    _build_af_chain(atempo, tight_tail),
                    "-ac",
                    "2",
                    "-ar",
                    str(SR),
                    "-b:a",
                    "192k",
                    str(out_mp3),
                ],
                check=True,
            )
        finally:
            tmp_in.unlink(missing_ok=True)

    dur_s = round(probe_duration(out_mp3, ffprobe_bin), 4)
    tr_payload = {
        "model": GEMINI_TRANSCRIBE_MODEL,
        "input": [{"type": "audio", "data": base64.b64encode(out_mp3.read_bytes()).decode("ascii"), "mime_type": "audio/mp3"}],
        "generation_config": {"transcription_config": {"mode": "verbatim", "timestamp_granularities": ["word"]}},
    }
    tr = _gemini_post(tr_payload, api_key)
    words: list[dict[str, Any]] = []
    for step in tr.get("steps", []):
        for c in step.get("content", []):
            for ann in c.get("annotations", []):
                if ann.get("type") == "word_info" and ann.get("text"):
                    s = _parse_sec(ann.get("start_offset", 0))
                    e = _parse_sec(ann.get("end_offset", s + 0.14))
                    words.append({"text": ann["text"], "start": round(s, 3), "end": round(e, 3)})
    words_cache.write_text(json.dumps(words, ensure_ascii=False), encoding="utf-8")
    print(f"[gemini-tts:{tts_model}:{voice}] beat {beat_idx:02d}: {dur_s:.2f}s ({len(words)} words) -> {out_mp3.name}", flush=True)
    return words, dur_s


async def synth_beat_edge(
    beat_idx: int,
    tts_text: str,
    out_mp3: Path,
    ffmpeg_bin: str,
    ffprobe_bin: str,
    atempo: float,
    tight_tail: bool,
) -> tuple[list[dict[str, Any]], float]:
    import edge_tts

    words: list[dict[str, Any]] = []
    raw = bytearray()
    comm = edge_tts.Communicate(tts_text, voice="id-ID-ArdiNeural", rate="+4%", boundary="WordBoundary")
    async for ch in comm.stream():
        if ch["type"] == "audio":
            raw.extend(ch["data"])
        elif ch["type"] == "WordBoundary":
            s = ch["offset"] / 10_000_000.0
            d = ch["duration"] / 10_000_000.0
            scale = 1.0 / atempo if abs(atempo - 1.0) > 1e-4 else 1.0
            words.append({"text": ch["text"], "start": round(s * scale, 3), "end": round((s + d) * scale, 3)})
    with tempfile.NamedTemporaryFile(suffix=".mp3", delete=False) as tmp:
        tmp_raw = Path(tmp.name)
    try:
        tmp_raw.write_bytes(raw)
        subprocess.run(
            [
                ffmpeg_bin,
                "-y",
                "-v",
                "error",
                "-i",
                str(tmp_raw),
                "-af",
                _build_af_chain(atempo, tight_tail),
                "-ac",
                "2",
                "-ar",
                str(SR),
                "-b:a",
                "192k",
                str(out_mp3),
            ],
            check=True,
        )
    finally:
        tmp_raw.unlink(missing_ok=True)
    dur_s = round(probe_duration(out_mp3, ffprobe_bin), 4)
    print(f"[edge-tts] beat {beat_idx:02d}: {dur_s:.2f}s ({len(words)} words) -> {out_mp3.name}", flush=True)
    return words, dur_s


async def run(args: argparse.Namespace) -> None:
    proj = Path(args.project).resolve()
    audio_dir = proj / "assets" / "audio"
    audio_dir.mkdir(parents=True, exist_ok=True)

    ffmpeg_bin = args.ffmpeg or resolve_binary("ffmpeg", FALLBACK_FFMPEG)
    ffprobe_bin = args.ffprobe or resolve_binary("ffprobe", FALLBACK_FFPROBE)

    if not args.vo_only:
        generate_sfx_and_music(proj, ffmpeg_bin)
    if args.sfx_only:
        return

    items = json.loads(Path(args.scripts_json).read_text(encoding="utf-8-sig"))
    api_key = os.environ.get("GEMINI_API_KEY", "")
    provider = args.provider
    if provider == "gemini" and not api_key:
        print("[warn] GEMINI_API_KEY missing -> falling back to edge-tts", file=sys.stderr)
        provider = "edge"

    tts_model = args.tts_model
    beats_meta: list[dict[str, Any]] = []
    cursor = 0.0
    total_beats = len(items)
    for idx, item in enumerate(items, start=1):
        is_last = idx == total_beats
        beat_id = item.get("id", f"beat_{idx:02d}")
        display_text = str(item["text"]).strip()
        tts_text = str(item.get("ttsText", display_text)).strip()
        lead_in = float(item.get("leadIn", 0.08))
        pause = 0.0 if (args.seamless_loop and is_last) else float(item.get("pause", 0.14))
        min_slot = float(item.get("minDuration", 0.0))
        style = str(item.get("style", args.style))
        tight_tail = bool(args.seamless_loop and is_last)
        mp3_path = audio_dir / f"vo_beat{idx:02d}.mp3"

        if provider == "gemini":
            try:
                words, vo_dur = synth_beat_gemini(
                    idx, tts_text, mp3_path, args.voice, style, ffmpeg_bin, ffprobe_bin,
                    api_key, args.skip_existing, tts_model, args.atempo, tight_tail,
                )
            except RuntimeError as exc:
                if "daily quota exhausted" in str(exc).lower() and tts_model == GEMINI_TTS_MODEL:
                    print(f"[quota-switch] {GEMINI_TTS_MODEL} daily quota reached -> switching to {GEMINI_TTS_LITE_MODEL}", file=sys.stderr, flush=True)
                    tts_model = GEMINI_TTS_LITE_MODEL
                    words, vo_dur = synth_beat_gemini(
                        idx, tts_text, mp3_path, args.voice, style, ffmpeg_bin, ffprobe_bin,
                        api_key, args.skip_existing, tts_model, args.atempo, tight_tail,
                    )
                else:
                    raise
        else:
            words, vo_dur = await synth_beat_edge(
                idx, tts_text, mp3_path, ffmpeg_bin, ffprobe_bin, args.atempo, tight_tail
            )

        slot_dur = snap_frame(max(min_slot, lead_in + vo_dur + pause), args.fps)
        vo_start = round(cursor + lead_in, 4)
        beats_meta.append(
            {
                "index": idx,
                "id": beat_id,
                "src": f"assets/audio/vo_beat{idx:02d}.mp3",
                "slotStart": round(cursor, 4),
                "slotDuration": slot_dur,
                "slotEnd": round(cursor + slot_dur, 4),
                "voStart": vo_start,
                "voDuration": vo_dur,
                "text": display_text,
                "ttsText": tts_text,
                "words": words,
            }
        )
        cursor = round(cursor + slot_dur, 4)

    total_dur = snap_frame(cursor, args.fps)
    out_json = audio_dir / "vo_timeline.json"
    out_json.write_text(
        json.dumps(
            {
                "provider": provider,
                "ttsModel": tts_model if provider == "gemini" else "edge-tts",
                "voice": args.voice,
                "fps": args.fps,
                "atempo": args.atempo,
                "seamlessLoop": bool(args.seamless_loop),
                "totalDuration": total_dur,
                "beats": beats_meta,
            },
            indent=2,
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )
    print(f"[done] Wrote {out_json} (beats={len(beats_meta)}, totalDuration={total_dur:.4f}s)")


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser(description="Synthesize Indonesian Puck VO + procedural SFX/music for 3D shader & hybrid reels.")
    p.add_argument("--project", required=True)
    p.add_argument("--scripts-json", default="")
    p.add_argument("--provider", choices=("gemini", "edge"), default="gemini")
    p.add_argument("--voice", default="Puck")
    p.add_argument("--tts-model", default=GEMINI_TTS_MODEL)
    p.add_argument("--style", default=DEFAULT_STYLE)
    p.add_argument("--fps", type=int, default=30)
    p.add_argument("--atempo", type=float, default=1.0)
    p.add_argument("--seamless-loop", action="store_true")
    p.add_argument("--ffmpeg", default="")
    p.add_argument("--ffprobe", default="")
    p.add_argument("--skip-existing", action="store_true")
    p.add_argument("--sfx-only", action="store_true")
    p.add_argument("--vo-only", action="store_true")
    args = p.parse_args()
    asyncio.run(run(args))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
