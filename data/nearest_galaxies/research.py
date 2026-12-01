# SPDX-FileCopyrightText: 2026 Cade Summers
# SPDX-License-Identifier: AGPL-3.0-or-later
"""The 100 galaxies nearest the Sun: the list, where each is and how it moves.

    python data/nearest_galaxies/research.py <cache dir>

Writes `list.json` beside this file, nearest first, and `in_q1..5.json` under `research/` for the
research agents. Nothing here writes to the workbook; `build.py` does.

What counts (decided by the owner, 27 Nov 2026): the hundred nearest galaxies by distance from
the Sun, the Milky Way first at 0. An object whose nature as a galaxy is unsettled stays in and
is flagged.

- The base is the Local Volume Database (Pace 2025, Open Journal of Astrophysics 8, 142;
  github.com/apace7/local_volume_database, release `LVDB`, CC0): one adopted measurement per
  quantity per galaxy, each with the bibcode of the paper it is printed in. Its table of dwarf
  galaxies (`dwarf_all.csv`) is the list.
- In: every row the database marks a real system (`confirmed_real` = 1). One it has not
  confirmed as a galaxy (`confirmed_galaxy` = 0) is a candidate.
- Out, and listed in `list.json` under `left_out` for the validation report: a row the database
  does not count as a confirmed real system, and its separate table of faint compact systems
  that may be star clusters (`gc_ambiguous.csv`).
- Two rows of that compact table are taken in all the same, by the owner's decision of 30 Nov
  2026 (`ADOPTED`): Balbinot 1 and Eridanus III, whose published case for a galaxy is of the
  same kind as Draco II's, which the database counts. They are flagged, never confirmed.
- The database leaves out the Milky Way and M31, being a list of dwarfs. `HOSTS` adds them;
  their values are the research agents' (`research/q*.json`), and M31's distance here only
  places it in the order.
- Derived here (orange on the tab): galactic l, b and heliocentric X, Y, Z from RA, Dec and
  distance through this code's own ICRS-to-galactic matrix; everything galactocentric through
  astropy's `Galactocentric` frame at its defaults, which `FRAME_NOTE` spells out.
"""
import csv
import json
import math
import sys
import urllib.parse
import urllib.request
from pathlib import Path

HERE = Path(__file__).parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))

from hybrasil.mechanics.orientation import EQUATORIAL_TO_GALACTIC, equatorial_unit  # noqa: E402

LVDB = "v1.1.2"
LVDB_URL = f"https://raw.githubusercontent.com/apace7/local_volume_database/{LVDB}/data/"
LVDB_CITE = f"Local Volume Database {LVDB} (Pace 2025, OJAp 8, 142)"
SIMBAD = "https://simbad.harvard.edu/simbad/sim-tap/sync"
N = 100
ADOPTED = ("balbinot_1", "eridanus_3")
MARGIN = 15 + len(ADOPTED)        # the same runners-up as before those two moved the cut
BATCHES = 5
LY_PER_PC = 3.261563777
KLY_PER_KPC = LY_PER_PC
C_KMS = 299792.458
PM_K = 4.740470463533349          # km/s per (mas/yr x kpc)
FRAME_NOTE = ("astropy's Galactocentric frame at its defaults: Sun 8.122 kpc from the centre (GRAVITY 2018) and "
              "20.8 pc above the plane (Bennett & Bovy 2019), moving at (12.9, 245.6, 7.78) km/s (Drimmel & Poggio "
              "2018; Reid & Brunthaler 2004)")
# The two galaxies a list of dwarfs leaves out. M31's position is SIMBAD's; its distance is
# Savino et al. 2022 (ApJ 938, 101), the one the database measures its satellites against, and is
# replaced by the research agent's sourced value in plan.py.
HOSTS = [
    {"key": "milky_way", "name": "Milky Way", "host": "", "distance_kpc": 0.0},
    {"key": "m_031", "name": "Andromeda Galaxy (M31)", "host": "", "ra": 10.684708, "dec": 41.268750,
     "distance_kpc": 776.2, "distance_em": 21.0, "distance_ep": 22.0, "ref_distance": "Savino2022ApJ...938..101S"},
]
HOST_NAMES = {"mw": "Milky Way", "lmc": "Large Magellanic Cloud", "m_031": "Andromeda Galaxy (M31)",
              "m_033": "Triangulum Galaxy (M33)", "": ""}
# Quantities read straight from the database: key here -> (its column, its reference column).
MEASURED = {
    "distance_modulus": ("distance_modulus", "ref_distance"), "rhalf_arcmin": ("rhalf", "ref_structure"),
    "ellipticity": ("ellipticity", "ref_structure"), "position_angle": ("position_angle", "ref_structure"),
    "apparent_v": ("apparent_magnitude_v", "ref_m_v"), "vlos": ("vlos_systemic", "ref_vlos"),
    "sigma": ("vlos_sigma", "ref_vlos"), "pmra": ("pmra", "ref_proper_motion"), "pmdec": ("pmdec", "ref_proper_motion"),
    "feh": ("metallicity_spectroscopic", "ref_metallicity_spectroscopic"),
    "feh_photometric": ("metallicity_photometric", "ref_metallicity_photometric"),
    "flux_hi": ("flux_HI", "ref_flux_HI"), "age": ("age", "ref_age"),
}
# Quantities the database works out from those, with its own stated method.
DERIVED = {"distance_kpc": "distance", "m_v": "M_V", "log_mass_stellar": "mass_stellar", "log_mass_hi": "mass_HI",
           "log_mass_dynamical": "mass_dynamical_wolf", "rhalf_pc": "rhalf_physical",
           "surface_brightness": "surface_brightness_rhalf", "v_gsr_lvdb": "velocity_gsr", "v_lg": "velocity_lg",
           "distance_gc_lvdb": "distance_gc", "distance_m31_lvdb": "distance_m31", "distance_host_lvdb": "distance_host"}


def fetch(url: str, data: dict | None = None) -> bytes:
    body = urllib.parse.urlencode(data).encode() if data else None
    req = urllib.request.Request(url, data=body, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=300) as r:
        return r.read()


def table(cache: Path, name: str) -> list[dict]:
    f = cache / f"{LVDB}_{name}"
    if not f.exists():
        f.write_bytes(fetch(LVDB_URL + name))
    return list(csv.DictReader(f.open(encoding="utf-8")))


def num(v):
    try:
        x = float(v)
    except (TypeError, ValueError):
        return None
    return None if math.isnan(x) else x


def cite(ref: str) -> dict:
    """An LVDB reference, "Ji2021ApJ...921...32J" -> who, the bibcode and its ADS page."""
    ref = (ref or "").strip()
    i = next((k for k, ch in enumerate(ref) if ch.isdigit()), None)
    if not ref or i is None:
        return {"source": ref, "bibcode": "", "url": ""}
    bib = ref[i:]
    return {"source": f"{ref[:i]} {bib[:4]} ({bib})", "bibcode": bib,
            "url": "https://ui.adsabs.harvard.edu/abs/" + urllib.parse.quote(bib)}


def galactic(ra: float, dec: float) -> tuple[float, float]:
    e = equatorial_unit(ra, dec)
    x, y, z = (sum(m * c for m, c in zip(row, e)) for row in EQUATORIAL_TO_GALACTIC)
    return math.degrees(math.atan2(y, x)) % 360.0, math.degrees(math.asin(max(-1.0, min(1.0, z))))


def place(g: dict) -> None:
    """l, b, heliocentric X Y Z (kly) and the galactocentric position, in place."""
    import astropy.units as u
    from astropy.coordinates import Galactocentric, SkyCoord
    if g["key"] == "milky_way":
        frame = Galactocentric()
        g.update({"x_kly": 0.0, "y_kly": 0.0, "z_kly": 0.0,
                  "distance_gc_kly": float(frame.galcen_distance.to(u.kpc).value) * KLY_PER_KPC})
        return
    l, b = galactic(g["ra"], g["dec"])
    d = g["distance_kpc"] * KLY_PER_KPC
    cl, sl, cb, sb = (math.cos(math.radians(l)), math.sin(math.radians(l)),
                      math.cos(math.radians(b)), math.sin(math.radians(b)))
    c = SkyCoord(ra=g["ra"] * u.deg, dec=g["dec"] * u.deg, distance=g["distance_kpc"] * u.kpc, frame="icrs")
    gc = c.transform_to(Galactocentric())
    g.update({"l": l, "b": b, "x_kly": d * cb * cl, "y_kly": d * cb * sl, "z_kly": d * sb,
              "gc_xyz_kpc": [float(v) for v in gc.cartesian.xyz.to(u.kpc).value],
              "distance_gc_kly": float(gc.cartesian.norm().to(u.kpc).value) * KLY_PER_KPC})


def motion(g: dict) -> None:
    """Redshift, the rest-frame radial velocity and, with a proper motion, the space velocity. In place."""
    import astropy.units as u
    from astropy.coordinates import Galactocentric, SkyCoord
    v = g.get("vlos")
    if v is None or "ra" not in g:
        return
    g["z"] = v / C_KMS
    frame = Galactocentric()
    sun = frame.galcen_v_sun.d_xyz.to(u.km / u.s).value if hasattr(frame.galcen_v_sun, "d_xyz") else frame.galcen_v_sun.xyz.to(u.km / u.s).value
    cl, sl, cb, sb = (math.cos(math.radians(g["l"])), math.sin(math.radians(g["l"])),
                      math.cos(math.radians(g["b"])), math.sin(math.radians(g["b"])))
    g["v_gsr"] = v + sun[0] * cb * cl + sun[1] * cb * sl + sun[2] * sb
    if g.get("pmra") is None or g.get("pmdec") is None:
        return
    d = g["distance_kpc"]
    g["v_tan_helio"] = PM_K * math.hypot(g["pmra"], g["pmdec"]) * d
    e = [x for x in (g.get("pmra_em"), g.get("pmra_ep"), g.get("pmdec_em"), g.get("pmdec_ep")) if x is not None]
    g["v_tan_err"] = PM_K * max(e) * d if e else None
    c = SkyCoord(ra=g["ra"] * u.deg, dec=g["dec"] * u.deg, distance=d * u.kpc, pm_ra_cosdec=g["pmra"] * u.mas / u.yr,
                 pm_dec=g["pmdec"] * u.mas / u.yr, radial_velocity=v * u.km / u.s, frame="icrs").transform_to(frame)
    vel = [float(x) for x in c.velocity.d_xyz.to(u.km / u.s).value]
    pos = [float(x) for x in c.cartesian.xyz.to(u.kpc).value]
    r = math.sqrt(sum(p * p for p in pos))
    speed = math.sqrt(sum(x * x for x in vel))
    vr = sum(p * x for p, x in zip(pos, vel)) / r
    # Astropy's galactocentric x points from the Sun to the centre, as galactic x does, so the
    # components read as (toward l = 0, toward l = 90, toward the north galactic pole).
    g.update({"gc_velocity": vel, "gc_speed": speed, "gc_v_radial": vr,
              "gc_v_tangential": math.sqrt(max(0.0, speed * speed - vr * vr))})


def record(r: dict) -> dict:
    g = {"key": r["key"], "name": r["name"], "host": r["host"], "ra": num(r["ra"]), "dec": num(r["dec"]),
         "confirmed_real": r["confirmed_real"], "confirmed_galaxy": r["confirmed_galaxy"],
         "distance_method": r.get("distance_measurement_method", ""), "refs": {}}
    for k, (colname, ref) in MEASURED.items():
        g[k] = num(r[colname])
        g[k + "_em"], g[k + "_ep"] = num(r.get(colname + "_em")), num(r.get(colname + "_ep"))
        if g[k] is not None:
            g["refs"][k] = cite(r[ref])
    for k, colname in DERIVED.items():
        g[k] = num(r[colname])
    g["distance_em"], g["distance_ep"] = num(r["distance_em"]), num(r["distance_ep"])
    g["m_v_em"], g["m_v_ep"] = num(r["M_V_em"]), num(r["M_V_ep"])
    g["ellipticity_ul"], g["sigma_ul"] = num(r["ellipticity_ul"]), num(r["vlos_sigma_ul"])
    g["feh_adopted"], g["feh_type"] = num(r["metallicity"]), r["metallicity_type"]
    return g


def simbad(cache: Path, names: list[str]) -> dict[str, str]:
    """SIMBAD's main id for each name it knows, by the name itself or as `NAME <name>`."""
    f = cache / "simbad_galaxies.tsv"
    if not f.exists():
        ids = ",".join("'" + n.replace("'", "''") + "'" for n in names for n in (n, "NAME " + n))
        f.write_bytes(fetch(SIMBAD, {"request": "doQuery", "lang": "adql", "format": "tsv", "maxrec": 5000,
                                     "query": "SELECT i.id, b.main_id, b.otype FROM ident AS i JOIN basic AS b "
                                              f"ON b.oid = i.oidref WHERE i.id IN ({ids})"}))
    out = {}
    for r in csv.DictReader(f.open(encoding="utf-8"), delimiter="\t"):
        out[r["id"].strip().strip('"').removeprefix("NAME ").strip()] = r["main_id"].strip().strip('"')
    return out


def brief_input(g: dict) -> dict:
    """What a research agent is handed: the adopted values and the papers they came from."""
    keep = ("rank", "key", "name", "host_name", "candidate", "ra", "dec", "distance_kpc", "distance_em", "distance_ep",
            "distance_modulus", "distance_method", "vlos", "vlos_em", "sigma", "pmra", "pmdec", "rhalf_arcmin",
            "ellipticity", "position_angle", "apparent_v", "m_v", "feh", "log_mass_hi", "simbad")
    out = {k: g.get(k) for k in keep}
    out["sources"] = {k: v["source"] for k, v in g.get("refs", {}).items()}
    return out


def main(cache: Path) -> None:
    cache.mkdir(parents=True, exist_ok=True)
    rows = [r for r in table(cache, "dwarf_all.csv") if num(r["distance"]) is not None]
    compact = [r for r in table(cache, "gc_ambiguous.csv") if num(r["distance"]) is not None]
    taken = [r for r in compact if r["key"] in ADOPTED]
    assert len(taken) == len(ADOPTED), "an adopted compact system is not in the database's table"
    compact = [r for r in compact if r["key"] not in ADOPTED]
    real = sorted((record(r) for r in rows + taken if r["confirmed_real"] == "1"),
                  key=lambda g: (g["distance_kpc"], g["key"]))
    hosts = [dict(h, refs={"distance_modulus": cite(h["ref_distance"])} if h.get("ref_distance") else {},
                  confirmed_real="1", confirmed_galaxy="1") for h in HOSTS]
    ranked = sorted(hosts + real, key=lambda g: (g["distance_kpc"], g["key"]))
    top, runners = ranked[:N], ranked[N:N + MARGIN]
    edge = runners[0]["distance_kpc"]
    ids = simbad(cache, [g["name"] for g in top + runners])
    for rank, g in enumerate(top + runners, 1):
        g["rank"] = rank if rank <= N else None
        g["host_name"] = HOST_NAMES.get(g["host"], g["host"])
        g["candidate"] = g["confirmed_galaxy"] != "1"
        g["simbad"] = ids.get(g["name"], "")
        place(g)
        motion(g)
    by_key = {g["key"]: g for g in top + runners}
    for g in top + runners:                      # distance from the galaxy it is filed under
        p = by_key.get({"mw": "milky_way"}.get(g["host"], g["host"]))
        if p and p is not g:
            g["distance_parent_kly"] = math.dist((g["x_kly"], g["y_kly"], g["z_kly"]),
                                                 (p["x_kly"], p["y_kly"], p["z_kly"]))
    left_out = [{"name": r["name"], "key": r["key"], "distance_kly": round(num(r["distance"]) * KLY_PER_KPC),
                 "why": why} for src, why in (
        ([r for r in rows if r["confirmed_real"] != "1"], "the database does not count it a confirmed real system"),
        (compact, "in the database's table of faint compact systems that may be star clusters"))
        for r in src if num(r["distance"]) < edge]
    out = {"lvdb": LVDB, "cite": LVDB_CITE, "frame": FRAME_NOTE, "galaxies": top, "runners_up": runners,
           "left_out": sorted(left_out, key=lambda x: x["distance_kly"])}
    (HERE / "list.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    (HERE / "research").mkdir(exist_ok=True)
    # The runners-up are researched too: the 100th place is decided inside the distance errors.
    # A batch already handed to an agent is the record of what it was given and is never
    # rewritten; a galaxy in none of them goes into one new batch.
    everyone = top + runners
    batches = sorted((HERE / "research").glob("in_q*.json"))
    if not batches:
        size = math.ceil(len(everyone) / BATCHES)
        for i in range(BATCHES):
            (HERE / "research" / f"in_q{i + 1}.json").write_text(json.dumps(
                [brief_input(g) for g in everyone[i * size:(i + 1) * size]], ensure_ascii=False, indent=1),
                encoding="utf-8")
    else:
        given = {r["key"] for f in batches for r in json.loads(f.read_text(encoding="utf-8"))}
        new = [brief_input(g) for g in everyone if g["key"] not in given]
        if new:
            (HERE / "research" / f"in_q{len(batches) + 1}.json").write_text(
                json.dumps(new, ensure_ascii=False, indent=1), encoding="utf-8")
    for g in top:
        print(f"{g['rank']:3d} {g['name']:26s} {g['host']:6s} {g['distance_kpc'] * KLY_PER_KPC:7.0f} kly "
              f"{'cand' if g['candidate'] else '    '} v {g.get('vlos')}  vgsr {round(g['v_gsr']) if 'v_gsr' in g else ''}"
              f"  |v| {round(g['gc_speed']) if 'gc_speed' in g else ''}  {g['simbad']}")
    print("next:", [(g["name"], round(g["distance_kpc"] * KLY_PER_KPC)) for g in runners])
    print("left out:", [(x["name"], x["distance_kly"]) for x in out["left_out"]])


if __name__ == "__main__":
    main(Path(sys.argv[1]))
