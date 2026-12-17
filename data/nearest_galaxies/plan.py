# SPDX-FileCopyrightText: 2026 Cade Summers
# SPDX-License-Identifier: AGPL-3.0-or-later
"""The 100 Nearest Galaxies tab, as rows: `list.json` + `research/*.json` + the owner's table.

    python data/nearest_galaxies/plan.py

Reads nothing online and never writes the sheet. Writes `plan.json` (headers, rows, the
inferred (orange) and Wikipedia (pink) cells with their notes, the CHECK notes) and
`validation.md`, the owner's pasted table checked row by row.

Where a value comes from, in order:
1. `list.json`: the Local Volume Database's adopted measurement, with the paper it names. It is
   one compilation applied the same way to every dwarf, so a research agent's different figure
   becomes a CHECK note on the cell, not the cell. Only a ruling in `check.json` replaces one.
2. The research agents (`research/q*.json`, brief `BRIEF.md`), for what the database does not
   hold (type, parent, ages, masses, orbits, discovery) and, under `better`, for a measurement
   it lacks. The Milky Way and M31 are theirs entirely.
3. `research/completeness.json`: its verdict on whether an object is a confirmed galaxy.
4. `research/check.json`, where it exists: the checking agent's rulings, which win, and under
   `owner_decision` what the owner decided where the agent recommended nothing.

The tab runs past the hundredth galaxy to M31 (`THROUGH`), every row ranked: galaxies among the
hundred are M31's satellites, and a ranking that stopped at 100 and then named M31 would skip
the rows between.

Computed here or by `research.py`, boxed orange (`INFERRED`): the distance rank, galactic l and
b, X Y Z, both galactocentric distances, redshift, every velocity that is not the measured
radial one, sizes in light years, M_V, surface brightness, and a mass taken from a magnitude or
a dispersion.
"""
import csv
import json
import math
import re
import sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[1]))

import research as base  # noqa: E402

N = 100
# The last row of the tab: the ranking runs on past the hundredth to this galaxy, which others
# on the tab orbit, with every galaxy between.
THROUGH = "m_031"
KLY = base.KLY_PER_KPC
LY_PER_PC = base.LY_PER_PC
HEADERS = [
    "Galaxy", "Distance rank", "Other names", "SIMBAD main_id", "Type", "Classification confidence", "Parent galaxy",
    "Group / association", "Discovery year", "Discovery",
    "RA (deg, ICRS)", "Dec (deg, ICRS)", "Galactic longitude l (deg)", "Galactic latitude b (deg)", "Distance (kly)",
    "Distance uncertainty - (kly)", "Distance uncertainty + (kly)", "Distance modulus (mag)", "Distance method",
    "Distance source", "X (kly, toward galactic centre)", "Y (kly, toward l = 90)",
    "Z (kly, toward north galactic pole)", "Distance from galactic centre (kly)", "Distance from parent (kly)",
    "Radial velocity (km/s)", "Radial velocity uncertainty (km/s)", "Redshift z", "Blueshift / redshift",
    "Radial velocity, galactic rest frame (km/s)", "Proper motion in RA, μα·cos δ (mas/yr)",
    "Proper motion in RA uncertainty (mas/yr)", "Proper motion in Dec, μδ (mas/yr)",
    "Proper motion in Dec uncertainty (mas/yr)", "Tangential velocity (km/s, heliocentric)",
    "Galactocentric speed (km/s)", "Galactocentric radial velocity (km/s)",
    "Galactocentric tangential velocity (km/s)", "Galactocentric velocity Vx (km/s)",
    "Galactocentric velocity Vy (km/s)", "Galactocentric velocity Vz (km/s)", "Orbit pericentre (kly)",
    "Orbit apocentre (kly)", "Orbital eccentricity", "Orbital period (Gyr)", "Infall (Gyr ago)", "Kinematics source",
    "Half-light radius (arcmin)", "Half-light radius (ly)", "Diameter (ly)", "Diameter definition", "Ellipticity",
    "Position angle (deg)", "Inclination (deg)", "Apparent magnitude (V)", "Absolute magnitude (M_V)",
    "Surface brightness (mag/arcsec²)",
    "Stellar mass (M-sun)", "Dynamical mass (M-sun)", "Halo mass (M-sun)", "Mass-to-light ratio (V, solar)",
    "Velocity dispersion (km/s)", "Rotation velocity (km/s)", "Metallicity [Fe/H]", "HI gas mass (M-sun)",
    "Age (Gyr)", "Star formation history", "Quenched (Gyr ago)", "Star formation rate (M-sun/yr)",
    "Globular clusters", "Central black hole mass (M-sun)", "Tidal features",
    "Pasted-table rank", "Galaxy data source", "Notes",
]
# Research key -> (column, label in Galaxy data source, scale applied to the value).
RESEARCH = {
    "type": ("Type", "Type", None), "association": ("Group / association", "Association", None),
    "discovery_year": ("Discovery year", "Discovery", None), "discovery": ("Discovery", None, None),
    "age_gyr": ("Age (Gyr)", "Age", None), "star_formation_history": ("Star formation history", "Star formation history", None),
    "quenching_gyr_ago": ("Quenched (Gyr ago)", "Quenching", None),
    "sfr_msun_yr": ("Star formation rate (M-sun/yr)", "Star formation rate", None),
    "stellar_mass_msun": ("Stellar mass (M-sun)", "Stellar mass", None),
    "dynamical_mass_msun": ("Dynamical mass (M-sun)", "Dynamical mass", None),
    "halo_mass_msun": ("Halo mass (M-sun)", "Halo mass", None),
    "mass_to_light": ("Mass-to-light ratio (V, solar)", "Mass-to-light", None),
    "pericentre_kpc": ("Orbit pericentre (kly)", "Orbit", KLY), "apocentre_kpc": ("Orbit apocentre (kly)", None, KLY),
    "eccentricity": ("Orbital eccentricity", None, None), "orbital_period_gyr": ("Orbital period (Gyr)", "Orbital period", None),
    "infall_gyr_ago": ("Infall (Gyr ago)", "Infall", None), "hi_mass_msun": ("HI gas mass (M-sun)", "HI mass", None),
    "globular_clusters": ("Globular clusters", "Globular clusters", None),
    "black_hole_mass_msun": ("Central black hole mass (M-sun)", "Central black hole", None),
    "inclination_deg": ("Inclination (deg)", "Inclination", None), "rotation_kms": ("Rotation velocity (km/s)", "Rotation", None),
    "tidal_features": ("Tidal features", "Tidal features", None),
}
# `better` sub-key -> (list.json key, its error keys, label).
BETTER = {"distance_kpc": "distance_kpc", "vlos": "vlos", "pmra": "pmra", "pmdec": "pmdec", "rhalf_arcmin": "rhalf_arcmin",
          "ellipticity": "ellipticity", "position_angle": "position_angle", "apparent_v": "apparent_v", "sigma": "sigma",
          "feh": "feh"}
BETTER_ERR = {"distance_err_kpc": ("distance_em", "distance_ep"), "vlos_err": ("vlos_em", "vlos_ep"),
              "pmra_err": ("pmra_em", "pmra_ep"), "pmdec_err": ("pmdec_em", "pmdec_ep")}
LABEL = {"distance_modulus": "Distance", "distance_kpc": "Distance", "vlos": "Radial velocity", "pmra": "Proper motion",
         "rhalf_arcmin": "Half-light radius, ellipticity, position angle", "apparent_v": "Apparent magnitude",
         "sigma": "Velocity dispersion", "feh": "Metallicity", "flux_hi": "HI flux", "ellipticity": "Ellipticity",
         "position_angle": "Position angle", "pmdec": "Proper motion in Dec"}
# The owner's names for galaxies the database spells otherwise: pasted name -> database key.
PASTED_KEYS = {
    "Milky Way": "milky_way", "Sagittarius Dwarf": "sagittarius_1", "Large Magellanic Cloud": "lmc",
    "Small Magellanic Cloud": "smc", "Carina Dwarf": "carina_1", "Phoenix Dwarf": "phoenix_1",
    "Barnard's Galaxy (NGC 6822)": "ngc_6822", "Cassiopeia II (And XXX)": "cassiopeia_2", "Pisces I (LGS 3)": "lgs_3",
    "NGC 185": "ngc_0185", "NGC 147": "ngc_0147", "IC 10": "ic_0010", "Pegasus V (And XXXIV)": "pegasus_5",
    "Perseus I (And XXXIII)": "perseus_1", "Lacerta I (And XXXI)": "lacerta_1", "Messier 32": "m_032",
    "Andromeda Galaxy (M31)": "m_031", "Cetus Dwarf": "cetus_1", "Cassiopeia III (And XXXII)": "cassiopeia_3",
}
ROMAN = {"I": 1, "II": 2, "III": 3, "IV": 4, "V": 5, "VI": 6, "VII": 7, "IX": 9, "X": 10, "XI": 11, "XII": 12, "XIII": 13,
         "XIV": 14, "XV": 15, "XVI": 16, "XVII": 17, "XIX": 19, "XX": 20, "XXI": 21, "XXII": 22, "XXIII": 23, "XXIV": 24,
         "XXV": 25, "XXVI": 26, "XXVIII": 28, "XXIX": 29}
# The tab's name for a galaxy the database abbreviates.
DISPLAY = {"lmc": "Large Magellanic Cloud", "smc": "Small Magellanic Cloud", "sagittarius_1": "Sagittarius Dwarf",
           "m_032": "Messier 32", "ngc_6822": "NGC 6822 (Barnard's Galaxy)", "lgs_3": "LGS 3 (Pisces I)",
           "carina_1": "Carina Dwarf", "phoenix_1": "Phoenix Dwarf", "cetus_1": "Cetus Dwarf"}
TYPES = {"SB", "SA", "Irr", "dIrr", "dSph", "UFD", "dE", "cE", "dTrans"}


def blank(v):
    return v is None or (isinstance(v, str) and not v.strip())


def sig(x, n=4):
    """A float to n significant figures, as a number the sheet stores exactly."""
    if x is None:
        return ""
    if x == 0:
        return 0
    return float(f"{x:.{n}g}")


def val(rec, key):
    """A research value and its record, or (None, None)."""
    r = (rec or {}).get(key)
    if isinstance(r, dict) and not blank(r.get("value")):
        return r["value"], r
    return None, None


def number(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def pasted_key(name: str, keys: set) -> str:
    if name in PASTED_KEYS:
        return PASTED_KEYS[name]
    s = name.replace("ö", "o").lower()
    m = re.match(r"^(.*) ([ivx]+)$", s)
    if m and m.group(2).upper() in ROMAN:
        n = ROMAN[m.group(2).upper()]
        stem = m.group(1).replace(" ", "_")
        for k in (f"{stem}_{n}", f"{stem}_{n:02d}"):
            if k in keys:
                return k
    for k in (s.replace(" ", "_"), s.replace(" ", "_") + "_1"):
        if k in keys:
            return k
    raise KeyError(name)


def pasted_table(keys: set) -> dict:
    out = {}
    for r in csv.DictReader((HERE / "pasted_table.tsv").open(encoding="utf-8"), delimiter="\t"):
        out[pasted_key(r["Galaxy"], keys)] = r
    return out


def display(g: dict) -> str:
    return DISPLAY.get(g["key"], g["name"]).replace("Bootes", "Boötes")


def published_velocities() -> dict:
    """Galaxy name -> a space velocity adopted from a paper that prints the vector and not the proper
    motion behind it (research/still_galaxies_motion.json, the entries marked `adopted`)."""
    f = HERE / "research" / "still_galaxies_motion.json"
    if not f.exists():
        return {}
    doc = json.loads(f.read_text(encoding="utf-8"))
    return {g["name"]: dict(g["velocity_gc_kms"], cite=g["adopted"]["cite"], note=g["adopted"]["note"])
            for g in doc["galaxies"] if g.get("adopted")}


def load():
    lst = json.loads((HERE / "list.json").read_text(encoding="utf-8"))
    res = {}
    for f in sorted((HERE / "research").glob("q*.json")):
        for r in json.loads(f.read_text(encoding="utf-8")):
            res[r["key"]] = r
    comp_f, check_f = HERE / "research" / "completeness.json", HERE / "research" / "check.json"
    comp = json.loads(comp_f.read_text(encoding="utf-8")) if comp_f.exists() else {}
    check = json.loads(check_f.read_text(encoding="utf-8")) if check_f.exists() else []
    return lst, res, comp, check


def adopt(g: dict, res: dict, cite: list, wiki: list, name: str) -> None:
    """Fill what the database lacks from the agent's `better`, then place and move the galaxy again."""
    better = (res or {}).get("better") or {}
    took = False
    for sub, key in BETTER.items():
        v, rec = val(better, sub)
        if v is None or g.get(key) is not None or number(v) is None:
            continue
        if rec.get("upper_limit") or rec.get("lower_limit"):     # a bound is not a measurement
            continue
        g[key], took = float(v), True
        g.setdefault("refs", {})[key] = {"source": rec.get("source", ""), "url": rec.get("url", ""), "agent": True}
        if rec.get("wikipedia"):
            wiki.append({"name": name, "key": key, "value": v, "url": rec.get("url", ""), "source": rec.get("source", "")})
    for sub, (em, ep) in BETTER_ERR.items():
        v, _ = val(better, sub)
        if number(v) is not None and not g.get(em):          # the database writes 0 for "no error given"
            g[em] = g[ep] = float(v)
    if g["key"] == "m_031":                       # the agent's sourced distance replaces the placeholder
        v, rec = val(better, "distance_kpc")
        v = v if v is not None else val(res, "distance_check")[0]
        rec = rec or val(res, "distance_check")[1]
        if number(v) is not None:
            g["distance_kpc"], took = float(v), True
            g["refs"]["distance_kpc"] = {"source": rec.get("source", ""), "url": rec.get("url", ""), "agent": True}
            g["refs"].pop("distance_modulus", None)
            err = number(rec.get("error_kpc")) or number(val(better, "distance_err_kpc")[0])
            if err and not g.get("distance_em"):
                g["distance_em"] = g["distance_ep"] = err
    dc, dcrec = val(res, "distance_check")                   # the same reading, with the error the database lacks
    em = number((dcrec or {}).get("error_minus_kpc")) or number((dcrec or {}).get("error_kpc"))
    ep = number((dcrec or {}).get("error_plus_kpc")) or number((dcrec or {}).get("error_kpc"))
    if (not g.get("distance_em") and number(dc) is not None and em and ep
            and g["distance_kpc"] and abs(float(dc) / g["distance_kpc"] - 1) < 0.01):
        g["distance_em"], g["distance_ep"] = em, ep
    if took and "ra" in g:
        base.place(g)
        base.motion(g)


def rule(g: dict, ruling: dict, res: dict) -> None:
    """The checking agent's replacement for a value the row would otherwise hold. In place."""
    a = (ruling or {}).get("adopt") or {}
    moved = False
    was = g.get("distance_kpc")
    for sub, key in (("distance_kpc", "distance_kpc"), ("vlos", "vlos"), ("sigma", "sigma")):
        v, rec = val(a, sub)
        if number(v) is None:
            continue
        g[key], moved = float(v), True
        g.setdefault("refs", {})[key] = {"source": rec.get("source", ""), "url": rec.get("url", ""), "agent": True}
        if key == "distance_kpc":
            g["replaced"] = {"distance_kpc": was,
                             "source": (g["refs"].pop("distance_modulus", None) or {}).get("source", "")}
            g["m_v"] = None
            g["distance_modulus"] = number(val(a, "distance_modulus")[0])
            g["distance_method"] = val(a, "distance_method")[0]
            g["distance_em"] = number(val(a, "distance_err_minus_kpc")[0])
            g["distance_ep"] = number(val(a, "distance_err_plus_kpc")[0])
            if was:                                # what the database derived at its own distance
                step = math.log10(float(v) / was)
                for k, power in (("log_mass_stellar", 2), ("log_mass_hi", 2), ("log_mass_dynamical", 1)):
                    if g.get(k) is not None:
                        g[k] += power * step
        if key == "vlos" and number(val(a, "vlos_err")[0]) is not None:
            g["vlos_em"] = g["vlos_ep"] = float(val(a, "vlos_err")[0])
    if val(a, "absolute_magnitude_v")[0] is not None:
        res["absolute_magnitude_v"] = dict(a["absolute_magnitude_v"], ruled=True)
    if moved and "ra" in g:
        base.place(g)
        base.motion(g)


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    lst, research, comp, check = load()
    everyone = lst["galaxies"] + lst["runners_up"]
    keys = {g["key"] for g in everyone}
    pasted = pasted_table(keys)
    verdicts = {v["key"]: v for v in ((comp.get("candidates_review") or {}).get("objects") or [])}
    rulings = {c["key"]: c for c in check if isinstance(c, dict) and c.get("key")}

    rows, inferred, wiki, notes, missing, report = [], {}, [], {}, [], []
    published = published_velocities()
    names = {g["key"]: display(g) for g in everyone}
    staged = []
    for g in everyone:
        res = dict(research.get(g["key"]) or {})
        for k, v in (rulings.get(g["key"]) or {}).items():      # the checking agent's replacements win
            if isinstance(v, dict) and not blank(v.get("value")):
                res[k] = v
        cite, w = [], []
        rule(g, rulings.get(g["key"]), res)
        adopt(g, res, cite, w, names[g["key"]])
        staged.append((g, res, w))
    # The order is by the adopted distance, the Milky Way first; a tie keeps the database's key order.
    staged.sort(key=lambda t: (t[0]["distance_kpc"], t[0]["key"]))
    last = next(i for i, t in enumerate(staged) if t[0]["key"] == THROUGH)
    on_tab = staged[:max(N, last + 1)]
    parents = {names[g["key"]]: g for g, _, _ in on_tab}

    for place_in_order, (g, res, agent_wiki) in enumerate(staged, 1):
        if place_in_order > len(on_tab):
            break
        name = names[g["key"]]
        r = dict.fromkeys(HEADERS, "")
        cite = []
        refs = g.get("refs", {})

        def src(key):
            ref = refs.get(key)
            if not ref:
                return ""
            return ref["source"] if ref.get("agent") else f"{ref['source']} [LVDB]"

        def infer(h, how):
            if not blank(r[h]):
                inferred[f"{name}|{h}"] = "INFERRED: " + how

        r["Galaxy"] = name
        r["Distance rank"] = place_in_order
        infer("Distance rank", f"this row's place by Distance (kly) among every Local Group galaxy on file. Rows within "
                               "one another's distance uncertainty can swap.")
        other, orec = val(res, "other_names")
        alias = [g["name"]] if g["name"] != name and g["name"].replace("Bootes", "Boötes") != name else []
        p = pasted.get(g["key"])
        if p and p["Galaxy"] != name:
            alias.append(p["Galaxy"])
        r["Other names"] = "; ".join(dict.fromkeys(n for n in alias + list(other or []) if n and n != name))
        r["SIMBAD main_id"] = g.get("simbad") or (val(res, "simbad_id")[0] or "")

        # what it is
        t, trec = val(res, "type")
        if t in TYPES:
            r["Type"] = t
            cite.append(f"Type: {trec.get('source', '')}")
        elif p:
            r["Type"] = p["Type"]
            notes[f"{name}|Type"] = "CHECK: the owner's table's type; the research found no paper that states one."
        v = verdicts.get(g["key"]) or verdicts.get(g["name"])
        c, crec = val(res, "classification")
        if v and v.get("verdict"):
            r["Classification confidence"] = (v["verdict"] if v["verdict"] == "confirmed"
                                              else f"{v['verdict']}: {v.get('reason', '')}".strip(": "))
            cite.append("Classification: " + "; ".join(x.get("source", "") for x in (v.get("papers") or [])[:2]))
        elif c:
            r["Classification confidence"] = c
            cite.append(f"Classification: {crec.get('source', '')}")
        else:
            r["Classification confidence"] = ("candidate: the Local Volume Database does not count it a confirmed "
                                              "galaxy" if g.get("candidate") else "confirmed")
        par, prec = val(res, "parent")
        r["Parent galaxy"] = par or g.get("host_name") or "none (isolated Local Group member)"
        if g["key"] == "milky_way":
            r["Parent galaxy"] = "none (the galaxy the Sun is in)"
        cite.append(f"Parent: {prec.get('source', '')}" if par else
                    (f"Parent: host as filed by {lst['cite']}" if g.get("host_name") else ""))

        # where it is
        if "ra" in g:
            r["RA (deg, ICRS)"], r["Dec (deg, ICRS)"] = round(g["ra"], 5), round(g["dec"], 5)
            r["Galactic longitude l (deg)"], r["Galactic latitude b (deg)"] = round(g["l"], 4), round(g["b"], 4)
            for h in ("Galactic longitude l (deg)", "Galactic latitude b (deg)"):
                infer(h, "RA and Dec through the ICRS-to-galactic rotation (Hipparcos, ESA 1997). Exact transform.")
        d_kly = g["distance_kpc"] * KLY
        r["Distance (kly)"] = sig(d_kly, 4)
        if g.get("distance_em"):
            r["Distance uncertainty - (kly)"] = sig(g["distance_em"] * KLY, 3)
            r["Distance uncertainty + (kly)"] = sig(g["distance_ep"] * KLY, 3)
        if g.get("distance_modulus") is not None:
            r["Distance modulus (mag)"] = g["distance_modulus"]
        r["Distance method"] = g.get("distance_method") or ""
        r["Distance source"] = src("distance_modulus") or src("distance_kpc") or (
            "the Sun is inside it" if g["key"] == "milky_way" else "")
        for h, k, axis in (("X (kly, toward galactic centre)", "x_kly", "l = 0, b = 0"),
                           ("Y (kly, toward l = 90)", "y_kly", "l = 90, b = 0"),
                           ("Z (kly, toward north galactic pole)", "z_kly", "b = +90")):
            r[h] = sig(g[k], 5)
            infer(h, f"Distance x the unit vector toward (l, b); this axis points at {axis}. The Sun is the origin. "
                     "Its error is the distance's.")
        r["Distance from galactic centre (kly)"] = sig(g["distance_gc_kly"], 4)
        infer("Distance from galactic centre (kly)", f"from RA, Dec and distance in {lst['frame']}.")
        par_g = parents.get(r["Parent galaxy"])
        if par_g and par_g["key"] == "milky_way" and par_g is not g:
            # Not from the Milky Way's X, Y, Z, which are the Sun's: until 17 Dec 2026 that gave 58 satellites
            # their distance from the Sun.
            r["Distance from parent (kly)"] = sig(g["distance_gc_kly"], 4)
            infer("Distance from parent (kly)", "the distance from the galactic centre, where the Milky Way is.")
        elif par_g and par_g is not g:
            r["Distance from parent (kly)"] = sig(math.dist(
                (g["x_kly"], g["y_kly"], g["z_kly"]), (par_g["x_kly"], par_g["y_kly"], par_g["z_kly"])), 4)
            infer("Distance from parent (kly)",
                  f"straight-line distance between this row's X, Y, Z and those of {r['Parent galaxy']}. For a "
                  "satellite of M31 the error is dominated by the two line-of-sight distances: tens of kly.")

        # how it moves
        if g.get("vlos") is not None:
            r["Radial velocity (km/s)"] = g["vlos"]
            e = [x for x in (g.get("vlos_em"), g.get("vlos_ep")) if x is not None]
            r["Radial velocity uncertainty (km/s)"] = max(e) if e else ""
            r["Redshift z"] = sig(g["z"], 4)
            r["Blueshift / redshift"] = "blueshift" if g["vlos"] < 0 else "redshift"
            r["Radial velocity, galactic rest frame (km/s)"] = round(g["v_gsr"], 1)
            infer("Redshift z", "z = radial velocity / c (non-relativistic). Negative is a blueshift. This is motion "
                                "through the Local Group, not cosmic expansion.")
            infer("Blueshift / redshift", "the sign of the heliocentric radial velocity: approaching the Sun is a "
                                          "blueshift. Much of it is the Sun's own orbit round the Milky Way; see the "
                                          "rest-frame column.")
            infer("Radial velocity, galactic rest frame (km/s)",
                  "the heliocentric radial velocity plus the Sun's own velocity along the line of sight "
                  f"(v_GSR), with the Sun's motion from {lst['frame']}.")
        if g.get("pmra") is not None and g.get("pmdec") is not None:
            r[HEADERS[30]], r[HEADERS[32]] = g["pmra"], g["pmdec"]
            for h, a, b in ((HEADERS[31], "pmra_em", "pmra_ep"), (HEADERS[33], "pmdec_em", "pmdec_ep")):
                e = [x for x in (g.get(a), g.get(b)) if x is not None]
                r[h] = max(e) if e else ""
        if g.get("gc_speed") is not None:
            err = g.get("v_tan_err")
            weak = bool(err and err > 0.5 * max(g["v_tan_helio"], 1e-9))
            tail = (f" The proper-motion error alone is +/-{err:.0f} km/s here."
                    + (" WEAK: that is over half the value." if weak else "")) if err else ""
            r["Tangential velocity (km/s, heliocentric)"] = round(g["v_tan_helio"], 1)
            infer("Tangential velocity (km/s, heliocentric)",
                  "4.74047 x total proper motion (mas/yr) x distance (kpc). Mostly the reflex of the Sun's motion "
                  "for a distant galaxy." + tail)
            for h, k, what in (("Galactocentric speed (km/s)", "gc_speed", "the size of the velocity"),
                               ("Galactocentric radial velocity (km/s)", "gc_v_radial",
                                "its part along the line from the galactic centre (positive is receding from it)"),
                               ("Galactocentric tangential velocity (km/s)", "gc_v_tangential",
                                "its part across that line")):
                r[h] = round(g[k], 1)
                infer(h, f"{what}, from RA, Dec, distance, radial velocity and proper motion in {lst['frame']}." + tail)
            for h, i, axis in ((HEADERS[38], 0, "toward l = 0"), (HEADERS[39], 1, "toward l = 90"),
                               (HEADERS[40], 2, "toward the north galactic pole")):
                r[h] = round(g["gc_velocity"][i], 1)
                infer(h, f"the galactocentric velocity's component {axis}, in {lst['frame']}." + tail)
        kin = [f"RV: {src('vlos')}" if src("vlos") else "", f"PM: {src('pmra')}" if src("pmra") else ""]
        pub = published.get(name)
        if pub and g.get("gc_speed") is None:
            # A published vector with no published proper motion: looked up, so not orange, and each
            # cell says what it is.  The proper-motion and heliocentric tangential cells stay empty.
            for h, k in ((HEADERS[38], "vx"), (HEADERS[39], "vy"), (HEADERS[40], "vz"),
                         ("Galactocentric speed (km/s)", "v_tot"), ("Galactocentric radial velocity (km/s)", "v_rad"),
                         ("Galactocentric tangential velocity (km/s)", "v_tan")):
                r[h] = pub[k]
                notes[f"{name}|{h}"] = f"CHECK: {pub[k]:g} +/- {pub[k + '_err']:g} km/s. {pub['note']}"
            kin.append(f"Space velocity: {pub['cite']}")

        # the research agents' columns
        for key, (h, label, scale) in RESEARCH.items():
            v, rec = val(res, key)
            if v is None or key == "type":
                continue
            limit = bool(rec.get("upper_limit"))
            x = number(v)
            if x is not None and not isinstance(v, bool):
                x = sig(x * scale, 4) if scale else (int(x) if key in ("discovery_year", "globular_clusters") else x)
                r[h] = f"< {x:g}" if limit else f"> {x:g}" if rec.get("lower_limit") else x
            else:
                r[h] = str(v)
            if label:
                cite.append(f"{label}: {rec.get('source', '')}")
            if rec.get("wikipedia"):
                wiki.append({"name": name, "header": h, "value": r[h], "url": rec.get("url", ""),
                             "source": rec.get("source", "")})
        if not blank(r["Orbit pericentre (kly)"]):
            kin.append(f"Orbit: {val(res, 'pericentre_kpc')[1].get('source', '')}")
        r["Kinematics source"] = "; ".join(k for k in kin if k)

        # size and shape
        if g.get("rhalf_arcmin") is not None:
            rh_ly = math.radians(g["rhalf_arcmin"] / 60.0) * d_kly * 1000.0
            r["Half-light radius (arcmin)"] = g["rhalf_arcmin"]
            r["Half-light radius (ly)"] = sig(rh_ly, 4)
            infer("Half-light radius (ly)", f"the angular half-light radius ({g['rhalf_arcmin']} arcmin, along the major "
                                            f"axis) x Distance ({r['Distance (kly)']} kly). Its error is both of theirs.")
        dk, drec = val(res, "diameter_kly")
        if number(dk) is not None:
            r["Diameter (ly)"] = sig(float(dk) * 1000.0, 4)
            r["Diameter definition"] = drec.get("source", "")
            cite.append(f"Diameter: {drec.get('source', '')}")
            if drec.get("wikipedia"):
                wiki.append({"name": name, "header": "Diameter (ly)", "value": r["Diameter (ly)"],
                             "url": drec.get("url", ""), "source": drec.get("source", "")})
        elif not blank(r["Half-light radius (ly)"]):
            r["Diameter (ly)"] = sig(2.0 * rh_ly, 4)
            r["Diameter definition"] = "2 x half-light radius: the span holding half its light"
            infer("Diameter (ly)", "2 x Half-light radius (ly). Half the galaxy's light falls inside this span; its "
                                   "faint outskirts reach several times farther.")
        for h, k in (("Ellipticity", "ellipticity"), ("Position angle (deg)", "position_angle"),
                     ("Apparent magnitude (V)", "apparent_v"), ("Velocity dispersion (km/s)", "sigma")):
            if g.get(k) is not None:
                r[h] = g[k]
        if blank(r["Ellipticity"]) and g.get("ellipticity_ul") is not None:
            r["Ellipticity"] = f"< {g['ellipticity_ul']:g}"
        if blank(r["Velocity dispersion (km/s)"]) and g.get("sigma_ul") is not None:
            r["Velocity dispersion (km/s)"] = f"< {g['sigma_ul']:g}"
        mu = g.get("distance_modulus") or (5 * math.log10(g["distance_kpc"] * 100.0) if g["distance_kpc"] else None)
        mv = g.get("m_v") if g.get("m_v") is not None else (
            g["apparent_v"] - mu if g.get("apparent_v") is not None and mu else None)
        if g["key"] == "milky_way":                          # only a figure the checking agent has ruled on
            mv = number(val(res, "absolute_magnitude_v")[0]) if (res.get("absolute_magnitude_v") or {}).get("ruled") else None
        if mv is not None:
            r["Absolute magnitude (M_V)"] = round(mv, 2)
            if g["key"] == "milky_way":
                cite.append(f"Absolute magnitude: {val(res, 'absolute_magnitude_v')[1].get('source', '')}")
            else:
                infer("Absolute magnitude (M_V)", f"M_V = apparent V ({g.get('apparent_v')}) - distance modulus "
                                                  f"({mu:.2f}). 0.1 mag per 5% in distance.")
        if g.get("surface_brightness") is not None:
            r["Surface brightness (mag/arcsec²)"] = g["surface_brightness"]
            infer("Surface brightness (mag/arcsec²)",
                  f"the mean V surface brightness inside the half-light radius, computed by {lst['cite']} from the "
                  "apparent magnitude, half-light radius and ellipticity.")

        # what it is made of
        if blank(r["Stellar mass (M-sun)"]) and g.get("log_mass_stellar") is not None:
            r["Stellar mass (M-sun)"] = sig(10 ** g["log_mass_stellar"], 3)
            infer("Stellar mass (M-sun)", f"from M_V with a stellar mass-to-light ratio of 2 in V ({lst['cite']}). "
                                          "WEAK: good to a factor of about two; no fit to the stars themselves.")
        if blank(r["Dynamical mass (M-sun)"]) and g.get("log_mass_dynamical") is not None:
            r["Dynamical mass (M-sun)"] = sig(10 ** g["log_mass_dynamical"], 3)
            infer("Dynamical mass (M-sun)",
                  "the mass inside the half-light radius by the Wolf et al. 2010 (MNRAS 406, 1220) estimator, "
                  f"930 x sigma^2 x R_half, from this row's dispersion and radius ({lst['cite']}). It assumes a "
                  "pressure-supported system in equilibrium: wrong for one being pulled apart.")
        if blank(r["HI gas mass (M-sun)"]) and g.get("log_mass_hi") is not None:
            r["HI gas mass (M-sun)"] = sig(10 ** g["log_mass_hi"], 3)
            cite.append(f"HI flux: {src('flux_hi')}")
            infer("HI gas mass (M-sun)", f"2.36e5 x distance(Mpc)^2 x the 21 cm flux ({g.get('flux_hi')} Jy km/s), "
                                         f"by {lst['cite']}.")
        feh = g.get("feh") if g.get("feh") is not None else g.get("feh_photometric")
        if feh is not None:
            r["Metallicity [Fe/H]"] = feh
            cite.append(f"Metallicity ({'spectroscopic' if g.get('feh') is not None else 'photometric'}): "
                        f"{src('feh') or src('feh_photometric')}")
        for k in ("distance_modulus", "distance_kpc", "rhalf_arcmin", "apparent_v", "vlos", "pmra", "sigma"):
            if src(k):
                cite.append(f"{LABEL[k]}: {src(k)}")
        for w in agent_wiki:
            h = {"distance_kpc": "Distance (kly)", "vlos": "Radial velocity (km/s)", "pmra": HEADERS[30],
                 "pmdec": HEADERS[32], "rhalf_arcmin": "Half-light radius (arcmin)", "ellipticity": "Ellipticity",
                 "position_angle": "Position angle (deg)", "apparent_v": "Apparent magnitude (V)",
                 "sigma": "Velocity dispersion (km/s)", "feh": "Metallicity [Fe/H]"}[w["key"]]
            wiki.append({"name": name, "header": h, "value": r[h], "url": w["url"], "source": w["source"]})

        # the agents' independent re-reads, against what the row holds
        dc, dcrec = val(res, "distance_check")
        if number(dc) is not None and g["distance_kpc"] and not refs.get("distance_kpc", {}).get("agent"):
            tol = max(g.get("distance_em") or 0, g.get("distance_ep") or 0, 0.02 * g["distance_kpc"])
            if abs(float(dc) - g["distance_kpc"]) > tol:
                notes[f"{name}|Distance (kly)"] = (
                    f"CHECK: {dcrec.get('source', '')} prints {float(dc):g} kpc = {float(dc) * KLY:,.0f} kly, "
                    f"{(float(dc) / g['distance_kpc'] - 1) * 100:+.0f}% from this value.")
        vc, vcrec = val(res, "vlos_check")
        if number(vc) is not None and g.get("vlos") is not None and not refs.get("vlos", {}).get("agent"):
            tol = max(g.get("vlos_em") or 0, g.get("vlos_ep") or 0, 2.0)
            if abs(float(vc) - g["vlos"]) > 2 * tol:
                notes[f"{name}|Radial velocity (km/s)"] = (
                    f"CHECK: {vcrec.get('source', '')} prints {float(vc):g} km/s against this row's {g['vlos']:g}.")
        better = res.get("better") or {}
        for sub, key in BETTER.items():                      # a newer paper the agent would rather use
            v, rec = val(better, sub)
            if number(v) is None or refs.get(key, {}).get("agent") or g.get(key) is None:
                continue
            h = {"distance_kpc": "Distance (kly)", "vlos": "Radial velocity (km/s)", "pmra": HEADERS[30],
                 "pmdec": HEADERS[32], "rhalf_arcmin": "Half-light radius (arcmin)", "ellipticity": "Ellipticity",
                 "position_angle": "Position angle (deg)", "apparent_v": "Apparent magnitude (V)",
                 "sigma": "Velocity dispersion (km/s)", "feh": "Metallicity [Fe/H]"}[sub]
            if abs(float(v) - g[key]) > 1e-9 and f"{name}|{h}" not in notes and blank(inferred.get(f"{name}|{h}")):
                unit = " kpc" if sub == "distance_kpc" else ""
                notes[f"{name}|{h}"] = f"CHECK: {rec.get('source', '')} gives {float(v):g}{unit}, a later measurement."

        if g.get("replaced"):
            old = g["replaced"]
            notes[f"{name}|Distance (kly)"] = (
                f"CHECK: replaces the database's {old['distance_kpc']:g} kpc = {old['distance_kpc'] * KLY:,.0f} kly"
                + (f" ({old['source']})" if old["source"] else "") + "; the row's Notes say why.")
        r["Pasted-table rank"] = int(p["#"]) if p else ""
        cite = list(dict.fromkeys(c for c in cite if c and not c.endswith((": ", ": n/a"))))
        if any("[LVDB]" in c for c in cite):
            cite.append(f"[LVDB]: the measurement the {lst['cite']} adopts, from the paper named.")
        r["Galaxy data source"] = "\n".join(cite)
        why = (v or {}).get("reason", "") if isinstance(v, dict) else ""
        ruling = rulings.get(g["key"], {})
        r["Notes"] = " ".join(x for x in (res.get("notes") or "", ruling.get("verdict", ""),
                                          ruling.get("owner_decision", "")) if x)
        if place_in_order > N:
            r["Notes"] = ((f"Beyond the nearest {N} by adopted distance; listed so that the ranking runs unbroken to "
                           f"{names[THROUGH]}. " if g["key"] != THROUGH else
                           f"Beyond the nearest {N} by adopted distance; listed because galaxies on this tab are its "
                           "satellites. ") + r["Notes"]).strip()
        for h in ("Type", "Distance (kly)", "RA (deg, ICRS)", "Radial velocity (km/s)", "Age (Gyr)",
                  "Absolute magnitude (M_V)"):
            if blank(r[h]) and g["key"] != "milky_way":
                missing.append((r["Distance rank"], name, h))
        rows.append(r)
        report.append((g, r, res, why))

    plan = {"headers": HEADERS, "rows": [[r[h] for h in HEADERS] for r in rows], "inferred": inferred,
            "wikipedia": wiki, "notes": notes}
    (HERE / "plan.json").write_text(json.dumps(plan, ensure_ascii=False, indent=1), encoding="utf-8")
    validation(lst, staged, names, pasted, report, comp, notes, len(on_tab))
    print(f"{len(rows)} rows x {len(HEADERS)} columns; research for {len(research)} galaxies; "
          f"{len(inferred)} inferred cells; {len(wiki)} Wikipedia cells; {len(notes)} check notes")
    filled = {h: sum(1 for r in rows if not blank(r[h])) for h in HEADERS}
    print("filled:", {h: n for h, n in filled.items() if n < len(rows)})
    print("missing:", len(missing), missing[:60])


def validation(lst, staged, names, pasted, report, comp, notes, n_tab):
    """`validation.md`: the owner's table against the research, row by row."""
    order = {g["key"]: i for i, (g, _, _) in enumerate(staged, 1)}
    by_key = {g["key"]: (g, r, res) for g, r, res, _ in report}
    every = {g["key"]: (g, res) for g, res, _ in staged}
    lines = ["# The owner's table of 100 galaxies, checked", "",
             f"Checked against {lst['cite']} and the research agents' papers (`research/q*.json`).",
             "Distance is from the Sun, in thousands of light years. `Now` is the row's place by adopted distance.", "",
             "| Pasted # | Galaxy | Now | Distance: pasted | adopted | change | Diameter: pasted | 2 x half-light | "
             "ratio | Type: pasted | researched | Age: pasted | researched |",
             "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    ratios, circular = [], []
    for key, p in sorted(pasted.items(), key=lambda kv: int(kv[1]["#"])):
        g, res = every[key]
        d_p = float(p["Distance (kly)"].replace(",", ""))
        d_a = g["distance_kpc"] * KLY
        diam_p = number(re.sub(r"[^\d.]", "", p["Diameter (ly)"]))
        two_rh = (2 * math.radians(g["rhalf_arcmin"] / 60.0) * d_a * 1000.0) if g.get("rhalf_arcmin") else None
        ratio = diam_p / two_rh if diam_p and two_rh else None
        if ratio:
            ratios.append(ratio)
            if g.get("ellipticity") is not None:             # the same radius made circular: r x sqrt(1 - e)
                circular.append(diam_p / (two_rh * math.sqrt(1.0 - g["ellipticity"])))
        t, age = val(res, "type")[0], val(res, "age_gyr")[0]
        change = "same" if abs(d_a - d_p) <= max(1.0, 0.005 * d_a) else f"{(d_a / d_p - 1) * 100:+.0f}%" if d_p else "n/a"
        now = (order[key] if order[key] <= N else
               f"{order[key]} (past the 100th)" if order[key] <= n_tab else f"{order[key]} (out)")
        lines.append(f"| {p['#']} | {p['Galaxy']} | {now} | {d_p:,.0f} | {d_a:,.0f} | {change} | {p['Diameter (ly)']} | "
                     f"{f'{two_rh:,.0f}' if two_rh else ''} | {f'{ratio:.2f}' if ratio else ''} | {p['Type']} | "
                     f"{t or ''}{'' if not t or t == p['Type'] else ' (differs)'} | {p['Age (Gyr)']} | {age if age is not None else ''} |")
    new = [(order[g["key"]], names[g["key"]], g["distance_kpc"] * KLY) for g, _, _ in staged[:N] if g["key"] not in pasted]
    out = [(int(p["#"]), p["Galaxy"], f"{order[k]}, {'on the tab' if order[k] <= n_tab else 'not on the tab'}")
           for k, p in pasted.items() if order[k] > N]
    lines += ["", "## In the nearest 100 but not in the pasted table", ""]
    lines += [f"- {rank}. {name}, {d:,.0f} kly" for rank, name, d in new]
    lines += ["", "## In the pasted table but outside the nearest 100", ""]
    lines += [f"- pasted #{n} {name}: now {rank}" for n, name, rank in sorted(out)]
    lines += ["", "## Nearer than the cut and left out", ""]
    lines += [f"- {x['name']}, {x['distance_kly']:,} kly: {x['why']}" for x in lst["left_out"]]
    if ratios:
        ratios.sort()
        lines += ["", "## What the pasted Diameter is", "",
                  f"Pasted diameter over twice this tab's half-light radius: median {ratios[len(ratios) // 2]:.2f}, "
                  f"from {ratios[0]:.2f} to {ratios[-1]:.2f} over {len(ratios)} dwarfs.",
                  "", "Against twice the circularised half-light radius, r x sqrt(1 - ellipticity): "
                  f"median {sorted(circular)[len(circular) // 2]:.2f}, "
                  f"{sum(1 for c in circular if abs(c - 1) < 0.05)} of {len(circular)} within 5%. "
                  "The pasted Diameter is that: the diameter of the circle holding half the galaxy's light. "
                  "The Milky Way and M31 figures are disc diameters, a different measure."]
    missing = (comp.get("missing") or {}).get("objects") or []
    if missing:
        lines += ["", "## Objects in none of the lists, from the completeness check", ""]
        for x in missing:
            d = x.get("distance_kpc") or {}
            where = f"{d['value']:g} kpc = {d['value'] * KLY:,.0f} kly ({d.get('source', '')})" if number(d.get("value")) else ""
            lines.append(f"- **{x['name']}**, {where}. {x.get('what_it_is', '')} Belongs on the list: "
                         f"{x.get('belongs_on_the_list', '')}")
    review = (comp.get("left_out_review") or {}).get("objects") or []
    if review:
        lines += ["", "## The left-out objects, one by one", ""]
        lines += [f"- **{x['name']}** ({x.get('distance_kly', '')} kly): {x.get('verdict', '')}. {x.get('line', '')}"
                  + (f" Now on the tab, rank {order[x['key']]}, as disputed (the owner's decision)."
                     if x.get("key") in order else "") for x in review]
    checks = [(names[g["key"]], k.split("|")[1], n) for g, r, _, _ in report
              for k, n in sorted(notes.items()) if k.split("|")[0] == names[g["key"]]]
    if checks:
        lines += ["", "## Cells carrying a CHECK note", ""]
        lines += [f"- **{name}**, {h}: {n.removeprefix('CHECK: ')}" for name, h, n in checks]
    lines += ["", "## The galaxies with no full velocity", "",
              "A search for their motion (2 Dec 2026), what it found and every source: `motion_search.md` and "
              "`research/still_galaxies_motion.json`."]
    (HERE / "validation.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
