# SPDX-FileCopyrightText: 2026 Cade Summers
# SPDX-License-Identifier: AGPL-3.0-or-later
"""Nearest Bursts: where fast radio bursts and gamma-ray bursts come from, seen from the Sun.

A listed *view* of its own kind ("bursts", listed under the Other System Type), built like Nearest Galaxies (`galaxies.py`) from
`models.Burst` rows of three workbook tabs, in million light years (Mly) with the Sun at the origin
on galactic axes.  A burst is one marker: a disc for a fast radio burst source, a diamond for a
gamma-ray burst, a square for a magnetar giant flare, hollow where its distance or origin is in
doubt.  A burst is a direction and a distance; what else the map can draw is behind a switch each
and says what it is: the expansion of space (not a measured motion), a jet's direction (not its
length), a host galaxy's place (not its size), and brightness as it was received here.
Play sends each burst's light from its source to the Sun, in two acts: the journey, then the
arrivals by calendar date (`pulse_timeline()`, `mechanics/light_travel.py`).
`overlay_traces()` gives the same markers in kly for the Nearest Galaxies view.
See docs/architecture/bursts.md.
"""

from __future__ import annotations

import datetime
import math

import plotly.graph_objects as go

from ..data import object_sources
from ..data.builtin_systems import system_id_for_host
from ..data.bursts_loader import TABS
from ..mechanics import light_travel
from ..models.burst import Burst
from . import themes
from .brightest_stars import _circles, sphere_trace
from .star_motion import REFERENCE, SUN_COLOUR, SUN_NAME, arrow_points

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

# Expansion arrows.  The sheet's cosmology (data/bursts/research.py): a source at comoving distance
# D recedes at H0 * D today.  The arrow is how far that carries it in ARROW_GYR, so every arrow is
# the same fraction of its burst's distance.  Nearer than FLOW_MIN_MLY a galaxy's own motion is as
# large as the expansion, and no burst has a measured motion: no arrow.
H0_KMS_PER_MPC = 70.0
MLY_PER_MPC = 3.26156
C_KMS = 299792.458
ARROW_GYR = 1.0
MLY_PER_KMS = ARROW_GYR * 1000.0 / C_KMS
ARROW_HEAD_MLY = 60.0
FLOW_MIN_MLY = 30.0
EXPANSION_SET = "expansion"
EXPANSION_COLOUR = "#FF8A80"
# Jets.  A gamma-ray burst is seen because one of its two jets points here, so each is drawn along
# the line of sight.  Length and width are the drawing's: a real jet is light years long.
JETS_SET = "jets"
JET_FRACTION = 0.12            # of the burst's distance, each way
JET_HALF_ANGLE_DEG = 8.0
JET_STEPS = 16
JET_OPACITY = 0.4
# Host galaxies.  No host's size or tilt is on the burst tabs: each is a disc the Milky Way's size,
# facing the Sun.  The Milky Way's own is its plane, about its centre.  The diameters are the 100
# Nearest Galaxies tab's, for the three hosts it lists (a host's name starts with the key).
HOSTS_SET = "hosts"
HOST_DIAMETER_KLY = {"milky way": 87.4, "large magellanic cloud": 18.15, "andromeda galaxy": 137.0}
HOST_RADIUS_MLY = HOST_DIAMETER_KLY["milky way"] / 2000.0
HOST_OPACITY = 0.3
GALACTIC_CENTRE_MLY = (0.0265, 0.0, 0.0)
# Size by brightness: the fluence received here, on a logarithmic scale per kind.
SIZE_SET = "size-by-brightness"
FLUENCE = {"frb": "discovery burst fluence (jy ms)", "grb": "fluence (erg/cm2)", "flare": "fluence (erg/cm2)"}
SIZE_RANGE = (3.0, 14.0)
SIZE_ZERO = {"frb": -1.0, "grb": -8.0, "flare": -8.0}      # log10 fluence drawn at the smallest size
SIZE_PER_DEX = {"frb": 1.5, "grb": 1.8, "flare": 1.8}
CM_PER_MLY = 9.4607e23
# A yardstick: a sphere round the Sun at the Andromeda Galaxy's distance, the farthest thing the
# eye can see.  The distance is the 100 Nearest Galaxies tab's (2,532 kly).
ANDROMEDA_SET = "andromeda-distance"
ANDROMEDA_MLY = 2.532
ANDROMEDA_COLOUR = "#C9A0FF"
ANDROMEDA_NAME = "Distance of the Andromeda Galaxy"
# Play: each burst's light, from its source to the Sun.  Two acts, PULSE_STEPS frames each: the
# journey (the Sun's past light cone shrinking from past the farthest source to the first arrival),
# then the arrivals in calendar time, drawn ARRIVAL_MARGIN times the light years that span covers.
PULSE_STEPS = 300
JOURNEY, ARRIVALS, WHOLE = "journey", "arrivals", "whole"
FAR_MARGIN = 1.02
ARRIVAL_MARGIN = 1.15
ARRIVAL_SHELLS_LY = (10.0, 20.0, 30.0, 40.0)
ARRIVAL_SHELL_COLOUR = "#8888BB"
CONE_COLOUR = "#FFE9A8"
PULSE_SIZE = 5.0
MLY_PER_LY = 1.0e-6
DAYS_PER_YEAR = 365.25
# A travel time worked out from a distance that is not a redshift's is inferred: its line is dotted.
INFERRED_DASH = "dot"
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


def arrival_date(b: Burst):
    """The day the burst's light was first detected here, or None where the tab's date is not one."""
    try:
        return datetime.date.fromisoformat(b.date.strip())
    except ValueError:
        return None


def travel_inferred(b: Burst) -> bool:
    """Whether the light-travel time rests on a distance and not on a redshift: a host's or a
    magnetar's measured distance, turned into a time.  Dotted in Play, orange on the tab."""
    return b.redshift is None


def travel_years(b: Burst, table=None) -> float:
    """How long the burst's light took, from where the map draws its source: the time at which the
    Sun's past light cone was at its distance.  The tab's Light-travel time is this to its rounding."""
    return light_travel.travel_years(b.distance_mly, table or light_travel.cone_table())


def pulse_timeline(bursts: list[Burst]):
    """What Play runs over, or None where no burst has a date.

    The arrivals act runs from 1 January of the year before the first arrival to 1 January of the
    year after the last (`start`, `epoch`), `span` years; `arrive` is each burst's arrival, in years
    before `epoch`.  The journey act ends where the arrivals begin."""
    dates = {b.name: arrival_date(b) for b in bursts}
    known = [d for d in dates.values() if d is not None]
    if not known:
        return None
    start = datetime.date(min(known).year - 1, 1, 1)
    epoch = datetime.date(max(known).year + 1, 1, 1)
    return {"start": start, "epoch": epoch, "span": (epoch - start).days / DAYS_PER_YEAR,
            "arrive": {n: (epoch - d).days / DAYS_PER_YEAR for n, d in dates.items() if d is not None}}


def pulse_ranges(t: dict) -> list[dict]:
    first, last = t["start"].year, t["epoch"].year
    return [{"key": WHOLE, "label": f"The whole story: emission to {last}", "from": 0, "to": 2},
            {"key": JOURNEY, "label": f"The journey: each burst's light, from its source to {first}", "from": 0, "to": 1},
            {"key": ARRIVALS, "label": f"The arrivals: {first} to {last}, day by day", "from": 1, "to": 2}]


def _unit(p):
    n = math.sqrt(sum(c * c for c in p))
    return tuple(c / n for c in p)


def position(b: Burst) -> tuple[float, float, float]:
    return (b.x_mly, b.y_mly, b.z_mly)


def implied_redshift(b: Burst):
    return b.redshift if b.redshift is not None else b.measures.get("redshift implied by distance")


def recession_kms(b: Burst):
    """How fast the expansion of space carries the source away today, or None nearer than FLOW_MIN_MLY."""
    if b.distance_mly is None or b.distance_mly < FLOW_MIN_MLY:
        return None
    return H0_KMS_PER_MPC * b.distance_mly / MLY_PER_MPC


def brightness_size(b: Burst):
    """Marker size by the fluence received here, or None where the tab has none."""
    f = b.measures.get(FLUENCE[b.kind])
    if not isinstance(f, (int, float)) or f <= 0:
        return None
    lo, hi = SIZE_RANGE
    size = lo + SIZE_PER_DEX[b.kind] * (math.log10(f) - SIZE_ZERO[b.kind])
    # A ring drawn smaller than RING_SIZE closes up into a dot.
    return round(max(lo if b.firm else RING_SIZE, min(hi, size)), 2)


def energy_erg(b: Burst):
    """A gamma-ray burst's energy had it shone equally in all directions: 4 pi D_L^2 S / (1 + z)."""
    f, z = b.measures.get("fluence (erg/cm2)"), implied_redshift(b)
    if b.kind != "grb" or not isinstance(f, (int, float)) or z is None or not b.distance_mly:
        return None
    d_l = b.distance_mly * (1.0 + z) * CM_PER_MLY
    return 4.0 * math.pi * d_l * d_l * f / (1.0 + z)


def jet_mesh(b: Burst):
    """(points, triangles) of two cones, apex at the burst, along the line of sight."""
    c = position(b)
    u = _unit(c)
    length = JET_FRACTION * b.distance_mly
    radius = length * math.tan(math.radians(JET_HALF_ANGLE_DEG))
    side = _unit((u[1], -u[0], 0.0)) if abs(u[2]) < 0.999 else (1.0, 0.0, 0.0)
    up = (u[1] * side[2] - u[2] * side[1], u[2] * side[0] - u[0] * side[2], u[0] * side[1] - u[1] * side[0])
    pts, tris = [c], []
    for sign in (-1.0, 1.0):
        first = len(pts)
        for s in range(JET_STEPS):
            t = 2 * math.pi * s / JET_STEPS
            pts.append(tuple(c[k] + sign * length * u[k] + radius * (math.cos(t) * side[k] + math.sin(t) * up[k])
                             for k in range(3)))
        tris += [(0, first + s, first + (s + 1) % JET_STEPS) for s in range(JET_STEPS)]
    return pts, tris


def in_milky_way(b: Burst) -> bool:
    return b.host.strip().lower().startswith("milky way")


def host_radius_mly(b: Burst) -> float:
    host = b.host.strip().lower()
    return next((d / 2000.0 for k, d in HOST_DIAMETER_KLY.items() if host.startswith(k)), HOST_RADIUS_MLY)


def host_mesh(b: Burst):
    """(points, triangles) of the disc that stands for the burst's host galaxy."""
    from .galaxies import outline_mesh, sky_axes       # galaxies.py imports this module
    r = host_radius_mly(b)
    if in_milky_way(b):
        return outline_mesh(GALACTIC_CENTRE_MLY, (r, 0.0, 0.0), (0.0, r, 0.0), rings=6)
    _, north, east = sky_axes(position(b))
    return outline_mesh(position(b), tuple(k * r for k in north), tuple(k * r for k in east))


def _mesh_trace(pts, tris, colour: str, opacity: float, name: str, owner: str, optional: str) -> go.Mesh3d:
    return go.Mesh3d(
        x=[p[0] for p in pts], y=[p[1] for p in pts], z=[p[2] for p in pts],
        i=[t[0] for t in tris], j=[t[1] for t in tris], k=[t[2] for t in tris],
        color=colour, opacity=opacity, name=name, hoverinfo="skip", showlegend=False,
        legendgroup=optional, meta={"owner": owner, "optional": optional})


def andromeda_trace() -> go.Scatter3d:
    """Three great circles at Andromeda's distance, behind their switch, owned by the Sun's marker."""
    pts = _circles(ANDROMEDA_MLY)
    label = f"Andromeda Galaxy: {ANDROMEDA_MLY:g} Mly"
    return go.Scatter3d(
        x=[p[0] for p in pts], y=[p[1] for p in pts], z=[p[2] for p in pts], mode="lines+text",
        name=ANDROMEDA_NAME, text=[""] * (len(pts) - 1) + [label],
        line=dict(color=ANDROMEDA_COLOUR, width=2), opacity=0.8, showlegend=False, hoverinfo="skip",
        meta={"owner": SUN_NAME, "optional": ANDROMEDA_SET})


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
    timeline = pulse_timeline(placed)
    arrive = timeline["arrive"] if timeline else {}
    for b in placed:
        size = brightness_size(b)
        meta = {} if size is None else {"alt_size": size}
        if b.name in arrive:
            # Play: when its light reaches the Sun, in years before the timeline's epoch.
            meta["pulse"] = {"arrive": round(arrive[b.name], 6)}
        traces.append(_marker_trace(b, 1.0, meta or None))
    flowing = jets = 0
    meshes, home_drawn = [], False
    arrival_half = ARRIVAL_MARGIN * timeline["span"] * MLY_PER_LY if timeline else 0.0
    approach = 1.5 * arrival_half
    for b in placed:
        _, colour = group_of(b)
        v = recession_kms(b)
        if v is not None:
            flowing += 1
            pts = arrow_points(position(b), tuple(c * v for c in _unit(position(b))), MLY_PER_KMS, ARROW_HEAD_MLY)
            traces.append(go.Scatter3d(
                x=[q[0] for q in pts], y=[q[1] for q in pts], z=[q[2] for q in pts], mode="lines",
                name=f"{b.name} expansion", line=dict(color=EXPANSION_COLOUR, width=1), opacity=0.7,
                showlegend=False, hoverinfo="skip", meta={"owner": b.name, "optional": EXPANSION_SET}))
        if b.kind == "grb":
            jets += 1
            meshes.append(_mesh_trace(*jet_mesh(b), colour, JET_OPACITY, f"{b.name} jets", b.name, JETS_SET))
        if not (in_milky_way(b) and home_drawn):
            home_drawn = home_drawn or in_milky_way(b)
            meshes.append(_mesh_trace(*host_mesh(b), colour, HOST_OPACITY, f"{b.name} host", b.name, HOSTS_SET))
        flies = b.name in arrive
        dash = INFERRED_DASH if travel_inferred(b) else "solid"
        # Play draws it while the burst's light is on its way (`flight`: in which act), whatever the switch.
        traces.append(go.Scatter3d(
            x=[0.0, b.x_mly], y=[0.0, b.y_mly], z=[0.0, b.z_mly], mode="lines", name=f"{b.name} line of sight",
            line=dict(color=colour, width=1, dash=dash), opacity=0.35, showlegend=False, hoverinfo="skip",
            meta={"owner": b.name, "optional": LINES_SET, **({"flight": 0} if flies else {})}))
        if flies:
            # The last light years of the same line, for the arrivals act: a line drawn from the source
            # is not exact enough, a hundred-millionth of its length from its end.
            tip = tuple(c * approach for c in _unit(position(b)))
            traces.append(go.Scatter3d(
                x=[0.0, tip[0]], y=[0.0, tip[1]], z=[0.0, tip[2]], mode="lines", name=f"{b.name} approach",
                line=dict(color=colour, width=1, dash=dash), opacity=0.35, showlegend=False, hoverinfo="skip",
                meta={"owner": b.name, "flight": 1}))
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
    traces.append(andromeda_trace())
    if timeline:
        # The arrivals act's yardsticks: light a year away arrives in a year.
        for r in ARRIVAL_SHELLS_LY:
            pts = _circles(r * MLY_PER_LY)
            label = f"{r:g} light years: {r:g} years away"
            traces.append(go.Scatter3d(
                x=[q[0] for q in pts], y=[q[1] for q in pts], z=[q[2] for q in pts], mode="lines+text",
                name=label, text=[""] * (len(pts) - 1) + [label], line=dict(color=ARRIVAL_SHELL_COLOUR, width=1),
                opacity=0.4, showlegend=False, hoverinfo="skip", meta={"act": 1}))
    traces += meshes

    n = {k: sum(1 for b in placed if b.kind == k) for k in ("frb", "grb", "flare")}
    doubt = sum(1 for b in placed if not b.firm)
    title = (f"{VIEW_NAME} — {n['frb']} fast radio burst sources, {n['grb']} gamma-ray bursts and {n['flare']} "
             f"magnetar giant flares, out to {far.distance_mly:,.0f} Mly ({far.name}) · the nearest with a known "
             f"distance, not the nearest there are · {doubt} hollow: distance or origin in doubt"
             + (" · Play: each burst's light, from its source to the Sun" if timeline else "")
             + (f" · {source}" if source else ""))
    shells = ", ".join(f"{r:,.0f}" for r in SHELLS_MLY)
    sets = [
        {"key": COMPRESS_SET, "label": "Compress distances",
         "title": "Draw each burst at the logarithm of its distance, in its true direction, so the Milky Way's "
                  f"magnetars and the far gamma-ray bursts share the screen; shells mark {shells} Mly"},
        {"key": LINES_SET, "label": "Lines from the Sun",
         "title": "A line from the Sun to each burst: the direction its light came from"},
        {"key": EXPANSION_SET, "label": "Expansion arrows",
         "title": f"How far the expansion of space carries each source in {ARROW_GYR:g} billion years at today's "
                  f"rate ({H0_KMS_PER_MPC:g} km/s per megaparsec): straight away from the Sun, {flowing} of them. "
                  f"Not a measured motion: no burst has one. None nearer than {FLOW_MIN_MLY:g} Mly, where a "
                  "galaxy's own motion is as large"},
        {"key": JETS_SET, "label": "Gamma-ray burst jets",
         "title": f"The two jets of each of the {jets} gamma-ray bursts, along the line of sight: a burst is seen "
                  "because one jet points here. Direction only: a real jet is light years long, and its width "
                  "is not on the tab"},
        {"key": HOSTS_SET, "label": "Host galaxies",
         "title": f"A disc {2000 * HOST_RADIUS_MLY:,.0f} kly across (the Milky Way's size) where each burst's host "
                  "galaxy is, facing the Sun: a stand-in, since no host's true size or tilt is on the tabs. Zoom "
                  "in on a burst to see it. The Milky Way, the Large Magellanic Cloud and Andromeda are their own "
                  "sizes, and the Milky Way's disc is its own plane"},
        {"key": ANDROMEDA_SET, "label": "Andromeda's distance",
         "title": f"A sphere round the Sun at the distance of the Andromeda Galaxy, {ANDROMEDA_MLY:g} Mly: the "
                  "farthest thing the eye can see, for scale. The farthest burst here is "
                  f"{far.distance_mly / ANDROMEDA_MLY:,.0f} times as far, so zoom in on the Sun or compress the "
                  "distances to see it"},
        {"key": SIZE_SET, "label": "Size by brightness",
         "title": "Size each marker by the energy received here per unit area (fluence), on a logarithmic scale: "
                  "a gamma-ray burst's in gamma rays, a radio source's discovery burst in radio. It says as much "
                  "about the telescope and the distance as about the burst; a marker with no fluence on the "
                  "tab keeps its size"},
    ]
    meta = {
        "units": UNITS, "view": VIEW_KEY, "group_heading": GROUP_HEADING,
        # At this scale the whole galaxy is a point at the origin, so its sky is for looks.
        "sky": themes.OPTIONAL_GALACTIC_SKY,
        "compress": {"set": COMPRESS_SET, "r0": COMPRESS_R0_MLY},
        "alt_size": {"set": SIZE_SET},
        "optional_sets": [dict(o, default=False, menu="features") for o in sets],
    }
    table = light_travel.cone_table()
    if timeline:
        # Play: the viewer places each body's `pulse` from this, and only interpolates `cone`.
        meta["drift"] = {"steps": PULSE_STEPS, "default": WHOLE, "ranges": pulse_ranges(timeline)}
        meta["pulses"] = {
            "cone": [round(v, 6 - int(math.floor(math.log10(v)))) for row in table for v in row],
            "far": round(far.distance_mly * FAR_MARGIN, 3), "span": round(timeline["span"], 6),
            "epoch": timeline["epoch"].isoformat(), "half": arrival_half, "size": PULSE_SIZE,
            "cone_colour": CONE_COLOUR, "total": len(arrive)}
    fig = go.Figure(data=traces)
    fig.update_layout(
        title=dict(text=title, font=dict(color=themes.FONT_COLOR, size=16)),
        scene=themes.make_scene_style(half, half, half),
        meta=meta,
        **themes.LAYOUT_DEFAULTS,
    )
    return fig, bursts_info(placed, {k: len(v) for k, v in bursts.items()}, table=table, timeline=timeline)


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


def _years(y: float) -> str:
    for size, word in ((1e9, "billion"), (1e6, "million")):
        if y >= size:
            return f"{y / size:,.3g} {word} years"
    return f"{float(f'{y:.3g}'):,.0f} years"


def burst_rows(b: Burst, n: int, unit: str = UNITS, table=None) -> list[list]:
    """[label, value, note] rows for one burst's info panel, lengths in `unit` ("Mly" or "kly").
    `table`: the light cone (`light_travel.cone_table()`), for a travel time the tab does not hold."""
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
        rows.append(["Redshift", f"{z:g}", src.get("redshift source", "") if b.redshift is not None
                     else "implied by the distance; not what the distance comes from"])
    # What the distance rests on, where the Redshift row has not just said it.
    rests = src.get("redshift source", "") if b.kind == "grb" and b.redshift is None else \
        src.get("distance source", "") if b.kind == "frb" else ""
    if rests:
        # "40.7 Mpc: the paper" and "redshift 0.19: the paper" read as a value and its source;
        # anything else is all source.
        head, _, tail = rests.partition(": ")
        short = bool(tail) and len(head) <= 24
        rows.append(["Distance rests on", head if short else "its host's distance", tail if short else rests])
    inferred = " · INFERRED from its distance, which is not a redshift's: dotted in Play" if travel_inferred(b) else ""
    if b.lookback_myr is not None:
        rows.append(["Light-travel time", _years(b.lookback_myr * 1e6), "how long ago it happened" + inferred])
    elif table is not None and b.distance_mly:
        rows.append(["Light-travel time", _years(travel_years(b, table)), "how long ago it happened" + inferred])
    v = recession_kms(b)
    if v is not None:
        rows.append(["Receding at", f"{v:,.0f} km/s ({100 * v / C_KMS:.2g}% of light speed)",
                     f"the expansion of space today, {H0_KMS_PER_MPC:g} km/s per megaparsec; its own motion "
                     "is not measured"])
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
        rows.append(["Duration (T90)", f"{m['duration t90 (s)']:,.3g} s",
                     "the time 90% of its gamma rays took: " + src.get("t90 source", "")])
    elif b.kind == "grb" and src.get("t90 source"):
        rows.append(["Duration (T90)", "none published", src["t90 source"]])
    if m.get("fluence (erg/cm2)") is not None:
        rows.append(["Fluence", f"{m['fluence (erg/cm2)']:.2e} erg/cm²", "energy received here, per unit area"])
    e = energy_erg(b)
    if e is not None:
        rows.append(["Energy if isotropic", f"{e:.1e} erg",
                     "as if sent equally all ways: from the fluence and the distance, in the detector's band; a jet sends far less"])
    if m.get("found by"):
        rows.append(["Found by", str(m["found by"]),
                     src.get("discovery burst source", "") or src.get("found-by source", "")])
    if m.get(FLUENCE["frb"]) is not None:
        rows.append(["Discovery burst: fluence", f"{m[FLUENCE['frb']]:,.3g} Jy ms",
                     "; ".join(x for x in (str(m.get("fluence note") or ""), "energy received here per unit "
                                           "area and bandwidth; other bursts of a repeater differ") if x)])
    if m.get("discovery burst width (ms)") is not None:
        rows.append(["Discovery burst: width", f"{m['discovery burst width (ms)']:,.3g} ms",
                     str(m.get("width kind") or "")])
    if m.get("observing frequency (mhz)") is not None:
        rows.append(["Observed at", f"{m['observing frequency (mhz)']:,.0f} MHz", ""])
    if counterpart(b):
        rows.append(["Seen with it", counterpart(b), src.get("supernova / kilonova source", "")])
    if b.notes:
        rows.append(["Notes", b.notes, ""])
    cite = src.get("event source") or src.get("position source")
    if cite:
        rows.append(["Source", cite, src.get("distance source", "")])
    return rows


def bursts_info(bursts: list[Burst], totals: dict, unit: str = UNITS, table=None, timeline=None) -> dict:
    """Body name -> info-panel entry, keyed as the figure names the markers.  `timeline`: what Play
    runs over (`pulse_timeline()`), for the Sun's rows."""
    sun = [["Position", "the origin", "every distance here is measured from the Sun"],
           ["Scale", "1 Mly = 1,000,000 light years", "the Milky Way is 0.1 Mly across"]]
    if timeline:
        first, last = timeline["start"].year, timeline["epoch"].year
        sun += [
            ["Play: the journey", "each burst's light, from its source to the Sun",
             "the pale sphere is everything whose light reaches us in our era; a source sends its light as the "
             "sphere passes it, and the light rides the sphere in. Sources are drawn where they are now, so the "
             "sphere is in the same expanding space: it shrinks faster than light early on"],
            ["Play: the arrivals", f"{first} to {last}, day by day",
             f"the last {timeline['span']:.0f} light years: each burst comes in from its own direction at a light "
             "year a year and lands on the date it was detected"],
            ["What the dates are", "when telescopes saw them",
             "they crowd after 2018 because that is when the radio telescopes that find these bursts began, not "
             "because bursts became more common; a repeating source is its first burst only"],
            ["Dotted lines", "a travel time inferred from a distance",
             "where the distance is a host galaxy's or a magnetar's own and not from a redshift"]]
    out = {SUN_NAME: {
        "rows": sun,
        "zoom_half": SUN_ZOOM_MLY, "sources": [], "goto": system_id_for_host("Sun")}}
    scale = KLY_PER_MLY if unit == "kly" else 1.0
    for b in bursts:
        out[b.name] = {"rows": burst_rows(b, totals.get(b.kind, 0), unit, table),
                       "zoom_half": max(0.08 * (b.distance_mly or 0.0), 0.004) * scale,
                       # The row's Links cell: every address a reader can open to check it.  The dataset is
                       # named for the tab this row is on.
                       "sources": object_sources.add(b.links, b.name, *object_sources.BURSTS, own=TABS[b.kind][0])}
    return out
