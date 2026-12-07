# SPDX-FileCopyrightText: 2026 Cade Summers
# SPDX-License-Identifier: AGPL-3.0-or-later
"""The special objects, assembled into list.json from what was fetched and read.

    python data/special_objects/horizons.py     research/tracks.json  (JPL Horizons, thinned)
    python data/special_objects/research.py     list.json

Inputs, all under research/ (downloads, git-ignored):

* tracks.json     `horizons.py`: every trajectory, its encounters, asymptote and state today
* sbdb.json       JPL Small-Body Database API records (orbital elements), fetched here if absent
* craft.json      what the agency pages and papers say of each craft, interstellar object and
                  boundary: one fact per value, with the address and the sentence it was read in
* signals.json    the same for the signals, messages and messengers
* wow_gaia.json   Gaia DR3 stars inside each Wow! horn's box, fetched here if absent

A special object is not a model of its own: each row names the views it belongs in, and the
viewer's Even more features menu will draw it there.
"""
from __future__ import annotations

import datetime
import importlib.util
import json
import math
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
R = HERE / "research"
READ = "6 Dec 2026"
RULED = "6 Dec 2026"                    # the owner's rulings on validation.md's open questions
AS_OF = "2026-12-06"
LY_PER_PC = 3.261563777
AU_PER_LY = 63241.077
HORIZONS = ["JPL Horizons", "https://ssd.jpl.nasa.gov/horizons/"]


def _module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


H = _module("special_horizons", HERE / "horizons.py")
bursts = _module("bursts_research", ROOT / "data" / "bursts" / "research.py")

SOLAR, NEARBY, BRIGHT = "Solar System", "Nearby Stellar Motion", "Brightest Stars in the Night Sky"
ALPHA, PROXIMA = "Alpha Centauri", "Proxima Centauri"
PULSARS, GALAXIES, BURSTS = "Nearest Pulsars and Magnetars", "Nearest Galaxies", "Nearest Bursts"

SBDB = {"1I/'Oumuamua": "1I", "2I/Borisov": "2I", "3I/ATLAS": "3I", "Sedna": "90377", "2012 VP113": "2012 VP113",
        "1P/Halley": "1P", "C/1995 O1 (Hale-Bopp)": "C/1995 O1",
        "C/2014 UN271 (Bernardinelli-Bernstein)": "C/2014 UN271"}
CRAFT_ORDER = ["Voyager 1", "Voyager 2", "Pioneer 10", "Pioneer 11", "New Horizons", "Parker Solar Probe",
               "Cassini-Huygens", "Europa Clipper", "Galileo", "Juno", "Ulysses", "JUICE", "Lucy", "Psyche",
               "Rosetta", "Dawn", "MESSENGER", "BepiColombo", "Solar Orbiter", "Mariner 2", "Mariner 10",
               "OSIRIS-REx", "Hayabusa2"]
KEYS = ["name", "kind", "other", "status", "depicted", "views", "start", "start_event", "end", "end_event",
        "e", "q", "inc", "node", "argp", "tp", "a", "ad", "period_yr", "epoch",
        "vinf", "in_ra", "in_dec", "in_l", "in_b", "out_ra", "out_dec", "out_l", "out_b",
        "l", "b", "ra", "dec", "dir_unc", "dmin_ly", "dmax_ly", "dist_ly", "dist_basis", "front_ly",
        "radius_au", "radius_low_au", "radius_high_au", "radius_ly",
        "now_au", "now_kms", "as_of", "peri_au", "peri_kms", "peri_date",
        "enc_star", "enc_ly", "enc_kyr", "events", "n_track",
        "checked", "notes", "orbit_source", "direction_source", "event_source", "links"]


def sig(x, n=6):
    return 0 if not x else round(x, n - 1 - int(math.floor(math.log10(abs(x)))))


def row(**kw):
    out = {k: None for k in KEYS}
    out["inferred"] = {}
    for k, v in kw.items():
        assert k in out, k
        out[k] = v
    return out


def facts(obj, field):
    return [f for f in obj["facts"] if f["field"] == field and f["value"] is not None]


def fact(obj, field):
    got = facts(obj, field)
    return got[0] if got else None


def val(obj, field):
    f = fact(obj, field)
    return f["value"] if f else None


def utc(jd, minutes=True):
    """A TDB Julian Date as a UTC calendar string."""
    from astropy.time import Time
    import warnings
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        t = Time(jd, format="jd", scale="tdb").utc
        s = t.strftime("%Y-%m-%d %H:%M") if minutes else t.strftime("%Y-%m-%d")
    return s


def lb(ra, dec):
    l, b_ = bursts.galactic(ra, dec)
    return sig(l, 7), sig(b_, 6)


def years_since(date):
    d0 = datetime.date.fromisoformat(date[:10])
    return (datetime.date.fromisoformat(AS_OF) - d0).days / 365.25


def same_day(published, when):
    """A published date (a day, or only a month or year) against a computed one: within a day, or inside it."""
    if len(published) < 10:
        return when.startswith(published)
    try:
        d = datetime.date.fromisoformat(published[:10])
    except ValueError:
        return False
    return abs((d - datetime.date.fromisoformat(when[:10])).days) <= 1


def sexa(ra, dec):
    """'19h25m31s', '-26d57m' to degrees."""
    h = [float(x) for x in re.findall(r"[\d.]+", ra)] + [0, 0]
    d = [float(x) for x in re.findall(r"[\d.]+", dec)] + [0, 0]
    sign = -1 if dec.strip().startswith("-") else 1
    return (h[0] + h[1] / 60 + h[2] / 3600) * 15, sign * (d[0] + d[1] / 60 + d[2] / 3600)


def fetch_sbdb():
    path = R / "sbdb.json"
    if path.exists():
        return json.loads(path.read_text())
    import requests
    out = {k: requests.get("https://ssd-api.jpl.nasa.gov/sbdb.api", params={
        "sstr": s, "full-prec": "true", "phys-par": "true", "discovery": "true"}, timeout=60).json()
        for k, s in SBDB.items()}
    path.write_text(json.dumps(out, indent=1))
    return out


def elements(rec):
    o = rec["orbit"]
    el = {e["name"]: (float(e["value"]) if e["value"] is not None else None) for e in o["elements"]}
    return el, float(o["epoch"]), f"JPL Small-Body Database, orbit solution {o['source']} {o['orbit_id']} " \
                                  f"(solution date {o['soln_date'][:10]}), read {READ}"


N_ELEMENTS = None
N_LB = "INFERRED: RA and Dec through the ICRS-to-galactic rotation."
N_ASYM = ("INFERRED: two-body motion about the Solar System's barycentre (GM = 1.32890e11 km3/s2, the Sun and "
          "planets) from JPL Horizons' barycentric state {where}. The speed is sqrt(v^2 - 2 GM / r); the direction "
          "is the hyperbola's asymptote, turned from the ecliptic of J2000 to RA and Dec by the obliquity "
          "84381.448 arcsec. Checked against Bailer-Jones & Farnocchia 2019 for the Voyagers and Pioneers: within "
          "0.03 deg and 0.001 km/s. Ignores the Galaxy's tide and every star, so it is the direction on leaving the "
          "Sun's neighbourhood, valid for some thousands of years.")
N_ENC = ("INFERRED: the encounters are minima of the range to each body, found in JPL Horizons' trajectory and "
         "refined on a one-minute series about the body's centre (horizons.py); times are UTC, distances from the "
         "body's centre. 'arrival' means the craft then stayed within the body's reach for 200 days or to the end "
         "of the ephemeris. The mission events after them are the agency's dates as published.")
N_NOW = f"INFERRED: the length of JPL Horizons' Sun-centred state vector at {AS_OF} 00:00 TDB (a predicted " \
        "ephemeris for a craft no longer tracked)."
N_PERI = "INFERRED: the smallest Sun-centred distance in JPL Horizons' series for this object, at the step " \
         "horizons.py fetched it (an hour for Parker Solar Probe, six hours or a day for the rest), and the speed there; where later passes come as close to within half a percent, the first."
N_NTRACK = "INFERRED: a count of this object's rows on the Special Object Trajectories tab."
N_LY = "INFERRED: parsecs x 3.261563777."
N_FRONT = f"INFERRED: light years = Julian years from Start date to {AS_OF}. It grows by one a year: the viewer " \
          "should compute it from Start date, not read this cell."


def craft_rows(tracks, craft):
    out = []
    for name in CRAFT_ORDER:
        c, t = craft[name], tracks.get(name)
        escaping = name in H.ESCAPING
        status = val(c, "status")
        m = re.match(r"(\w[\w ]*?)\s*\((.*)\)\s*$", status or "")
        r = row(name=name, kind="Spacecraft, leaving the Solar System" if escaping else "Spacecraft",
                other="; ".join(x for x in (val(c, "other_name"), val(c, "nssdca_id") and "NSSDCA " + val(c, "nssdca_id"))
                                if x) or None,
                status=status, depicted="trajectory" if t else "not drawn (no trajectory)",
                views=f"{SOLAR}; {NEARBY}" if escaping else SOLAR if t else "none",
                start=val(c, "launch_date"), start_event="launch", end=val(c, "end_date"),
                end_event=(m.group(2) if m and val(c, "end_date") else None))
        lit = [(f["date"], f["value"]) for f in facts(c, "event") if f.get("date")]
        lit.sort()
        links = [list(x) for x in c["links"]]
        r["event_source"] = "; ".join(sorted({re.sub(r"^https?://(www\.)?", "", f["source_url"]).split("/")[0]
                                              for f in facts(c, "event")})) + f", read {READ}"
        if t:
            r["n_track"] = len(t["samples"])
            r["inferred"]["n_track"] = N_NTRACK
            enc, agree, differ = [], 0, []
            for e in t["encounters"]:
                when = utc(e["jd"])
                enc.append(f"{when} {e['body']} {e['kind']}, {e['range_km']:,.0f} km")
                near = [d for d, text in lit if e["body"].split()[-1].lower() in text.lower()
                        and same_day(d, when)]
                if near:
                    agree += 1
                else:
                    differ.append(f"{when[:10]} {e['body']} {e['kind']}")
            r["events"] = ("Encounters (computed from JPL Horizons): " + "; ".join(enc) + ". " if enc else "") + \
                "Mission events (as published): " + "; ".join(f"{d} {text}" for d, text in lit) + "."
            if enc:
                r["inferred"]["events"] = N_ENC
            r["checked"] = (
                f"Trajectory: JPL Horizons target '{t['target']}' ({t['command']}), {t['start']} to {t['stop']} TDB, "
                f"read {READ}; {t['dense_rows']:,} samples at {t['step']} thinned to {len(t['samples'])}. "
                + (f"Encounters computed from it: {len(enc)}; {agree} fall within a day of a date the agency pages "
                   f"give for the same body" + (f"; not matched to a published date: {'; '.join(differ)}" if differ
                                               else "") + ". " if enc else "")
                + f"Launch, status and events: the pages in Links, read {READ}.")
            r["orbit_source"] = f"JPL Horizons, {t['target']} ({t['command']}), read {READ}"
            cs = t["closest_sun"]
            if cs["r_au"] < 0.75:
                r.update(peri_au=sig(cs["r_au"], 4), peri_kms=sig(cs["speed_kms"], 4), peri_date=utc(cs["jd"]))
                for k in ("peri_au", "peri_kms", "peri_date"):
                    r["inferred"][k] = N_PERI
            if "now" in t:
                r.update(now_au=sig(t["now"]["r_au"], 6), now_kms=sig(t["now"]["speed_kms"], 5), as_of=AS_OF)
                for k in ("now_au", "now_kms"):
                    r["inferred"][k] = N_NOW
            links.append(HORIZONS)
        else:
            r["events"] = "Mission events (as published): " + "; ".join(f"{d} {text}" for d, text in lit) + "."
            r["checked"] = (f"JPL Horizons has no ephemeris for Mariner 10 (searched {READ}: 'Mariner' matches "
                            "Mariner 2 only), so it has no row on Special Object Trajectories and is not drawn. The "
                            f"row is kept by the owner's ruling ({RULED}). "
                            f"Launch, end and flybys: the pages in Links, read {READ}.")
        notes = [c["summary"]]
        if escaping:
            a = t["asymptote"][0]
            pub = fact(c, "asymptote")
            if pub:
                ra, dec, v = (float(x) for x in re.findall(r"RA ([\d.]+) deg, Dec ([+-]?[\d.]+) deg, v ([\d.]+)", pub["value"])[0])
                r["direction_source"] = ("Bailer-Jones & Farnocchia 2019, RNAAS 3, 59 (arXiv:1912.03503): the "
                                         f"asymptotic direction and speed, barycentric ICRF; read {READ}")
                r["checked"] += (f" Exit direction and speed: the paper's; this file's own two-body value from "
                                 f"Horizons is RA {a['out_ra']:.3f}, Dec {a['out_dec']:.3f}, {a['v_inf_kms']:.3f} km/s.")
            else:
                ra, dec, v = a["out_ra"], a["out_dec"], a["v_inf_kms"]
                where = f"at {utc(a['state_jd'], False)}, {a['state_r_au']:.0f} AU out"
                for k in ("vinf", "out_ra", "out_dec"):
                    r["inferred"][k] = N_ASYM.format(where=where)
                r["direction_source"] = f"Computed from JPL Horizons' barycentric state {where} (horizons.py)"
            r.update(vinf=sig(v, 6), out_ra=sig(ra, 7), out_dec=sig(dec, 6))
            r["out_l"], r["out_b"] = lb(ra, dec)
            r["inferred"]["out_l"] = r["inferred"]["out_b"] = N_LB
            encs = facts(c, "future_stellar_encounter")
            if encs:
                best = min(encs, key=lambda f: f["d_enc_pc"])
                r.update(enc_star=best["star"], enc_ly=sig(best["d_enc_pc"] * LY_PER_PC, 4), enc_kyr=best["t_enc_kyr"])
                r["inferred"]["enc_ly"] = N_LY
                notes.append("Future stellar encounters (Bailer-Jones & Farnocchia 2019, Table 1; time from now, "
                             "closest distance, relative speed): " + "; ".join(
                                 f"{f['star']} in {f['t_enc_kyr']:g} kyr at {f['d_enc_pc']:g} pc, {f['v_enc_km_s']:g} km/s"
                                 for f in sorted(encs, key=lambda f: f["t_enc_kyr"])) + ".")
                for f in facts(c, "future_stellar_encounter_note"):
                    notes.append(f["value"] + ".")
            else:
                notes.append("No published future stellar encounter: Bailer-Jones & Farnocchia 2019 leave New "
                             "Horizons out.")
            for f in facts(c, "nasa_stellar_encounter_statement"):
                notes.append("NASA's older statement: " + f["value"] + ".")
            for key, label in (("termination_shock_distance", "termination shock"), ("heliopause_distance", "heliopause")):
                f = fact(c, key)
                if f:
                    notes.append(f"Crossed the {label} on {f.get('date') or val(c, key.replace('distance', 'crossing')) or 'a date not read'} at {f['value']} AU.")
        if name == "Cassini-Huygens":
            notes.append("The trajectory is the orbiter's. Huygens has its own Horizons ephemeris from 25 Dec 2004, "
                         "not on the trajectories tab.")
        if name == "Dawn":
            notes.append("The trajectory stops at the end of the mission; the craft is still in orbit of Ceres.")
        if name == "Ulysses":
            notes.append("After 30 June 2009 the trajectory is a prediction for a craft no longer tracked.")
        if name in ("Pioneer 10", "Pioneer 11"):
            notes.append("After last contact the trajectory is a prediction.")
        if c["unverified"]:
            notes.append("Not confirmed: " + " ".join(c["unverified"]))
        r["notes"] = " ".join(notes)
        r["links"] = links
        out.append(r)
    return out


def interstellar_rows(tracks, craft, sbdb):
    out = []
    for name in ("1I/'Oumuamua", "2I/Borisov", "3I/ATLAS"):
        c, t = craft[name], tracks[name]
        el, epoch, src = elements(sbdb[name])
        a_in, a_out = t["asymptote"]
        r = row(name=name, kind="Interstellar object",
                other="; ".join(f["value"] for f in facts(c, "designation_history")),
                status="leaving the Solar System", depicted="trajectory", views=f"{SOLAR}; {NEARBY}",
                start=val(c, "discovery_date"), start_event="discovery: " + val(c, "discoverer"),
                e=el["e"], q=el["q"], inc=el["i"], node=el["om"], argp=el["w"], tp=el["tp"], a=el["a"], epoch=epoch,
                orbit_source=src, n_track=len(t["samples"]))
        r["inferred"]["n_track"] = N_NTRACK
        pub, pv = fact(c, "incoming_radiant"), fact(c, "v_infinity_nongrav") or fact(c, "v_infinity")
        r.update(in_ra=pub["ra_deg"], in_dec=pub["dec_deg"], vinf=float(re.match(r"[\d.]+", str(pv["value"])).group(0)))
        r["in_l"], r["in_b"] = lb(r["in_ra"], r["in_dec"])
        r["inferred"]["in_l"] = r["inferred"]["in_b"] = N_LB
        where = f"at {utc(a_out['state_jd'], False)}, {a_out['state_r_au']:.0f} AU out"
        r.update(out_ra=sig(a_out["out_ra"], 6), out_dec=sig(a_out["out_dec"], 5))
        r["out_l"], r["out_b"] = lb(a_out["out_ra"], a_out["out_dec"])
        for k in ("out_ra", "out_dec"):
            r["inferred"][k] = N_ASYM.format(where=where)
        r["inferred"]["out_l"] = r["inferred"]["out_b"] = N_LB
        r["direction_source"] = (f"Arrival direction and speed at infinity: {pub['value'].split(' deg;')[0]}; "
                                 f"{pv['value']} ({pub['source_url']}). Departure direction: computed from JPL "
                                 f"Horizons' barycentric state {where} (horizons.py).")
        v_peri = math.sqrt(1.32712440018e11 * (2 / el["q"] - 1 / el["a"]) / 149597870.7)
        r.update(peri_au=el["q"], peri_kms=sig(v_peri, 4), peri_date=utc(el["tp"], False),
                 now_au=sig(t["now"]["r_au"], 5), now_kms=sig(t["now"]["speed_kms"], 5), as_of=AS_OF)
        r["inferred"]["peri_kms"] = ("INFERRED: sqrt(GM_sun x (2/q - 1/a)) from this row's elements, GM_sun = "
                                     "1.32712440018e11 km3/s2: the Sun-centred speed at perihelion.")
        r["inferred"]["peri_date"] = "INFERRED: Perihelion time (JD TDB) written as a UTC calendar date."
        for k in ("now_au", "now_kms"):
            r["inferred"][k] = N_NOW
        ev = []
        f = fact(c, "earth_closest_approach")
        if f:
            ev.append(f"closest to Earth {f.get('date', '')} {f['value']} {f.get('unit', '')}".strip())
        for e in t["encounters"]:
            ev.append(f"{utc(e['jd'], False)} closest to {e['body']}, {e['range_au']:.4f} AU (computed from Horizons)")
        r["events"] = "; ".join(ev) + "." if ev else None
        if t["encounters"]:
            r["inferred"]["events"] = "INFERRED: a minimum of the range to the planet in JPL Horizons' series " \
                                      "(horizons.py), where the cell says computed."
        r["event_source"] = "; ".join(sorted({re.sub(r"^https?://(www\.)?", "", f["source_url"]).split("/")[0]
                                              for f in c["facts"] if f["value"] is not None and f["source_url"]}))
        r["checked"] = (
            f"Elements: {src}; osculating, Sun-centred, ecliptic of J2000. Trajectory: JPL Horizons, {t['start']} to "
            f"{t['stop']}, {t['dense_rows']:,} daily samples thinned to {len(t['samples'])}. This file's own two-body "
            f"arrival asymptote from Horizons' barycentric state {a_in['state_r_au']:.0f} AU out before perihelion: RA "
            f"{a_in['from_ra']:.3f}, Dec {a_in['from_dec']:.3f}, {a_in['v_inf_kms']:.3f} km/s, against the published "
            f"RA {r['in_ra']}, Dec {r['in_dec']}, {r['vinf']} km/s. Read {READ}.")
        notes = [c["summary"]]
        for key, label in (("size", "Size"), ("size_nasa", "NASA"), ("incoming_radiant_constellation", "Arrived from"),
                           ("outgoing_direction", "Leaving"), ("closest_stellar_encounter_past", "Past stellar encounter"),
                           ("age_estimate", "Age")):
            if val(c, key):
                notes.append(f"{label}: {val(c, key)}.")
        if c["unverified"]:
            notes.append("Not confirmed: " + " ".join(c["unverified"]))
        r["notes"] = " ".join(notes)
        r["links"] = [list(x) for x in c["links"]] + [HORIZONS]
        out.append(r)
    return out


def frontier_rows(craft, sbdb):
    out = []
    ts, hp, oc, sgl = (craft[k] for k in ("Termination shock", "Heliopause", "Oort cloud", "Solar gravitational lens"))

    def shell(name, c, radius, low, high, basis, extra="", views=SOLAR, other=None):
        r = row(name=name, kind="Solar System boundary", other=other, status="a region, not an object",
                depicted="shell", views=views, radius_au=radius, radius_low_au=low, radius_high_au=high,
                radius_ly=sig(radius / AU_PER_LY, 4), direction_source=basis,
                checked=f"The pages and papers in Links, read {READ}. " + extra,
                notes=c["summary"] + (" Not confirmed: " + " ".join(c["unverified"]) if c["unverified"] else ""),
                links=[list(x) for x in c["links"]])
        r["inferred"]["radius_ly"] = "INFERRED: Radius (AU) / 63241.077 AU per light year."
        return r

    v1, v2 = fact(ts, "voyager_1_crossing"), fact(ts, "voyager_2_crossing")
    r = shell("Termination shock", ts, float(v1["value"]), float(v2["value"]), float(v1["value"]),
              f"Voyager 1 crossed it on {v1['date']} at {v1['value']} AU (Stone et al. 2005, Science 309, 2017); "
              f"Voyager 2 on {v2['date']} at {v2['value']} AU (Stone et al. 2008, Nature 454, 71)",
              "Radius is Voyager 1's crossing; low and high are the two crossings. The shock is not a sphere and "
              "moves with the solar cycle: two points, in two directions, at two dates.")
    r.update(start=v1["date"], start_event="first crossed, by Voyager 1")
    out.append(r)
    v1, v2 = fact(hp, "voyager_1_crossing"), fact(hp, "voyager_2_crossing")
    r = shell("Heliopause", hp, float(v1["value"]), float(v2["value"]), float(v1["value"]),
              f"Voyager 1 crossed it on {v1['date']} at {v1['value']} AU (Stone et al. 2013, Science 341, 150; "
              f"Gurnett et al. 2013, Science 341, 1489); Voyager 2 on {v2['date']} at {v2['value']} AU (Stone et al. "
              "2019, Nature Astronomy 3, 1013)",
              "Radius is Voyager 1's crossing; low and high are the two crossings. Not a sphere: two points only.")
    r.update(start=v1["date"], start_event="first crossed, by Voyager 1")
    out.append(r)
    basis = "NASA Science, Oort Cloud facts: inner edge between 2,000 and 5,000 AU, outer edge 10,000 to 100,000 AU"
    weak = ("INFERRED, WEAK: the middle of NASA's stated range (Radius low to Radius high). Nothing has observed the "
            "Oort cloud in place; the range is a model's.")
    r = shell("Oort cloud, inner edge", oc, 3500.0, 2000.0, 5000.0, basis, "No Oort cloud object has been seen in place.",
              f"{SOLAR}; {NEARBY}")
    r["inferred"]["radius_au"] = weak
    out.append(r)
    r = shell("Oort cloud, outer edge", oc, 55000.0, 10000.0, 100000.0, basis,
              "No Oort cloud object has been seen in place.", f"{SOLAR}; {NEARBY}")
    r["inferred"]["radius_au"] = weak
    out.append(r)
    f = fact(sgl, "minimum_focal_distance")
    r = shell("Solar gravitational lens focus", sgl, float(f["value"]), None, None,
              "Turyshev & Toth 2017, Phys. Rev. D 96, 024008 (arXiv:1704.06824): the nearest point of the focal line",
              "The focus is a line outward from here in the direction opposite each target, not a shell; the radius "
              "is where it begins.")
    out.append(r)
    for name, kind in (("Sedna", "Distant minor planet"), ("2012 VP113", "Distant minor planet"),
                       ("1P/Halley", "Comet"), ("C/1995 O1 (Hale-Bopp)", "Comet"),
                       ("C/2014 UN271 (Bernardinelli-Bernstein)", "Comet")):
        c = craft[name]
        el, epoch, src = elements(sbdb[name])
        disc = val(c, "discovery") or ""
        date = re.match(r"\d{4}-\d\d-\d\d", disc) or re.match(r"\d{4}-\d\d-\d\d", val(c, "discovery_observation") or "")
        r = row(name=name, kind=kind, other=val(c, "designation"), status="in orbit of the Sun", depicted="orbit",
                views=SOLAR, start=date.group(0) if date else None, start_event="discovery: " + disc,
                e=el["e"], q=el["q"], inc=el["i"], node=el["om"], argp=el["w"], tp=el["tp"], a=el["a"],
                period_yr=sig(el["per"] / 365.25, 7), epoch=epoch, orbit_source=src,
                ad=el["ad"], peri_date=val(c, "perihelion_date").split()[0],
                checked=f"Elements: {src}; osculating, Sun-centred, ecliptic of J2000. Discovery and the rest: the "
                        f"pages in Links, read {READ}.",
                links=[list(x) for x in c["links"]])
        r["inferred"]["period_yr"] = "INFERRED: the database's period in days / 365.25."
        r["inferred"]["peri_date"] = "INFERRED: Perihelion time (JD TDB) written as a calendar date."
        notes = [c["summary"]]
        for key, label in (("size", "Size"), ("paper_orbit", "Its discovery paper's orbit"),
                           ("discovery_paper_orbit", "Its discovery paper's orbit"), ("period_nasa", "NASA's period, yr"),
                           ("next_perihelion", "Next perihelion")):
            if val(c, key):
                notes.append(f"{label}: {val(c, key)}.")
        if name.startswith("C/2014"):
            notes.append("The semi-major axis, aphelion and period are of the osculating Sun-centred orbit at the "
                         "epoch and are not the comet's long-term orbit: its paper gives a previous aphelion of "
                         "40,400 AU.")
        if c["unverified"]:
            notes.append("Not confirmed: " + " ".join(c["unverified"]))
        r["notes"] = " ".join(notes)
        out.append(r)
    return out


def wow_gaia():
    path = R / "wow_gaia.json"
    assert path.exists(), "research/wow_gaia.json: run the Gaia query (see validation.md)"
    return json.loads(path.read_text())


def signal_rows(sig_, workbook):
    out = []
    w, gaia = sig_["Wow! signal"], wow_gaia()
    notes_w = (
        w["summary"] + " Frequency: 1420.4556 MHz +/- 0.005 (Ehman); 1420.3556 (Kraus 1994); 1420.726 +/- 0.005 in the "
        "2025 re-analysis (Mendez et al., Arecibo Wow! II, a preprint), which also moves the two positions to RA "
        "19h25m02s and 19h27m55s +/- 3s at the same declination and raises the flux to over 250 Jy. Duration 72 s, "
        "the time a fixed point on the sky takes to cross the beam; peak 30 times the noise ('6EQUJ5'). Beam 8 "
        "arcmin in RA by 40 in Dec; the declination is known to +/- 20 arcmin and the RA to +/- 10 s of time. The "
        "telescope had two horns and the record does not say which one caught it, so there are two positions and "
        "two rows. The VLA found no source at either to about 20 mJy (Gray & Marvel 2001). The rows keep Ehman's "
        "positions (the owner's ruling, " + RULED + "): the 2025 preprint's differ by about 28 s of time in RA, some "
        "6 arcmin on the sky, inside the 8 arcmin beam.")
    basis = (
        "NOTHING MEASURES THIS DISTANCE. Ehman: 'at such a large distance that there is no perceptible motion "
        "relative to the background stars'. Minimum on this row: the nearest Gaia DR3 star inside this horn's box "
        "({near:.0f} ly, source {src}; {n} stars with a parallax over ten times its error, the farthest about "
        "{far:,.0f} ly). Maximum on this row: 4.9 +/- 1.8 kpc, the kinematic limit of Mendez, Ortiz Ceballos & "
        "Zuluaga 2024 (arXiv:2408.08513) for a hydrogen cloud as the source. RULED BY THE OWNER, " + RULED + ": both "
        "horns are drawn, each from its minimum, labelled minimum, to its maximum, labelled maximum. Other "
        "published figures, not drawn: 544 ly, "
        "the nearest Sun-like star Caballero 2022 (arXiv:2011.06090) sampled in the region; 1,801 ly, his one "
        "Sun-like candidate 2MASS 19281982-2640123 (in the negative horn's field); 0.5 to 1.2 kpc (1,600 to 3,900 "
        "ly), Mendez et al.'s limit for a cloud within the gas layer; 2 kpc, their minimum for a 10 km/s cloud.")
    for horn, ra_s, other in (("positive", val(w, "positive_horn_RA_J2000"), "Big Ear positive horn"),
                              ("negative", val(w, "negative_horn_RA_J2000"), "Big Ear negative horn")):
        ra, dec = sexa(ra_s.split("+/-")[0], val(w, "declination_J2000 (both horns)").split("+/-")[0])
        g = gaia[horn]
        near = LY_PER_PC * 1000 / float(g["nearest"][0]["parallax"])
        far = LY_PER_PC * 1000 / float(g["farthest"][0]["parallax"])
        r = row(name=f"Wow! signal ({horn} horn)", kind="Radio signal, unexplained", other=other + "; 6EQUJ5",
                status="seen once, never again", depicted="direction ray",
                views=f"{SOLAR}; {NEARBY}; {BRIGHT}; {PULSARS}; {GALAXIES}",
                start="1977-08-16 03:16 UTC", start_event="received at the Big Ear radio telescope, Ohio (15 Aug, "
                                                         "23:16 EDT)",
                ra=sig(ra, 7), dec=sig(dec, 6), dir_unc=20, dmin_ly=sig(near, 3), dmax_ly=sig(4900 * LY_PER_PC, 3),
                dist_basis=basis.format(near=near, src=g["nearest"][0]["source_id"], n=g["n_stars_plx10"], far=far),
                direction_source="Ehman, 'The Big Ear Wow! Signal', 30th anniversary report (bigear.org): the J2000 "
                                 f"positions; read {READ}",
                checked=f"Position, time, frequency and intensity: Ehman's report, read {READ}. The distance "
                        f"bounds are not a measurement (Distance basis); the owner ruled on {RULED} that both are "
                        "drawn, and that Ehman's positions are kept with the 2025 revision noted. Gaia DR3 queried "
                        f"{READ} (ESA archive, gaiadr3.gaia_source) over RA +/- {g['half_width_ra_deg']:.3f} deg, "
                        "Dec +/- 0.333 deg about this position.",
                notes=notes_w, links=[list(x) for x in w["links"]])
        r["l"], r["b"] = lb(ra, dec)
        r["inferred"]["l"] = r["inferred"]["b"] = N_LB
        r["inferred"]["dmin_ly"] = ("INFERRED, WEAK: 3261.563777 / parallax (mas) of the Gaia DR3 star of largest "
                                    "parallax in this horn's box (RA +/- 10 s and half the 8 arcmin beam, Dec +/- 20 "
                                    "arcmin), parallax over ten times its error. A floor only if the source is a "
                                    "star or lies beyond the nearest one; nothing says it is.")
        r["inferred"]["dmax_ly"] = ("INFERRED, WEAK: 4.9 kpc x 3261.563777. The limit is Mendez et al. 2024's, from "
                                    "Galactic rotation, and holds only if the source was a hydrogen cloud; its own "
                                    "error is 1.8 kpc.")
        out.append(r)

    b1 = sig_["BLC1"]
    prox = workbook.get("Proxima Cen")
    ra, dec = sexa("14h29m42.95s", "-62d40m46s") if prox is None else prox[:2]
    r = row(name="BLC1", kind="Radio signal, explained as interference", other="Breakthrough Listen Candidate 1",
            status="retracted: interference", depicted="direction ray", views=f"{ALPHA}; {PROXIMA}; {NEARBY}",
            start="2019-04-29 13:17 UTC", start_event="recorded at Parkes while pointed at Proxima Centauri",
            end="2019-04-29 18:19 UTC", end_event="last detection",
            ra=prox and sig(prox[0], 8), dec=prox and sig(prox[1], 7), dist_ly=prox and prox[2],
            dist_basis="The distance of Proxima Centauri, where the telescope pointed: this workbook's own row "
                       "(Known within 100ly, Proxima Cen, which holds the Alpha Centauri system's distance). The signal did not come from there.",
            direction_source="This workbook's Proxima Cen (Known within 100ly). The paper prints the pointing "
                             "as 14h29m42.95s, -61d59m53.84s, a declination 41 arcmin from the star's",
            checked=f"Smith et al. 2021 and Sheikh et al. 2021, read {READ}: 982.002 MHz, drifting at about 0.03 "
                    "Hz/s, seen for some hours in on-source pointings only; found to be an intermodulation product "
                    "of local interference.",
            notes=b1["summary"] + " Duration: 2.5 hours (Smith et al.) or 5.03 hours of persistence (Sheikh et "
                  "al., Table 1). Drift 0.038 Hz/s (Smith) or 0.0326 Hz/s at first (Sheikh).",
            links=[list(x) for x in b1["links"]])
    if prox:
        r["l"], r["b"] = lb(prox[0], prox[1])
        r["inferred"]["l"] = r["inferred"]["b"] = N_LB
    out.append(r)

    am = sig_["Arecibo message"]
    ra, dec = (float(x) for x in val(am, "target_RA_Dec_J2000 (NED)").split(","))
    kpc = float(val(am, "target_distance (Baumgardt globular cluster database: Rsun, Delta_R)").split()[0])
    front = years_since("1974-11-16")
    r = row(name="Arecibo message", kind="Human message", other="aimed at Messier 13 (NGC 6205)",
            status="on its way", depicted="direction ray, with the light front",
            views=f"{NEARBY}; {BRIGHT}; {PULSARS}; {GALAXIES}",
            start="1974-11-16", start_event="transmitted from the Arecibo radio telescope at 2380 MHz",
            ra=sig(ra, 8), dec=sig(dec, 7), dist_ly=sig(kpc * 1000 * LY_PER_PC, 4), front_ly=sig(front, 4),
            dist_basis=f"The distance of its target, M13: {kpc} +/- 0.08 kpc (Baumgardt's globular cluster "
                       "database, after Baumgardt & Vasiliev 2021); the Harris catalogue (2010 edition) has 7.1 kpc",
            direction_source=f"NED's position of Messier 13, read {READ}. The beam's own pointing is not published "
                             "as coordinates",
            checked=f"SETI Institute and Cornell pages, read {READ}: 1,679 bits at 10 bits a second, under three "
                    "minutes. The Icarus paper (26, 462, 1975) could not be opened; only its catalogue record.",
            notes=am["summary"] + " The pages disagree on M13's distance (21,000 and 25,000 light years); the row "
                  "uses a measured one. The cluster will have moved on by the time the beam arrives."
                  + (" Not confirmed: " + " ".join(am["unverified"]) if am["unverified"] else ""),
            links=[list(x) for x in am["links"]])
    r["l"], r["b"] = lb(ra, dec)
    r["inferred"].update({"l": N_LB, "b": N_LB, "dist_ly": "INFERRED: kpc x 3261.563777.", "front_ly": N_FRONT})
    out.append(r)

    rs = sig_["Human radio shell"]
    start = "1946-01-10"
    alt = {"1901-12-12": "Marconi's first transatlantic signal", "1920-11-02": "KDKA's first scheduled broadcast",
           "1936-08-01": "the Berlin Olympics television broadcasts (the year only is sourced)"}
    r = row(name="Human radio shell", kind="Human message", other="radio bubble",
            status="expanding at the speed of light", depicted="shell", views=f"{NEARBY}; {BRIGHT}",
            start=start, start_event="Project Diana: the first radar signal shown to cross the ionosphere",
            front_ly=sig(years_since(start), 4),
            dist_basis="A CHOICE, NOT A MEASUREMENT: the shell's radius is the time since a start date, and which "
                       "date is a ruling. RULED BY THE OWNER, " + RULED + ": 10 Jan 1946, the first transmission known "
                       "to have left the Earth. Other starts, not drawn, and the radius each gives today: "
                       + "; ".join(f"{d[:4]}, {t}: {years_since(d):.1f} ly" for d, t in alt.items())
                       + ". Signals before the late 1930s were at frequencies the ionosphere mostly turns back",
            direction_source="IEEE Milestone, Detection of Radar Signals Reflected from the Moon, 1946 (ethw.org): "
                             f"'resolved doubts about whether Electromagnetic Waves ... could penetrate the Earth's "
                             f"Ionosphere'; read {READ}",
            checked=f"The start dates: the IEEE Milestone pages in Links, read {READ}. Detectability: Sheikh et al. "
                    "2025 (arXiv:2502.02614) and Saide et al. 2023 (arXiv:2304.13779).",
            notes=rs["summary"] + " The shell marks how far the signals have gone, not how far they could be "
                  "heard: by Sheikh et al. 2025, with our own instruments, Earth's mobile-network leakage would be "
                  "detectable to 4 ly, the Deep Space Network to 65 ly and a planetary radar to 12,000 ly, and none "
                  "of those signals has travelled that far yet."
                  + (" Not confirmed: " + " ".join(rs["unverified"]) if rs["unverified"] else ""),
            links=[list(x) for x in rs["links"]])
    r["inferred"]["front_ly"] = N_FRONT
    out.append(r)

    from astropy.coordinates import SkyCoord
    import astropy.units as u
    om = sig_["Oh-My-God particle"]
    c = SkyCoord(85.2 * u.deg, 48.0 * u.deg, frame="fk4", equinox="B1950").icrs
    r = row(name="Oh-My-God particle", kind="Messenger, cosmic ray", other="Fly's Eye event of 15 Oct 1991",
            status="seen once", depicted="direction ray", views=f"{SOLAR}; {GALAXIES}; {BURSTS}",
            start="1991-10-15 07:34 UTC", start_event="air shower recorded by the Fly's Eye detector, Utah",
            ra=sig(c.ra.deg, 5), dec=sig(c.dec.deg, 4), dir_unc=378, dmax_ly=sig(30e6 * LY_PER_PC, 3),
            dist_basis="Bird et al. 1995: a particle of this energy 'could not have propagated freely through the "
                       "cosmic background radiation', so its source 'should lie within a distance of about 30 Mpc'. "
                       "An upper bound from theory; no source was identified, and magnetic fields bend the path, so "
                       "the arrival direction need not point at it",
            direction_source="Bird et al. 1995, ApJ 441, 144 (arXiv:astro-ph/9410067): RA 85.2 +/- 0.5, Dec 48.0 "
                             f"+5.2/-6.3 deg, epoch 1950; read {READ}",
            checked=f"Bird et al. 1995, abstract and full text, read {READ}: 3.2e20 eV (320 +/- 90 EeV, about 51 "
                    "joules). The paper's own galactic coordinates are l = 163.4, b = 9.6.",
            notes=om["summary"] + " Direction uncertainty is the larger declination error (6.3 deg); in RA it is "
                  "0.5 deg." + (" Not confirmed: " + " ".join(om["unverified"]) if om["unverified"] else ""),
            links=[list(x) for x in om["links"]])
    r["l"], r["b"] = lb(c.ra.deg, c.dec.deg)
    r["inferred"].update({"ra": "INFERRED: the paper's epoch-1950 position (FK4) precessed to ICRS with astropy.",
                          "dec": "INFERRED: the paper's epoch-1950 position (FK4) precessed to ICRS with astropy.",
                          "l": N_LB, "b": N_LB,
                          "dmax_ly": "INFERRED: 30 Mpc x 3.261563777 million light years. The bound is the paper's."})
    out.append(r)

    ic = sig_["IceCube-170922A"]
    z = 0.3365
    mly = bursts.comoving_mly(z)
    r = row(name="IceCube-170922A", kind="Messenger, neutrino", other="blazar TXS 0506+056",
            status="seen once; source identified at about 3 sigma", depicted="direction ray, to its source",
            views=BURSTS, start="2017-09-22 20:54 UTC", start_event="detected by IceCube at the South Pole",
            ra=77.43, dec=5.72, dir_unc=57, dist_ly=sig(mly * 1e6, 4),
            dist_basis=f"The blazar TXS 0506+056, 0.1 deg from the neutrino's best direction, at redshift {z} +/- "
                       "0.0010 (Paiano et al. 2018, arXiv:1802.01939): comoving distance in the burst tabs' "
                       f"cosmology ({bursts.H0:g}, {bursts.OM:g}), light-travel time {bursts.lookback_myr(z):,.0f} "
                       "Myr. It is the neutrino's distance only if the blazar is its source",
            direction_source="IceCube et al. 2018, Science 361, eaat1378 (arXiv:1807.08816): RA 77.43 +0.95/-0.65, "
                             f"Dec +5.72 +0.50/-0.30 deg (J2000, 90% containment); read {READ}",
            checked=f"IceCube et al. 2018 and Paiano et al. 2018, read {READ}: a neutrino of about 290 TeV. The "
                    "blazar is at RA 77.358, Dec 5.693 (NED).",
            notes=ic["summary"] + " Direction uncertainty is the largest 90% bound (0.95 deg)."
                  + (" Not confirmed: " + " ".join(ic["unverified"]) if ic["unverified"] else ""),
            links=[list(x) for x in ic["links"]])
    r["l"], r["b"] = lb(77.43, 5.72)
    r["inferred"].update({"l": N_LB, "b": N_LB, "dist_ly":
                          f"INFERRED: comoving distance from z = {z} in a flat universe, H0 {bursts.H0:g}, Omega_m "
                          f"{bursts.OM:g} (data/bursts/research.py), as on the burst tabs. Where the source is now."})
    out.append(r)

    gw = sig_["GW170817"]
    grb = workbook["GRB 170817A"]
    r = row(name="GW170817", kind="Messenger, gravitational wave", other="GRB 170817A; AT 2017gfo; in NGC 4993",
            status="seen once, in gravitational waves and light", depicted="point", views=BURSTS,
            start="2017-08-17 12:41 UTC", start_event="two neutron stars merged; detected by LIGO and Virgo",
            ra=grb[0], dec=grb[1], l=grb[3], b=grb[4], dist_ly=grb[2] * 1e6,
            dmin_ly=sig(26e6 * LY_PER_PC, 3), dmax_ly=sig(48e6 * LY_PER_PC, 3),
            dist_basis="This workbook's row GRB 170817A (100 Nearest GRBs): the same event, 1.7 s later in gamma "
                       "rays, at its host galaxy's distance. Minimum and maximum: the gravitational-wave distance "
                       "alone, 40 +8/-14 Mpc (Abbott et al. 2017, PRL 119, 161101). The host: 41.0 +/- 3.1 Mpc "
                       "(Hjorth et al. 2017), 40.7 Mpc (Cantiello et al. 2018)",
            direction_source="This workbook's row GRB 170817A (100 Nearest GRBs), the optical counterpart's position",
            checked=f"Abbott et al. 2017 (both papers), Hjorth et al. 2017, Cantiello et al. 2018, read {READ}. The "
                    "position and distance are the GRB tab's, so the two rows cannot disagree.",
            notes=gw["summary"] + (" Not confirmed: " + " ".join(gw["unverified"]) if gw["unverified"] else ""),
            links=[list(x) for x in gw["links"]])
    r["inferred"].update({"dmin_ly": "INFERRED: (40 - 14) Mpc x 3.261563777 million light years.",
                          "dmax_ly": "INFERRED: (40 + 8) Mpc x 3.261563777 million light years."})
    out.append(r)

    sn = sig_["SN 1987A"]
    ra, dec = (float(x) for x in val(sn, "position_J2000 (NED)").split(","))
    r = row(name="SN 1987A", kind="Messenger, neutrinos and light", other="in the Large Magellanic Cloud",
            status="seen once; its remnant is still watched", depicted="point", views=f"{PULSARS}; {GALAXIES}",
            start="1987-02-23 07:35 UTC", start_event="neutrino burst at Kamiokande-II, IMB and Baksan, hours "
                                                     "before the light",
            ra=sig(ra, 8), dec=sig(dec, 8), dist_ly=sig(51.4e3 * LY_PER_PC, 4),
            dmin_ly=sig(50.2e3 * LY_PER_PC, 4), dmax_ly=sig(52.6e3 * LY_PER_PC, 4),
            dist_basis="Panagia 2005: 51.4 +/- 1.2 kpc, from the light echo of the supernova's own ring. The Large "
                       "Magellanic Cloud itself is on 100 Nearest Galaxies at 161.7 kly (Pietrzynski et al. 2019, "
                       "49.59 kpc)",
            direction_source=f"NED's position of SN 1987A, read {READ}",
            checked=f"Hirata et al. 1987 (11 events), Bionta et al. 1987 (8), Alekseev et al. 1988 (5), IAU Circular "
                    f"4316, read {READ} as catalogue records and abstracts.",
            notes=sn["summary"] + (" Not confirmed: " + " ".join(sn["unverified"]) if sn["unverified"] else ""),
            links=[list(x) for x in sn["links"]])
    r["l"], r["b"] = lb(ra, dec)
    r["inferred"].update({"l": N_LB, "b": N_LB, "dist_ly": "INFERRED: 51.4 kpc x 3261.563777.",
                          "dmin_ly": "INFERRED: (51.4 - 1.2) kpc x 3261.563777.",
                          "dmax_ly": "INFERRED: (51.4 + 1.2) kpc x 3261.563777."})
    out.append(r)
    return out


def from_workbook():
    """Rows other tabs already hold, so a special object that is one of them cannot disagree with it."""
    from hybrasil.data import snapshot
    wb = snapshot.load_snapshot_workbook()
    out = {"title": wb["title"]}

    def find(tab, name, cols):
        rows = wb["tabs"][tab]
        h = [str(x) for x in rows[0]]
        for r in rows[1:]:
            if str(r[0]).strip() == name:
                return [r[h.index(c)] for c in cols]
        return None
    out["GRB 170817A"] = find("100 Nearest GRBs", "GRB 170817A",
                              ["RA (deg, ICRS)", "Dec (deg, ICRS)", "Distance (Mly)", "Galactic longitude l (deg)",
                               "Galactic latitude b (deg)"])
    out["Proxima Cen"] = find("Known within 100ly", "Proxima Cen",
                              ["RA (deg, ICRS)", "Dec (deg, ICRS)", "Distance (ly)"])
    return out


def trajectory_rows(tracks, order):
    out = []
    for name in order:
        t = tracks.get(name)
        if not t:
            continue
        src = f"JPL Horizons {t['command']}, read {READ}"
        for n, s in enumerate(t["samples"], 1):
            out.append({"sample": f"{name} {n:04d}", "name": name, "date": H.jd_date(s[0], True), "jd": round(s[0], 6),
                        "x": round(s[1], 7), "y": round(s[2], 7), "z": round(s[3], 7),
                        "vx": round(s[4], 9), "vy": round(s[5], 9), "vz": round(s[6], 9),
                        "event": s[7] or None, "source": src})
    return out


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    tracks = json.loads((R / "tracks.json").read_text())
    craft = json.loads((R / "craft.json").read_text(encoding="utf-8"))
    signals = json.loads((R / "signals.json").read_text(encoding="utf-8"))
    sbdb = fetch_sbdb()
    wb = from_workbook()
    print("workbook:", wb["title"], "| Proxima Cen:", wb.get("Proxima Cen"), "| GRB 170817A:", wb.get("GRB 170817A"))
    objects = (craft_rows(tracks, craft) + interstellar_rows(tracks, craft, sbdb) + frontier_rows(craft, sbdb)
               + signal_rows(signals, wb))
    names = [o["name"] for o in objects]
    assert len(set(names)) == len(names)
    traj = trajectory_rows(tracks, names)
    kinds = {}
    for o in objects:
        kinds[o["kind"]] = kinds.get(o["kind"], 0) + 1
    lst = {"read": READ, "ruled": RULED, "as_of": AS_OF, "snapshot": wb["title"], "objects": objects, "trajectories": traj,
           "report": {"objects": len(objects), "kinds": kinds, "trajectory_rows": len(traj),
                      "with_trajectory": sum(1 for o in objects if o["n_track"]),
                      "tol": H.TOL, "dense": sum(t["dense_rows"] for t in tracks.values()),
                      "encounters": sum(len(t["encounters"]) for t in tracks.values())}}
    cols = list(traj[0])
    body = dict(lst, trajectories="@@")
    body["trajectory_columns"] = cols
    rows = ("," + chr(10)).join("  " + json.dumps([s[c] for c in cols], ensure_ascii=False) for s in traj)
    text = json.dumps(body, indent=1, ensure_ascii=False).replace('"@@"', "[" + chr(10) + rows + chr(10) + " ]")
    (HERE / "list.json").write_text(text, encoding="utf-8")
    print(json.dumps(lst["report"], indent=1))
    for o in objects:
        print(f"{o['name']:42} {o['kind']:38} {o['views']}")


if __name__ == "__main__":
    main()
