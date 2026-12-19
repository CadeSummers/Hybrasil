# SPDX-FileCopyrightText: 2026 Cade Summers
# SPDX-License-Identifier: AGPL-3.0-or-later
"""Nearest Pulsars and Magnetars: the pulsars nearest the Sun, and every magnetar with a distance.

A listed *view* of its own kind ("pulsars", listed under the Other System Type), built like Nearest
Black Holes (`black_holes.py`) from `models.NeutronStar` rows of two workbook tabs, in thousand
light years (kly) with the Sun at the origin on galactic axes.  A neutron star is one marker: a
disc for a pulsar (a smaller one for a millisecond pulsar), a diamond for a magnetar, a square for
a pulsar that has burst like one, coloured by kind.

**Hollow means the row's place or nature is not established**: a pulsar whose distance is a
dispersion-measure model's, a magnetar candidate, or a magnetar drawn at an assumed distance.
Three quarters of the pulsars are hollow, the nearest thirteen among them.

The pulsars are all inside 1,300 light years and the magnetars reach the Small Magellanic Cloud,
200,000 light years away, so at true distances the pulsars are under the Sun's marker until the
reader zooms in; Compress distances (Even more features) spreads them out.
See docs/architecture/pulsars.md.
"""

from __future__ import annotations

import math

import plotly.graph_objects as go

from ..data import object_sources
from ..data.builtin_systems import system_id_for_host
from ..data.pulsars_loader import TABS
from ..mechanics.units import LY_PER_YEAR_PER_KMS
from ..models.neutron_star import NeutronStar
from . import themes
from .black_holes import MILKY_WAY_NAME, MILKY_WAY_RADIUS_MLY, PLANE_COLOUR, PLANE_NAME
from .brightest_stars import sphere_trace
from .star_motion import REFERENCE, SUN_COLOUR, SUN_NAME, arrow_points

VIEW_KEY = "nearest-pulsars"
VIEW_NAME = "Nearest Pulsars and Magnetars"
UNITS = "kly"
KLY_PER_LY = 1.0e-3
LY_PER_KPC = 3261.563777
MARGIN = 1.1
REFERENCE_FRACTION = 0.82

PULSAR, MSP, RRAT = "pulsar", "millisecond pulsar", "rotating radio transient"
MAGNETAR, MAGNETAR_LIKE, CANDIDATE, ASSUMED = "magnetar", "magnetar-like pulsar", "candidate", "assumed"
# kind -> (legend title, colour, symbol, size).  The viewer draws a disc, a diamond or a square.
KINDS = {
    PULSAR: ("Pulsars", "#7FD4FF", "circle", 5.0),
    MSP: ("Millisecond pulsars", "#FFD166", "circle", 4.0),
    RRAT: ("Rotating radio transients", "#B8F28B", "circle", 5.0),
    MAGNETAR: ("Magnetars", "#FF6BB5", "diamond", 6.0),
    MAGNETAR_LIKE: ("Magnetar-like pulsars", "#FF9F6B", "square", 6.0),
    CANDIDATE: ("Magnetar candidates", "#C792EA", "diamond", 6.0),
}
MEASURED_TITLE, MODEL_TITLE = "measured distance", "model distance (hollow)"
MAP_TITLE = "Voyager map pulsars"
CANDIDATE_TITLE = "Magnetar candidates (hollow)"
ASSUMED_TITLE = "Magnetars at an assumed distance (hollow)"
GROUP_HEADING = "Neutron stars by kind"
RING_SIZE, RING_WIDTH = 7.0, 1.5
SUN_SIZE = 7.0
SUN_ZOOM_KLY = 1.5                      # the Sun's double-click frames the pulsars, all inside 1.3 kly

# Even more features.
COMPRESS_SET = "compress-distances"
COMPRESS_R0_KLY = 0.03
# Distance spheres round the Sun: always drawn, or only while the distances are compressed.
SPHERES = ((1.0, "1,000 light years", False), (10.0, "10,000 light years", False),
           (100.0, "100,000 light years", True))
LINES_SET = "sun-lines"
RANGE_SET = "model-range"
ASSUMED_SET = "assumed-distances"
SIZE_SET = "size-by-field"
MOTION_SET = "sky-motion"
# The Pioneer and Voyager pulsar map (the Voyager Pulsar Map tab), and the view's opening on the record's cover.
MAP_SET = "voyager-map"
OPENING_SET = "opening"
OPENING_IMAGE = "golden-record"
MAP_COLOUR = "#E8C766"
# What the opening's note says while the record's cover is up and for a few seconds after: what the record
# and its map are, and why the scene's lines are not the etched ones' length (docs/architecture/pulsars.md).
OPENING_NOTE = {
    "title": "The Golden Record's pulsar map",
    "paragraphs": [
        "This is the cover of the Golden Record: a gold-plated disc of sounds and pictures from Earth that "
        "NASA sent out of the Solar System on the two Voyager probes in 1977. The starburst on it is a map "
        "to the Sun. Each of its fourteen lines points to a pulsar, a dead star that spins and ticks like a "
        "clock, with the rate of its ticking written along the line. The long fifteenth line points to the "
        "centre of the Galaxy.",
        "The map was drawn in 1971, and it is partly wrong. Its directions hold up, but the length of a line "
        "stands for the pulsar's distance, and distances to pulsars were rough estimates then: some are off "
        "by as much as ten times. The gold lines in the scene are the same fourteen pulsars at the distances "
        "known today, which is why they do not match the etching.",
    ],
}
MAP_CENTRE_LINE = "Voyager map line to the Galactic centre"
# Size by magnetic field: the logarithm of the dipole field, from 10^8 gauss (a millisecond pulsar) up.
SIZE_RANGE = (3.0, 15.0)
SIZE_ZERO_LOG = 8.0
SIZE_PER_DEX = 1.6
# An arrow's tip is where the star would be after this long, moving only across the line of sight.
ARROW_YEARS = 100_000
KLY_PER_KMS = ARROW_YEARS * LY_PER_YEAR_PER_KMS * KLY_PER_LY          # 0.00033356 kly (0.33 ly) per km/s
ARROW_HEAD_KLY = 0.05
MILKY_WAY_RADIUS_KLY = MILKY_WAY_RADIUS_MLY * 1000.0
# The magnetar at the Galactic centre, 3 arcsec from Sgr A*: the disc's edge is drawn about it,
# so the ring and the marker agree.  Without it, the Galactic centre at the galaxies tab's distance.
GALACTIC_CENTRE_MAGNETAR = "SGR J1745-2900"
GALACTIC_CENTRE_KLY = (26.5, 0.0, 0.0)


def kind_of(s: NeutronStar) -> str:
    """What the star is, as this view groups it."""
    k = s.kind.strip().lower()
    if s.tab != "magnetar":
        return k if k in (MSP, RRAT) else PULSAR
    if "candidate" in k:
        return CANDIDATE
    return MAGNETAR_LIKE if k.startswith("magnetar-like") else MAGNETAR


def group_of(s: NeutronStar) -> tuple[str, str]:
    """(legend title, colour).  A title names the kind and, where the marker is hollow, why."""
    title, colour, _, _ = KINDS[kind_of(s)]
    if s.assumed:
        return ASSUMED_TITLE, colour
    if s.tab == "map":
        title = MAP_TITLE
    if s.tab != "magnetar":
        return f"{title}: {MODEL_TITLE if s.model_distance else MEASURED_TITLE}", colour
    return (CANDIDATE_TITLE if s.candidate else title), colour


def _legend_rank(s: NeutronStar) -> tuple:
    return (s.tab == "map", s.assumed, list(KINDS).index(kind_of(s)), s.tab != "magnetar" and s.model_distance)


def has_position(s: NeutronStar) -> bool:
    return None not in (s.x_ly, s.y_ly, s.z_ly, s.distance_ly)


def position(s: NeutronStar) -> tuple[float, float, float]:
    """Where it is, in the scene's kly."""
    return (s.x_ly * KLY_PER_LY, s.y_ly * KLY_PER_LY, s.z_ly * KLY_PER_LY)


def marker(s: NeutronStar) -> dict:
    """The Plotly marker: shape and colour by kind, hollow where the distance or the star is not established."""
    _, colour, symbol, size = KINDS[kind_of(s)]
    if not s.solid:
        return dict(size=max(size, RING_SIZE), symbol=symbol, color="rgba(0,0,0,0)",
                    line=dict(width=RING_WIDTH, color=colour))
    return dict(size=size, symbol=symbol, color=colour, line=dict(width=0))


def field_size(s: NeutronStar):
    """Marker size by the logarithm of the dipole field, or None where the tab has no field."""
    if not s.field_gauss or s.field_gauss <= 0:
        return None
    lo, hi = SIZE_RANGE
    size = lo + SIZE_PER_DEX * (math.log10(s.field_gauss) - SIZE_ZERO_LOG)
    return round(max(lo if s.solid else RING_SIZE, min(hi, size)), 2)


def placed_rows(stars: dict[str, list[NeutronStar]]) -> list[NeutronStar]:
    """Every row with a position, in legend order, nearest first within a group.

    A star on both tabs is drawn once, as the magnetar tab has it (PSR J1119-6127 would be, were
    it near enough for the pulsar tab).
    """
    seen, out = set(), []
    for tab in ("magnetar", "pulsar"):
        for s in stars.get(tab, []):
            if has_position(s) and s.name not in seen:
                seen.add(s.name)
                out.append(s)
    return sorted(out, key=lambda s: (_legend_rank(s), s.distance_ly))


def map_rows(stars: dict[str, list[NeutronStar]], placed: list[NeutronStar]) -> list[tuple[NeutronStar, bool]]:
    """The Voyager map's pulsars in line order: (the row that is drawn, whether the map tab adds it).

    A map pulsar that is on the view already (three are among the nearest hundred) is that row,
    drawn once; the rest are the map tab's own rows, which exist only while the map is switched on.
    """
    own = {s.name: s for s in placed}
    return [(own.get(s.name, s), s.name not in own) for s in sorted(stars.get("map", []), key=lambda s: s.map_line or 0)
            if has_position(s)]


def model_range(s: NeutronStar):
    """The two electron-density models' places for a model-distance pulsar, in kly, or None."""
    if not s.model_distance or None in (s.dm_ymw16_kpc, s.dm_ne2001_kpc) or not s.distance_ly:
        return None
    unit = tuple(c / s.distance_ly for c in (s.x_ly, s.y_ly, s.z_ly))
    return [tuple(c * d * LY_PER_KPC * KLY_PER_LY for c in unit) for d in (s.dm_ymw16_kpc, s.dm_ne2001_kpc)]


def _circle(centre, radius: float, steps: int = 180):
    return [(centre[0] + radius * math.cos(2 * math.pi * k / steps),
             centre[1] + radius * math.sin(2 * math.pi * k / steps), centre[2]) for k in range(steps + 1)]


def _ring_trace(pts, name: str, colour: str) -> go.Scatter3d:
    return go.Scatter3d(
        x=[p[0] for p in pts], y=[p[1] for p in pts], z=[p[2] for p in pts], mode="lines", name=name,
        line=dict(color=colour, width=1), opacity=0.45, showlegend=True, hoverinfo="skip")


def _sphere(radius: float, label: str, compress_only: bool) -> go.Scatter3d:
    """A sphere round the Sun, labelled in light years whatever the scene's unit."""
    t = sphere_trace(radius, compress_only, UNITS)
    t.name = f"{label} from the Sun"
    t.text = [""] * (len(t.x) - 1) + [label]
    return t


def _optional(s: NeutronStar, key: str) -> dict:
    """A line's meta: its owner, and the set that shows it."""
    return {"owner": s.name, "optional": key}


def build_pulsars_figure(stars: dict[str, list[NeutronStar]], source: str = "") -> tuple[go.Figure, dict]:
    """(figure, body info) for the tabs' rows, with the Sun at the origin."""
    placed = placed_rows(stars)
    on_map = map_rows(stars, placed)
    added = sorted((s for s, new in on_map if new), key=lambda s: (_legend_rank(s), s.distance_ly))
    shown = [s for s in placed if not s.assumed]
    far = max(shown, key=lambda s: s.distance_ly)
    half = far.distance_ly * KLY_PER_LY * MARGIN

    traces = [go.Scatter3d(
        x=[0.0], y=[0.0], z=[0.0], mode="markers+text", name=SUN_NAME, text=[SUN_NAME],
        marker=dict(size=SUN_SIZE, color=SUN_COLOUR, line=dict(width=0)), showlegend=True, hoverinfo="name",
    )]
    for s in placed:
        title, _ = group_of(s)
        p = position(s)
        meta = {}
        size = field_size(s)
        if size is not None:
            meta["alt_size"] = size
        if s.assumed:
            meta["optional"] = ASSUMED_SET
        traces.append(go.Scatter3d(
            x=[p[0]], y=[p[1]], z=[p[2]], mode="markers", name=s.name, marker=marker(s), showlegend=False,
            hoverinfo="name", legendgroup=title, legendgrouptitle=dict(text=title), meta=meta or None))
    for s in added:
        # A map pulsar beyond the nearest hundred: there only while the map is on, as an assumed magnetar is.
        title, _ = group_of(s)
        p = position(s)
        meta = {"optional": MAP_SET}
        if field_size(s) is not None:
            meta["alt_size"] = field_size(s)
        traces.append(go.Scatter3d(
            x=[p[0]], y=[p[1]], z=[p[2]], mode="markers", name=s.name, marker=marker(s), showlegend=False,
            hoverinfo="name", legendgroup=title, legendgrouptitle=dict(text=title), meta=meta))
    for s, _ in on_map:
        p = position(s)
        traces.append(go.Scatter3d(
            x=[0.0, p[0]], y=[0.0, p[1]], z=[0.0, p[2]], mode="lines", name=f"{s.name} Voyager map line",
            line=dict(color=MAP_COLOUR, width=2, dash="solid" if s.solid else "dot"), opacity=0.85,
            showlegend=False, hoverinfo="skip", meta=_optional(s, MAP_SET)))
    if on_map:
        # The map's fifteenth line.  It is the Sun's: the viewer hides a line with its set only if it has an owner.
        traces.append(go.Scatter3d(
            x=[0.0, GALACTIC_CENTRE_KLY[0]], y=[0.0, GALACTIC_CENTRE_KLY[1]], z=[0.0, GALACTIC_CENTRE_KLY[2]],
            mode="lines", name=MAP_CENTRE_LINE, line=dict(color=MAP_COLOUR, width=2), opacity=0.85,
            showlegend=False, hoverinfo="skip", meta={"owner": SUN_NAME, "optional": MAP_SET}))
    for s in placed:
        _, colour = group_of(s)
        p = position(s)
        traces.append(go.Scatter3d(
            x=[0.0, p[0]], y=[0.0, p[1]], z=[0.0, p[2]], mode="lines", name=f"{s.name} line of sight",
            line=dict(color=colour, width=1, dash="solid" if s.solid else "dot"), opacity=0.35,
            showlegend=False, hoverinfo="skip", meta=_optional(s, LINES_SET)))
    for s in placed:
        ends = model_range(s)
        if ends:
            traces.append(go.Scatter3d(
                x=[e[0] for e in ends], y=[e[1] for e in ends], z=[e[2] for e in ends], mode="lines",
                name=f"{s.name} distance model range", line=dict(color=group_of(s)[1], width=2), opacity=0.6,
                showlegend=False, hoverinfo="skip", meta=_optional(s, RANGE_SET)))
    for s in placed:
        if s.velocity_kms is not None:
            pts = arrow_points(position(s), s.velocity_kms, KLY_PER_KMS, ARROW_HEAD_KLY)
            traces.append(go.Scatter3d(
                x=[p[0] for p in pts], y=[p[1] for p in pts], z=[p[2] for p in pts], mode="lines",
                name=f"{s.name} motion across the sky", line=dict(color=group_of(s)[1], width=2), opacity=0.8,
                showlegend=False, hoverinfo="skip", meta=_optional(s, MOTION_SET)))
    for name, axis, colour in REFERENCE:
        tip = tuple(a * half * REFERENCE_FRACTION for a in axis)
        traces.append(go.Scatter3d(
            x=[0, tip[0]], y=[0, tip[1]], z=[0, tip[2]], mode="lines+text", name=name, text=["", name],
            line=dict(color=colour, width=2, dash="dash"), opacity=0.6, showlegend=True, hoverinfo="skip"))
    traces.append(_ring_trace(_circle((0.0, 0.0, 0.0), half / MARGIN), PLANE_NAME, PLANE_COLOUR))
    centre = next((position(s) for s in shown if s.name == GALACTIC_CENTRE_MAGNETAR), GALACTIC_CENTRE_KLY)
    traces.append(_ring_trace(_circle(centre, MILKY_WAY_RADIUS_KLY), MILKY_WAY_NAME, PLANE_COLOUR))
    traces += [_sphere(r, label, only) for r, label, only in SPHERES]

    pulsars = [s for s in shown if s.tab == "pulsar"]
    magnetars = [s for s in shown if s.tab == "magnetar"]
    assumed = [s for s in placed if s.assumed]
    n = {k: sum(1 for s in shown if kind_of(s) == k) for k in KINDS}
    measured = sum(1 for s in pulsars if not s.model_distance)
    reach = max(s.distance_ly for s in pulsars) if pulsars else 0.0
    title = (f"{VIEW_NAME} — {len(pulsars)} pulsars within {_length(reach)} ({n[MSP]} millisecond, "
             f"{n[RRAT]} rotating radio transients; {measured} distances measured, "
             f"{len(pulsars) - measured} a model's and drawn hollow) · {len(magnetars)} magnetars out to "
             f"{_length(far.distance_ly)} ({n[MAGNETAR]} confirmed, {n[MAGNETAR_LIKE]} magnetar-like pulsars, "
             f"{n[CANDIDATE]} candidates) · the nearest known, not the nearest there are"
             + (f" · {source}" if source else ""))
    shells = ", ".join(label for _, label, _ in SPHERES)
    sets = [
        {"key": COMPRESS_SET, "label": "Compress distances", "default": False,
         "title": "Draw each star at the logarithm of its distance, in its true direction, so the pulsars a few "
                  "hundred light years away and the magnetars across the Galaxy share the screen; spheres mark "
                  f"{shells}. Off, the distances are true: the pulsars are then under the Sun's marker until "
                  "you zoom in"},
        {"key": LINES_SET, "label": "Lines from the Sun", "default": False,
         "title": "A line from the Sun to each star, dotted to a hollow one"},
        {"key": RANGE_SET, "label": "Distance model range", "default": False,
         "title": "For each pulsar whose distance is a model's: a line along its direction from where the YMW16 "
                  "model of the Galaxy's electrons puts it (its marker, for all but one) to where the older "
                  "NE2001 model does. The two can differ tenfold; neither is a measurement"},
        *([{"key": ASSUMED_SET, "label": "Assumed distances", "default": False,
            "title": f"Draw the {len(assumed)} magnetars with no published distance, each at a distance a paper "
                     "assumed for it or, failing that, the median of the Milky Way's other magnetars. Their "
                     "directions are known; their places along them are not"}] if assumed else []),
        {"key": SIZE_SET, "label": "Size by magnetic field", "default": False,
         "title": "Size each marker by the logarithm of its surface dipole field, from a hundred million gauss "
                  "(millisecond pulsars) to a million billion (magnetars). The field is a proxy computed from "
                  "the spin and its slowing, not a measurement; a row with none keeps its size"},
        *([{"key": MAP_SET, "label": "Voyager pulsar map", "default": False,
            "title": f"The pulsar map on the Pioneer plaques and the Voyager Golden Record cover, drawn where its "
                     f"{len(on_map)} pulsars are now thought to be: a line from the Sun to each, and one to the "
                     f"Galaxy's centre. {len(added)} of them lie beyond the nearest hundred and are drawn only "
                     "while this is on. They were chosen in 1971 for their timing and their spread of "
                     "directions, not for being near"},
           {"key": OPENING_SET, "label": "Golden Record opening", "default": True, "persist": True,
            "title": "Open this view on NASA's photograph of the Voyager Golden Record cover, which fades into "
                     "its pulsar map drawn here. Off, the view opens at once"}] if on_map else []),
        {"key": MOTION_SET, "label": "Motion across the sky", "default": False,
         "title": f"An arrow for each star with a measured proper motion: its travel in {ARROW_YEARS:,} years "
                  "at its distance, across the line of sight only and relative to the Sun. No radial speed is "
                  "measured for any of them, and where the distance is a model's the arrow's length is too"},
    ]
    meta = {
        "units": UNITS, "view": VIEW_KEY, "group_heading": GROUP_HEADING,
        # The magnetars lie across the Galaxy and beyond it, so the sky is for looks.
        "sky": themes.OPTIONAL_GALACTIC_SKY,
        "compress": {"set": COMPRESS_SET, "r0": COMPRESS_R0_KLY},
        "alt_size": {"set": SIZE_SET},
        "optional_sets": [dict(o, menu="features") for o in sets],
    }
    if on_map:
        # What the viewer needs to open on the record's cover: the picture, the switch that allows it, the
        # set it turns on, the point that sits under the picture's mark, and the picture's ruler in the
        # scene (the map's line to the Galactic centre, which the photograph's own line is laid over).
        meta["opening"] = {"set": OPENING_SET, "image": OPENING_IMAGE, "show": MAP_SET, "anchor": [0.0, 0.0, 0.0],
                           "normal": [0.0, 0.0, 1.0], "ruler": list(GALACTIC_CENTRE_KLY),
                           "note": OPENING_NOTE}
    fig = go.Figure(data=traces)
    fig.update_layout(
        title=dict(text=title, font=dict(color=themes.FONT_COLOR, size=16)),
        scene=themes.make_scene_style(half, half, half),
        meta=meta,
        **themes.LAYOUT_DEFAULTS,
    )
    ranked = {"pulsar": sum(1 for s in pulsars if s.rank is not None),
              "magnetar": sum(1 for s in magnetars if s.rank is not None)}
    return fig, pulsars_info(placed + added, ranked, len(assumed), {s.name: m for m in stars.get("map", [])
                                                                    for s, _ in on_map if s.name == m.name})


# ── the info panel ─────────────────────────────────────────────────────────

def _length(ly: float) -> str:
    """A distance in light years, to the figures the tab has."""
    return f"{float(f'{ly:.4g}'):,.0f} light years" if ly >= 100 else f"{ly:.3g} light years"


def _kpc(v: float) -> str:
    return f"{v:.3g} kpc"


def _sci(v: float, unit: str) -> str:
    """1.3e12 as 1.3 × 10^12, with its unit."""
    exp = int(math.floor(math.log10(abs(v))))
    return f"{v / 10 ** exp:.3g} × 10^{exp} {unit}".strip()


def _years(v: float) -> str:
    for size, word in ((1e9, "billion"), (1e6, "million")):
        if v >= size:
            return f"{v / size:,.3g} {word} years"
    return f"{float(f'{v:.3g}'):,.0f} years"


def _period(p: float) -> str:
    return f"{p * 1000:.4g} milliseconds" if p < 0.1 else f"{p:.4g} seconds"


PROXY = "a proxy from the spin and its slowing (a dipole in a vacuum), not a measurement"


def neutron_star_rows(s: NeutronStar, n: int, on_map: NeutronStar | None = None) -> list[list]:
    """[label, value, note] rows for one neutron star's info panel; `on_map` is its Voyager map row, if any."""
    kind = KINDS[kind_of(s)][0].rstrip("s")
    if s.tab == "magnetar" and s.kind:
        k = s.kind.strip()
        kind = k if k.lower().startswith("magnetar") else             f"{k} magnetar" if k.lower() == "confirmed" else k.replace("andidate", "andidate magnetar")
    hollow = ("" if s.solid else
              "drawn hollow: " + ("at an assumed distance, which nothing measures" if s.assumed else
                                  "a candidate, not a confirmed magnetar" if s.candidate else
                                  "its distance is a model's, not a measurement"))
    rows = [["Kind", kind, hollow]]
    if s.other_name:
        rows.append(["Also called", s.other_name, ""])
    if s.rank is not None and s.tab != "map":
        among = "pulsars on the tab" if s.tab == "pulsar" else "magnetars with a published distance"
        rows.append(["Distance rank", f"{s.rank} of {n}", f"1 = nearest the Sun, among the {among}"])
    note = _kpc(s.distance_kpc) if s.distance_kpc is not None else ""
    if s.distance_low_kpc is not None and s.distance_high_kpc is not None:
        note += f" ({s.distance_low_kpc:.3g} to {s.distance_high_kpc:.3g})"
    rows.append(["Distance", _length(s.distance_ly) + (" (assumed)" if s.assumed else ""),
                 " · ".join(v for v in (note, s.basis) if v)])
    if s.assumed:
        rows.append(["Distance standing", "assumed", "no distance is published for it: no rank, and off the map "
                                                     "unless Assumed distances is switched on"])
    if s.tab != "magnetar":
        rows.append(["Distance confidence", s.confidence or "no data",
                     "a parallax, an association or hydrogen absorption" if not s.model_distance else
                     "from how far its pulses are delayed by the Galaxy's electrons, through a model of them"])
        if s.model_distance and s.dm_ymw16_kpc is not None:
            other = "no value" if s.dm_ne2001_kpc is None else \
                f"{_kpc(s.dm_ne2001_kpc)} ({_length(s.dm_ne2001_kpc * LY_PER_KPC)})"
            rows.append(["The two models", f"YMW16 {_kpc(s.dm_ymw16_kpc)} · NE2001 {other}",
                         "two models of the Galaxy's electrons; Distance model range draws the span between them"])
        if s.parallax_mas is not None:
            rows.append(["Parallax", f"{s.parallax_mas:g} mas", ""])
    if s.period_s is not None:
        rows.append(["Spin period", _period(s.period_s),
                     "" if s.period_derivative is None else
                     f"slowing by {_sci(s.period_derivative, 's/s')}"
                     + (" (an upper limit)" if s.derivative_limit else "")])
    limit = " · an upper limit" if s.derivative_limit else ""
    if s.field_gauss:
        rows.append(["Magnetic field", _sci(s.field_gauss, "gauss"), PROXY + limit])
    if s.age_yr:
        rows.append(["Characteristic age", _years(s.age_yr),
                     PROXY + (" · a lower limit" if s.derivative_limit else "")])
    if s.power_erg_s:
        rows.append(["Spin-down power", _sci(s.power_erg_s, "erg/s"), PROXY + limit])
    if s.binary:
        rows.append(["Companion", s.binary, ""])
    if s.association:
        rows.append(["Associated with", s.association, ""])
    if s.pm_ra_mas_yr is not None and s.pm_dec_mas_yr is not None:
        rows.append(["Proper motion", f"{math.hypot(s.pm_ra_mas_yr, s.pm_dec_mas_yr):.3g} mas a year",
                     f"RA {s.pm_ra_mas_yr:+.3g}, Dec {s.pm_dec_mas_yr:+.3g}" + (f" · {s.pm_source}" if s.pm_source else "")])
    if s.transverse_kms is not None:
        rows.append(["Speed across the sky", f"{s.transverse_kms:,.3g} km/s",
                     f"{s.transverse_kms * KLY_PER_KMS * 1000:,.3g} light years in {ARROW_YEARS:,} years, the arrow's "
                     "length · relative to the Sun, with no speed along the line of sight"
                     + (" · scales with a model distance" if s.model_distance else "")
                     + (" · scales with an assumed distance" if s.assumed else "")])
    if on_map is not None and on_map.map_line is not None:
        m = on_map
        rows.append(["Voyager pulsar map", f"line {m.map_line} of 14",
                     "counted clockwise from the line to the Galaxy's centre"
                     + (f" · {m.map_name} to the map's designers" if m.map_name else "")])
        if m.map_units is not None and m.map_period_s is not None:
            rows.append(["Period on the map", _period(m.map_period_s),
                         f"written along the line in binary as {m.map_units:,} periods of the hydrogen "
                         "hyperfine transition, as measured about 1970"])
        if m.map_longitude_deg is not None and m.map_length is not None:
            rows.append(["Drawn on the map", f"toward l {m.map_longitude_deg:.0f}°, length {m.map_length:g}",
                         "the line to the Galaxy's centre is 100; the map's distances are those of 1971 and off "
                         "by factors of several, so the line here is longer or shorter than the etched one"])
    if s.l_deg is not None and s.b_deg is not None:
        rows.append(["Galactic position", f"l {s.l_deg:.2f}°, b {s.b_deg:+.2f}°",
                     f"RA {s.ra_deg:.3f}°, Dec {s.dec_deg:+.3f}°" if s.ra_deg is not None else ""])
    if s.notes:
        rows.append(["Notes", s.notes, ""])
    if s.checked:
        rows.append(["Checked", "against its catalogue", s.checked])
    if s.distance_source:
        rows.append(["Distance source", s.distance_source, ""])
    if s.timing_source:
        rows.append(["Timing source", s.timing_source, s.position_source and f"position: {s.position_source}"])
    return rows


def pulsars_info(stars: list[NeutronStar], ranked: dict, n_assumed: int = 0, on_map: dict | None = None) -> dict:
    """Body name -> info-panel entry, keyed as the figure names the markers."""
    out = {SUN_NAME: {
        "rows": [["Position", "the origin", "every distance here is measured from the Sun"],
                 ["Scale", "1 kly = 1,000 light years", "the pulsars are all inside 1,300 light years; the "
                                                        "farthest magnetar is 200 times farther"],
                 ["Filled markers", "a measured or published distance",
                  "a disc is a pulsar (smaller: a millisecond pulsar), a diamond a magnetar, a square a pulsar "
                  "that has burst like a magnetar"],
                 ["Hollow markers", "not established",
                  "a pulsar whose distance is a model's (three in four of them, the nearest thirteen included), "
                  "a magnetar candidate, or a magnetar at an assumed distance"
                  + (f" ({n_assumed}, behind the Assumed distances switch)" if n_assumed else "")],
                 ["Field, age and power", "proxies",
                  "computed from each star's spin period and how fast it is slowing, for an ideal dipole: "
                  "conventional figures, not measurements"],
                 ["Arrows", f"{ARROW_YEARS:,} years of travel",
                  "Motion across the sky: a proper motion at the star's distance. Relative to the Sun, with no "
                  "speed along the line of sight, so not a space velocity"],
                 ["What is missing", "most of them",
                  "a pulsar is seen only if its beam sweeps the Earth, and surveys reach the faint ones only "
                  "nearby: this is the nearest known, not the nearest there are"]],
        "zoom_half": SUN_ZOOM_KLY, "sources": [], "goto": system_id_for_host("Sun")}}
    for s in stars:
        out[s.name] = {"rows": neutron_star_rows(s, ranked.get(s.tab, 0), (on_map or {}).get(s.name)),
                       "zoom_half": max(0.08 * s.distance_ly, 40.0) * KLY_PER_LY,
                       # Sources from every tab it is on (a pulsar of the map may be on the pulsar tab too), and
                       # the dataset named for the tab this row is on.
                       "sources": object_sources.add(s.links, s.name, *object_sources.NEUTRON_STARS,
                                                     own=TABS[s.tab][0])}
    return out
