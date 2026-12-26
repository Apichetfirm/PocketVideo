#!/usr/bin/env python3
"""Generate an original PocketVideo application mark for Windows and macOS.

Source-only, deterministic build step. No downloaded images, icon fonts, or
third-party brand assets. The desktop window uses the same geometric mark.
"""
from __future__ import annotations

import platform
from pathlib import Path
import subprocess

from PIL import Image, ImageDraw


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "assets"


def _vgrad(n: int, top: tuple, bottom: tuple) -> Image.Image:
    g = Image.new("RGBA", (n, n), (0, 0, 0, 0))
    d = ImageDraw.Draw(g)
    for y in range(n):
        k = y / max(n - 1, 1)
        rgb = tuple(round(a * (1 - k) + b * k) for a, b in zip(top, bottom))
        d.line((0, y, n, y), fill=(*rgb, 255))
    return g


def render_icon() -> Image.Image:
    """Graphite Gold mark: graphite tile, solid gold screen, play cut-out."""
    n = 1024
    s = n / 100
    tile = Image.new("L", (n, n))
    ImageDraw.Draw(tile).rounded_rectangle((4 * s, 4 * s, 96 * s, 96 * s), radius=24 * s, fill=255)
    canvas = Image.new("RGBA", (n, n), (0, 0, 0, 0))
    canvas.paste(_vgrad(n, (38, 38, 42), (14, 14, 16)), (0, 0), tile)
    screen = Image.new("L", (n, n))
    sd = ImageDraw.Draw(screen)
    sd.rounded_rectangle((20 * s, 24 * s, 80 * s, 76 * s), radius=12 * s, fill=255)
    sd.polygon(((43 * s, 35 * s), (43 * s, 65 * s), (67 * s, 50 * s)), fill=0)
    canvas.paste(_vgrad(n, (226, 192, 120), (176, 132, 62)), (0, 0), screen)
    return canvas


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    image = render_icon()
    image.resize((256, 256), Image.Resampling.LANCZOS).save(OUT / "pocketvideo.png")
    sizes = (16, 24, 32, 48, 64, 128, 256)
    image.save(OUT / "pocketvideo.ico", format="ICO", sizes=[(x, x) for x in sizes])

    if platform.system() == "Darwin":
        iconset = OUT / "pocketvideo.iconset"
        iconset.mkdir(parents=True, exist_ok=True)
        for n in (16, 32, 128, 256, 512):
            image.resize((n, n), Image.Resampling.LANCZOS).save(
                iconset / f"icon_{n}x{n}.png"
            )
            image.resize((n * 2, n * 2), Image.Resampling.LANCZOS).save(
                iconset / f"icon_{n}x{n}@2x.png"
            )
        subprocess.run(
            ["iconutil", "-c", "icns", str(iconset), "-o", str(OUT / "pocketvideo.icns")],
            check=True,
        )
    print(f"Generated PocketVideo icon assets in {OUT}")


if __name__ == "__main__":
    main()
