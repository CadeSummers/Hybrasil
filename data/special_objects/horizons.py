# SPDX-FileCopyrightText: 2026 Cade Summers
# SPDX-License-Identifier: AGPL-3.0-or-later
"""Trajectories from JPL Horizons, thinned, with the encounters along them. Writes research/tracks.json.

    python data/special_objects/horizons.py            every object (cached downloads are reused)
    python data/special_objects/horizons.py "Voyager 1" one object

Everything is Sun-centred, on the ecliptic and equinox of J2000 (Horizons REF_PLANE=ECLIPTIC),
the frame the built-in Solar System is drawn in. Times are Julian Dates, TDB.

What is computed here, and so is orange on the sheet:

* the thinning: a dense Horizons series (`STEP`) cut down to the samples a straight line in time
  between neighbours needs to stay within `TOL` of the heliocentric distance of every sample
  left out. Each kept sample is Horizons' own value.
* the encounters: local minima of the range to a planet (or a listed small body), found on the
  dense series, then refined by a one-minute Horizons series about that body's centre.
* the asymptote of an object that is leaving, or arrived from outside: two-body motion about the
  Solar System's barycentre from Horizons' barycentric state far from the Sun.
"""
from __future__ import annotations

import json
import math
import re
import sys
import time
from pathlib import Path

import numpy as np
import requests

HERE = Path(__file__).resolve().parent
CACHE = HERE / "research" / "horizons"
OUT = HERE / "research" / "tracks.json"
API = "https://ssd.jpl.nasa.gov/api/horizons.api"
AU_KM = 149597870.7
AUD_KMS = AU_KM / 86400.0
MU_BARY = 1.32712440018e11 * 1.0013418            # km3/s2: the Sun plus the planets (1/1047.35 + 1/3497.9 + ...)
OBLIQUITY = math.radians(84381.448 / 3600.0)       # IAU 1976, the one Horizons' ecliptic frame uses
TOL = 0.005
AS_OF = "2026-12-06"

# name: (Horizons command, dense step, optional stop date)
CRAFT = {
    "Voyager 1": ("-31", "1 d", None), "Voyager 2": ("-32", "1 d", None),
    "Pioneer 10": ("-23", "1 d", None), "Pioneer 11": ("-24", "1 d", None),
    "New Horizons": ("-98", "1 d", None), "Parker Solar Probe": ("-96", "1 h", None),
    "Cassini-Huygens": ("-82", "1 d", None), "Europa Clipper": ("-159", "1 d", None),
    "Galileo": ("-77", "1 d", None), "Juno": ("-61", "1 d", None), "Ulysses": ("-55", "1 d", None),
    "JUICE": ("-28", "6 h", None), "Lucy": ("-49", "1 d", None), "Psyche": ("-255", "1 d", None),
    "Rosetta": ("-226", "1 d", None), "Dawn": ("-203", "1 d", "2018-11-01"),
    "MESSENGER": ("-236", "6 h", None), "BepiColombo": ("-121", "6 h", None),
    "Solar Orbiter": ("-144", "6 h", None), "Mariner 2": ("-2", "6 h", None),
    "OSIRIS-REx": ("-64", "6 h", None), "Hayabusa2": ("-37", "6 h", None),
}
ESCAPING = ("Voyager 1", "Voyager 2", "Pioneer 10", "Pioneer 11", "New Horizons")
# name: (command, start, stop): fifteen years either side of perihelion
INTERSTELLAR = {
    "1I/'Oumuamua": ("DES=1I;", "2002-09-09", "2032-09-09"),
    "2I/Borisov": ("DES=2I;", "2004-12-08", "2034-12-08"),
    "3I/ATLAS": ("DES=3I;", "2010-10-29", "2040-10-29"),
}
# body: (command about the Sun, centre code for the refinement, detection range AU, accepted range AU)
PLANETS = {
    "Mercury": ("199", "500@199", 0.02, 0.0015), "Venus": ("299", "500@299", 0.03, 0.0068),
    "Earth": ("399", "500@399", 0.03, 0.010), "Mars": ("499", "500@499", 0.02, 0.0067),
    "Jupiter": ("5", "500@599", 0.40, 0.355), "Saturn": ("6", "500@699", 0.45, 0.43),
    "Uranus": ("7", "500@799", 0.50, 0.47), "Neptune": ("8", "500@899", 0.60, 0.78),
    "Pluto": ("9", "500@999", 0.05, 0.04),
}
# craft: {small body: its Horizons command}. A listed target, not a search of every asteroid.
SMALL = {
    "New Horizons": {"Arrokoth": "486958;"},
    "Galileo": {"Gaspra": "951;", "Ida": "243;"},
    "Rosetta": {"Steins": "2867;", "Lutetia": "21;", "comet 67P": "DES=67P;CAP;"},
    "Dawn": {"Vesta": "4;", "Ceres": "1;"},
    "OSIRIS-REx": {"Bennu": "101955;", "Apophis": "99942;"},
    "Hayabusa2": {"Ryugu": "162173;", "Torifune": "98943;"},
    "Lucy": {"Dinkinesh": "152830;", "Donaldjohanson": "52246;", "Eurybates": "3548;",
             "Polymele": "15094;", "Leucus": "11351;", "Orus": "21900;", "Patroclus": "617;"},
    "Psyche": {"Psyche": "16;"},
}
SMALL_DETECT, SMALL_ACCEPT = 0.01, 0.0005
STAY_DAYS = 200.0


def _get(params, tries=5):
    for n in range(tries):
        try:
            text = requests.get(API, params=params, timeout=300).text
            if "$$SOE" in text or "No ephemeris" in text or "No matches" in text or "prior to" in text:
                return text
        except requests.RequestException:
            text = ""
        time.sleep(3 * (n + 1))
    raise RuntimeError(f"Horizons gave no table for {params.get('COMMAND')}: {text[-400:]}")


def _rows(text):
    body = text.split("$$SOE")[1].split("$$EOE")[0]
    out = []
    for line in body.strip().splitlines():
        f = [x.strip() for x in line.split(",")]
        out.append([float(f[0])] + [float(x) for x in f[2:8]])
    return out


def _params(command, centre, **more):
    return {"format": "text", "COMMAND": f"'{command}'", "OBJ_DATA": "NO", "MAKE_EPHEM": "YES",
            "EPHEM_TYPE": "VECTORS", "CENTER": f"'{centre}'", "REF_PLANE": "ECLIPTIC", "REF_SYSTEM": "ICRF",
            "VEC_TABLE": "2", "CSV_FORMAT": "YES", "OUT_UNITS": "AU-D", "VEC_CORR": "NONE", **more}


def coverage(command):
    """The first and last instant Horizons has for a spacecraft, as it words them."""
    lo = _get(_params(command, "500@10", START_TIME="'1900-01-01'", STOP_TIME="'1900-01-02'", STEP_SIZE="'1 d'"))
    hi = _get(_params(command, "500@10", START_TIME="'2190-01-01'", STOP_TIME="'2190-01-02'", STEP_SIZE="'1 d'"))
    a = re.search(r"prior to A\.D\. (\S+) (\d\d:\d\d)", lo)
    z = re.search(r"after A\.D\. (\S+) (\d\d:\d\d)", hi)
    name = re.search(r'target "(.*?)"', lo)
    return a.group(1), a.group(2), z.group(1), z.group(2), name.group(1)


def series(command, start, stop, step, centre="500@10", key=None):
    """A Horizons vector table as rows of [jd, x, y, z, vx, vy, vz], cached on disk."""
    CACHE.mkdir(parents=True, exist_ok=True)
    slug = re.sub(r"[^A-Za-z0-9]+", "_", f"{key or command}_{centre}_{start}_{stop}_{step}").strip("_")
    path = CACHE / f"{slug}.json"
    if path.exists():
        return json.loads(path.read_text())
    per_day = {"1 d": 1, "6 h": 4, "1 h": 24, "1 m": 1440}[step]
    y0, y1 = int(start[:4]), int(stop[:4])
    span = max(1, int(60000 / per_day / 366))
    edges = [start] + [f"{y}-01-01" for y in range(y0 + span, y1 + 1, span) if f"{y}-01-01" > start[:10]] + [stop]
    edges = [e for i, e in enumerate(edges) if i == 0 or e[:10] > edges[i - 1][:10] or i == len(edges) - 1]
    rows = []
    for a, z in zip(edges, edges[1:]):
        if a == z:
            continue
        got = _rows(_get(_params(command, centre, START_TIME=f"'{a}'", STOP_TIME=f"'{z}'", STEP_SIZE=f"'{step}'")))
        rows += got if not rows else [r for r in got if r[0] > rows[-1][0] + 1e-9]
    path.write_text(json.dumps(rows))
    return rows


def at_times(command, jds, centre="500@10"):
    """State at listed instants (one request)."""
    out = []
    for i in range(0, len(jds), 40):
        tl = " ".join(f"{j:.9f}" for j in jds[i:i + 40])
        out += _rows(_get(_params(command, centre, TLIST=f"'{tl}'", TLIST_TYPE="JD", TIME_TYPE="TDB")))
    return out


def month_date(d):
    """Horizons' 1977-SEP-05 as 1977-09-05."""
    m = dict(JAN=1, FEB=2, MAR=3, APR=4, MAY=5, JUN=6, JUL=7, AUG=8, SEP=9, OCT=10, NOV=11, DEC=12)
    y, mon, day = d.split("-")
    return f"{y}-{m[mon.upper()]:02d}-{day}"


def hermite(t, T, P, V):
    """Positions at times t from samples (T, P, V), cubic in each interval."""
    i = np.clip(np.searchsorted(T, t) - 1, 0, len(T) - 2)
    h = (T[i + 1] - T[i])[:, None]
    s = ((t - T[i]) / h[:, 0])[:, None]
    return ((2 * s**3 - 3 * s**2 + 1) * P[i] + (s**3 - 2 * s**2 + s) * h * V[i]
            + (-2 * s**3 + 3 * s**2) * P[i + 1] + (s**3 - s**2) * h * V[i + 1])


def minima(t, d, limit):
    """Indices of interior local minima of d under limit."""
    k = np.where((d[1:-1] < d[:-2]) & (d[1:-1] <= d[2:]) & (d[1:-1] < limit))[0] + 1
    return list(k)


def encounters(name, command, rows, bodies):
    """Closest approaches along a dense series. bodies: {label: (sun command, centre, detect, accept)}."""
    t = np.array([r[0] for r in rows])
    p = np.array([r[1:4] for r in rows])
    found = []
    for label, (sun_cmd, centre, detect, accept) in bodies.items():
        y0, y1 = jd_date(t[0])[:4], jd_date(t[-1])[:4]
        eph = series(sun_cmd, f"{int(y0) - 1}-01-01", f"{min(int(y1) + 2, 2199)}-01-01", "1 d")
        T = np.array([r[0] for r in eph])
        if t[0] < T[0] or t[-1] > T[-1]:
            continue
        d = np.linalg.norm(p - hermite(t, T, np.array([r[1:4] for r in eph]), np.array([r[4:7] for r in eph])), axis=1)
        last_arrival = None
        for k in minima(t, d, detect):
            if last_arrival is not None and np.all(d[last_arrival:k + 1] < detect):
                continue                                   # still in orbit of it: a periapsis, not a new encounter
            a, z = jd_date(t[k] - 1.5, True), jd_date(t[k] + 1.5, True)
            try:
                fine = series(command, a, z, "1 m", centre or "500@10", key=f"{name}_{label}")
                if centre is None:                         # a small body is no Horizons centre: difference two series
                    other = series(sun_cmd, a, z, "1 m", key=f"{label}_for_{name}")
                    fine = [[f[0]] + [x - y for x, y in zip(f[1:4], o[1:4])] for f, o in zip(fine, other)
                            if abs(f[0] - o[0]) < 1e-7]
            except RuntimeError:
                fine = None
            if fine:
                r = np.linalg.norm(np.array([f[1:4] for f in fine]), axis=1)
                j = int(np.argmin(r))
                jd, rng = fine[j][0], float(r[j])
                if j in (0, len(fine) - 1):
                    jd, rng = float(t[k]), float(d[k])
            else:
                jd, rng = float(t[k]), float(d[k])
            if rng > accept:
                continue
            after = d[k:][t[k:] <= t[k] + STAY_DAYS]
            kind = "arrival" if bool(np.all(after < detect)) and t[-1] - t[k] >= 5 else "flyby"
            if kind == "arrival":
                last_arrival = k
            else:
                last_arrival = None
            found.append({"body": label, "kind": kind, "jd": jd, "range_au": rng, "range_km": rng * AU_KM,
                          "refined": bool(fine)})
    return sorted(found, key=lambda e: e["jd"])


def jd_date(jd, minutes=False):
    """A TDB Julian Date as a calendar date string (proleptic Gregorian), for Horizons arguments."""
    z = int(jd + 0.5)
    f = jd + 0.5 - z
    a = z if z < 2299161 else z + 1 + int((z - 1867216.25) / 36524.25) - int(int((z - 1867216.25) / 36524.25) / 4)
    b_ = a + 1524
    c = int((b_ - 122.1) / 365.25)
    d = int(365.25 * c)
    e = int((b_ - d) / 30.6001)
    day = b_ - d - int(30.6001 * e)
    month = e - 1 if e < 14 else e - 13
    year = c - 4716 if month > 2 else c - 4715
    if not minutes:
        return f"{year:04d}-{month:02d}-{day:02d}"
    mins = int(round(f * 1440))
    if mins >= 1440:
        return jd_date(jd + 0.5 / 1440 + 1e-9, True)
    return f"{year:04d}-{month:02d}-{day:02d} {mins // 60:02d}:{mins % 60:02d}"


def thin(rows, forced):
    """The samples a line in time between neighbours needs: every dropped sample within TOL x its distance."""
    t = np.array([r[0] for r in rows])
    p = np.array([r[1:4] for r in rows])
    r = np.linalg.norm(p, axis=1)
    must = set(forced) | {0, len(rows) - 1}
    must |= set(np.where((r[1:-1] < r[:-2]) & (r[1:-1] <= r[2:]))[0] + 1)       # perihelia
    must |= set(np.where((r[1:-1] > r[:-2]) & (r[1:-1] >= r[2:]))[0] + 1)       # aphelia
    must = sorted(must)

    def ok(i, j):
        if j <= i + 1:
            return True
        s = ((t[i + 1:j] - t[i]) / (t[j] - t[i]))[:, None]
        err = np.linalg.norm(p[i + 1:j] - (p[i] + s * (p[j] - p[i])), axis=1)
        return bool(np.all(err <= TOL * r[i + 1:j]))

    keep = [0]
    for stop in must[1:]:
        i = keep[-1]
        while i < stop:
            lo, step = i + 1, 1
            while lo + step <= stop and ok(i, lo + step):
                lo, step = lo + step, step * 2
            hi = min(lo + step, stop)
            while hi > lo and not ok(i, hi):                                     # largest reachable j in (lo, hi]
                mid = (lo + hi) // 2
                if mid == lo:
                    hi = lo
                elif ok(i, mid):
                    lo = mid
                else:
                    hi = mid
            i = max(hi, lo)
            keep.append(i)
    return sorted(set(keep))


def ecl_to_radec(v):
    x, y, z = v
    ce, se = math.cos(OBLIQUITY), math.sin(OBLIQUITY)
    xe, ye, ze = x, ce * y - se * z, se * y + ce * z
    n = math.sqrt(xe * xe + ye * ye + ze * ze)
    return math.degrees(math.atan2(ye, xe)) % 360.0, math.degrees(math.asin(ze / n))


def asymptote(state):
    """Speed at infinity and the directions of travel far before and far after, from one barycentric state."""
    r = np.array(state[1:4]) * AU_KM
    v = np.array(state[4:7]) * AUD_KMS
    rn, v2 = np.linalg.norm(r), float(v @ v)
    energy = v2 / 2 - MU_BARY / rn
    if energy <= 0:
        return None
    h = np.cross(r, v)
    evec = np.cross(v, h) / MU_BARY - r / rn
    e = float(np.linalg.norm(evec))
    eh, hh = evec / e, h / np.linalg.norm(h)
    qh = np.cross(hh, eh)
    nu = math.acos(-1.0 / e)
    out = math.cos(nu) * eh + math.sin(nu) * qh           # where it is heading, long after
    came = math.cos(nu) * eh - math.sin(nu) * qh          # where on the sky it came from, long before
    q = float(h @ h) / MU_BARY / (1 + e) / AU_KM
    ro, do = ecl_to_radec(out)
    rc, dc = ecl_to_radec(came)
    return {"v_inf_kms": math.sqrt(2 * energy), "e": e, "q_au": q, "out_ra": ro, "out_dec": do,
            "from_ra": rc, "from_dec": dc, "state_jd": state[0], "state_r_au": rn / AU_KM,
            "state_speed_kms": math.sqrt(v2)}


def build(name):
    craft = name in CRAFT
    if craft:
        command, step, cap = CRAFT[name]
        d0, h0, d1, h1, target = coverage(command)
        start = f"{month_date(d0)} {h0}"
        # the first whole minute after the first instant, the last whole minute before the last
        start = jd_date(_jd(start) + 2.0 / 1440, True)
        stop = cap or jd_date(_jd(f"{month_date(d1)} {h1}") - 2.0 / 1440, True)
    else:
        command, start, stop = INTERSTELLAR[name]
        step, target = "1 d", name
    rows = series(command, start, stop, step, key=name)
    bodies = dict(PLANETS) if craft else {k: PLANETS[k] for k in ("Earth", "Mars", "Jupiter")}
    for label, cmd in SMALL.get(name, {}).items():
        bodies[label] = (cmd, "500@" + cmd, SMALL_DETECT, SMALL_ACCEPT)
    enc = encounters(name, command, rows, {k: (v[0], _centre(v[1]), v[2], v[3]) for k, v in bodies.items()})
    if not craft:
        enc = [dict(e, kind="closest approach") for e in enc if e["body"] in ("Earth", "Mars", "Jupiter")]
    extra = at_times(command, [e["jd"] for e in enc]) if enc else []
    merged = sorted(rows + extra, key=lambda r: r[0])
    merged = [r for i, r in enumerate(merged) if i == 0 or r[0] - merged[i - 1][0] > 1e-7]
    index = {round(r[0], 6): i for i, r in enumerate(merged)}
    forced = {index[round(e["jd"], 6)]: e for e in enc if round(e["jd"], 6) in index}
    keep = thin(merged, forced)
    t = np.array([r[0] for r in merged])
    rr = np.array([math.sqrt(r[1]**2 + r[2]**2 + r[3]**2) for r in merged])
    peri = int(np.argmax(rr <= rr.min() * 1.005))          # the first time it came this close, not a later repeat
    lo = max(peri - 200, 0)
    peri = lo + int(np.argmin(rr[lo:peri + 200]))
    samples = []
    for i in keep:
        r = merged[i]
        event = ""
        if i in forced:
            e = forced[i]
            event = f"{e['body']} {e['kind']}"
        elif i == 0:
            event = "ephemeris begins" if craft else ""
        elif i == len(merged) - 1:
            event = "ephemeris ends" if craft else ""
        elif i == peri and (not craft or rr[peri] < 0.75):
            event = "perihelion" if not craft else "closest to the Sun"
        samples.append([r[0]] + r[1:7] + [event])
    out = {"name": name, "command": command, "target": target, "start": start, "stop": stop, "step": step,
           "dense_rows": len(merged), "samples": samples, "encounters": enc,
           "closest_sun": {"jd": float(t[peri]), "r_au": float(rr[peri]),
                           "speed_kms": float(np.linalg.norm(merged[peri][4:7]) * AUD_KMS)}}
    if name in ESCAPING or not craft:
        far = at_times(command, [merged[-1][0]] if craft else [merged[0][0], merged[-1][0]], "500@0")
        out["asymptote"] = [asymptote(s) for s in far]
    now = _jd(AS_OF)
    if merged[0][0] <= now <= merged[-1][0]:
        s = at_times(command, [now])[0]
        out["now"] = {"jd": now, "date": AS_OF, "xyz": s[1:4], "r_au": float(np.linalg.norm(s[1:4])),
                      "speed_kms": float(np.linalg.norm(s[4:7]) * AUD_KMS)}
    return out


def _centre(code):
    """Small bodies cannot be a Horizons centre by designation: refine on the dense grid instead."""
    return None if ";" in code else code


def _jd(date):
    """Calendar date [hh:mm] to JD, for coverage arithmetic."""
    parts = date.split()
    y, m, d = (int(x) for x in parts[0].split("-"))
    hh, mm = (int(x) for x in parts[1].split(":")) if len(parts) > 1 else (0, 0)
    a = (14 - m) // 12
    yy, mm_ = y + 4800 - a, m + 12 * a - 3
    jdn = d + (153 * mm_ + 2) // 5 + 365 * yy + yy // 4 - yy // 100 + yy // 400 - 32045
    return jdn - 0.5 + hh / 24 + mm / 1440


def main():
    names = sys.argv[1:] or list(CRAFT) + list(INTERSTELLAR)
    done = json.loads(OUT.read_text()) if OUT.exists() else {}
    for name in names:
        t0 = time.time()
        done[name] = build(name)
        o = done[name]
        print(f"{name}: {o['start']} to {o['stop']}, {o['dense_rows']} dense -> {len(o['samples'])} kept; "
              + "; ".join(f"{e['body']} {e['kind']} {jd_date(e['jd'], True)} {e['range_km']:.0f} km"
                          for e in o["encounters"]) + f"  [{time.time() - t0:.0f}s]", flush=True)
        OUT.write_text(json.dumps(done))
    print("rows in all:", sum(len(o["samples"]) for o in done.values()))


if __name__ == "__main__":
    main()
