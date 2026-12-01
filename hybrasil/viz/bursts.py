# SPDX-FileCopyrightText: 2026 Cade Summers
# SPDX-License-Identifier: AGPL-3.0-or-later
"""Nearest Bursts: where fast radio bursts and gamma-ray bursts come from, seen from the Sun.

A listed *view* under its own System Type (Bursts), built like Nearest Galaxies (`galaxies.py`) from
`models.Burst` rows of three workbook tabs, in million light years (Mly) with the Sun at the origin
on galactic axes.  A burst is one marker: a disc for a fast radio burst source, a diamond for a
gamma-ray burst, a square for a magnetar giant flare, hollow where its distance or origin is in
doubt.  Nothing moves and nothing has a size: a burst is a direction and a distance.
`overlay_traces()` gives the same markers in kly for the Nearest Galaxies view.
See docs/architecture/bursts.md.
"""

from __future__ import annotations

import math

import plotly.graph_objects as go

from ..data.builtin_systems import system_id_for_host
from ..models.burst import Burst
from . import themes
from .brightest_stars import sphere_trace
from .star_motion import REFERENCE, SUN_COLOUR, SUN_NAME

VIEW_KEY = "nearest-bursts"
VIEW_NAME = "Nearest Bursts (FRBs and GRBs)"
UNITS = "Mly"
MARGIN = 1.1
REFERENCE_FRACTION = 0.82
KLY_PER_MLY = 1000.0

# Legend groups, in legend order: (kind, class) -> (title, colour).  A class the tabs gain later
# falls to its kind's last entry.
CLASS_GROUPS = {
    ("frb", "repeater"): ("FRB sources: repeaters", "#3DDBD9"),
    ("frb", "one-off so far"): ("FRB sources: one burst so far", "#7AA8FF"),
    ("grb", "long"): ("GRBs: long (a collapsing star)", "#FF9F6B"),
    ("grb", "short"): ("GRBs: short (a merger)", "#FFD166"),
    ("grb", "long-duration merger"): ("GRBs: long, from a merger", "#FF6BB5"),
    ("grb", "X-ray flash"): ("GRBs: X-ray flash", "#C792EA"),
    ("flare", "giant flare"): ("Magnetar giant flares", "#B8F36B"),
}
FALLBACK = {"frb": ("frb", "one-off so far"), "grb": ("grb", "long"), "flare": ("flare", "giant flare")}
GROUP_HEADING = "Bursts by class"
KIND_NAMES = {"frb": "fast radio burst source", "grb": "gamma-ray burst", "flare": "magnetar giant flare"}
SYMBOL = {"frb": "circle", "grb": "diamond", "flare": "square"}
SIZE = {"frb": 5.0, "grb": 6.0, "flare": 6.0}
RING_SIZE, RING_WIDTH = 7.0, 1.5
# A gamma-ray burst seen with its supernova or kilonova carries a white edge.
SEEN_EDGE, SEEN_WIDTH = "#FFFFFF", 1.0
SUN_SIZE = 7.0
SUN_ZOOM_MLY = 0.06

COMPRESS_SET = "compress-distances"
# Small against the nearest burst (0.03 Mly), so the map is a logarithm all the way in: the Milky
# Way's magnetars are drawn a tenth of the way out, not on top of the Sun.
COMPRESS_R0_MLY = 0.01
SHELLS_MLY = (0.1, 10.0, 100.0, 1000.0)
SPHERE_MLY = 5000.0
LINES_SET = "sun-lines"
PLANE_NAME = "Plane of the Milky Way"
PLANE_COLOUR = "#88CCFF"
# The set of the Nearest Galaxies view that shows the bursts inside it.
OVERLAY_SET = "bursts"
OVERLAY_HEADING = "Bursts and magnetar flares"


def group_of(b: Burst) -> tuple[str, str]:
    """(legend title, colour) for a burst."""
    key = (b.kind, b.cls)
    return CLASS_GROUPS.get(key) or CLASS_GROUPS[FALLBACK[b.kind]]


def has_position(b: Burst) -> bool:
    return None not in (b.x_mly, b.y_mly, b.z_mly)


def counterpart(b: Burst) -> str:
    return str(b.measures.get("supernova / kilonova") or "")


def marker(b: Burst) -> dict:
    """The Plotly marker of a burst: shape by kind, colour by class, a ring where it is not firm."""
    _, colour = group_of(b)
    if not b.firm:
        # Never smaller than RING_SIZE: a ring drawn smaller closes up into a dot.
        return dict(size=max(SIZE[b.kind], RING_SIZE), symbol=SYMBOL[b.kind], color="rgba(0,0,0,0)",
                    line=dict(width=RING_WIDTH, color=colour))
    seen = b.kind == "grb" and counterpart(b)
    return dict(size=SIZE[b.kind], symbol=SYMBOL[b.kind], color=colour,
                line=dict(width=SEEN_WIDTH, color=SEEN_EDGE) if seen else dict(width=0))


def _marker_trace(b: Burst, scale: float, meta: dict | None = None) -> go.Scatter3d:
    title, _ = group_of(b)
    return go.Scatter3d(
        x=[b.x_mly * scale], y=[b.y_mly * scale], z=[b.z_mly * scale], mode="markers", name=b.name,
        marker=marker(b), showlegend=False, hoverinfo="name", legendgroup=title,
        legendgrouptitle=dict(text=title), meta=meta)


def _order(bursts: list[Burst]) -> list[Burst]:
    keys = list(CLASS_GROUPS.values())
    return sorted(bursts, key=lambda b: (keys.index(group_of(b)), b.distance_mly or 0.0))


def _circle(radius: float, steps: int = 180):
    return [(radius * math.cos(2 * math.pi * s / steps), radius * math.sin(2 * math.pi * s / steps), 0.0)
            for s in range(steps + 1)]


def build_bursts_figure(bursts: dict[str, list[Burst]], source: str = "") -> tuple[go.Figure, dict]:
    """(figure, body info) for the three tabs' bursts, with the Sun at the origin."""
    placed = _order([b for kind in ("frb", "grb", "flare") for b in bursts.get(kind, []) if has_position(b)])
    far = max(placed, key=lambda b: b.distance_mly or 0.0)
    half = far.distance_mly * MARGIN

    traces = [go.Scatter3d(
        x=[0.0], y=[0.0], z=[0.0], mode="markers+text", name=SUN_NAME, text=[SUN_NAME],
        marker=dict(size=SUN_SIZE, color=SUN_COLOUR, line=dict(width=0)), showlegend=True, hoverinfo="name",
    )]
    traces += [_marker_trace(b, 1.0) for b in placed]
    for b in placed:
        _, colour = group_of(b)
        traces.append(go.Scatter3d(
            x=[0.0, b.x_mly], y=[0.0, b.y_mly], z=[0.0, b.z_mly], mode="lines", name=f"{b.name} line of sight",
            line=dict(color=colour, width=1), opacity=0.35, showlegend=False, hoverinfo="skip",
            meta={"owner": b.name, "optional": LINES_SET}))
    for name, axis, colour in REFERENCE:
        tip = tuple(a * half * REFERENCE_FRACTION for a in axis)
        traces.append(go.Scatter3d(
            x=[0, tip[0]], y=[0, tip[1]], z=[0, tip[2]], mode="lines+text", name=name, text=["", name],
            line=dict(color=colour, width=2, dash="dash"), opacity=0.6, showlegend=True, hoverinfo="skip"))
    ring = _circle(SPHERE_MLY)
    traces.append(go.Scatter3d(
        x=[p[0] for p in ring], y=[p[1] for p in ring], z=[p[2] for p in ring], mode="lines", name=PLANE_NAME,
        line=dict(color=PLANE_COLOUR, width=1), opacity=0.45, showlegend=True, hoverinfo="skip"))
    traces.append(sphere_trace(SPHERE_MLY, False, UNITS))
    traces += [sphere_trace(r, True, UNITS) for r in SHELLS_MLY]

    n = {k: sum(1 for b in placed if b.kind == k) for k in ("frb", "grb", "flare")}
    doubt = sum(1 for b in placed if not b.firm)
    title = (f"{VIEW_NAME} — {n['frb']} fast radio burst sources, {n['grb']} gamma-ray bursts and {n['flare']} "
             f"magnetar giant flares, out to {far.distance_mly:,.0f} Mly ({far.name}) · the nearest with a known "
             f"distance, not the nearest there are · {doubt} hollow: distance or origin in doubt"
             + (f" · {source}" if source else ""))
    shells = ", ".join(f"{r:,.0f}" for r in SHELLS_MLY)
    sets = [
        {"key": COMPRESS_SET, "label": "Compress distances",
         "title": "Draw each burst at the logarithm of its distance, in its true direction, so the Milky Way's "
                  f"magnetars and the far gamma-ray bursts share the screen; shells mark {shells} Mly"},
        {"key": LINES_SET, "label": "Lines from the Sun",
         "title": "A line from the Sun to each burst: the direction its light came from"},
    ]
    meta = {
        "units": UNITS, "view": VIEW_KEY, "group_heading": GROUP_HEADING,
        # No Milky Way backdrop: at this scale the whole galaxy is a point at the origin.
        "sky": None,
        "compress": {"set": COMPRESS_SET, "r0": COMPRESS_R0_MLY},
        "optional_sets": [dict(o, default=False, menu="features") for o in sets],
    }
    fig = go.Figure(data=traces)
    fig.update_layout(
        title=dict(text=title, font=dict(color=themes.FONT_COLOR, size=16)),
        scene=themes.make_scene_style(half, half, half),
        meta=meta,
        **themes.LAYOUT_DEFAULTS,
    )
    return fig, bursts_info(placed, {k: len(v) for k, v in bursts.items()})


# ── the Nearest Galaxies overlay ───────────────────────────────────────────

def overlay_traces(bursts: dict[str, list[Burst]], limit_kly: float) -> tuple[list[go.Scatter3d], dict]:
    """(marker traces in kly, info entries) for the bursts within `limit_kly` of the Sun.

    Each trace belongs to the optional set OVERLAY_SET, so the Nearest Galaxies view shows it
    only while that switch is on.
    """
    near = _order([b for kind in ("frb", "grb", "flare") for b in bursts.get(kind, [])
                   if has_position(b) and (b.distance_mly or 0.0) * KLY_PER_MLY <= limit_kly])
    traces = [_marker_trace(b, KLY_PER_MLY, {"optional": OVERLAY_SET}) for b in near]
    info = bursts_info(near, {k: len(v) for k, v in bursts.items()}, unit="kly")
    info.pop(SUN_NAME, None)
    return traces, info


# ── the info panel ─────────────────────────────────────────────────────────

def _length(mly: float, unit: str) -> str:
    v = mly * KLY_PER_MLY if unit == "kly" else mly
    return f"{v:,.0f} {unit}" if abs(v) >= 1000 else f"{v:,.4g} {unit}"


def burst_rows(b: Burst, n: int, unit: str = UNITS) -> list[list]:
    """[label, value, note] rows for one burst's info panel, lengths in `unit` ("Mly" or "kly")."""
    m, src = b.measures, b.sources
    rows = [["Kind", KIND_NAMES[b.kind], ""],
            ["Class", b.cls or "no data", src.get("class source", "")],
            ["Distance confidence" if b.kind != "flare" else "Confidence", b.confidence or "no data",
             "" if b.firm else "drawn hollow: the host, the redshift or the origin is in doubt"]]
    if b.rank is not None:
        rows.append(["Distance rank", f"{b.rank} of {n}", f"1 = nearest the Sun, among the {KIND_NAMES[b.kind]}s"])
    spread = ""
    if b.distance_low_mly is not None and b.distance_high_mly is not None:
        spread = f" ({_length(b.distance_low_mly, unit)} to {_length(b.distance_high_mly, unit)})"
    rows.append(["Distance", f"{_length(b.distance_mly, unit)}{spread}",
                 b.basis + (" · where it is now, not how far its light travelled" if b.redshift is not None else "")])
    z = b.redshift if b.redshift is not None else m.get("redshift implied by distance")
    if z is not None:
        rows.append(["Redshift", f"{z:g}", "" if b.redshift is not None else "implied by the distance on file"])
    if b.lookback_myr is not None:
        rows.append(["Light-travel time", f"{b.lookback_myr:,.0f} million years", "how long ago it happened"])
    if b.l_deg is not None and b.b_deg is not None:
        rows.append(["Galactic position", f"l {b.l_deg:.2f}°, b {b.b_deg:+.2f}°",
                     f"RA {b.ra_deg:.3f}°, Dec {b.dec_deg:+.3f}°" if b.ra_deg is not None else ""])
    if b.host:
        rows.append(["Host galaxy", b.host, ""])
    if b.kind == "flare" and m.get("magnetar"):
        rows.append(["Magnetar", str(m["magnetar"]), ""])
    if b.date:
        when = f"{b.date} {m['time (utc)']} UTC" if m.get("time (utc)") else b.date
        rows.append(["First detected" if b.kind == "frb" else "Date", when, ""])
    if m.get("dispersion measure (pc/cm3)") is not None:
        rows.append(["Dispersion measure", f"{m['dispersion measure (pc/cm3)']:,.1f} pc/cm³",
                     "how much gas the burst crossed: " + src.get("dispersion measure source", "")])
    if m.get("duration t90 (s)") is not None:
        rows.append(["Duration (T90)", f"{m['duration t90 (s)']:,.3g} s", "the time 90% of its gamma rays took"])
    if m.get("fluence (erg/cm2)") is not None:
        rows.append(["Fluence", f"{m['fluence (erg/cm2)']:.2e} erg/cm²", "energy received here, per unit area"])
    if m.get("found by"):
        rows.append(["Found by", str(m["found by"]), ""])
    if counterpart(b):
        rows.append(["Seen with it", counterpart(b), src.get("supernova / kilonova source", "")])
    if b.notes:
        rows.append(["Notes", b.notes, ""])
    cite = src.get("event source") or src.get("position source")
    if cite:
        rows.append(["Source", cite, src.get("distance source", "")])
    return rows


def bursts_info(bursts: list[Burst], totals: dict, unit: str = UNITS) -> dict:
    """Body name -> info-panel entry, keyed as the figure names the markers."""
    out = {SUN_NAME: {
        "rows": [["Position", "the origin", "every distance here is measured from the Sun"],
                 ["Scale", "1 Mly = 1,000,000 light years", "the Milky Way is 0.1 Mly across"]],
        "zoom_half": SUN_ZOOM_MLY, "sources": [], "goto": system_id_for_host("Sun")}}
    scale = KLY_PER_MLY if unit == "kly" else 1.0
    for b in bursts:
        out[b.name] = {"rows": burst_rows(b, totals.get(b.kind, 0), unit),
                       "zoom_half": max(0.08 * (b.distance_mly or 0.0), 0.004) * scale, "sources": []}
    return out
