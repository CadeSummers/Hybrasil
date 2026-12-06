# SPDX-FileCopyrightText: 2026 Cade Summers
# SPDX-License-Identifier: AGPL-3.0-or-later
"""Write the pulsar and magnetar tabs from list.json (`research.py` makes it).

    python data/nearest_pulsars_and_magnetars/build.py                what it would do; touches nothing
    python data/nearest_pulsars_and_magnetars/build.py write          add the tabs, mark them, record them, rename
    python data/nearest_pulsars_and_magnetars/build.py revise         what a rewrite in place would change
    python data/nearest_pulsars_and_magnetars/build.py revise write   rewrite the tabs in place, and record it

The pattern, and the helpers, are `data/bursts/build.py`'s: the tabs are new, so every cell is
expected blank before it is written and a tab of either name already there aborts the run;
orange boxes and notes are keyed by the row's name, re-read from column A.

`revise` is `data/bursts/revise.py`'s pattern: plan.json is the tabs as last written, each live
tab must still equal it cell for cell before anything is touched, and then the tab is rewritten
whole, its marks put back by name. 6 Dec 2026: the proper-motion columns, and an assumed distance
for the seven magnetars with none (`research.py`, `ASSUMED`).
"""
from __future__ import annotations

import datetime
import importlib.util
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))


def _module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


bursts = _module("bursts_build", ROOT / "data" / "bursts" / "build.py")
gal, kin = bursts.gal, bursts.kin
letter, q, sheets, now = kin.letter, kin.q, kin.sheets, kin.now
b, links_cell, sig = bursts.b, bursts.links_cell, bursts.sig

LIST, PLAN, LOG = HERE / "list.json", HERE / "plan.json", HERE / "write_log.json"
PULSAR_TAB, MAGNETAR_TAB = "100 Nearest Pulsars", "Magnetars"
SP, LG, SYS, AFTER = "Sources & Provenance", "Legend & Notes", "Systems within 100 ly", "Nearest Black Hole Candidates"
GREY_RULE = "FFBFBFBF"
DATE = datetime.date.today().strftime("%d %b %Y").lstrip("0").upper()
POSITION = ["Galactic longitude l (deg)", "Galactic latitude b (deg)", "RA (deg, ICRS)", "Dec (deg, ICRS)"]
XYZ = ["X (ly, toward galactic centre)", "Y (ly, toward l = 90)", "Z (ly, toward north galactic pole)"]
SPIN = ["Surface dipole field (G)", "Characteristic age (yr)", "Spin-down power (erg/s)"]
VELOCITY = ["Sky-plane velocity X (km/s, toward galactic centre)", "Sky-plane velocity Y (km/s, toward l = 90)",
            "Sky-plane velocity Z (km/s, toward north galactic pole)"]
MOTION = ["Proper motion RA (mas/yr)", "Proper motion RA error (mas/yr)", "Proper motion Dec (mas/yr)",
          "Proper motion Dec error (mas/yr)", "Transverse speed (km/s)", *VELOCITY, "Proper motion source"]
TAIL = ["Checked", "Notes", "Position source", "Distance source", "Timing source", "Links"]
PULSAR_HEADERS = ["Pulsar", "Distance rank", "Other name", "Class", "Distance confidence", "Distance (ly)",
                  "Distance (kpc)", "Distance basis", "Parallax (mas)", "Parallax error (mas)",
                  "DM distance, YMW16 (kpc)", "DM distance, NE2001 (kpc)", "Dispersion measure (pc/cm3)", *POSITION,
                  *XYZ, "Period (s)", "Period derivative (s/s)", *SPIN, "Binary", "Associations",
                  "Owner's file rank", *MOTION, *TAIL]
MAGNETAR_HEADERS = ["Magnetar", "Distance rank", "Status", "Distance standing", "Distance (ly)", "Distance (kpc)", "Distance low (kpc)",
                    "Distance high (kpc)", "Distance basis", *POSITION, *XYZ, "Period (s)", "Period derivative (s/s)",
                    "Derivative limit", *SPIN, "Association", "Owner's file order", *MOTION, *TAIL]
WIDE = {"Pulsar": 140, "Magnetar": 190, "Other name": 120, "Class": 160, "Status": 150, "Distance basis": 240,
        "Binary": 240, "Associations": 260, "Association": 180, "Checked": 420, "Notes": 420, "Position source": 300,
        "Distance source": 380, "Timing source": 300, "Links": 420, "Proper motion source": 300,
        "Distance standing": 130, **{h: 150 for h in VELOCITY}}
N_RANK = "INFERRED: this row's place by Distance among the rows of this tab that have one; equal distances by name."
N_LY = "INFERRED: Distance (kpc) x 3261.563777 light years per kiloparsec."
N_LB = "INFERRED: RA and Dec through the ICRS-to-galactic rotation."
N_XYZ = "INFERRED: Distance (ly) x the unit vector toward (l, b). X points at the galactic centre, Y at l = 90 deg, " \
        "Z at the north galactic pole; the Sun is the origin."
N_PX = "INFERRED: 1 / Parallax (mas), in kpc, as the ATNF catalogue does for a parallax over 3 sigma. No prior and " \
       "no Lutz-Kelker correction."
N_ECL = "INFERRED: the ATNF catalogue gives this pulsar in ecliptic coordinates only; turned to RA and Dec by the " \
        "J2000 obliquity, 84381.406 arcsec."
N_MSP = "INFERRED: 'millisecond pulsar' is this tab's label for a period under 0.03 s. The catalogue has no such type."
N_B = "INFERRED: 3.2e19 x sqrt(P x Pdot) gauss, the equatorial dipole field of a 10 km, 1e45 g cm2 star. A proxy, " \
      "not a measured field."
N_AGE = "INFERRED: P / (2 Pdot), in years of 365.25 days. Assumes dipole braking and a fast birth spin; not a true age."
N_EDOT = "INFERRED: 4 pi^2 x 1e45 g cm2 x Pdot / P^3."
N_OBSERVED = " From the observed derivative: the star's motion across the sky (the Shklovskii effect) is not taken " \
             "out, which matters for a nearby millisecond pulsar."
N_LIMIT = " The derivative is an upper limit, so the field and power are upper limits and the age a lower limit."
N_RANGE = "INFERRED: Distance (kpc) less, or plus, the published error."
N_SUN = " Relative to the Sun: the Sun's own motion and the Galaxy's rotation are not taken out, and no pulsar " \
        "here has a measured speed along the line of sight, so this is not a space velocity."
N_VT = "4.740470 x sqrt(PM RA^2 + PM Dec^2) (mas/yr) x Distance (kpc), in km/s: the speed across the line of sight." + N_SUN
N_VXYZ = "4.740470 x Distance (kpc) x (PM RA x the unit vector toward increasing RA + PM Dec x the unit vector " \
         "toward increasing Dec), turned to galactic axes. It has no part along the line of sight." + N_SUN
N_PM_ECL = "INFERRED: ATNF gives this pulsar's proper motion in ecliptic coordinates only (PMELONG, PMELAT); turned " \
           "to the RA and Dec directions through the J2000 obliquity, 84381.406 arcsec, the two errors carried as " \
           "independent."
W_MODEL = "INFERRED, WEAK: the distance is a dispersion-measure model value, which can be wrong by a factor of " \
          "several nearby, and this scales with it. "
W_ASSUMED = "INFERRED, WEAK: from an ASSUMED distance that nothing measures (Distance (kpc)). "


def motion_cells(r):
    return [b(r[k]) for k in ("pmra", "pmra_err", "pmdec", "pmdec_err", "vt", "vx", "vy", "vz")] + [r["pm_source"]]


def motion_notes(inferred, k, r, weak):
    if r["pm_ecliptic"]:
        for h in MOTION[:4]:
            inferred[k + h] = N_PM_ECL
    if r["vt"] is not None:
        inferred[k + "Transverse speed (km/s)"] = (weak or "INFERRED: ") + N_VT
        for h in VELOCITY:
            inferred[k + h] = (weak or "INFERRED: ") + N_VXYZ


def spin_notes(inferred, k, r, extra):
    for h, key, note in zip(SPIN, ("b_dipole", "age", "edot"), (N_B, N_AGE, N_EDOT)):
        if r[key] is not None:
            inferred[k + h] = note + extra


def tabs(lst):
    out = []
    rows, inferred = [], {}
    for r in lst["pulsars"]:
        g = gal_xyz(r)
        rows.append([r["name"], r["rank"], r["other"], r["cls"], r["confidence"], r["ly"], r["kpc"], r["basis"],
                     b(r["px"]), b(r["px_err"]), b(r["dm_kpc"]), b(r["ne2001_kpc"]), b(r["dm"]), r["l"], r["b"],
                     r["ra"], r["dec"], *g, b(r["period"]), b(r["pdot"]), b(r["b_dipole"]), b(r["age"]), b(r["edot"]),
                     r["binary"], r["assoc"], b(r["owner_rank"]), *motion_cells(r), r["checked"], r["notes"], r["position_source"],
                     r["distance_source"], r["timing_source"], links_cell(r["links"])])
        k = r["name"] + "|"
        inferred[k + "Distance rank"] = N_RANK
        inferred[k + "Distance (ly)"] = N_LY
        for h in POSITION[:2]:
            inferred[k + h] = N_LB
        for h in XYZ:
            inferred[k + h] = N_XYZ
        if r["basis"] == "parallax":
            inferred[k + "Distance (kpc)"] = N_PX
        if "ecliptic" in r["notes"]:
            for h in POSITION[2:]:
                inferred[k + h] = N_ECL
        if r["cls"] == "millisecond pulsar":
            inferred[k + "Class"] = N_MSP
        spin_notes(inferred, k, r, N_OBSERVED)
        motion_notes(inferred, k, r, W_MODEL if r["confidence"] == "model" else "")
    out.append(dict(tab=PULSAR_TAB, headers=PULSAR_HEADERS, rows=rows, inferred=inferred))
    rows, inferred = [], {}
    for r in lst["magnetars"]:
        g = gal_xyz(r) if r["ly"] is not None else ["", "", ""]
        assumed = r["standing"] == "assumed"
        rows.append([r["name"], b(r["rank"]), r["status"], r["standing"], b(r["ly"]), b(r["kpc"]), b(r["kpc_low"]), b(r["kpc_high"]),
                     r["basis"], r["l"], r["b"], r["ra"], r["dec"], *g, b(r["period"]), b(r["pdot"]),
                     r["pdot_is_limit"], b(r["b_dipole"]), b(r["age"]), b(r["edot"]), r["assoc"], b(r["owner_order"]),
                     *motion_cells(r), r["checked"], r["notes"], r["position_source"], r["distance_source"], r["timing_source"],
                     links_cell(r["links"])])
        k = r["name"] + "|"
        for h in POSITION[:2]:
            inferred[k + h] = N_LB
        if assumed:
            inferred[k + "Distance (kpc)"] = r["assumed_note"]
            inferred[k + "Distance (ly)"] = W_ASSUMED + N_LY[10:]
            for h in XYZ:
                inferred[k + h] = W_ASSUMED + N_XYZ[10:]
        elif r["ly"] is not None:
            inferred[k + "Distance rank"] = N_RANK
            inferred[k + "Distance (ly)"] = N_LY
            for h in XYZ:
                inferred[k + h] = N_XYZ
        for h, key in (("Distance low (kpc)", "kpc_low"), ("Distance high (kpc)", "kpc_high")):
            if r[key] is not None:
                inferred[k + h] = N_RANGE
        spin_notes(inferred, k, r, N_LIMIT if r["pdot_is_limit"] else "")
        motion_notes(inferred, k, r, W_ASSUMED if assumed else "")
    out.append(dict(tab=MAGNETAR_TAB, headers=MAGNETAR_HEADERS, rows=rows, inferred=inferred))
    for t in out:
        assert all(len(r) == len(t["headers"]) for r in t["rows"]), t["tab"]
        assert len({r[0] for r in t["rows"]}) == len(t["rows"]), t["tab"]
    return out


def gal_xyz(r):
    return bursts.xyz(r["l"], r["b"], r["ly"])


def sp_column_rows(lst):
    p, m, read = lst["report"]["pulsars"], lst["report"]["magnetars"], lst["read"].upper()
    return [
        [f"{PULSAR_TAB}: the list, Distance (kpc), Distance basis, Parallax, the two DM distances, Dispersion "
         "measure, RA, Dec, Period, Period derivative, Binary, Associations, the source columns, Proper motion RA "
         "and Dec with their errors, Proper motion source",
         f"The ATNF Pulsar Catalogue, version {p['atnf_version']} (Manchester et al. 2005, AJ 129, 1993; "
         "www.atnf.csiro.au/research/pulsar/psrcat), its own database file psrcat.db, read " + read + ": "
         f"{p['atnf_pulsars']} pulsars. The tab is every pulsar as near as the hundredth by the catalogue's "
         "best-estimate distance, which is its association or HI distance (DIST_A) where it has one, else 1/parallax "
         "where the parallax is over 3 sigma, else the YMW16 dispersion-measure distance (held inside association "
         f"limits where the catalogue has them). Left out: the catalogue's {p['provisional_excluded']} provisional "
         "entries (names ending _P) and the thermal X-ray neutron stars J1856-3754 and J0720-3125, as the owner's "
         f"file does. The owner's file (data/nearest_pulsars_and_magnetars/pulsars_catalogued_partial.json, "
         f"{p['owner_rows']} rows transcribed from spacecatalog.org) was checked against it: {p['kept']} rows kept, "
         f"{len(p['changed'])} with the distance changed, 1 dropped (PSR J1930+2441, which the secondary catalogue "
         f"puts at 203.8 ly and ATNF at 3.265 kpc), {len(p['added'])} added. Each row's Checked cell says which.",
         f"High for the {p['measured']} rows whose Distance confidence is 'measured'. LOW for the "
         f"{p['rows'] - p['measured']} 'model' rows: a dispersion-measure distance depends on a model of the "
         "Galaxy's electrons that is poor nearby, and the two models on the tab (YMW16, NE2001) differ by a factor "
         "of two to ten for these rows. The ranking among 'model' rows is the model's, not a measurement. A period "
         "derivative is the observed one. Proper motions (added 6 Dec 2026): ATNF's PMRA and PMDEC, the RA part "
         f"being mu_alpha x cos Dec, for {p['with_pm']} rows; {p['pm_ecliptic']} of them ATNF gives in ecliptic "
         "coordinates only and are turned to RA and Dec (orange)",
         "data/nearest_pulsars_and_magnetars/research.py rebuilds list.json from research/psrcat_tar/psrcat.db; "
         "atnf.py reproduces the catalogue's distance rule"],
        [f"{PULSAR_TAB}, {MAGNETAR_TAB}: Distance rank, Distance (ly), Galactic l and b, X Y Z, Surface dipole "
         f"field, Characteristic age, Spin-down power. {PULSAR_TAB}: Distance (kpc) where the basis is 'parallax', "
         f"RA and Dec of a pulsar given in ecliptic coordinates, Class where 'millisecond pulsar'. {MAGNETAR_TAB}: "
         "Distance low and high. Both, added 6 Dec 2026: Transverse speed, Sky-plane velocity X Y Z; a proper "
         "motion given in ecliptic coordinates only",
         "INFERRED (orange). Light years: kpc x 3261.563777. l, b: RA and Dec through the ICRS-to-galactic rotation. "
         "X, Y, Z: distance x the unit vector toward (l, b), Sun at the origin. Field: 3.2e19 x sqrt(P x Pdot) G. "
         "Age: P / (2 Pdot). Power: 4 pi^2 x 1e45 g cm2 x Pdot / P^3. Parallax distance: 1 / parallax. 'millisecond "
         "pulsar': a period under 0.03 s. The functions are data/nearest_pulsars_and_magnetars/calculations.py, "
         "which reproduce all 1,634 derived values in the owner's files to a part in a million. Transverse speed: "
         "4.740470 x total proper motion (mas/yr) x Distance (kpc), km/s. Sky-plane velocity: the same motion as a "
         "vector on galactic axes (calculations.transverse). An ecliptic proper motion: turned through the J2000 "
         "obliquity at the pulsar's position (atnf.proper_motion), errors carried as independent.",
         "The arithmetic is exact; the spin quantities are conventional dipole proxies (a 10 km star of 1e45 g cm2, "
         "braking by a dipole alone), not measurements, and a magnetar's derivative changes with its outbursts. "
         "Valid for a positive derivative only; an upper limit on the derivative makes the field and power upper "
         "limits and the age a lower limit (Derivative limit). 1E 161348-5055's 6.67 h modulation has none. The speeds are relative "
         "to the Sun, across the line of sight only (no radial velocity is measured for any row), and scale with "
         "the distance: WEAK where that is a dispersion-measure model's, as each such cell's note says. Scatter: "
         "the proper motion's own error and the distance's, a factor of several for a model distance. Valid for "
         "any row with a proper motion and a distance",
         "Recompute from the row's Distance (kpc), RA, Dec, Period and Period derivative"],
        [f"{MAGNETAR_TAB}: the list, Status, Distance (kpc), Distance basis, RA, Dec, Period, Period derivative, "
         "Association, the source columns, Distance standing, the proper-motion columns",
         "The McGill Online Magnetar Catalog (Olausen & Kaspi 2014, ApJS 212, 6; "
         "www.physics.mcgill.ca/~pulsar/magnetar/main.html, its table TabO1.csv, last modified 17 Nov 2020), read "
         + read + ": all " + str(m["mcgill_rows"]) + " of its rows, through the owner's files "
         "(data/nearest_pulsars_and_magnetars/magnetars_confirmed.json, magnetar_like_pulsars.json, "
         "magnetars_candidates.json), which agree with it in every distance, period and derivative but the three "
         "distances the owner updated: XTE J1810-197 (Ding et al. 2020, arXiv:2008.06438), Swift J1818.0-1607 (Ding "
         "et al. 2024, arXiv:2406.04674) and SGR 1935+2154 (Zhou et al. 2020, arXiv:2005.03517), each abstract read "
         "that day. Four rows are not McGill's: 1E 161348-5055, SGR J1830-0645 and Swift J1555.2-5402 (the owner's "
         "file and the source it names; positions from SIMBAD) and PSR J1119-6127 (ATNF). Status is the owner's "
         "file's: Confirmed, Magnetar-like pulsar (a rotation-powered pulsar that has burst like a magnetar), "
         "Candidate, Disputed candidate.",
         "High for positions and timing. Medium for distances: most rest on an association with a supernova remnant "
         "or cluster and McGill's own are as of 2020; 'Approximate' marks a distance McGill flags with a tilde. LOW "
         "for 1E 161348-5055's distance and the timing of SGR J1830-0645 and Swift J1555.2-5402's derivative: the "
         "owner's file's values, their sources not opened or not showing them (Checked, Timing source). Seven rows "
         "have no published distance and no rank: since 6 Dec 2026 each holds an ASSUMED distance (Distance "
         "standing 'assumed', orange, the cell's note starting WEAK), which is an assumption and not a datum. "
         "Proper motions are ATNF's, for the " + str(m["with_pm"]) + " magnetars it has one for",
         "data/nearest_pulsars_and_magnetars/research.py; research/mcgill_TabO1.csv; the row's Links"],
    ]


def sp_lines(plans, lst, n_orange):
    p, m = lst["report"]["pulsars"], lst["report"]["magnetars"]
    return [
        "",
        f"PULSAR AND MAGNETAR TABS ADDED, {DATE} (data/nearest_pulsars_and_magnetars/, log write_log.json).",
        "Why: a model of the nearest pulsars and of the magnetars, relative to the Solar System. "
        + "; ".join(f"{t['tab']}: {len(t['rows'])} rows in {len(t['headers'])} columns" for t in plans) + ".",
        "The lists are the owner's research files of 5 Dec 2026, checked against the ATNF Pulsar Catalogue 2.9.0 and "
        "the McGill Online Magnetar Catalog (validation.md). Distances are from the Sun, in light years and kpc.",
        f"Pulsars: {p['kept']} of the owner's {p['owner_rows']} rows kept, {len(p['changed'])} distances changed to "
        f"the catalogue's best estimate, 1 dropped, {len(p['added'])} added from the catalogue; {p['measured']} of "
        f"{p['rows']} distances are measured and the rest are dispersion-measure model values.",
        f"Magnetars: {m['rows']} rows, " + ", ".join(f"{n} {s}" for s, n in m["by_status"].items()) + f"; "
        f"{m['with_distance']} have a distance. Not on the tab: the seven proposed sources of arXiv:2609.26897 "
        "(no distance and no identified star), the owner's 72 pulsar candidates (no distance) and the six "
        "extragalactic flare events (events, four of them already on Magnetar Giant Flares).",
        f"Orange (inferred) cells: {n_orange}. Each cell's note gives the method. No Wikipedia-derived cell.",
    ]


def revision_lines(log, lst):
    p, m = lst["report"]["pulsars"], lst["report"]["magnetars"]
    med = m["assumed_median"]
    rows = {r["name"]: r for r in lst["magnetars"]}
    return [
        "",
        f"PULSAR AND MAGNETAR TABS REVISED, {DATE} (data/nearest_pulsars_and_magnetars/build.py revise, log "
        "write_log.json): proper motions on both tabs, and an assumed distance for the seven magnetars with none.",
        "Why: the Nearest Pulsars and Magnetars view draws an arrow for each star's motion across the sky, and, "
        "behind a switch that is off to begin with, the magnetars that have no published distance.",
        f"PROPER MOTION. New columns on both tabs: Proper motion RA and Dec (mas/yr) with their errors, Proper "
        f"motion source, Transverse speed (km/s), Sky-plane velocity X, Y, Z (km/s). Source: the ATNF Pulsar "
        f"Catalogue 2.9.0 (PMRA, PMDEC; the database file read 5 Dec 2026), for {p['with_pm']} of the "
        f"{p['rows']} pulsars and {m['with_pm']} of the {m['rows']} magnetars (" + ", ".join(
            f"{r['name']} as {r['atnf_name']}" for r in lst["magnetars"] if r["pmra"] is not None) + "; a magnetar "
        "is matched to its ATNF entry by position, within 6 arcsec). The McGill table has no proper motions. "
        "Proper motion RA is in the RA direction, mu_alpha x cos Dec. Confidence: high that each is ATNF's value; "
        "ATNF's own reference is in Proper motion source.",
        f"INFERRED (orange), {p['pm_ecliptic']} pulsars' proper motions: ATNF gives them in ecliptic coordinates "
        "only (PMELONG, PMELAT), turned to the RA and Dec directions through the J2000 obliquity (84381.406 arcsec) "
        "at the pulsar's position, the two errors carried as independent (atnf.proper_motion). Checked on PSR "
        "J0437-4715, which ATNF gives both ways: the turned values agree with its PMRA and PMDEC to 0.06 mas/yr, "
        "the two being different papers' fits. Valid for any position off the ecliptic poles.",
        "INFERRED (orange), Transverse speed and Sky-plane velocity X Y Z, every row with a proper motion and a "
        "distance: 4.740470 km/s x proper motion (mas/yr) x Distance (kpc), the vector turned to galactic axes "
        "(calculations.transverse). Relative to the Sun: the Sun's own motion and Galactic rotation are not taken "
        "out. Across the line of sight only: no row has a measured radial velocity, so none of these is a space "
        "velocity. Scatter: the proper motion's error and the distance's; for a row whose Distance confidence is "
        "'model' the distance, and so the speed, can be wrong by a factor of several, and those cells' notes "
        "start WEAK. Valid range: any row with both inputs.",
        "ASSUMED DISTANCES, Magnetars tab (the owner's rule, 6 Dec 2026). New column Distance standing: "
        "'published' or 'assumed'. The seven rows with no published distance now hold, in Distance (kpc), the "
        "distance a paper on that source assumes (the most recent that states one), or, where no paper states "
        f"any, {med['kpc']:g} kpc: the median of the {med['n']} Confirmed Milky Way magnetars on the tab with a "
        f"published distance (range {med['low']:g} to {med['high']:g} kpc, half between {med['q1']:.3g} and "
        f"{med['q3']:.3g}; the two Magellanic Cloud magnetars left out). Orange, each cell's note starting WEAK. "
        "Distance (ly), X, Y, Z and Distance basis follow. An assumed row has NO Distance rank, and the ranks of "
        "the 28 published rows are unchanged.",
        *(f"{n}: {rows[n]['kpc']:g} kpc. {rows[n]['distance_source']}" for n in m["assumed"]),
        "Confidence in the assumed distances: NONE as distances. Method scatter: a paper's assumed value is "
        "typically a round 10 kpc chosen for convenience; the median's scatter is the range above. Valid only as "
        "a place to draw a marker along a known direction. Each paper was opened on " + DATE.title() + " and its "
        "full text searched for every distance; the quoted sentences are its own. SGR 0755-2933's 3.5 kpc is the "
        "distance of a Be star in the burst's error circle that its own paper says is likely not the burst's "
        "source.",
        "No other cell of either tab changed. Orange (inferred) cells after the revision: "
        + "; ".join(f"{t}: {v['orange']}" for t, v in log["tabs"].items()) + ". No Wikipedia-derived cell.",
    ]


LEGEND_REVISED = (
    f"PULSARS AND MAGNETARS, PROPER MOTION AND ASSUMED DISTANCES ({DATE}): on '{PULSAR_TAB}' and '{MAGNETAR_TAB}', "
    "Proper motion RA and Dec are in mas a year (the RA part times cos Dec), from the ATNF catalogue. Transverse "
    "speed and Sky-plane velocity are computed from them and the row's distance: relative to the Sun and across "
    "the line of sight only, not space velocities. On 'Magnetars', Distance standing is 'published' or 'assumed'. "
    "An assumed distance is one a paper adopted for convenience, or the median of the Milky Way's other "
    "magnetars: nothing measures it, the row has no rank, and the view draws it only behind a switch. Sources on "
    f"Sources & Provenance under 'PULSAR AND MAGNETAR TABS REVISED, {DATE}'.")


def same(x, y):
    return x == y or (isinstance(x, (int, float)) and isinstance(y, (int, float))
                      and abs(x - y) <= 1e-9 * max(1.0, abs(y)))


def changes(old, new):
    """What differs between two plans of one tab, for the log and the dry run."""
    was, now_ = {r[0] for r in old["rows"]}, {r[0] for r in new["rows"]}
    ho, hn = old["headers"], new["headers"]
    kept = [h for h in hn if h in ho]
    before = {r[0]: r for r in old["rows"]}
    cells = sum(1 for r in new["rows"] if r[0] in before for h in kept
                if not same(r[hn.index(h)], before[r[0]][ho.index(h)]))
    return {"rows_added": sorted(now_ - was), "rows_removed": sorted(was - now_),
            "columns_added": [h for h in hn if h not in ho], "columns_removed": [h for h in ho if h not in hn],
            "cells_changed_in_kept_columns": cells}


def revise(plans, lst, write):
    """Rewrite both tabs where they stand. Nothing is touched unless each still equals plan.json."""
    old = {p["tab"]: p for p in json.loads(PLAN.read_text(encoding="utf-8"))}
    new = {p["tab"]: p for p in plans}
    assert list(old) == list(new)
    for tab in new:
        print(tab, json.dumps(changes(old[tab], new[tab]), ensure_ascii=False))
        assert {r[0] for r in new[tab]["rows"]} == {r[0] for r in old[tab]["rows"]}, "a revision keeps the rows"
        assert not changes(old[tab], new[tab])["columns_removed"], "a revision never narrows a tab"
    if not write:
        return
    gs, sid, api = sheets()
    meta = {s["properties"]["title"]: s["properties"] for s in
            api.get(spreadsheetId=sid, fields="sheets.properties").execute()["sheets"]}
    source = meta[SYS]
    grey = {"style": "SOLID", "color": gs._hex_to_color(GREY_RULE)}
    for tab, o in old.items():                     # every tab against its plan before any is touched
        nrows, ncols = len(o["rows"]) + 1, len(o["headers"])
        live = api.values().get(spreadsheetId=sid, range=f"{q(tab)}!A1:{letter(ncols - 1)}{nrows}",
                                valueRenderOption="UNFORMATTED_VALUE").execute()["values"]
        assert len(live) == nrows, f"{tab}: {len(live)} rows live, {nrows} planned"
        for i, (got, want) in enumerate(zip(live, [o["headers"]] + o["rows"])):
            got = list(got) + [""] * (ncols - len(got))
            for j, (x, y) in enumerate(zip(got, want)):
                assert same(x, y), f"{tab} row {i + 1} {o['headers'][j]}: plan {y!r}, live {x!r}"
        assert meta[tab]["gridProperties"]["columnCount"] == ncols, f"{tab}: a column was added by hand"
        assert meta[tab]["gridProperties"]["rowCount"] == nrows, f"{tab}: a row was added by hand"
    log = {"at": now(), "tabs": {}}
    for tab, p in new.items():
        o, tid = old[tab], meta[tab]["sheetId"]
        headers, rows = p["headers"], p["rows"]
        nrows, ncols, was = len(rows) + 1, len(headers), len(o["headers"])
        last = f"{letter(ncols - 1)}{nrows}"
        requests = [{"clearBasicFilter": {"sheetId": tid}}]
        if ncols > was:
            requests.append({"appendDimension": {"sheetId": tid, "dimension": "COLUMNS", "length": ncols - was}})
        requests += [
            {"copyPaste": {"source": gal.rng(source["sheetId"], 0, 1, 0, 1),
                           "destination": gal.rng(tid, 0, 1, 0, ncols), "pasteType": "PASTE_FORMAT"}},
            {"repeatCell": {"range": gal.rng(tid, 0, nrows, 0, ncols), "cell": {}, "fields": "note"}},
            {"updateBorders": {"range": gal.rng(tid, 1, nrows, 0, ncols), "top": grey, "bottom": grey, "left": grey,
                               "right": grey, "innerHorizontal": grey, "innerVertical": grey}},
            {"repeatCell": {"range": gal.rng(tid, 1, nrows, 0, ncols), "cell": {"userEnteredFormat": {
                "verticalAlignment": "TOP", "wrapStrategy": "CLIP"}},
                "fields": "userEnteredFormat.verticalAlignment,userEnteredFormat.wrapStrategy"}},
        ] + [{"updateDimensionProperties": {
            "range": {"sheetId": tid, "dimension": "COLUMNS", "startIndex": i, "endIndex": i + 1},
            "properties": {"pixelSize": WIDE.get(h, 115)}, "fields": "pixelSize"}} for i, h in enumerate(headers)]
        api.batchUpdate(spreadsheetId=sid, body={"requests": requests}).execute()
        gs.invalidate_cache(sid)
        gs.update_cells(sid, {f"{q(tab)}!A1:{last}": [headers] + rows},
                        expect={f"{q(tab)}!A1": o["headers"][0], f"{q(tab)}!A2": o["rows"][0][0],
                                f"{q(tab)}!A{nrows}": o["rows"][-1][0]})
        api.batchUpdate(spreadsheetId=sid, body={"requests": [
            {"setBasicFilter": {"filter": {"range": gal.rng(tid, 0, nrows, 0, ncols)}}}]}).execute()
        orange, notes = bursts.mark_and_check(gs, api, sid, p)
        log["tabs"][tab] = dict(changes(o, p), sheet_id=tid, rows=len(rows), cols=ncols, orange=orange, notes=notes)
    # The column table's rows for these tabs, found by their first words and rewritten whole.
    sp = api.values().get(spreadsheetId=sid, range=f"{q(SP)}!A1:A200").execute()["values"]
    log["sp_rows"], fresh = [], []
    for row in sp_column_rows(lst):
        at = [i + 1 for i, r in enumerate(sp) if r and str(r[0])[:60] == row[0][:60]]
        if not at:
            fresh.append(row)
            continue
        assert len(at) == 1, (row[0][:60], at)
        gs.update_cells(sid, {f"{q(SP)}!A{at[0]}:D{at[0]}": [row]}, expect={f"{q(SP)}!A{at[0]}": sp[at[0] - 1][0]})
        log["sp_rows"].append(at[0])
    if fresh:
        log["sp_rows_added"] = gal.column_table_rows(gs, api, sid, meta, fresh)
    log["sp_block"] = gal.append_rows(gs, api, sid, SP, revision_lines(log, lst))
    lv = api.values().get(spreadsheetId=sid, range=f"{q(LG)}!A1:A3000").execute().get("values", [])
    log["legend_row"] = len(lv) + 2
    gs.update_cells(sid, {f"{q(LG)}!A{log['legend_row']}": [[LEGEND_REVISED]]},
                    expect={f"{q(LG)}!A{log['legend_row']}": ""})
    log["title"] = gs.rename_workbook(None, gs.versioned_title())
    gs.invalidate_cache(sid)
    PLAN.write_text(json.dumps(plans, indent=1, ensure_ascii=False), encoding="utf-8")
    history = json.loads(LOG.read_text(encoding="utf-8"))
    history.setdefault("revisions", []).append(log)
    LOG.write_text(json.dumps(history, indent=1, ensure_ascii=False), encoding="utf-8")
    print("done:", json.dumps(log, ensure_ascii=False))


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    write = "write" in sys.argv[1:]
    lst = json.loads(LIST.read_text(encoding="utf-8"))
    plans = tabs(lst)
    for p in plans:
        print(f"{p['tab']}: {len(p['rows'])} rows x {len(p['headers'])} columns; {len(p['inferred'])} orange cells")
    if "revise" in sys.argv[1:]:
        return revise(plans, lst, write)
    if not write:
        return
    PLAN.write_text(json.dumps(plans, indent=1, ensure_ascii=False), encoding="utf-8")
    gs, sid, api = sheets()
    meta = {s["properties"]["title"]: s["properties"] for s in
            api.get(spreadsheetId=sid, fields="sheets.properties").execute()["sheets"]}
    for p in plans:
        assert p["tab"] not in meta, f"{p['tab']} already exists"
    index, source, log = meta[AFTER]["index"], meta[SYS], {"at": now(), "tabs": {}}
    grey = {"style": "SOLID", "color": gs._hex_to_color(GREY_RULE)}
    n_orange = 0
    for n, p in enumerate(plans, 1):
        tab, headers, rows = p["tab"], p["headers"], p["rows"]
        nrows, ncols = len(rows) + 1, len(headers)
        last = f"{letter(ncols - 1)}{nrows}"
        res = api.batchUpdate(spreadsheetId=sid, body={"requests": [{"addSheet": {"properties": {
            "title": tab, "index": index + n,
            "gridProperties": {"rowCount": nrows, "columnCount": ncols, "frozenRowCount": 1,
                               "frozenColumnCount": 1}}}}]}).execute()
        tid = res["replies"][0]["addSheet"]["properties"]["sheetId"]
        gs.invalidate_cache(sid)
        api.batchUpdate(spreadsheetId=sid, body={"requests": [
            {"copyPaste": {"source": gal.rng(source["sheetId"], 0, 1, 0, 1),
                           "destination": gal.rng(tid, 0, 1, 0, ncols), "pasteType": "PASTE_FORMAT"}}]}).execute()
        gs.update_cells(sid, {f"{q(tab)}!A1:{last}": [headers] + rows},
                        expect={f"{q(tab)}!A1": "", f"{q(tab)}!A2": "", f"{q(tab)}!{last}": ""})
        widths = [{"updateDimensionProperties": {
            "range": {"sheetId": tid, "dimension": "COLUMNS", "startIndex": i, "endIndex": i + 1},
            "properties": {"pixelSize": WIDE.get(h, 115)}, "fields": "pixelSize"}} for i, h in enumerate(headers)]
        api.batchUpdate(spreadsheetId=sid, body={"requests": widths + [
            {"updateBorders": {"range": gal.rng(tid, 1, nrows, 0, ncols), "top": grey, "bottom": grey, "left": grey,
                               "right": grey, "innerHorizontal": grey, "innerVertical": grey}},
            {"repeatCell": {"range": gal.rng(tid, 1, nrows, 0, ncols), "cell": {"userEnteredFormat": {
                "verticalAlignment": "TOP", "wrapStrategy": "CLIP"}},
                "fields": "userEnteredFormat.verticalAlignment,userEnteredFormat.wrapStrategy"}},
            {"setBasicFilter": {"filter": {"range": gal.rng(tid, 0, nrows, 0, ncols)}}},
        ]}).execute()
        orange, notes = bursts.mark_and_check(gs, api, sid, p)
        n_orange += orange
        log["tabs"][tab] = {"sheet_id": tid, "rows": len(rows), "cols": ncols, "orange": orange, "notes": notes}
        LOG.write_text(json.dumps(log, indent=1, ensure_ascii=False), encoding="utf-8")
    log["sp_column_rows"] = gal.column_table_rows(gs, api, sid, meta, sp_column_rows(lst))
    log["sp_block"] = gal.append_rows(gs, api, sid, SP, sp_lines(plans, lst, n_orange))
    lv = api.values().get(spreadsheetId=sid, range=f"{q(LG)}!A1:A3000").execute().get("values", [])
    row = len(lv) + 2
    gs.update_cells(sid, {f"{q(LG)}!A{row}": [[
        f"PULSARS AND MAGNETARS ({DATE}): the tab '{PULSAR_TAB}' lists the pulsars nearest the Sun in the ATNF "
        f"Pulsar Catalogue, and '{MAGNETAR_TAB}' every confirmed magnetar with the catalogued candidates, in light "
        "years and kpc from the Sun. Distance confidence: 'measured' (a parallax, or a distance from an association "
        "or HI absorption) or 'model' (from the dispersion measure through a model of the Galaxy's electrons, which "
        "can be wrong by a factor of several nearby). Magnetar Status: Confirmed, Magnetar-like pulsar, Candidate, "
        "Disputed candidate; a row with no distance has no rank. Surface dipole field, Characteristic age and "
        "Spin-down power are conventional proxies computed from the period and its derivative. Orange cells are "
        f"computed. Sources on Sources & Provenance under 'PULSAR AND MAGNETAR TABS ADDED, {DATE}'."]]},
        expect={f"{q(LG)}!A{row}": ""})
    log["legend_row"] = row
    log["title"] = gs.rename_workbook(None, gs.versioned_title())
    gs.invalidate_cache(sid)
    LOG.write_text(json.dumps(log, indent=1, ensure_ascii=False), encoding="utf-8")
    print("done:", json.dumps(log, ensure_ascii=False))


if __name__ == "__main__":
    main()
