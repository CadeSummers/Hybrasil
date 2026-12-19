# SPDX-FileCopyrightText: 2026 Cade Summers
# SPDX-License-Identifier: AGPL-3.0-or-later
"""Nearest Black Holes: the black holes nearest the Sun, and the candidates nearer still.

A listed *view* of its own kind ("black-holes", listed under the Other System Type), built like Nearest Bursts (`bursts.py`)
from `models.BlackHole` rows of two workbook tabs, in million light years (Mly) with the Sun at
the origin on galactic axes.  A black hole is one marker: a disc for a stellar-mass one, a diamond
for an intermediate-mass one, a square for a supermassive one, coloured by mass class.  A
candidate is the same marker hollow, as a candidate planet is, coloured by how it was put forward;
a disputed claim in a star cluster is a hollow diamond.
The rows run from 32 light years to 54 million.  The map opens at true distances, as every other
view does, with every stellar-mass row under the Sun's marker; Compress distances (Even more
features) spreads them out.
See docs/architecture/black-holes.md.
"""

from __future__ import annotations

import math

import plotly.graph_objects as go

from ..data import object_sources
from ..data.black_holes_loader import TABS
from ..data.builtin_systems import system_id_for_host
from ..models.black_hole import BlackHole
from . import themes
from .brightest_stars import sphere_trace
from .star_motion import REFERENCE, SUN_COLOUR, SUN_NAME

VIEW_KEY = "nearest-black-holes"
VIEW_NAME = "Nearest Black Holes"
UNITS = "Mly"
MLY_PER_LY = 1.0e-6
MARGIN = 1.1
REFERENCE_FRACTION = 0.82

STELLAR, INTERMEDIATE, SUPERMASSIVE = "Stellar mass", "Intermediate mass", "Supermassive"
# Legend groups, in legend order: key -> (title, colour).  A confirmed black hole's key is its mass
# class; a candidate's is how it was put forward (its Status).
GROUPS = {
    STELLAR: ("Confirmed: stellar mass", "#FFD166"),
    INTERMEDIATE: ("Confirmed: intermediate mass", "#3DDBD9"),
    SUPERMASSIVE: ("Confirmed: supermassive", "#FF6BB5"),
    # The 29 Gaia DR4 calls uncertain (arXiv:2612.04279, confidence level 2), added 18 Dec 2026.
    "gaia dr4 candidate": ("Candidates: Gaia DR4, uncertain", "#8FD3FF"),
    "survey candidate": ("Candidates: Gaia survey", "#FFE9A8"),
    "candidate": ("Candidates: single studies", "#FF9F6B"),
    "likely spurious": ("Candidates: likely spurious", "#9AA0B5"),
    # A cluster with a published claim of a central black hole that later work contests (5 Dec 2026).
    "disputed candidate": ("Candidates: disputed", "#C792EA"),
}
GROUP_HEADING = "Black holes by standing"
SYMBOL = {STELLAR: "circle", INTERMEDIATE: "diamond", SUPERMASSIVE: "square"}
SIZE = {STELLAR: 5.0, INTERMEDIATE: 6.0, SUPERMASSIVE: 7.0}
# A candidate's ring: never smaller than this, since a ring drawn smaller closes up into a dot.
RING_SIZE, RING_WIDTH = 7.0, 1.5
SUN_SIZE = 7.0
SUN_ZOOM_MLY = 0.00006

# Compress distances, off to begin with (the owner, 5 Dec 2026: as the other views open).  Small
# against the nearest row (32 ly), so the map is a logarithm all the way in.  The shells are drawn
# only while it is on.
COMPRESS_SET = "compress-distances"
COMPRESS_R0_MLY = 0.00001
SHELLS = ((0.0001, "100 light years"), (0.001, "1,000 light years"), (0.01, "10,000 light years"),
          (0.1, "100,000 light years"), (1.0, "1 million light years"), (10.0, "10 million light years"))
SPHERE_MLY = 50.0
LINES_SET = "sun-lines"
# Andromeda's distance: a sphere round the Sun at the distance of the Andromeda Galaxy, a yardstick
# for the reader and on to begin with.  The figure is the one the confirmed tab holds for the
# galaxy's nucleus, so the map agrees with itself, but the sphere is the Sun's, not that marker's:
# hiding the black hole leaves it drawn (the owner, 5 Dec 2026).
ANDROMEDA_SET = "andromeda-distance"
ANDROMEDA_NUCLEUS = "M31 / Andromeda (NGC 224) nucleus"
ANDROMEDA_COLOUR = "#B8A6FF"
PLANE_NAME = "Plane of the Milky Way"
PLANE_COLOUR = "#88CCFF"
# The Milky Way's disc, as a ring about its centre: the 100 Nearest Galaxies tab's diameter, about
# the place of the galaxy's own black hole on this tab.
MILKY_WAY_NAME = "Edge of the Milky Way's disc"
MILKY_WAY_RADIUS_MLY = 0.0437
MILKY_WAY_NUCLEUS = "Milky Way nucleus"
# Size by mass: the logarithm of the mass, from 3 solar masses up.
SIZE_SET = "size-by-mass"
SIZE_RANGE = (3.0, 15.0)
SIZE_ZERO_LOG = 0.5
SIZE_PER_DEX = 1.25


def group_key(h: BlackHole) -> str:
    if h.confirmed:
        return h.mass_class if h.mass_class in GROUPS else STELLAR
    status = h.status.strip().lower()
    return status if status in GROUPS else "candidate"


def group_of(h: BlackHole) -> tuple[str, str]:
    """(legend title, colour) for a black hole or a candidate."""
    return GROUPS[group_key(h)]


def has_position(h: BlackHole) -> bool:
    return None not in (h.x_ly, h.y_ly, h.z_ly, h.distance_ly)


def position(h: BlackHole) -> tuple[float, float, float]:
    """Where it is, in the scene's Mly."""
    return (h.x_ly * MLY_PER_LY, h.y_ly * MLY_PER_LY, h.z_ly * MLY_PER_LY)


def marker(h: BlackHole) -> dict:
    """The Plotly marker: shape by mass class, colour by group, hollow where it is not confirmed."""
    _, colour = group_of(h)
    symbol = SYMBOL.get(h.mass_class, "circle")
    size = SIZE.get(h.mass_class, SIZE[STELLAR])
    if not h.confirmed:
        return dict(size=max(size, RING_SIZE), symbol=symbol, color="rgba(0,0,0,0)",
                    line=dict(width=RING_WIDTH, color=colour))
    return dict(size=size, symbol=symbol, color=colour, line=dict(width=0))


def mass_size(h: BlackHole):
    """Marker size by the logarithm of the mass, or None where the tab gives no single figure."""
    if not h.mass_msun or h.mass_msun <= 0:
        return None
    lo, hi = SIZE_RANGE
    size = lo + SIZE_PER_DEX * (math.log10(h.mass_msun) - SIZE_ZERO_LOG)
    return round(max(lo if h.confirmed else RING_SIZE, min(hi, size)), 2)


def _order(holes: list[BlackHole]) -> list[BlackHole]:
    keys = list(GROUPS)
    return sorted(holes, key=lambda h: (keys.index(group_key(h)), h.distance_ly or 0.0))


def placed_rows(holes: dict[str, list[BlackHole]]) -> list[BlackHole]:
    """Every row with a position, in legend order.  A name on both tabs is drawn once, confirmed."""
    seen, out = set(), []
    for tab in ("confirmed", "candidate"):
        for h in holes.get(tab, []):
            if has_position(h) and h.name not in seen:
                seen.add(h.name)
                out.append(h)
    return _order(out)


def _circle(centre, radius: float, steps: int = 180):
    return [(centre[0] + radius * math.cos(2 * math.pi * s / steps),
             centre[1] + radius * math.sin(2 * math.pi * s / steps), centre[2]) for s in range(steps + 1)]


def _ring_trace(pts, name: str, colour: str) -> go.Scatter3d:
    return go.Scatter3d(
        x=[p[0] for p in pts], y=[p[1] for p in pts], z=[p[2] for p in pts], mode="lines", name=name,
        line=dict(color=colour, width=1), opacity=0.45, showlegend=True, hoverinfo="skip")


def _shell_trace(radius: float, label: str) -> go.Scatter3d:
    """A sphere round the Sun drawn only while the distances are compressed, labelled in plain words."""
    t = sphere_trace(radius, True, UNITS)
    t.name = f"{label} from the Sun"
    t.text = [""] * (len(t.x) - 1) + [label]
    return t


def _andromeda_trace(h: BlackHole) -> go.Scatter3d:
    """The sphere round the Sun at the Andromeda Galaxy's distance: the Sun's, as a line of the scene."""
    t = sphere_trace(h.distance_ly * MLY_PER_LY, False, UNITS)
    label = f"Andromeda Galaxy's distance · {_length(h.distance_ly)}"
    t.name = f"{label} from the Sun"
    t.text = [""] * (len(t.x) - 1) + [label]
    t.line.color = ANDROMEDA_COLOUR
    t.showlegend = False
    t.meta = {"owner": SUN_NAME, "optional": ANDROMEDA_SET}
    return t


def build_black_holes_figure(holes: dict[str, list[BlackHole]], source: str = "") -> tuple[go.Figure, dict]:
    """(figure, body info) for the two tabs' rows, with the Sun at the origin."""
    placed = placed_rows(holes)
    far = max(placed, key=lambda h: h.distance_ly)
    half = far.distance_ly * MLY_PER_LY * MARGIN

    traces = [go.Scatter3d(
        x=[0.0], y=[0.0], z=[0.0], mode="markers+text", name=SUN_NAME, text=[SUN_NAME],
        marker=dict(size=SUN_SIZE, color=SUN_COLOUR, line=dict(width=0)), showlegend=True, hoverinfo="name",
    )]
    for h in placed:
        title, _ = group_of(h)
        p = position(h)
        size = mass_size(h)
        traces.append(go.Scatter3d(
            x=[p[0]], y=[p[1]], z=[p[2]], mode="markers", name=h.name, marker=marker(h), showlegend=False,
            hoverinfo="name", legendgroup=title, legendgrouptitle=dict(text=title),
            meta=None if size is None else {"alt_size": size}))
    for h in placed:
        _, colour = group_of(h)
        p = position(h)
        traces.append(go.Scatter3d(
            x=[0.0, p[0]], y=[0.0, p[1]], z=[0.0, p[2]], mode="lines", name=f"{h.name} line of sight",
            line=dict(color=colour, width=1, dash="solid" if h.confirmed else "dot"), opacity=0.35,
            showlegend=False, hoverinfo="skip", meta={"owner": h.name, "optional": LINES_SET}))
    for name, axis, colour in REFERENCE:
        tip = tuple(a * half * REFERENCE_FRACTION for a in axis)
        traces.append(go.Scatter3d(
            x=[0, tip[0]], y=[0, tip[1]], z=[0, tip[2]], mode="lines+text", name=name, text=["", name],
            line=dict(color=colour, width=2, dash="dash"), opacity=0.6, showlegend=True, hoverinfo="skip"))
    traces.append(_ring_trace(_circle((0.0, 0.0, 0.0), SPHERE_MLY), PLANE_NAME, PLANE_COLOUR))
    nucleus = next((h for h in placed if h.system == MILKY_WAY_NUCLEUS), None)
    if nucleus is not None:
        traces.append(_ring_trace(_circle(position(nucleus), MILKY_WAY_RADIUS_MLY), MILKY_WAY_NAME, PLANE_COLOUR))
    traces.append(sphere_trace(SPHERE_MLY, False, UNITS))
    traces += [_shell_trace(r, label) for r, label in SHELLS]
    andromeda = next((h for h in placed if h.name == ANDROMEDA_NUCLEUS), None)
    if andromeda is not None:
        traces.append(_andromeda_trace(andromeda))

    confirmed = [h for h in placed if h.confirmed]
    hollow = [h for h in placed if not h.confirmed]
    n = {c: sum(1 for h in confirmed if h.mass_class == c) for c in (STELLAR, INTERMEDIATE, SUPERMASSIVE)}
    title = (f"{VIEW_NAME} — {len(confirmed)} confirmed ({n[STELLAR]} stellar-mass, {n[INTERMEDIATE]} "
             f"intermediate-mass, {n[SUPERMASSIVE]} supermassive) out to {_length(far.distance_ly)} ({far.name})"
             + (f" · {len(hollow)} candidates, drawn hollow" if hollow else "")
             + " · the nearest known, not the nearest there are"
             + (f" · {source}" if source else ""))
    shells = ", ".join(label for _, label in SHELLS)
    sets = [
        {"key": COMPRESS_SET, "label": "Compress distances", "default": False,
         "title": "Draw each black hole at the logarithm of its distance, in its true direction, so the candidates "
                  "a few hundred light years away and the galaxy nuclei tens of millions of light years away "
                  f"share the screen; shells mark {shells}. Off, the distances are true: everything inside "
                  "the Milky Way is then under the Sun's marker until you zoom in"},
        {"key": LINES_SET, "label": "Lines from the Sun", "default": False,
         "title": "A line from the Sun to each black hole, dotted to a candidate"},
        *([{"key": ANDROMEDA_SET, "label": "Andromeda's distance", "default": True,
            "title": f"A sphere round the Sun at the distance of the Andromeda Galaxy, "
                     f"{_length(andromeda.distance_ly)}: the nearest large galaxy, as a yardstick"}] if andromeda is not None else []),
        {"key": SIZE_SET, "label": "Size by mass", "default": False,
         "title": "Size each marker by the logarithm of its mass, from a few Suns to billions. A row with no "
                  "single mass on its tab keeps its size; a candidate's mass is a fit, not a measurement"},
    ]
    meta = {
        "units": UNITS, "view": VIEW_KEY, "group_heading": GROUP_HEADING,
        # Most of the map is far outside the galaxy, so its sky is for looks.
        "sky": themes.OPTIONAL_GALACTIC_SKY,
        "compress": {"set": COMPRESS_SET, "r0": COMPRESS_R0_MLY},
        "alt_size": {"set": SIZE_SET},
        "optional_sets": [dict(o, menu="features") for o in sets],
    }
    fig = go.Figure(data=traces)
    fig.update_layout(
        title=dict(text=title, font=dict(color=themes.FONT_COLOR, size=16)),
        scene=themes.make_scene_style(half, half, half),
        meta=meta,
        **themes.LAYOUT_DEFAULTS,
    )
    return fig, black_holes_info(placed, {k: len(v) for k, v in holes.items()})


# ── the info panel ─────────────────────────────────────────────────────────

def _length(ly: float) -> str:
    """A distance in the unit a reader would say it in."""
    if ly >= 1e6:
        return f"{ly / 1e6:,.3g} million light years"
    return f"{float(f'{ly:.4g}'):,.0f} light years" if ly >= 100 else f"{ly:.3g} light years"


def _mass(m: float) -> str:
    for size, word in ((1e9, "billion"), (1e6, "million")):
        if m >= size:
            return f"{m / size:,.3g} {word} Suns"
    return f"{float(f'{m:.3g}'):,.0f} Suns" if m >= 1000 else f"{m:.3g} Suns"


def black_hole_rows(h: BlackHole, n: int) -> list[list]:
    """[label, value, note] rows for one black hole's info panel."""
    among = "confirmed black holes" if h.tab == "confirmed" else "candidates"
    rows = [["Status", h.status or "no data",
             "" if h.confirmed else "drawn hollow: a candidate, not a confirmed black hole"],
            ["Mass class", h.mass_class or "no data", ""]]
    if h.rank is not None:
        rows.append(["Distance rank", f"{h.rank} of {n}", f"1 = nearest the Sun, among the {among}"])
    pc = "" if h.distance_pc is None else (
        f"{float(f'{h.distance_pc:.4g}'):,.0f}" if h.distance_pc >= 100 else f"{h.distance_pc:.3g}") + " parsecs · "
    rows.append(["Distance", _length(h.distance_ly), pc + h.basis])
    if h.mass_msun:
        rows.append(["Mass", _mass(h.mass_msun), h.mass_detail])
    elif h.mass_detail:
        rows.append(["Mass", h.mass_detail, "no single figure on the tab"])
    if h.system:
        rows.append(["System", h.system, ""])
    if h.method:
        rows.append(["Found by", h.method, ""])
    if h.companion:
        rows.append(["Companion", h.companion, ""])
    if h.period_days is not None:
        rows.append(["Orbital period", f"{h.period_days:,.4g} days", ""])
    if h.l_deg is not None and h.b_deg is not None:
        rows.append(["Galactic position", f"l {h.l_deg:.2f}°, b {h.b_deg:+.2f}°",
                     f"RA {h.ra_deg:.3f}°, Dec {h.dec_deg:+.3f}°" if h.ra_deg is not None else ""])
    if h.notes:
        rows.append(["Notes", h.notes, ""])
    if h.checked:
        rows.append(["Checked", "against its sources", h.checked])
    if h.source:
        rows.append(["Source", h.source, h.position_source and f"position: {h.position_source}"])
    return rows


def black_holes_info(holes: list[BlackHole], totals: dict) -> dict:
    """Body name -> info-panel entry, keyed as the figure names the markers."""
    out = {SUN_NAME: {
        "rows": [["Position", "the origin", "every distance here is measured from the Sun"],
                 ["Scale", "1 Mly = 1,000,000 light years", "the Milky Way is 0.09 Mly across"],
                 ["Filled markers", "confirmed black holes",
                  "a disc is stellar-mass, a diamond intermediate-mass, a square supermassive"],
                 ["Hollow markers", "candidates",
                  "put forward and not confirmed; the nearest of them are called likely spurious by their own "
                  "paper, Gaia DR4 calls its own uncertain, and the claims in star clusters are disputed"],
                 ["What is missing", "most of them",
                  "a black hole is found by what it does to something else: a companion star, infalling gas, "
                  "the light of a star behind it. One alone is all but invisible, so this is the nearest "
                  "known, not the nearest there are"]],
        "zoom_half": SUN_ZOOM_MLY, "sources": [], "goto": system_id_for_host("Sun")}}
    for h in holes:
        out[h.name] = {"rows": black_hole_rows(h, totals.get(h.tab, 0)),
                       "zoom_half": max(0.08 * h.distance_ly, 4.0) * MLY_PER_LY,
                       # Sources from either tab, and the dataset named for the tab this row is on.
                       "sources": object_sources.add(h.links, h.name, *object_sources.BLACK_HOLES,
                                                     own=TABS[h.tab][0])}
    return out
