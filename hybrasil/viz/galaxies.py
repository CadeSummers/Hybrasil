# SPDX-FileCopyrightText: 2026 Cade Summers
# SPDX-License-Identifier: AGPL-3.0-or-later
"""Nearest Galaxies: the 100 Nearest Galaxies tab as a view of the Local Group.

A listed *view* of its own kind ("galaxies", listed under the Other System Type), built like the views of stars in motion
(`star_motion.py`) but from `models.Galaxy` rows, in thousands of light years (kly) with the Sun at
the origin on galactic axes: +x toward the galactic centre, +y along the Milky Way's rotation, +z to
its north pole.  Each galaxy is a marker, an outline at its true size (an ellipse on the plane of
the sky, or a tilted disc where an inclination is on file), and an arrow for 100 million years of
travel at today's velocity.  Play carries each galaxy with a measured space velocity along a
modelled orbit, 500 million years either side of today (`mechanics/galactic_orbits.py`).  See
docs/architecture/galaxies.md.
"""

from __future__ import annotations

import math
from typing import Optional

import plotly.graph_objects as go

from ..data import object_sources, star_sources
from ..data.builtin_systems import system_id_for_host
from ..mechanics import galactic_orbits
from ..mechanics.orientation import galactic_unit
from ..mechanics.units import LY_PER_YEAR_PER_KMS
from ..models.galaxy import Galaxy
from . import bursts as burst_overlay
from . import themes
from .brightest_stars import sphere_trace
from .star_motion import REFERENCE, SUN_COLOUR, SUN_NAME, arrow_points

VIEW_KEY = "nearest-galaxies"
VIEW_NAME = "Nearest Galaxies"
UNITS = "kly"
KLY_PER_KPC = 3.261563777
# The view's half-width, and how far out a burst is taken for its overlay (the owner's figure,
# 1 Dec 2026).  The farthest galaxy on the tab, M31, is at 2,532 kly.
RANGE_KLY = 2600.0
REFERENCE_FRACTION = 0.82

# An arrow's tip is where the galaxy would be after this long at today's velocity, in a straight
# line.  A satellite's real path is an orbit, so the arrow says how fast and which way, not where.
ARROW_YEARS = 100_000_000
KLY_PER_KMS = ARROW_YEARS * LY_PER_YEAR_PER_KMS / 1000.0        # 0.33356 kly per km/s
ARROW_HEAD_KLY = 15.0
ARROW_LABEL = "100 Myr"

# The two frames the frame button switches between.  The tab's space velocities are galactocentric:
# measured in the Milky Way's rest frame, the Sun's own motion taken out.
FRAME_MW, FRAME_SUN = "mw", "sun"
MOTION_FRAMES = ((FRAME_MW, "Milky Way Rest Frame"), (FRAME_SUN, "Solar Reference"))
MOTION_FRAME_TITLE = "Velocity Frame"
# The Sun's velocity in that frame, km/s on galactic axes: astropy's Galactocentric defaults, which
# the tab's velocities were computed with (data/nearest_galaxies/research.py, FRAME_NOTE; Drimmel &
# Poggio 2018, Reid & Brunthaler 2004).  Subtracting it gives a velocity as measured from the Sun.
SUN_GC_KMS = galactic_orbits.SUN_GC_KMS
MOTION_GROUP = "motion"
MOTION_TITLE = f"Space velocity ({ARROW_LABEL} of travel)"
RADIAL_GROUP = "radial"
RADIAL_TITLE = f"Radial velocity only ({ARROW_LABEL}, along the line of sight)"
APPROACHING, RECEDING = "#5AA0FF", "#FF5A4A"

# Legend groups by parent, in legend order: key -> (title, colour).
PARENT_GROUPS = {
    "mw": ("The Milky Way and its satellites", "#FFD166"),
    "lmc": ("Satellites of the Large Magellanic Cloud", "#4DD0C8"),
    "m31": ("Andromeda (M31) and its satellites", "#C792EA"),
    "isolated": ("Isolated Local Group members", "#C8CED8"),
}
PARENT_HEADING = "Galaxies by parent"
# The other grouping, behind the "Group by galaxy type" switch: key -> (title, colour, type codes).
TYPE_GROUPS = {
    "spiral": ("Spirals (SA, SB)", "#FFD166", ("SA", "SB")),
    "irregular": ("Irregulars (Irr, dIrr)", "#7FDBFF", ("Irr", "dIrr")),
    "elliptical": ("Dwarf and compact ellipticals (dE, cE)", "#FF9F6B", ("dE", "cE")),
    "transition": ("Transition dwarfs (dTrans)", "#9BE28A", ("dTrans",)),
    "spheroidal": ("Dwarf spheroidals (dSph)", "#C792EA", ("dSph",)),
    "ultrafaint": ("Ultra-faint dwarfs (UFD)", "#8FA3C8", ("UFD",)),
    "other": ("Type not on file", "#CCCCCC", ()),
}
TYPE_HEADING = "Galaxies by type"
TYPE_NAMES = {"SA": "spiral", "SB": "barred spiral", "Irr": "irregular", "dIrr": "dwarf irregular",
              "dSph": "dwarf spheroidal", "UFD": "ultra-faint dwarf", "dE": "dwarf elliptical",
              "cE": "compact elliptical", "dTrans": "transition dwarf"}

# Play: each galaxy with a measured space velocity, and the Sun, along an orbit integrated in the
# pull of the hosts, ORBIT_MYR either side of today.  ORBIT_STEPS frames cover ORBIT_MYR, one per
# sample of the path, so a marker on a whole frame is on a sample.
ORBIT_MYR = 500
ORBIT_STEPS = 200
ORBIT_LABEL = f"{ORBIT_MYR} Myr"
ORBIT_GROUP = "orbit"
ORBIT_TITLE = f"Modelled orbit (±{ORBIT_LABEL})"
ORBIT_OPACITY = 0.4
# The galaxies whose gravity the model counts, beside the Milky Way: each needs a halo mass and a
# space velocity on the tab.
HOST_NAMES = ("Large Magellanic Cloud", "Andromeda Galaxy (M31)")
ORBIT_NOTE = ("one orbit in an assumed field (the Milky Way, the Large Magellanic Cloud and Andromeda, at "
              "the tab's masses), not a measurement: no dynamical friction, no tides, no velocity errors")

# Outlines: one translucent mesh per galaxy, at its true size.
OUTLINE_GROUP = "Galaxy outlines (true size)"
OUTLINE_HEADING = "Outlines"
OUTLINE_OPACITY = 0.28
OUTLINE_STEPS = 48
# The north celestial pole on galactic axes (l, b), J2000: what turns a position angle, measured
# from north through east on the sky, into a direction in this scene.
NORTH_POLE_LB = (122.93192, 27.12825)

# Optional sets, each a row of the viewer's Even more features menu.
TYPE_SET = "group-by-type"
COMPRESS_SET = "compress-distances"
COMPRESS_R0_KLY = 50.0
SHELLS_KLY = (100.0, 1000.0)
VPOS_SET = "plane-vpos"
GPOA_SET = "plane-m31"
# The two planes of satellites, as fitted by Pawlowski, Kroupa & Jerjen 2013 (MNRAS 435, 1928;
# arXiv:1307.6210): the direction of the plane's normal in galactic (l, b), its RMS half-thickness,
# and the galaxy it passes through.  The radius drawn is the structure's reach: 250 kpc for the
# Milky Way's (Pawlowski, McGaugh & Jerjen 2015, arXiv:1407.2612), half of the "about 400 kpc"
# across that Ibata et al. 2013 (Nature 493, 62) give Andromeda's.
PLANES = (
    {"set": VPOS_SET, "label": "Milky Way satellite plane (VPOS)", "normal_lb": (169.5, -2.8),
     "rms_kpc": 19.9, "radius_kpc": 250.0, "colour": "#FFD166", "centre": "mw",
     "title": "The Vast Polar Structure: the plane most of the Milky Way's satellites lie near, almost "
              "square to its disc (the fit without three outliers, VPOS-3, of Pawlowski, Kroupa & Jerjen 2013)"},
    {"set": GPOA_SET, "label": "M31 satellite plane", "normal_lb": (205.8, 7.6),
     "rms_kpc": 13.6, "radius_kpc": 200.0, "colour": "#C792EA", "centre": "m31",
     "title": "The Great Plane of Andromeda: the thin plane about half of M31's satellites lie in, seen "
              "nearly edge-on from here (Ibata et al. 2013; the 19-galaxy fit of Pawlowski, Kroupa & Jerjen 2013)"},
)
M31_NAME = "Andromeda Galaxy (M31)"
SUN_SIZE = 7.0
RING_SIZE, RING_WIDTH = 7.0, 1.5
SUN_ZOOM_KLY = 40.0


# ── vectors ────────────────────────────────────────────────────────────────

def _add(a, b): return tuple(x + y for x, y in zip(a, b))
def _sub(a, b): return tuple(x - y for x, y in zip(a, b))
def _mul(a, k): return tuple(x * k for x in a)
def _dot(a, b): return sum(x * y for x, y in zip(a, b))
def _norm(a): return math.sqrt(_dot(a, a))


def _cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def _unit(a):
    n = _norm(a)
    return _mul(a, 1.0 / n) if n else (0.0, 0.0, 0.0)


# ── what a row is ──────────────────────────────────────────────────────────

def is_home(g: Galaxy) -> bool:
    """The Milky Way's own row: the tab puts it at distance 0, the Sun being inside it."""
    return g.distance_kly == 0


def position_kly(g: Galaxy) -> tuple[float, float, float]:
    """Where the galaxy is drawn.  The Milky Way is drawn at its centre, not at the Sun."""
    if is_home(g):
        return (g.distance_gc_kly or 26.5, 0.0, 0.0)
    return (g.x_kly, g.y_kly, g.z_kly)


def parent_group(g: Galaxy) -> str:
    p = g.parent
    if g.name == M31_NAME or p.startswith("Andromeda"):
        return "m31"
    if p.startswith("Large Magellanic"):
        return "lmc"
    if p.startswith("Milky Way") or is_home(g):
        return "mw"
    return "isolated"


def type_group(g: Galaxy) -> str:
    return next((k for k, (_, _, codes) in TYPE_GROUPS.items() if g.type in codes), "other")


def marker_size(abs_mag: Optional[float]) -> float:
    """Pixels from the absolute V magnitude: 13 for the Milky Way, 4 for the faintest dwarfs."""
    if abs_mag is None:
        return 4.5
    return max(3.5, min(14.0, 3.5 - 0.45 * abs_mag))


def radius_kly(g: Galaxy) -> Optional[float]:
    """The outline's semi-major axis: half the tab's Diameter, whose definition is its own column."""
    return None if not g.diameter_ly else g.diameter_ly / 2000.0


# ── motion ─────────────────────────────────────────────────────────────────

def velocity_kms(g: Galaxy, frame: str) -> Optional[tuple[tuple[float, float, float], str]]:
    """((vx, vy, vz) km/s, "space" or "radial") in `frame`, or None where nothing is measured.

    A galaxy with a proper motion has its whole velocity.  One with a radial velocity alone has
    only the part along the line of sight from the Sun, drawn as that.  The Milky Way is at rest
    in its own frame and moves against the Sun's.
    """
    if is_home(g):
        return None if frame == FRAME_MW else (tuple(-c for c in SUN_GC_KMS), "space")
    if g.velocity_gc_kms is not None:
        v = tuple(g.velocity_gc_kms)
        return (v if frame == FRAME_MW else _sub(v, SUN_GC_KMS)), "space"
    radial = g.radial_velocity_gsr_kms if frame == FRAME_MW else g.radial_velocity_kms
    if radial is None or not g.has_position:
        return None
    return _mul(_unit(position_kly(g)), radial), "radial"


def approaching(g: Galaxy, frame: str) -> Optional[bool]:
    """Whether the galaxy is closing in `frame`: on the Milky Way's centre in its rest frame, on the
    Sun in the Sun's.  A radial-only velocity is along the Sun's line of sight in both."""
    got = velocity_kms(g, frame)
    if got is None:
        return None
    v, kind = got
    p = position_kly(g)
    if is_home(g):
        return None
    if frame == FRAME_MW and kind == "space":
        p = _sub(p, (26.5, 0.0, 0.0))
    return _dot(v, p) < 0


def weak_motion(g: Galaxy) -> bool:
    """A space velocity good to a factor of two at best: the proper motion's uncertainty is over half
    the proper motion itself.  Drawn dashed.  (The tab's own WEAK cell notes apply a like test to the
    tangential velocity, data/nearest_galaxies/plan.py, and flag fewer.)

    A velocity with no proper motion on the tab is a vector taken whole from a paper whose proper
    motion is unpublished (Andromeda XVI, data/nearest_galaxies/motion_search.md): there is nothing
    to test it with, and it is weak."""
    pm = (g.pm_ra_mas_yr, g.pm_dec_mas_yr, g.pm_ra_err_mas_yr, g.pm_dec_err_mas_yr)
    if g.velocity_gc_kms is None:
        return False
    if None in pm:
        return True
    return math.hypot(pm[2], pm[3]) > 0.5 * math.hypot(pm[0], pm[1])


def orbit_ranges() -> list[dict]:
    """What Play can run over, as `star_motion.drift_ranges()` gives it for the stars."""
    span = ORBIT_LABEL
    return [{"key": "future", "label": f"Now \u2192 +{span}", "from": 0, "to": 1},
            {"key": "past", "label": f"\u2212{span} \u2192 Now", "from": -1, "to": 0},
            {"key": "both", "label": f"\u2212{span} \u2192 +{span}", "from": -1, "to": 1}]


def has_orbit(g: Galaxy) -> bool:
    """Whether Play moves it: the Milky Way, and any galaxy with a whole measured velocity."""
    return is_home(g) or (g.velocity_gc_kms is not None and g.has_position)


def orbit_paths(galaxies: list[Galaxy]) -> dict:
    """Name -> the points of its path in the scene (kly, today's Sun at the origin, the Milky Way's
    rest frame of today), 2 * ORBIT_STEPS + 1 of them from ORBIT_MYR ago to ORBIT_MYR ahead, the
    middle one being where it is drawn today.  The Sun's is under SUN_NAME.

    {} where the Milky Way's row or its masses are missing: there is then no field to move in.
    """
    home = next((g for g in galaxies if is_home(g)), None)
    if home is None or not home.halo_mass_sun or not home.stellar_mass_sun:
        return {}
    centre = position_kly(home)

    def kpc(p):
        return tuple(c / KLY_PER_KPC for c in _sub(p, centre))
    hosts = [galactic_orbits.Host(home.name, (0.0, 0.0, 0.0), (0.0, 0.0, 0.0),
                                  galactic_orbits.milky_way_parts(home.halo_mass_sun, home.stellar_mass_sun))]
    hosts += [galactic_orbits.Host(g.name, kpc(position_kly(g)), g.velocity_gc_kms,
                                   galactic_orbits.halo_parts(g.halo_mass_sun))
              for g in galaxies if g.name in HOST_NAMES and g.halo_mass_sun and has_orbit(g)]
    host_names = [h.name for h in hosts]
    tracers = [g for g in galaxies if has_orbit(g) and g.name not in host_names]
    orbits = galactic_orbits.integrate(
        hosts, [kpc(position_kly(g)) for g in tracers] + [kpc((0.0, 0.0, 0.0))],
        [g.velocity_gc_kms for g in tracers] + [SUN_GC_KMS],
        span_myr=ORBIT_MYR, sample_myr=ORBIT_MYR / ORBIT_STEPS)
    today = {g.name: position_kly(g) for g in galaxies}
    today[SUN_NAME] = (0.0, 0.0, 0.0)
    out = {}
    for names, block in ((host_names, orbits.hosts), ([g.name for g in tracers] + [SUN_NAME], orbits.tracers)):
        for i, name in enumerate(names):
            pts = [tuple(round(float(c) * KLY_PER_KPC + o, 3) for c, o in zip(p, centre)) for p in block[:, i]]
            pts[orbits.now] = tuple(today[name])
            out[name] = pts
    return out


def rides_with(g: Galaxy) -> Optional[str]:
    """The host a galaxy with no orbit of its own is carried by, or None.

    A satellite of a host that moves (HOST_NAMES) and has no whole velocity would be left behind as
    its parent goes: Andromeda travels some 120 kly in ORBIT_MYR.  It is held at today's offset from
    the parent instead.  That is an assumption, not an orbit: the panel says so and no line is drawn.
    The Milky Way's own still satellites are not carried: it is the frame's rest, and barely moves."""
    if has_orbit(g) or not g.has_position:
        return None
    return g.parent if g.parent in HOST_NAMES else None


def carried_paths(galaxies: list[Galaxy], paths: dict) -> dict:
    """Name -> the points of a carried galaxy's path (`rides_with`): its host's path from `orbit_paths`,
    moved by where the galaxy is from that host today.  Empty where the host has no path."""
    today = {g.name: position_kly(g) for g in galaxies if g.has_position}
    out = {}
    for g in galaxies:
        host = rides_with(g)
        if host is None or host not in paths or host not in today:
            continue
        offset = _sub(today[g.name], today[host])
        pts = [tuple(round(c + o, 3) for c, o in zip(p, offset)) for p in paths[host]]
        pts[len(pts) // 2] = tuple(today[g.name])
        out[g.name] = pts
    return out


# ── outlines ───────────────────────────────────────────────────────────────

def sky_axes(direction) -> tuple[tuple, tuple, tuple]:
    """(line of sight, north, east) unit vectors at a direction from the Sun, on galactic axes."""
    u = _unit(direction)
    east = _unit(_cross(galactic_unit(*NORTH_POLE_LB), u))
    return u, _cross(u, east), east


def outline_axes(g: Galaxy) -> Optional[tuple[str, tuple, tuple, tuple]]:
    """(shape, centre, semi-major vector, semi-minor vector) of the galaxy's outline, in kly.

    "disc": a circle seen at the row's inclination, turned about its position angle.  The edge a
    quarter turn anticlockwise on the sky from the position angle is drawn as the nearer one, which
    is M31's north-west; the tab holds no near side.  The Milky Way's is its own plane, about its
    centre.  "ellipse": the row's ellipticity and position angle, flat on the plane of the sky.
    "circle": no position angle or no ellipticity on file.
    """
    a = radius_kly(g)
    if a is None or not (g.has_position or is_home(g)):
        return None
    c = position_kly(g)
    if is_home(g):
        return "disc", c, (a, 0.0, 0.0), (0.0, a, 0.0)
    u, north, east = sky_axes(c)
    pa = g.position_angle_deg
    if pa is None:
        return "circle", c, _mul(north, a), _mul(east, a)
    major = _add(_mul(north, math.cos(math.radians(pa))), _mul(east, math.sin(math.radians(pa))))
    minor = _cross(u, major)
    if g.inclination_deg is not None:
        i = math.radians(g.inclination_deg)
        tilted = _sub(_mul(minor, math.cos(i)), _mul(u, math.sin(i)))
        return "disc", c, _mul(major, a), _mul(tilted, a)
    if g.ellipticity is None:
        return "circle", c, _mul(north, a), _mul(east, a)
    return "ellipse", c, _mul(major, a), _mul(minor, a * (1.0 - g.ellipticity))


def outline_mesh(centre, major, minor, rings: int = 2, steps: int = OUTLINE_STEPS):
    """(points, triangles) of a filled ellipse: its centre, then `rings` rings of `steps` points.
    More than one ring, so a map that bends space (compressed distances) bends the disc smoothly."""
    pts = [tuple(centre)]
    for r in range(1, rings + 1):
        f = r / rings
        for s in range(steps):
            t = 2 * math.pi * s / steps
            pts.append(_add(centre, _add(_mul(major, f * math.cos(t)), _mul(minor, f * math.sin(t)))))
    tris = []
    for s in range(steps):
        tris.append((0, 1 + s, 1 + (s + 1) % steps))
    for r in range(1, rings):
        a0, b0 = 1 + (r - 1) * steps, 1 + r * steps
        for s in range(steps):
            n = (s + 1) % steps
            tris += [(a0 + s, b0 + s, b0 + n), (a0 + s, b0 + n, a0 + n)]
    return pts, tris


def _outline_trace(g: Galaxy, colour: str, first: bool) -> Optional[go.Mesh3d]:
    shape = outline_axes(g)
    if shape is None:
        return None
    _, c, major, minor = shape
    pts, tris = outline_mesh(c, major, minor, rings=6 if is_home(g) else 2)
    return go.Mesh3d(
        x=[p[0] for p in pts], y=[p[1] for p in pts], z=[p[2] for p in pts],
        i=[t[0] for t in tris], j=[t[1] for t in tris], k=[t[2] for t in tris],
        color=colour, opacity=OUTLINE_OPACITY, name=f"{g.name} outline", hoverinfo="skip",
        legendgroup=OUTLINE_GROUP, showlegend=first, meta={"owner": g.name},
    )


# ── satellite planes ───────────────────────────────────────────────────────

def plane_traces(plane: dict, centre, owner: str) -> list[go.Scatter3d]:
    """A plane of satellites as three rings and three diameters about `centre`, behind its switch."""
    n = galactic_unit(*plane["normal_lb"])
    a = _unit(_cross(n, (0.0, 0.0, 1.0)))
    b = _cross(n, a)
    radius = plane["radius_kpc"] * KLY_PER_KPC
    lines = []
    for f in (1 / 3, 2 / 3, 1.0):
        lines.append([_add(centre, _add(_mul(a, radius * f * math.cos(t)), _mul(b, radius * f * math.sin(t))))
                      for t in (2 * math.pi * s / 96 for s in range(97))])
    for k in range(3):
        t = math.pi * k / 3
        d = _add(_mul(a, radius * math.cos(t)), _mul(b, radius * math.sin(t)))
        lines.append([_sub(centre, d), tuple(centre), _add(centre, d)])
    return [go.Scatter3d(
        x=[p[0] for p in pts], y=[p[1] for p in pts], z=[p[2] for p in pts], mode="lines",
        name=plane["label"], line=dict(color=plane["colour"], width=1), opacity=0.55,
        showlegend=False, hoverinfo="skip", legendgroup=plane["set"],
        legendgrouptitle=dict(text=plane["label"]), meta={"owner": owner, "optional": plane["set"]},
    ) for pts in lines]


# ── the figure ─────────────────────────────────────────────────────────────

def _xyz(points):
    return [p[0] for p in points], [p[1] for p in points], [p[2] for p in points]


def build_galaxies_figure(galaxies: list[Galaxy], source: str = "",
                          bursts: Optional[dict] = None) -> tuple[go.Figure, dict]:
    """(figure, body info) for the tab's galaxies, with the Sun at the origin.

    `bursts` is `bursts_loader.load_bursts()`'s dict: those within RANGE_KLY become markers of the
    optional set `bursts.OVERLAY_SET`.
    """
    placed = [g for g in galaxies if g.has_position or is_home(g)]
    # The legend lists groups in the order it first meets them.
    order = list(PARENT_GROUPS)
    placed.sort(key=lambda g: (order.index(parent_group(g)), g.rank or 0))
    far = max(placed, key=lambda g: g.distance_kly or 0.0)
    half = RANGE_KLY
    assert far.distance_kly <= RANGE_KLY, f"{far.name} is beyond the view's range"

    paths = orbit_paths(placed)
    # Satellites with no orbit of their own, moved with their host: a path, and no orbit line.
    carried = carried_paths(placed, paths)

    def flat(name):
        return [c for p in (paths.get(name) or carried[name]) for c in p]
    traces = [go.Scatter3d(
        x=[0.0], y=[0.0], z=[0.0], mode="markers+text", name=SUN_NAME, text=[SUN_NAME],
        marker=dict(size=SUN_SIZE, color=SUN_COLOUR, line=dict(width=0)), showlegend=True, hoverinfo="name",
        meta={"path": flat(SUN_NAME)} if SUN_NAME in paths else None,
    )]
    outlines = []
    for g in placed:
        x, y, z = position_kly(g)
        key, tkey = parent_group(g), type_group(g)
        title, colour = PARENT_GROUPS[key]
        hollow = not g.confirmed
        traces.append(go.Scatter3d(
            x=[x], y=[y], z=[z], mode="markers", name=g.name,
            # A candidate or disputed galaxy is a ring, as the Sgr A* cluster draws its disputed stars.
            # Never smaller than RING_SIZE: a ring drawn smaller closes up into a dot.
            marker=dict(size=max(marker_size(g.abs_mag), RING_SIZE) if hollow else marker_size(g.abs_mag),
                        color="rgba(0,0,0,0)" if hollow else colour,
                        line=dict(width=RING_WIDTH, color=colour) if hollow else dict(width=0)),
            showlegend=False, hoverinfo="name", legendgroup=title, legendgrouptitle=dict(text=title),
            meta={"alt_group": TYPE_GROUPS[tkey][0], "alt_colour": TYPE_GROUPS[tkey][1],
                  **({"path": flat(g.name)} if g.name in paths or g.name in carried else {})},
        ))
        mesh = _outline_trace(g, colour, first=not outlines)
        if mesh is not None:
            outlines.append(mesh)

    counts = {"space": 0, "radial": 0}
    arrows = []
    for frame, _ in MOTION_FRAMES:
        for g in placed:
            got = velocity_kms(g, frame)
            if got is None:
                continue
            v, kind = got
            if frame == FRAME_MW:
                counts[kind] += 1
            closing = approaching(g, frame)
            xs, ys, zs = _xyz(arrow_points(position_kly(g), v, KLY_PER_KMS, ARROW_HEAD_KLY))
            space = kind == "space"
            arrows.append(go.Scatter3d(
                x=xs, y=ys, z=zs, mode="lines", name=f"{g.name} motion ({frame})",
                line=dict(color="#DDDDDD" if closing is None else APPROACHING if closing else RECEDING,
                          width=2 if space else 1, dash="dash" if space and weak_motion(g) else "solid"),
                opacity=0.85 if space else 0.6, showlegend=False, hoverinfo="skip",
                legendgroup=MOTION_GROUP if space else RADIAL_GROUP,
                legendgrouptitle=dict(text=MOTION_TITLE if space else RADIAL_TITLE),
                meta={"owner": g.name, "frame": frame},
            ))
    traces += arrows
    # The path Play carries each galaxy along, point for point, so a marker never leaves its line.
    for g in placed:
        if g.name not in paths:
            continue
        xs, ys, zs = _xyz(paths[g.name])
        traces.append(go.Scatter3d(
            x=xs, y=ys, z=zs, mode="lines", name=f"{g.name} orbit",
            line=dict(color=PARENT_GROUPS[parent_group(g)][1], width=1, dash="dash" if weak_motion(g) else "solid"),
            opacity=ORBIT_OPACITY, showlegend=False, hoverinfo="skip", legendgroup=ORBIT_GROUP,
            legendgrouptitle=dict(text=ORBIT_TITLE), meta={"owner": g.name},
        ))

    by_name = {g.name: g for g in placed}
    home = next((g for g in placed if is_home(g)), None)
    centres = {"mw": home, "m31": by_name.get(M31_NAME)}
    planes = [p for p in PLANES if centres.get(p["centre"]) is not None]
    for p in planes:
        c = centres[p["centre"]]
        traces += plane_traces(p, position_kly(c), c.name)

    for name, axis, colour in REFERENCE:
        tip = _mul(axis, half * REFERENCE_FRACTION)
        traces.append(go.Scatter3d(
            x=[0, tip[0]], y=[0, tip[1]], z=[0, tip[2]], mode="lines+text",
            name=name, text=["", name], line=dict(color=colour, width=2, dash="dash"),
            opacity=0.6, showlegend=True, hoverinfo="skip",
        ))
    traces += [sphere_trace(r, True, UNITS) for r in SHELLS_KLY]
    burst_traces, burst_info = burst_overlay.overlay_traces(bursts or {}, RANGE_KLY)
    traces += burst_traces
    traces += outlines

    n = len(placed)
    title = (f"{VIEW_NAME} — {n} galaxies out to {far.distance_kly:,.0f} kly ({far.name}), {counts['space']} with "
             f"a measured space velocity, {counts['radial']} with a radial velocity only · arrow = {ARROW_LABEL} "
             "of travel, blue approaching, red receding"
             + (f" · Play: modelled orbits over ±{ORBIT_LABEL}" if paths else "") + (f" · {source}" if source else ""))
    shells = " and ".join(f"{r:,.0f}" for r in SHELLS_KLY)
    sets = [
        {"key": TYPE_SET, "label": "Group by galaxy type",
         "title": "Colour and list the galaxies by what kind they are (spiral, irregular, dwarf spheroidal, "
                  "ultra-faint dwarf...) instead of by the galaxy they orbit"},
        {"key": COMPRESS_SET, "label": "Compress distances",
         "title": "Draw each galaxy at the logarithm of its distance, in its true direction, so the Milky "
                  f"Way's satellites and Andromeda's share the screen; shells mark {shells} kly"},
    ] + [{"key": p["set"], "label": p["label"], "title": p["title"]} for p in planes]
    if burst_traces:
        sets.append({"key": burst_overlay.OVERLAY_SET, "label": burst_overlay.OVERLAY_HEADING,
                     "title": f"The {len(burst_traces)} fast radio burst sources and magnetar giant flares within "
                              f"{RANGE_KLY:,.0f} kly: a disc for a radio burst source, a square for a giant flare, "
                              "hollow where the origin is in doubt. The Bursts view has the rest"})
    meta = {
        "units": UNITS, "view": VIEW_KEY, "group_heading": PARENT_HEADING, "band_heading": OUTLINE_HEADING,
        # This is the Milky Way seen from outside, so its sky is for looks.
        "sky": themes.OPTIONAL_GALACTIC_SKY,
        "motion_frames": {"title": MOTION_FRAME_TITLE, "default": FRAME_MW,
                          "options": [{"key": k, "label": lbl} for k, lbl in MOTION_FRAMES]},
        "alt_group": {"set": TYPE_SET, "heading": TYPE_HEADING},
        "compress": {"set": COMPRESS_SET, "r0": COMPRESS_R0_KLY},
        "optional_sets": [dict(o, default=False, menu="features") for o in sets],
    }
    if paths:
        # Play moves each body with a `path` along it: 2 * steps + 1 samples over -years..+years, in the
        # Milky Way's rest frame whichever frame the arrows are drawn in.
        meta["drift"] = {"years": ORBIT_MYR * 1_000_000, "steps": ORBIT_STEPS, "unit": "Myr", "paths": True,
                         "default": "future", "ranges": orbit_ranges()}
    fig = go.Figure(data=traces)
    fig.update_layout(
        title=dict(text=title, font=dict(color=themes.FONT_COLOR, size=16)),
        scene=themes.make_scene_style(half, half, half),
        meta=meta,
        **themes.LAYOUT_DEFAULTS,
    )
    return fig, {**burst_info, **galaxies_info(placed, moving=set(paths), carried=set(carried))}


# ── the info panel ─────────────────────────────────────────────────────────

def _short(text: str, limit: int = 260) -> str:
    text = " ".join((text or "").split())
    return text if len(text) <= limit else text[:limit - 3].rstrip() + "..."


def _fmt(v: float, fmt: str) -> str:
    """`fmt`, but a length of a thousand or more is written out, not as 8.74e+04."""
    return f"{v:,.0f}" if fmt == ",.4g" and abs(v) >= 1000 else format(v, fmt)


def _value(g: Galaxy, field: str, fmt: str, unit: str = "") -> str:
    """A field's value, or its bound ("< 47") where the tab holds only one, or "no data"."""
    v = getattr(g, field)
    if v is not None:
        return f"{_fmt(v, fmt)}{unit}"
    if field in g.upper_limits:
        return f"< {_fmt(g.upper_limits[field], fmt)}{unit}"
    if field in g.lower_limits:
        return f"> {_fmt(g.lower_limits[field], fmt)}{unit}"
    return "no data"


def _outline_text(g: Galaxy) -> tuple[str, str]:
    shape = outline_axes(g)
    if shape is None:
        return "not drawn", "no diameter on file"
    kind = shape[0]
    if is_home(g):
        return "a disc in the galactic plane", "about the galactic centre"
    if kind == "disc":
        return (f"a disc tilted {g.inclination_deg:g}° from face-on, turned about its position angle",
                "which edge is nearer is not on file: drawn as M31's is")
    if kind == "ellipse":
        return "an ellipse on the plane of the sky", "from its ellipticity and position angle, as seen from the Sun"
    return "a circle on the plane of the sky", "no position angle or ellipticity on file"


def motion_row(g: Galaxy, moving: bool, carried: bool = False) -> list:
    """The panel's row on what Play does with this galaxy.  `carried`: it has no orbit and is moved
    with its host (`rides_with`)."""
    label = f"Motion over ±{ORBIT_LABEL}"
    if carried:
        why = ("no proper motion on file" if g.radial_velocity_kms is not None else "no measured velocity on file")
        return [label, f"carried with {g.parent}", f"ASSUMED: {why}, so it is held at today's place beside its "
                "parent as that moves along its modelled path · not an orbit, and no orbit line is drawn"]
    if moving:
        if is_home(g):
            return [label, "a modelled path", "it is drawn at rest today, and moves as the Large Magellanic "
                    "Cloud and Andromeda pull on it · " + ORBIT_NOTE]
        return [label, "a modelled orbit", ORBIT_NOTE
                + (" · WEAK: its proper motion is uncertain by over half, and the path with it" if weak_motion(g) else "")]
    if g.velocity_gc_kms is None and g.radial_velocity_kms is not None:
        return [label, "drawn still", "no proper motion on file: a radial velocity alone gives no orbit"]
    return [label, "drawn still", "no measured velocity to model an orbit from"]


def galaxy_rows(g: Galaxy, n: int, moving: Optional[bool] = None, carried: bool = False) -> list[list]:
    """[label, value, note] rows for one galaxy's info panel.  `moving`: whether Play carries it along
    a modelled orbit; None where the view has no Play, and the row is left out.  `carried`: whether
    Play moves it with its host instead (`rides_with`)."""
    src = g.sources or {}
    rows = []
    if g.other_names:
        rows.append(["Also known as", ", ".join(g.other_names), ""])
    rows.append(["Type", f"{TYPE_NAMES.get(g.type, 'no data')} ({g.type})" if g.type else "no data", ""])
    rows.append(["Classification", g.confidence or "no data",
                 "" if g.confirmed else "drawn as a ring: not settled as a galaxy"])
    rows.append(["Parent", g.parent or "no data", g.association])
    if g.rank is not None:
        rows.append(["Distance rank", f"{g.rank} of {n}", "1 = nearest the Sun"])
    if is_home(g):
        rows.append(["Distance", "the Sun is inside it",
                     f"drawn at its centre, {g.distance_gc_kly:,.1f} kly from the Sun"
                     if g.distance_gc_kly else ""])
    else:
        err = ""
        if g.distance_err_minus_kly is not None and g.distance_err_plus_kly is not None:
            err = f" (−{g.distance_err_minus_kly:,.3g} / +{g.distance_err_plus_kly:,.3g})"
        rows.append(["Distance", f"{_fmt(g.distance_kly, ',.4g')} kly{err} · {_fmt(g.distance_kly / KLY_PER_KPC, ',.4g')} kpc",
                     _short(src.get("distance source", ""), 160)])
        if g.l_deg is not None and g.b_deg is not None:
            rows.append(["Galactic position", f"l {g.l_deg:.2f}°, b {g.b_deg:+.2f}°", ""])
        if g.distance_gc_kly is not None:
            rows.append(["From the galactic centre", f"{_fmt(g.distance_gc_kly, ',.4g')} kly", ""])
        if g.distance_parent_kly is not None and not g.parent.startswith("none"):
            rows.append(["From its parent", f"{_fmt(g.distance_parent_kly, ',.4g')} kly", ""])
        kin = _short(src.get("kinematics source", ""), 200)
        if g.radial_velocity_kms is not None:
            rows.append(["Radial velocity", f"{g.radial_velocity_kms:+.1f} km/s "
                         f"({'blueshifted' if g.blueshifted else 'redshifted'})", kin])
            if g.radial_velocity_gsr_kms is not None:
                rows.append(["In the Milky Way's rest frame", f"{g.radial_velocity_gsr_kms:+.1f} km/s",
                             "along the line of sight, the Sun's motion taken out"])
        else:
            rows.append(["Radial velocity", "no data", "no arrow drawn"])
        if g.velocity_gc_kms is not None:
            vx, vy, vz = g.velocity_gc_kms
            speed = g.speed_gc_kms if g.speed_gc_kms is not None else _norm(g.velocity_gc_kms)
            rows += [
                ["Speed", f"{speed:,.0f} km/s", "in the Milky Way's rest frame"
                 + ("" if not weak_motion(g) else " · WEAK: the proper motion's uncertainty is over half its size"
                    if g.pm_ra_mas_yr is not None else
                    " · WEAK: a published vector whose proper motion is not yet published; see the source")],
                ["Velocity (x, y, z)", f"{vx:+.0f}, {vy:+.0f}, {vz:+.0f} km/s",
                 "toward the galactic centre, along rotation, to the north pole"],
                [f"Travel in {ARROW_LABEL}", f"{speed * KLY_PER_KMS:,.0f} kly",
                 "the arrow's length; a straight line, not its orbit"],
            ]
        elif g.radial_velocity_kms is not None:
            rows.append(["Space velocity", "no data", "no proper motion on file: the arrow is the radial part only"])
        if g.pericentre_kly is not None or g.apocentre_kly is not None:
            rows.append(["Orbit", f"{_value(g, 'pericentre_kly', ',.4g', ' kly')} to "
                         f"{_value(g, 'apocentre_kly', ',.4g', ' kly')}",
                         "" if g.eccentricity is None else f"eccentricity {g.eccentricity:.2f}"])
    if moving is not None:
        rows.append(motion_row(g, moving, carried))
    rows.append(["Diameter", _value(g, "diameter_ly", ",.4g", " ly"), _short(src.get("diameter definition", ""), 160)])
    if g.half_light_radius_ly is not None:
        rows.append(["Half-light radius", f"{_fmt(g.half_light_radius_ly, ',.4g')} ly",
                     "" if g.half_light_radius_arcmin is None else f"{g.half_light_radius_arcmin:.3g} arcmin"])
    shape = [f"{label} {_value(g, f, fmt, unit)}" for label, f, fmt, unit in (
        ("ellipticity", "ellipticity", ".2f", ""), ("position angle", "position_angle_deg", ".0f", "°"),
        ("inclination", "inclination_deg", ".0f", "°")) if getattr(g, f) is not None or f in g.upper_limits]
    if shape:
        rows.append(["Shape", ", ".join(shape), ""])
    rows.append(["Outline drawn", *_outline_text(g)])
    rows += [
        ["Absolute magnitude (M_V)", _value(g, "abs_mag", "+.2f"), ""],
        ["Apparent magnitude (V)", _value(g, "apparent_mag", "+.2f"), ""],
        ["Stellar mass", _value(g, "stellar_mass_sun", ",.3g", " M☉"), ""],
        ["Dynamical mass", _value(g, "dynamical_mass_sun", ",.3g", " M☉"), ""],
        ["Velocity dispersion", _value(g, "velocity_dispersion_kms", ".3g", " km/s"), ""],
        ["Metallicity [Fe/H]", _value(g, "metallicity", "+.2f"), ""],
        ["Age", _value(g, "age_gyr", ".3g", " Gyr"), g.star_formation_history],
    ]
    if g.discovery_year is not None:
        rows.append(["Discovered", str(g.discovery_year), ""])
    if g.tidal_features:
        rows.append(["Tidal features", _short(g.tidal_features), ""])
    if g.notes:
        rows.append(["Notes", _short(g.notes, 420), ""])
    return rows


def galaxies_info(galaxies: list[Galaxy], moving: Optional[set] = None, carried: Optional[set] = None) -> dict:
    """Body name -> info-panel entry, keyed as the figure names the markers.  `moving`: the names
    Play carries along a modelled orbit (`orbit_paths`); None or empty where there is no Play.
    `carried`: the names it moves with their host (`carried_paths`)."""
    n = len(galaxies)
    sun_rows = [["Position", "the origin", "every distance here is measured from where the Sun is today"],
                ["Scale", "1 kly = 1,000 light years", f"an arrow is {ARROW_LABEL} of travel"]]
    if moving and SUN_NAME in moving:
        sun_rows.append([f"Motion over ±{ORBIT_LABEL}", "its orbit round the galactic centre",
                         "about two laps each way · " + ORBIT_NOTE])
    out = {SUN_NAME: {
        "rows": sun_rows,
        "zoom_half": SUN_ZOOM_KLY, "sources": [], "goto": system_id_for_host("Sun")}}
    for g in galaxies:
        a = radius_kly(g)
        entry = {"rows": galaxy_rows(g, n, (g.name in moving) if moving else None, g.name in (carried or ())),
                 # Close enough to see the outline, which is the galaxy at its true size.
                 "zoom_half": max(2.5 * (a or 0.0), 0.3),
                 "sources": object_sources.add(
                     [[f"SIMBAD {g.simbad_id}", star_sources.link("simbad", g.simbad_id)]] if g.simbad_id else [],
                     g.name, object_sources.GALAXIES)}
        if g.other_names:
            entry["aka"] = list(g.other_names)
        out[g.name] = entry
    return out
