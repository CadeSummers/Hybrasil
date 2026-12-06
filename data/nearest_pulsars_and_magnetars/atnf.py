# SPDX-FileCopyrightText: 2026 Cade Summers
# SPDX-License-Identifier: AGPL-3.0-or-later
"""The ATNF Pulsar Catalogue's own database file, read without psrcat.

`research/psrcat_tar/psrcat.db` is the file inside ATNF's `psrcat_pkg.tar.gz`
(https://www.atnf.csiro.au/research/pulsar/psrcat/download.html; Manchester et
al. 2005, AJ 129, 1993). `load()` returns one dict per pulsar: every parameter
as `(value, error, reference)`. `best_distance()` is psrcat's own `DIST` rule
(`defineParams.c`, `defineDistance`), reproduced so the basis of each distance
can be named, which psrcat's output does not do.
"""
from __future__ import annotations

import math
import re
from pathlib import Path

HERE = Path(__file__).parent
DB = HERE / "research" / "psrcat_tar" / "psrcat.db"

_REF = re.compile(r"^[A-Za-z][A-Za-z0-9+]*$")


def _error(value: str, err: str) -> float | None:
    """psrcat writes an error as an integer in units of the value's last digit."""
    try:
        n = float(err)
    except ValueError:
        return None
    mantissa = re.split(r"[eE]", value)[0]
    exponent = re.split(r"[eE]", value)[1] if re.search(r"[eE]", value) else "0"
    last = mantissa.split(":")[-1]
    decimals = len(last.split(".")[1]) if "." in last else 0
    return n * 10.0 ** (-decimals) * 10.0 ** int(exponent)


def load(path: Path = DB) -> tuple[str, list[dict]]:
    """(catalogue version, pulsars)."""
    version, pulsars, cur = "", [], {}
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        if line.startswith("#CATALOGUE"):
            version = line.split()[1]
        if line.startswith("#") or not line.strip():
            continue
        if line.startswith("@"):
            if cur:
                pulsars.append(cur)
            cur = {}
            continue
        parts = line.split()
        key, value = parts[0], parts[1] if len(parts) > 1 else ""
        err = ref = None
        rest = parts[2:]
        if rest and re.fullmatch(r"\d+", rest[0]):
            err, rest = _error(value, rest[0]), rest[1:]
        if rest and _REF.match(rest[0]):
            ref = rest[0]
        cur[key] = (value, err, ref)
    if cur:
        pulsars.append(cur)
    return version, pulsars


def num(psr: dict, key: str) -> float | None:
    if key not in psr:
        return None
    try:
        return float(psr[key][0])
    except ValueError:
        return None


def best_distance(psr: dict) -> tuple[float, str, str | None] | None:
    """(kpc, basis, reference), by psrcat's DIST rule.

    DIST_A; else 1/PX where the parallax is over 3 sigma; else the DM distance
    (YMW16) held inside [DIST_AMN, DIST_AMX] where both exist; else the DM
    distance.
    """
    px, dm = num(psr, "PX"), num(psr, "DIST_DM")
    if "DIST_A" in psr:
        return num(psr, "DIST_A"), "association or HI (DIST_A)", psr["DIST_A"][2]
    if px is not None and psr["PX"][1] and abs(px / psr["PX"][1]) > 3:
        return 1.0 / px, "parallax", psr["PX"][2]
    lo, hi = num(psr, "DIST_AMN"), num(psr, "DIST_AMX")
    if lo is not None and hi is not None:
        if dm is None:
            return (lo + hi) / 2, "midpoint of association limits", psr["DIST_AMN"][2]
        if lo <= dm <= hi:
            return dm, "DM (YMW16), inside association limits", psr["DIST_DM"][2]
        return (hi if dm >= hi else lo), "association limit nearest the DM distance", psr["DIST_AMN"][2]
    if dm is not None:
        return dm, "DM (YMW16)", psr["DIST_DM"][2]
    return None


def sexagesimal(text: str, hours: bool) -> float:
    sign = -1.0 if text.strip().startswith("-") else 1.0
    parts = [abs(float(p)) for p in text.replace("+", "").split(":")]
    parts += [0.0] * (3 - len(parts))
    deg = parts[0] + parts[1] / 60 + parts[2] / 3600
    return sign * deg * (15.0 if hours else 1.0)


OBLIQUITY_ARCSEC = 84381.406          # J2000 mean obliquity, IERS 2010: psrcat's own value


def position(psr: dict) -> tuple[float, float, str | None, str] | None:
    """(RA deg, Dec deg, reference, how). ATNF gives some pulsars in ecliptic coordinates only."""
    if "RAJ" in psr and "DECJ" in psr:
        return (sexagesimal(psr["RAJ"][0], True), sexagesimal(psr["DECJ"][0], False), psr["RAJ"][2],
                f"RAJ {psr['RAJ'][0]}, DECJ {psr['DECJ'][0]}")
    if "ELONG" in psr and "ELAT" in psr:
        lam, bet = math.radians(float(psr["ELONG"][0])), math.radians(float(psr["ELAT"][0]))
        eps = math.radians(OBLIQUITY_ARCSEC / 3600.0)
        x, y, z = math.cos(bet) * math.cos(lam), math.cos(bet) * math.sin(lam), math.sin(bet)
        ye, ze = y * math.cos(eps) - z * math.sin(eps), y * math.sin(eps) + z * math.cos(eps)
        return (math.degrees(math.atan2(ye, x)) % 360.0, math.degrees(math.asin(ze)), psr["ELONG"][2],
                f"ecliptic ELONG {psr['ELONG'][0]}, ELAT {psr['ELAT'][0]}, turned by the J2000 obliquity")
    return None


def proper_motion(psr: dict) -> dict | None:
    """Proper motion in the RA and Dec directions, mas/yr (the RA part is mu_alpha x cos Dec).

    `{pmra, pmra_err, pmdec, pmdec_err, refs, ecliptic}`. PMRA and PMDEC where ATNF has both;
    else PMELONG and PMELAT turned through the J2000 obliquity at the pulsar's position
    (`ecliptic` True), their errors carried as independent. None where ATNF has neither pair.
    """
    if "PMRA" in psr and "PMDEC" in psr:
        refs = [r for r in dict.fromkeys((psr["PMRA"][2], psr["PMDEC"][2])) if r]
        return dict(pmra=num(psr, "PMRA"), pmra_err=psr["PMRA"][1], pmdec=num(psr, "PMDEC"),
                    pmdec_err=psr["PMDEC"][1], refs=refs, ecliptic=False)
    if not ("PMELONG" in psr and "PMELAT" in psr and "ELONG" in psr and "ELAT" in psr):
        return None
    lam, bet = math.radians(float(psr["ELONG"][0])), math.radians(float(psr["ELAT"][0]))
    eps = math.radians(OBLIQUITY_ARCSEC / 3600.0)

    def turn(v):                                   # ecliptic -> equatorial axes
        return (v[0], v[1] * math.cos(eps) - v[2] * math.sin(eps), v[1] * math.sin(eps) + v[2] * math.cos(eps))
    e_lon = turn((-math.sin(lam), math.cos(lam), 0.0))
    e_lat = turn((-math.sin(bet) * math.cos(lam), -math.sin(bet) * math.sin(lam), math.cos(bet)))
    ra, dec = (math.radians(v) for v in position(psr)[:2])
    e_ra = (-math.sin(ra), math.cos(ra), 0.0)
    e_dec = (-math.sin(dec) * math.cos(ra), -math.sin(dec) * math.sin(ra), math.cos(dec))
    dot = lambda u, v: sum(x * y for x, y in zip(u, v))
    pl, pb = num(psr, "PMELONG"), num(psr, "PMELAT")
    el, eb = psr["PMELONG"][1], psr["PMELAT"][1]
    out = {}
    for key, axis in (("pmra", e_ra), ("pmdec", e_dec)):
        cl, cb = dot(e_lon, axis), dot(e_lat, axis)
        out[key] = pl * cl + pb * cb
        out[key + "_err"] = math.hypot(el * cl, eb * cb) if el is not None and eb is not None else None
    refs = [r for r in dict.fromkeys((psr["PMELONG"][2], psr["PMELAT"][2])) if r]
    return dict(out, refs=refs, ecliptic=True)


def spin(psr: dict) -> tuple[float | None, float | None]:
    """(P seconds, Pdot s/s), from P0/P1 or F0/F1."""
    p, pd = num(psr, "P0"), num(psr, "P1")
    f, fd = num(psr, "F0"), num(psr, "F1")
    if p is None and f:
        p = 1.0 / f
    if pd is None and f and fd is not None:
        pd = -fd / f**2
    return p, pd


def names(psr: dict) -> set[str]:
    return {psr[k][0] for k in ("PSRJ", "PSRB") if k in psr}


if __name__ == "__main__":
    version, psrs = load()
    with_d = [(best_distance(p), p) for p in psrs]
    with_d = sorted((x for x in with_d if x[0]), key=lambda x: x[0][0])
    print(f"ATNF {version}: {len(psrs)} pulsars, {len(with_d)} with a distance")
    for (d, basis, ref), p in with_d[:15]:
        print(f"{p['PSRJ'][0]:14s} {d:7.3f} kpc  {basis}  [{ref}]")
    assert not math.isnan(with_d[0][0][0])
