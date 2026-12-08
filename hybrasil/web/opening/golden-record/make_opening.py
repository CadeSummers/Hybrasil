# SPDX-FileCopyrightText: 2026 Cade Summers
# SPDX-License-Identifier: AGPL-3.0-or-later
"""Make the Golden Record opening's slides and opening.json from NASA's photograph.

    python hybrasil/web/opening/golden-record/make_opening.py path/to/voyager-record-cover-446eb9.jpg

The photograph is NASA/JPL-Caltech's of the Voyager Golden Record's cover (`marks.json`, "photo":
its page, its file and the file's SHA-256, which is checked).  It is square, the record on black.
There is one picture, `record.webp`: the whole photograph at its own size, its edge feathered
into its own background, which the viewer fills the rest of the window with.  A slide is a way
of framing it for a window shape: `full`, the record's side as a fraction of the window's shorter
side when the opening starts on the whole cover, and `box`, the part of the picture, centred on
the pulsar map's centre, that the window then zooms in to and covers.  So the map's centre ends
at the centre of any window, and so does the Sun under it.  On the two wide slides the whole
map is in the box; on the upright one the long line to the Galaxy's centre runs off its right.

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
IMAGE = "record.webp"
# name -> (the window shape it is for, as width and height; px of the photograph from the map's
#          centre to the window's left and right edges once zoomed in; the whole record's side as a
#          fraction of the window's shorter side before that)
SLIDES = {"mobile": (1080, 1920, 480, 0.90), "standard": (2560, 1440, 1050, 0.95),
          "ultrawide": (3440, 1474, 1150, 0.95)}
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


def record(photo: Image.Image):
    """(the photograph, its edge feathered into its own background; that background)."""
    edge = np.asarray(photo)
    b = max(8, photo.width // 100)
    border = np.concatenate([edge[:b].reshape(-1, 3), edge[-b:].reshape(-1, 3),
                             edge[:, :b].reshape(-1, 3), edge[:, -b:].reshape(-1, 3)])
    fill = tuple(int(v) for v in np.median(border, axis=0))
    side = photo.width
    canvas = Image.new("RGB", (side, side), fill)
    f = max(2, round(side * FEATHER))
    mask = Image.new("L", (side, side), 0)
    mask.paste(255, (f, f, side - f, side - f))
    mask = mask.filter(ImageFilter.GaussianBlur(f / 2))
    canvas.paste(photo, (0, 0), mask)
    return canvas, fill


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
    canvas, fill = record(photo)
    canvas.save(HERE / IMAGE, "WEBP", quality=QUALITY, method=6)
    side = photo.width

    def at(p):
        return {"x": round(p[0] / side, 5), "y": round(p[1] / side, 5)}
    slides = [{"name": name, "image": IMAGE, "width": side, "height": side, "mark": at(c), "ruler": at(gc),
               "box": {"w": round(2 * half / side, 5), "h": round(2 * half * height / width / side, 5)},
               "full": full, "colour": "#%02x%02x%02x" % fill}
              for name, (width, height, half, full) in SLIDES.items()]
    out = {"credit": marks["photo"]["credit"], "source": marks["photo"]["page"],
           "roll_deg": round(float(np.degrees(np.arctan2(c[1] - gc[1], gc[0] - c[0]))), 3),
           "lines": lines, "slides": slides}
    (HERE / "opening.json").write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
