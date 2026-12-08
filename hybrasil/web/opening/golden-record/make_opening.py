# SPDX-FileCopyrightText: 2026 Cade Summers
# SPDX-License-Identifier: AGPL-3.0-or-later
"""Make the Golden Record opening's slides and opening.json from NASA's photograph.

    python hybrasil/web/opening/golden-record/make_opening.py path/to/voyager-record-cover-446eb9.jpg

The photograph is NASA/JPL-Caltech's of the Voyager Golden Record's cover (`marks.json`, "photo":
its page, its file and the file's SHA-256, which is checked).  It is square, the record on black.
Each slide is the whole photograph on a canvas of its own shape, the rest filled with the
photograph's own background, so the record is never cropped by a window near that shape.

`marks.json` holds two points of the photograph, in its pixels: the centre of the pulsar map,
where its fifteen lines meet, and the far end of the long line to the Galaxy's centre.  They
were read off the photograph by eye; `centre()` then moves the first to where the lines are
sharpest.  The viewer lays the scene under the picture by those two points alone: the Sun
under the first, the Galaxy's centre under the second.

The script also measures the direction of every etched line, counterclockwise from the line to
the Galaxy's centre, and writes them to opening.json ("lines"): `tests/test_voyager_map.py`
holds each map pulsar's galactic longitude against them.

Needs pillow and numpy, for the conversion only.
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

HERE = Path(__file__).resolve().parent
# name -> (width, height, the photograph's side as a fraction of the canvas's shorter side)
SLIDES = {"mobile": (1080, 1920, 0.90), "standard": (2560, 1440, 0.95), "ultrawide": (3440, 1474, 0.95)}
QUALITY = 82
FEATHER = 0.03                  # of the photograph's side: where its edge fades into the fill
PEAK = 12.0                     # a line: this much brighter than the metal round it
INNER, OUTER = 60, 150          # px from the centre: where every line is drawn, the short ones too


def brightness(photo: Image.Image) -> np.ndarray:
    return np.asarray(photo.convert("RGB")).astype(float).max(axis=2)


def ring(im: np.ndarray, cx: float, cy: float, angles: np.ndarray, radii: np.ndarray) -> np.ndarray:
    """Mean brightness along each direction from (cx, cy); an angle is counterclockwise on screen."""
    x = cx + np.outer(np.cos(angles), radii)
    y = cy - np.outer(np.sin(angles), radii)
    return im[np.round(y).astype(int), np.round(x).astype(int)].mean(axis=1)


def centre(im: np.ndarray, near: tuple[float, float]) -> tuple[float, float]:
    """The point within 8 px of `near` from which the lines are sharpest in angle."""
    angles, radii = np.radians(np.arange(0, 360, 0.2)), np.arange(50, 160, 2.0)
    return max(((float(ring(im, cx, cy, angles, radii).var()), float(cx), float(cy))
                for cx in np.arange(near[0] - 8, near[0] + 8.5, 1.0)
                for cy in np.arange(near[1] - 8, near[1] + 8.5, 1.0)))[1:]


def line_angles(im: np.ndarray, c: tuple[float, float], gc: tuple[float, float]) -> list[float]:
    """Each etched line's direction, in degrees counterclockwise from the line to the Galaxy's centre."""
    roll = np.degrees(np.arctan2(c[1] - gc[1], gc[0] - c[0]))
    step = 0.1
    theta = np.arange(0, 360, step)
    p = ring(im, c[0], c[1], np.radians(theta + roll), np.arange(INNER, OUTER, 1.0))
    k = 151
    padded = np.r_[p[-k:], p, p[:k]]
    q = p - np.array([np.median(padded[i:i + 2 * k + 1]) for i in range(len(p))])
    n = len(q)
    out = [float(round(theta[i], 1)) for i in range(n)
           if q[i] > PEAK and q[i] == q[np.arange(i - 15, i + 16) % n].max()]
    return [a for a in out if 3.0 < a < 357.0]         # not the line to the Galaxy's centre itself


def slide(photo: Image.Image, width: int, height: int, fraction: float):
    """(the slide, the photograph's left, top and side on it)."""
    side = round(min(width, height) * fraction)
    small = photo.resize((side, side), Image.LANCZOS)
    edge = np.asarray(photo.convert("RGB"))
    b = max(8, photo.width // 100)
    border = np.concatenate([edge[:b].reshape(-1, 3), edge[-b:].reshape(-1, 3),
                             edge[:, :b].reshape(-1, 3), edge[:, -b:].reshape(-1, 3)])
    fill = tuple(int(v) for v in np.median(border, axis=0))
    canvas = Image.new("RGB", (width, height), fill)
    f = max(2, round(side * FEATHER))
    mask = Image.new("L", (side, side), 0)
    mask.paste(255, (f, f, side - f, side - f))
    mask = mask.filter(ImageFilter.GaussianBlur(f / 2))
    left, top = (width - side) // 2, (height - side) // 2
    canvas.paste(small, (left, top), mask)
    return canvas, left, top, side, fill


def main():
    src = Path(sys.argv[1])
    marks = json.loads((HERE / "marks.json").read_text(encoding="utf-8"))
    digest = hashlib.sha256(src.read_bytes()).hexdigest()
    assert digest == marks["photo"]["sha256"], f"not the photograph marks.json was made from: {digest}"
    photo = Image.open(src).convert("RGB")
    assert photo.size == (marks["photo"]["width"], marks["photo"]["height"]), photo.size
    im = brightness(photo)
    c = centre(im, tuple(marks["centre"]))
    gc = tuple(marks["galactic_centre"])
    assert c == tuple(marks["centre"]), f"marks.json's centre is {marks['centre']}; the lines are sharpest at {c}"
    lines = line_angles(im, c, gc)
    slides = []
    for name, (width, height, fraction) in SLIDES.items():
        canvas, left, top, side, fill = slide(photo, width, height, fraction)
        canvas.save(HERE / f"{name}.webp", "WEBP", quality=QUALITY, method=6)
        k = side / photo.width

        def at(p):
            return {"x": round((left + p[0] * k) / width, 5), "y": round((top + p[1] * k) / height, 5)}
        slides.append({"name": name, "image": f"{name}.webp", "width": width, "height": height,
                       "mark": at(c), "ruler": at(gc), "colour": "#%02x%02x%02x" % fill})
    out = {"credit": marks["photo"]["credit"], "source": marks["photo"]["page"],
           "roll_deg": round(float(np.degrees(np.arctan2(c[1] - gc[1], gc[0] - c[0]))), 3),
           "lines": lines, "slides": slides}
    (HERE / "opening.json").write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
