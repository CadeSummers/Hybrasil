# SPDX-FileCopyrightText: 2026 Cade Summers
# SPDX-License-Identifier: AGPL-3.0-or-later
"""Special objects: spacecraft, interstellar visitors, boundaries, signals and messengers.

Each is a row of the workbook's Special Objects tab (`data/special_objects_loader.py`) naming the
views it belongs in.  None is a body of a system: a view draws its own behind one switch per kind
in the three.js viewer's Even more features menu, all off by default.  Like the photosynthesis
rings they travel in ``layout.meta`` and never as Plotly traces, so no trace index moves and the
Plotly viewer never sees them.

What a row becomes depends on the scene's unit:

* **AU, the Solar System** (ecliptic J2000, Sun at the origin, the frame of the trajectories tab):
  a trajectory is its sampled path, solid to today and dashed after, with a marker the viewer
  moves along it (`track`); an orbit is its ellipse and a marker placed by Kepler's equation; a
  shell is three circles of its radius; a direction is a stub, since no distance fits.
* **AU, another system**: BLC1 only, a ray from Proxima Centauri toward the Sun.
* **ly, kly, Mly** (galactic axes, Sun at the origin): a leaving craft or visitor is a ray along
  its asymptote, as far as it goes by its nearest stellar encounter; a direction with a distance
  is a point; one with only bounds is drawn from its minimum, labelled minimum, to its maximum,
  labelled maximum (the Wow! signal: the owner's ruling, 6 Dec 2026), both hollow.
"""

from __future__ import annotations

import math
import time
from typing import Optional

from ..data import object_sources
from ..mechanics.orientation import galactic_to_frame, galactic_unit
from ..models.special_object import SpecialObject

META_KEY = "special_objects"
AU_PER_LY = 63241.077
PER_LY = {"AU": AU_PER_LY, "ly": 1.0, "kly": 1e-3, "Mly": 1e-6}
LY_PER_KYR_PER_KMS = 0.0033356        # 1 km/s for a thousand years
DEFAULT_KYR = 100.0                   # a ray's length in time, where no stellar encounter sets one
RING_POINTS = 180
HELIOSPHERE_NOSE = (255.0, 5.0)       # ecliptic longitude and latitude of the heliosphere's nose, deg

# set key -> (menu label, colour, marker symbol, what the switch draws)
SETS = {
    "special-craft": ("Spacecraft", "#8fe3ff", "square",
                      "Interplanetary spacecraft: each one's path from launch, and where it is"),
    "special-interstellar": ("Interstellar objects", "#ff8a5c", "diamond",
                             "1I/'Oumuamua, 2I/Borisov and 3I/ATLAS: the three known visitors from other stars"),
    "special-frontier": ("Solar System frontier", "#b9a6ff", "circle",
                         "The heliosphere's boundaries, the Oort cloud's edges, the Sun's gravitational focus, "
                         "and the comets and minor planets that go farthest"),
    "special-signals": ("Unexplained signals", "#7dff9a", "circle",
                        "The Wow! signal and BLC1: where each came from. A hollow marker is a place nothing measures"),
    "special-messages": ("Human messages", "#ffd166", "circle",
                         "The Arecibo message on its way, and how far Earth's radio has reached"),
    "special-messengers": ("Messengers", "#ff7ad9", "circle",
                           "Single arrivals from far away: a cosmic ray, a neutrino, a gravitational wave, "
                           "a supernova's neutrinos"),
}
# Play spans that start in the past, for the Solar System: (key, label, first JD, last JD)
SPANS = (("space-age", "Space age: 1962 to 2035", 2437903.5, 2464228.5),
         ("visitors", "Interstellar visitors: 2017 to 2032", 2457754.5, 2462502.5))


def set_of(o: SpecialObject) -> str:
    k = o.kind.lower()
    if k.startswith("spacecraft"):
        return "special-craft"
    if k.startswith("interstellar"):
        return "special-interstellar"
    if k.startswith("radio signal"):
        return "special-signals"
    if k.startswith("human message"):
        return "special-messages"
    if k.startswith("messenger"):
        return "special-messengers"
    return "special-frontier"


def today_jd() -> float:
    return time.time() / 86400.0 + 2440587.5


def in_view(o: SpecialObject, view: str) -> bool:
    """Whether the row's Views cell names this view (a view's longer name counts: Nearest Bursts)."""
    return any(view == v or view.startswith(v + " ") for v in o.views)


# ── geometry ───────────────────────────────────────────────────────────────

def track_at(track: list, jd: float) -> tuple[float, float, float]:
    """Where a trajectory is at `jd`: linear between its samples, held at either end."""
    if jd <= track[0][0]:
        return track[0][1:4]
    if jd >= track[-1][0]:
        return track[-1][1:4]
    lo, hi = 0, len(track) - 1
    while hi - lo > 1:
        mid = (lo + hi) // 2
        if track[mid][0] <= jd:
            lo = mid
        else:
            hi = mid
    a, b = track[lo], track[hi]
    w = (jd - a[0]) / (b[0] - a[0])
    return tuple(a[i] + (b[i] - a[i]) * w for i in (1, 2, 3))


def elements(o: SpecialObject) -> Optional[list]:
    """[a, e, i, node, argp, M0, epoch, period in days] as `animation.kepler_meta` writes them, or None."""
    e, q, tp = o.n("e"), o.n("q"), o.n("tp")
    if None in (e, q, tp, o.n("inc"), o.n("node"), o.n("argp")) or not 0 <= e < 1:
        return None
    a = o.n("a") or q / (1 - e)
    period = (o.n("period_yr") or a ** 1.5) * 365.25
    return [a, e, o.n("inc"), o.n("node"), o.n("argp"), 0.0, tp, period]


def _orbit_point(el: list, ecc_anomaly: float) -> tuple[float, float, float]:
    a, e, inc, node, argp = el[0], el[1], *(math.radians(v) for v in el[2:5])
    xo, yo = a * (math.cos(ecc_anomaly) - e), a * math.sqrt(1 - e * e) * math.sin(ecc_anomaly)
    cO, sO, co, so, ci, si = (math.cos(node), math.sin(node), math.cos(argp), math.sin(argp),
                              math.cos(inc), math.sin(inc))
    return ((cO * co - sO * so * ci) * xo + (-cO * so - sO * co * ci) * yo,
            (sO * co + cO * so * ci) * xo + (-sO * so + cO * co * ci) * yo,
            so * si * xo + co * si * yo)


def orbit_at(el: list, jd: float) -> tuple[float, float, float]:
    m = (2 * math.pi * (jd - el[6]) / el[7]) % (2 * math.pi)
    ecc = m if el[1] < 0.8 else math.pi
    for _ in range(200):
        d = (ecc - el[1] * math.sin(ecc) - m) / (1 - el[1] * math.cos(ecc))
        ecc -= d
        if abs(d) < 1e-13:
            break
    return _orbit_point(el, ecc)


def orbit_path(el: list, n: int = 1440) -> list:
    return [_orbit_point(el, 2 * math.pi * k / n) for k in range(n + 1)]


def _cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def circles(radius: float, centre=(0.0, 0.0, 0.0)) -> list[list]:
    """A sphere as three great circles: the scene's own plane and two across it."""
    out = []
    for u, v in (((1, 0, 0), (0, 1, 0)), ((1, 0, 0), (0, 0, 1)), ((0, 1, 0), (0, 0, 1))):
        out.append([tuple(centre[i] + radius * (math.cos(t) * u[i] + math.sin(t) * v[i]) for i in range(3))
                    for t in (2 * math.pi * k / RING_POINTS for k in range(RING_POINTS + 1))])
    return out


def _scaled(unit, length):
    return tuple(c * length for c in unit)


# ── scene pieces ───────────────────────────────────────────────────────────

class _Overlay:
    """The bodies, lines and info entries one figure gets, and the sets they belong to."""

    def __init__(self, units: str, half: float, taken: set):
        self.units, self.half, self.taken = units, half, set(taken)
        self.bodies, self.lines, self.info, self.sets = [], [], {}, {}
        self.kepler: dict = {}

    def body(self, o: SpecialObject, pos, *, name: Optional[str] = None, hollow: bool = False,
             drawn: str = "", track: Optional[list] = None) -> Optional[str]:
        name = name or o.name
        if name in self.taken:
            return None
        self.taken.add(name)
        key = set_of(o)
        _, colour, symbol, _ = SETS[key]
        d = {"name": name, "color": colour, "fill": None if hollow else colour,
             "edge": colour if hollow else None, "size": 7.0 if hollow else 5.0,
             "border": 1.5 if hollow else 0.0, "label": True, "legend": True,
             "pos": [float(c) for c in pos], "optional": key}
        if symbol != "circle":
            d["shape"] = symbol
        if track:
            d["track"] = {"jd": [s[0] for s in track], "pos": [float(c) for s in track for c in s[1:4]]}
        self.bodies.append(d)
        self.sets[key] = self.sets.get(key, 0) + 1
        r = math.sqrt(sum(c * c for c in pos))
        self.info[name] = {"rows": info_rows(o, drawn), "sources": object_sources.add(o.links, o.name, object_sources.SPECIAL),
                           "zoom_half": max(0.12 * r, self.half * 1e-3)}
        return name

    def line(self, o: SpecialObject, owner: str, pts, what: str, *, dash: str = "solid",
             opacity: float = 0.75, label: str = "") -> None:
        if owner is None or len(pts) < 2:
            return
        reach = max(math.sqrt(sum(c * c for c in p)) for p in pts)
        d = {"name": f"{owner} {what}", "color": SETS[set_of(o)][1], "width": 1.0, "dash": dash,
             "opacity": opacity, "pts": [float(c) for p in pts for c in p], "label": label,
             "legend": False, "owner": owner, "optional": set_of(o)}
        if reach > self.half:
            d["reach"] = reach          # the camera may go far enough out to see it (zoomLimit)
        self.lines.append(d)


def _num(v: float, digits: int = 4) -> str:
    return f"{v:,.{digits}g}" if abs(v) < 1e4 else f"{v:,.0f}"


def info_rows(o: SpecialObject, drawn: str) -> list:
    """The info panel's rows: [label, value, note], only for the cells the row holds."""
    n, t = o.n, o.t
    rows = [["Kind", o.kind, t("other")]]
    if t("status"):
        rows.append(["Status", t("status"), ""])
    if drawn:
        rows.append(["Drawn here", drawn, ""])
    if t("start"):
        rows.append(["Start", t("start"), t("start_event")])
    if t("end"):
        rows.append(["End", t("end"), t("end_event")])
    if n("now_au") is not None:
        rows.append(["Distance from the Sun", f"{_num(n('now_au'))} AU",
                     (f"{_num(n('now_kms'))} km/s" if n("now_kms") is not None else "")
                     + (f", as of {t('as_of')}" if t("as_of") else "")])
    if n("peri_au") is not None:
        rows.append(["Closest to the Sun", f"{_num(n('peri_au'))} AU",
                     ", ".join(x for x in (t("peri_date"), f"{_num(n('peri_kms'))} km/s"
                                           if n("peri_kms") is not None else "") if x)])
    if n("q") is not None:
        rows.append(["Orbit", f"perihelion {_num(n('q'))} AU, eccentricity {_num(n('e'), 6)}",
                     ", ".join(x for x in (f"aphelion {_num(n('ad'))} AU" if n("ad") is not None else "",
                                           f"period {_num(n('period_yr'))} yr" if n("period_yr") is not None else "",
                                           f"inclination {_num(n('inc'))} deg") if x)])
    if n("vinf") is not None:
        rows.append(["Speed at infinity", f"{_num(n('vinf'))} km/s", "relative to the Sun, far from it"])
    if t("enc_star"):
        rows.append(["Nearest stellar encounter", t("enc_star"),
                     ", ".join(x for x in (f"{_num(n('enc_ly'))} ly" if n("enc_ly") is not None else "",
                                           f"in {_num(n('enc_kyr'))} thousand years"
                                           if n("enc_kyr") is not None else "") if x)])
    if n("radius_au") is not None:
        low, high = n("radius_low_au"), n("radius_high_au")
        rows.append(["Radius", f"{_num(n('radius_au'))} AU",
                     (f"{_num(low)} to {_num(high)} AU" if None not in (low, high) else "")
                     + (f"; {_num(n('radius_ly'))} ly" if n("radius_ly") is not None else "")])
    elif n("radius_ly") is not None:
        rows.append(["Radius", f"{_num(n('radius_ly'))} ly", ""])
    if n("l") is not None:
        rows.append(["Direction", f"l {n('l'):.2f}, b {n('b'):+.2f} deg",
                     (f"RA {n('ra'):.3f}, Dec {n('dec'):+.3f} deg" if None not in (n("ra"), n("dec")) else "")
                     + (f"; to {_num(n('dir_unc'))} arcmin" if n("dir_unc") is not None else "")])
    if n("dist_ly") is not None:
        rows.append(["Distance", f"{_num(n('dist_ly'))} ly", t("dist_basis")])
    elif n("dmin_ly") is not None or n("dmax_ly") is not None:
        rows.append(["Distance", f"minimum {_num(n('dmin_ly') or 0)} ly, maximum {_num(n('dmax_ly') or 0)} ly",
                     t("dist_basis")])
    elif t("dist_basis"):
        rows.append(["Distance", "not measured", t("dist_basis")])
    if n("front_ly") is not None:
        rows.append(["Light front", f"{_num(n('front_ly'))} ly from the Sun", "how far it has travelled"])
    if t("events"):
        rows.append(["Flybys and events", "", t("events")])
    if t("notes"):
        rows.append(["About", "", t("notes")])
    if t("checked"):
        rows.append(["Checked", "", t("checked")])
    return rows


# ── one figure's overlay ───────────────────────────────────────────────────

def _solar_system(ov: _Overlay, objects: list, jd: float) -> None:
    to_frame = galactic_to_frame(None)

    def ecliptic(l_deg, b_deg):
        g = galactic_unit(l_deg, b_deg)
        return tuple(sum(row[k] * g[k] for k in range(3)) for row in to_frame)

    for o in objects:
        if o.track:
            name = ov.body(o, track_at(o.track, jd), track=o.track,
                           drawn="its path from JPL Horizons, solid to today and dashed after; the marker "
                                 "moves along it in Play (pick a span that starts in the past)")
            past = [s[1:4] for s in o.track if s[0] <= jd]
            ahead = [s[1:4] for s in o.track if s[0] > jd]
            if past and ahead:
                here = track_at(o.track, jd)
                past, ahead = past + [here], [here] + ahead
            ov.line(o, name, past, "path")
            ov.line(o, name, ahead, "path ahead", dash="dash", opacity=0.45)
        elif (el := elements(o)) is not None:
            name = ov.body(o, orbit_at(el, jd), drawn="its orbit round the Sun, from its elements")
            if name:
                ov.kepler[name] = {"el": el, "parent": None}
            ov.line(o, name, orbit_path(el), "orbit", opacity=0.6)
        elif o.n("radius_au") is not None:
            # On the circle in the ecliptic, toward the heliosphere's nose.
            lon = math.radians(HELIOSPHERE_NOSE[0])
            r = o.n("radius_au")
            name = ov.body(o, _scaled((math.cos(lon), math.sin(lon), 0.0), r), hollow=True, drawn="a sphere of its radius, as three circles; the real boundary "
                                              "is not round and not sharp")
            for ring in circles(r):
                ov.line(o, name, ring, "radius", opacity=0.5)
        elif o.n("l") is not None:
            tip = _scaled(ecliptic(o.n("l"), o.n("b")), ov.half * 1.1)
            name = ov.body(o, tip, hollow=True,
                           drawn="its direction only: at this scale its source is far outside the picture")
            ov.line(o, name, [(0.0, 0.0, 0.0), tip], "direction", dash="dot", opacity=0.6)


def _other_system(ov: _Overlay, objects: list, toward_sun, anchor) -> None:
    for o in objects:
        if toward_sun is None:
            continue
        tip = tuple(anchor[i] + toward_sun[i] * ov.half * 0.6 for i in range(3))
        name = ov.body(o, tip, hollow=True,
                       drawn="a ray from Proxima Centauri toward the Sun, the way the signal would have gone")
        ov.line(o, name, [tuple(anchor), tip], "direction", dash="dot", opacity=0.6)


def _distance_view(ov: _Overlay, objects: list) -> None:
    per_ly = PER_LY[ov.units]
    origin = (0.0, 0.0, 0.0)
    for o in objects:
        n = o.n
        if n("out_l") is not None and n("vinf") is not None:
            kyr = n("enc_kyr") if n("enc_kyr") and n("enc_kyr") > 0 else DEFAULT_KYR
            reach = n("vinf") * kyr * LY_PER_KYR_PER_KMS * per_ly
            tip = _scaled(galactic_unit(n("out_l"), n("out_b")), reach)
            when = f"{kyr:,.0f} thousand years from now"
            name = ov.body(o, tip, drawn=f"where it will be {when}"
                           + (f", as it passes {o.t('enc_star')}" if o.t("enc_star") and n("enc_kyr") else "")
                           + ": a straight line along its departure direction. Today it is under the Sun's marker")
            ov.line(o, name, [origin, tip], "departure")
            if n("in_l") is not None:
                back = _scaled(galactic_unit(n("in_l"), n("in_b")), reach)
                ov.line(o, name, [back, origin], "arrival", dash="dash", opacity=0.5)
        elif n("radius_ly") is not None:
            r = n("radius_ly") * per_ly
            name = ov.body(o, (r, 0.0, 0.0), hollow=True, drawn="a sphere of its radius round the Sun, as three circles")
            for ring in circles(r):
                ov.line(o, name, ring, "radius", opacity=0.5)
        elif n("l") is not None:
            unit = galactic_unit(n("l"), n("b"))
            if n("front_ly") is not None:
                front = _scaled(unit, n("front_ly") * per_ly)
                name = ov.body(o, front, drawn="where the message is now, on the line to its target")
                ov.line(o, name, [origin, front], "travelled")
                if n("dist_ly") is not None:
                    ov.line(o, name, [front, _scaled(unit, n("dist_ly") * per_ly)], "still to go", dash="dot",
                            opacity=0.5, label="target")
            elif n("dist_ly") is not None:
                at = _scaled(unit, n("dist_ly") * per_ly)
                name = ov.body(o, at, hollow="interference" in o.kind.lower(), drawn="at its source's distance")
                ov.line(o, name, [origin, at], "line of sight", dash="dot", opacity=0.5)
            elif n("dmin_ly") is not None and n("dmax_ly") is not None:
                near, far = (_scaled(unit, n(k) * per_ly) for k in ("dmin_ly", "dmax_ly"))
                why = ("nothing measures its distance: drawn from the minimum to the maximum the workbook "
                       "infers, both weak")
                name = ov.body(o, near, name=f"{o.name}, minimum", hollow=True, drawn=why)
                ov.body(o, far, name=f"{o.name}, maximum", hollow=True, drawn=why)
                ov.line(o, name, [origin, near], "line of sight", dash="dot", opacity=0.4)
                ov.line(o, name, [near, far], "distance range", opacity=0.8)
            else:
                tip = _scaled(unit, ov.half * 0.9)
                name = ov.body(o, tip, hollow=True, drawn="its direction only: no distance is known")
                ov.line(o, name, [origin, tip], "direction", dash="dot", opacity=0.6)


def attach(fig, view: str, *, system=None, t_jd: Optional[float] = None, info: Optional[dict] = None,
           objects: Optional[list] = None) -> None:
    """Put this view's special objects on the figure's layout meta, and their sets in Even more features.

    `view` is the name a row's Views cell would use.  `info`, a view's info table, gets their entries;
    a star system's travel with the scene instead (`three_viewer.figure_to_scene`).  Does nothing for a
    view no row names, or when the workbook has no Special Objects tab.
    """
    if objects is None:
        try:
            from ..data.special_objects_loader import load_special_objects
            objects = load_special_objects()
        except Exception:                # no snapshot, no sheet: the figure is drawn without them
            return
    mine = [o for o in objects if in_view(o, view)]
    if not mine:
        return
    meta = dict(fig.layout.meta) if isinstance(fig.layout.meta, dict) else {}
    units = meta.get("units", "AU")
    scene = fig.layout.scene
    half = max(abs(float(v)) for v in list(scene.xaxis.range) + list(scene.yaxis.range) + list(scene.zaxis.range))
    ov = _Overlay(units, half, {t.name for t in fig.data})
    jd = t_jd if t_jd is not None else today_jd()
    if units != "AU":
        _distance_view(ov, mine)
    elif view == "Solar System":
        _solar_system(ov, mine, jd)
    else:
        anchor = next(((float(t.x[0]), float(t.y[0]), float(t.z[0])) for t in fig.data
                       if t.name and t.name.startswith("Proxima Centauri") and t.x is not None and len(t.x) == 1
                       and (t.name == "Proxima Centauri" or t.name.startswith("Proxima Centauri ("))),
                      (0.0, 0.0, 0.0))
        _other_system(ov, mine, getattr(system, "solar_system_direction", None), anchor)
    if not ov.bodies:
        return
    meta[META_KEY] = {"bodies": ov.bodies, "lines": ov.lines, "info": ov.info}
    sets = list(meta.get("optional_sets") or [])
    for key, (label, _, _, title) in SETS.items():
        if key in ov.sets:
            sets.append({"key": key, "label": label, "default": False, "menu": "features",
                         "count": ov.sets[key], "title": title})
    meta["optional_sets"] = sets
    kepler = meta.get("kepler")
    if isinstance(kepler, dict) and view == "Solar System":
        kepler = dict(kepler, bodies={**kepler.get("bodies", {}), **ov.kepler})
        if kepler.get("spans"):
            kepler["spans"] = list(kepler["spans"]) + [
                {"key": key, "label": label, "start": start, "days": end - start}
                for key, label, start, end in SPANS]
        meta["kepler"] = kepler
    if info is not None:
        info.update(ov.info)
    fig.update_layout(meta=meta)


def scene_parts(meta: Optional[dict]) -> tuple[list, list, dict]:
    """(bodies, lines, info) for `three_viewer.figure_to_scene`."""
    sp = (meta or {}).get(META_KEY) or {}
    return list(sp.get("bodies") or ()), list(sp.get("lines") or ()), dict(sp.get("info") or {})
