r"""Download pinned offline vendor assets (Three.js ES module + Kalam handwritten font)
into a HyperFrames project so preview, lint, and Google Colab T4 renders make zero network calls.

Usage:
  python fetch_vendor_assets.py --project ./my-project
"""

from __future__ import annotations

import argparse
import re
import urllib.request
from pathlib import Path

THREE_URLS = [
    "https://cdn.jsdelivr.net/npm/three@0.170.0/build/three.module.min.js",
    "https://unpkg.com/three@0.170.0/build/three.module.min.js",
]

GOOGLE_FONT_CSS_URL = "https://fonts.googleapis.com/css2?family=Kalam:wght@400;700&display=swap"
UA_WOFF2 = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
)


def download_bytes(url: str, headers: dict[str, str] | None = None) -> bytes:
    req = urllib.request.Request(url, headers=headers or {"User-Agent": UA_WOFF2})
    with urllib.request.urlopen(req, timeout=45) as resp:
        return resp.read()


def fetch_three(lib_dir: Path, force: bool = False) -> Path:
    lib_dir.mkdir(parents=True, exist_ok=True)
    target = lib_dir / "three.module.min.js"
    if target.exists() and target.stat().st_size > 200_000 and not force:
        print(f"[ok] Cached {target} ({target.stat().st_size:,} bytes)")
        return target

    last_err: Exception | None = None
    for url in THREE_URLS:
        try:
            data = download_bytes(url)
            if len(data) < 200_000:
                raise RuntimeError(f"Unexpected small response ({len(data)} bytes) from {url}")
            target.write_bytes(data)
            print(f"[ok] Downloaded {target} ({len(data):,} bytes) from {url}")
            return target
        except Exception as exc:  # noqa: BLE001
            last_err = exc
    raise RuntimeError(f"Failed to download Three.js bundle: {last_err}")


def fetch_kalam_fonts(fonts_dir: Path, force: bool = False) -> list[Path]:
    fonts_dir.mkdir(parents=True, exist_ok=True)
    expected = {
        "400": fonts_dir / "Kalam-Regular.woff2",
        "700": fonts_dir / "Kalam-Bold.woff2",
    }
    if all(p.exists() and p.stat().st_size > 5_000 for p in expected.values()) and not force:
        for p in expected.values():
            print(f"[ok] Cached {p} ({p.stat().st_size:,} bytes)")
        return list(expected.values())

    css = download_bytes(GOOGLE_FONT_CSS_URL, headers={"User-Agent": UA_WOFF2}).decode("utf-8")
    blocks = re.findall(r"/\*\s*latin\s*\*/\s*@font-face\s*\{([^}]+)\}", css, flags=re.IGNORECASE)
    if not blocks:
        blocks = re.findall(r"@font-face\s*\{([^}]+)\}", css)

    saved: list[Path] = []
    for block in blocks:
        m_w = re.search(r"font-weight:\s*(\d+)", block)
        m_u = re.search(r"url\((https://[^)]+\.woff2)\)", block)
        if not (m_w and m_u):
            continue
        weight = m_w.group(1)
        if weight not in expected:
            continue
        out_path = expected[weight]
        data = download_bytes(m_u.group(1))
        out_path.write_bytes(data)
        print(f"[ok] Downloaded {out_path.name} ({len(data):,} bytes)")
        saved.append(out_path)

    for weight, path in expected.items():
        if not path.exists():
            raise RuntimeError(f"Could not resolve Kalam weight {weight} woff2 from Google Fonts CSS.")
    return saved


def main() -> int:
    parser = argparse.ArgumentParser(description="Fetch offline Three.js + Kalam fonts for HyperFrames shader reels.")
    parser.add_argument("--project", required=True, help="Target HyperFrames project directory.")
    parser.add_argument("--force", action="store_true", help="Re-download even if cached.")
    args = parser.parse_args()

    proj = Path(args.project).resolve()
    fetch_three(proj / "assets" / "lib", force=args.force)
    fetch_kalam_fonts(proj / "assets" / "fonts", force=args.force)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
