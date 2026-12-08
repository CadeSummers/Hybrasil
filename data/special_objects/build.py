# SPDX-FileCopyrightText: 2026 Cade Summers
# SPDX-License-Identifier: AGPL-3.0-or-later
"""Write the two special-object tabs from list.json (`research.py` makes it).

    python data/special_objects/build.py          what it would do; writes plan.json, touches no sheet
    python data/special_objects/build.py write    add the tabs, mark them, record them, rename
    python data/special_objects/build.py rulings [write]   rewrite the text cells a ruling changed, each
                                                  guarded by what plan.json says it holds, and record it

The pattern and the helpers are `data/nearest_pulsars_and_magnetars/build.py`'s: the tabs are
new, so every cell is expected blank before it is written and a tab of either name already
there aborts the run; orange boxes and notes are keyed by column A, re-read from the sheet.
Column A of the trajectories tab is a sample's own name ("Voyager 1 0007") for that reason.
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
b, links_cell = bursts.b, bursts.links_cell

LIST, PLAN, LOG = HERE / "list.json", HERE / "plan.json", HERE / "write_log.json"
OBJECT_TAB, TRACK_TAB = "Special Objects", "Special Object Trajectories"
SP, LG, SYS, AFTER = "Sources & Provenance", "Legend & Notes", "Systems within 100 ly", "Magnetars"
GREY_RULE = "FFBFBFBF"
DATE = datetime.date.today().strftime("%d %b %Y").lstrip("0").upper()

# list.json key -> header, in column order
COLUMNS = [
    ("name", "Object"), ("kind", "Kind"), ("other", "Other name"), ("status", "Status"),
    ("depicted", "Depicted as"), ("views", "Views"), ("start", "Start date"), ("start_event", "Start event"),
    ("end", "End date"), ("end_event", "End event"),
    ("e", "Eccentricity"), ("q", "Perihelion distance (AU)"), ("inc", "Inclination (deg)"),
    ("node", "Ascending node (deg)"), ("argp", "Argument of perihelion (deg)"),
    ("tp", "Perihelion time (JD TDB)"), ("a", "Semi-major axis (AU)"), ("ad", "Aphelion distance (AU)"),
    ("period_yr", "Period (yr)"), ("epoch", "Elements epoch (JD TDB)"),
    ("vinf", "Speed at infinity (km/s)"), ("in_ra", "Arrival RA (deg, ICRS)"), ("in_dec", "Arrival Dec (deg, ICRS)"),
    ("in_l", "Arrival galactic longitude l (deg)"), ("in_b", "Arrival galactic latitude b (deg)"),
    ("out_ra", "Departure RA (deg, ICRS)"), ("out_dec", "Departure Dec (deg, ICRS)"),
    ("out_l", "Departure galactic longitude l (deg)"), ("out_b", "Departure galactic latitude b (deg)"),
    ("l", "Galactic longitude l (deg)"), ("b", "Galactic latitude b (deg)"), ("ra", "RA (deg, ICRS)"),
    ("dec", "Dec (deg, ICRS)"), ("dir_unc", "Direction uncertainty (arcmin)"), ("dmin_ly", "Distance min (ly)"),
    ("dmax_ly", "Distance max (ly)"), ("dist_ly", "Distance (ly)"), ("dist_basis", "Distance basis"),
    ("front_ly", "Light front distance (ly)"),
    ("radius_au", "Radius (AU)"), ("radius_low_au", "Radius low (AU)"), ("radius_high_au", "Radius high (AU)"),
    ("radius_ly", "Radius (ly)"),
    ("now_au", "Distance from Sun (AU)"), ("now_kms", "Speed (km/s)"), ("as_of", "As of"),
    ("peri_au", "Closest to the Sun (AU)"), ("peri_kms", "Speed at closest (km/s)"),
    ("peri_date", "Closest to the Sun date"),
    ("enc_star", "Nearest stellar encounter"), ("enc_ly", "Encounter distance (ly)"),
    ("enc_kyr", "Encounter time (kyr from now)"),
    ("events", "Flybys and events"), ("n_track", "Trajectory rows"), ("checked", "Checked"), ("notes", "Notes"),
    ("orbit_source", "Orbit source"), ("direction_source", "Direction and distance source"),
    ("event_source", "Event source"), ("links", "Links"),
]
TRACK_COLUMNS = [
    ("sample", "Sample"), ("name", "Object"), ("date", "Date (TDB)"), ("jd", "JD (TDB)"),
    ("x", "X (AU, ecliptic J2000, Sun-centred)"), ("y", "Y (AU, ecliptic J2000, Sun-centred)"),
    ("z", "Z (AU, ecliptic J2000, Sun-centred)"), ("vx", "VX (AU/day)"), ("vy", "VY (AU/day)"),
    ("vz", "VZ (AU/day)"), ("event", "Event"), ("source", "Source"),
]
WIDE = {"Object": 240, "Kind": 220, "Other name": 220, "Status": 220, "Depicted as": 150, "Views": 320,
        "Start event": 280, "End event": 240, "Distance basis": 420, "Flybys and events": 460, "Checked": 420,
        "Notes": 460, "Orbit source": 300, "Direction and distance source": 380, "Event source": 260, "Links": 420,
        "Nearest stellar encounter": 170, "Sample": 190, "Date (TDB)": 130, "Event": 190, "Source": 230,
        "Start date": 150, "End date": 150, "Closest to the Sun date": 150}
N_EVENT = ("INFERRED: found in JPL Horizons' series by data/special_objects/horizons.py. An encounter is the "
           "minimum of the range to that body, refined on a one-minute series, and this row is Horizons' state at "
           "that instant; 'closest to the Sun' and 'perihelion' are the smallest Sun-centred distance in the series.")


def tabs(lst):
    head = [h for _, h in COLUMNS]
    rows, inferred = [], {}
    for o in lst["objects"]:
        rows.append([links_cell(o["links"]) if k == "links" else b(o[k]) for k, _ in COLUMNS])
        for k, note in o["inferred"].items():
            assert o[k] is not None, (o["name"], k)
            inferred[o["name"] + "|" + dict(COLUMNS)[k]] = note
    out = [dict(tab=OBJECT_TAB, headers=head, rows=rows, inferred=inferred)]
    head = [h for _, h in TRACK_COLUMNS]
    rows, inferred = [], {}
    for values in lst["trajectories"]:
        s = dict(zip(lst["trajectory_columns"], values))
        rows.append([b(s[k]) for k, _ in TRACK_COLUMNS])
        if s["event"] and not s["event"].startswith("ephemeris"):
            inferred[s["sample"] + "|Event"] = N_EVENT
    out.append(dict(tab=TRACK_TAB, headers=head, rows=rows, inferred=inferred))
    for t in out:
        assert all(len(r) == len(t["headers"]) for r in t["rows"]), t["tab"]
        assert len({r[0] for r in t["rows"]}) == len(t["rows"]), t["tab"]
        assert all(len(str(c)) < 49000 for r in t["rows"] for c in r), t["tab"]
    return out


def sp_column_rows(lst):
    r, read = lst["report"], lst["read"].upper()
    return [
        [f"{TRACK_TAB}: every column. {OBJECT_TAB}: Trajectory rows, Distance from Sun, Speed, Closest to the Sun "
         "and its speed and date, and the encounters at the head of Flybys and events",
         "JPL Horizons (ssd.jpl.nasa.gov/horizons, the API ssd.jpl.nasa.gov/api/horizons.api), read " + read + ": "
         "vector tables, Sun-centred (500@10), on the ecliptic and equinox of J2000 (REF_PLANE=ECLIPTIC), no "
         f"aberration or light-time correction, TDB. {r['with_trajectory']} objects: 22 spacecraft over the whole "
         "span Horizons holds for each (Dawn stopped at the end of its mission) and the three interstellar objects "
         "for fifteen years either side of perihelion. Each row is Horizons' own state vector at that instant; "
         "Date (TDB) is the Julian Date written as a calendar date. Mariner 10 has no Horizons ephemeris and so no "
         "rows.",
         f"High that each row is Horizons' value. INFERRED (orange, the Event cells and the cells on {OBJECT_TAB} "
         f"named at left): which rows are kept, and what is found in them. THINNING: {r['dense']:,} samples (hourly "
         "for Parker Solar Probe, six-hourly for the inner craft, daily for the rest) cut to "
         f"{r['trajectory_rows']:,}, so that a straight line in time between neighbouring rows stays within "
         f"{r['tol'] * 100:g}% of the Sun-centred distance of every sample left out; every perihelion, aphelion and "
         "encounter is kept. Scatter: that tolerance, by construction. Valid for drawing a path and placing a "
         "marker on it; not for anything near a planet, where a craft in orbit is drawn riding with its planet. "
         f"ENCOUNTERS ({r['encounters']}): minima of the range to each planet, and to the small bodies a mission "
         "names as targets, refined on a one-minute Horizons series; accepted inside the body's Hill radius. Times "
         "are good to the minute, distances are from the body's centre. A trajectory past the last tracking (the "
         "Pioneers, Ulysses, every future date) is a prediction",
         "data/special_objects/horizons.py rebuilds research/tracks.json from Horizons; the Checked cell of each "
         "craft counts its encounters against the agency's published dates"],
        [f"{OBJECT_TAB}: the orbital elements (Eccentricity to Elements epoch) of the interstellar objects, minor "
         "planets and comets",
         "JPL Small-Body Database API (ssd-api.jpl.nasa.gov/sbdb.api), read " + read + ": osculating, Sun-centred, "
         "ecliptic of J2000, each row's Orbit source naming the solution",
         "High that each is JPL's value. An osculating orbit is the orbit at its epoch: for C/2014 UN271 the "
         "semi-major axis, aphelion and period are not the comet's long-term orbit (Notes). Period (yr) is days / "
         "365.25 and Closest to the Sun date the perihelion time as a calendar date (orange)",
         "The row's Links; research/sbdb.json"],
        [f"{OBJECT_TAB}: Speed at infinity, Arrival and Departure RA and Dec, the galactic l and b beside every RA "
         "and Dec, Nearest stellar encounter, Encounter distance and time",
         "Published where a paper gives it: the four Voyagers and Pioneers from Bailer-Jones & Farnocchia 2019, "
         "RNAAS 3, 59 (arXiv:1912.03503); the interstellar objects' arrival from Bailer-Jones et al. 2018 "
         "(arXiv:1809.09009), Bailer-Jones et al. 2020 (arXiv:1912.10213) and Seligman et al. 2025 "
         "(arXiv:2507.02757). INFERRED (orange) where none does: New Horizons' departure and the three interstellar "
         "objects' departure, by two-body motion about the Solar System's barycentre (GM 1.32890e11 km3/s2) from "
         "Horizons' barycentric state far from the Sun, the asymptote turned to RA and Dec by the obliquity "
         "84381.448 arcsec; every l and b, from RA and Dec by the ICRS-to-galactic rotation; Encounter distance in "
         "light years, parsecs x 3.261563777",
         "The method reproduces the published Voyager and Pioneer asymptotes to 0.03 deg and 0.001 km/s, and the "
         "published arrival directions of 1I and 2I to 0.03 deg and 0.1 km/s (each row's Checked). It ignores the "
         "Galaxy and every star: valid as the direction on leaving the Sun's neighbourhood, for some thousands of "
         "years. The encounters are the paper's medians; a star's own motion dominates them",
         "data/special_objects/horizons.py (asymptote); research/tracks.json"],
        [f"{OBJECT_TAB}: Status, Start and End dates and events, the mission events in Flybys and events, Notes, "
         "the boundary radii",
         "The agency pages and papers in each row's Links (NASA Science, NSSDCA, ESA, JAXA, the Minor Planet "
         "Center, the papers named), read " + read + " and recorded value by value with the sentence each was read "
         "in (data/special_objects/research/craft.json, a download and not in the repository). Termination shock "
         "and heliopause: the two Voyager crossings (Stone et al. 2005, 2008, 2013, 2019). Oort cloud: NASA's "
         "stated ranges. Solar gravitational lens: Turyshev & Toth 2017",
         "High for dates of launches and flybys. Status is as the pages stood on the day and will age. The two "
         "boundaries are two crossings each, not a surface. LOW for the Oort cloud: its Radius is the middle of a "
         "modelled range (orange, WEAK); nothing has observed it. Each row's Notes ends with what could not be "
         "confirmed",
         "The row's Links"],
        [f"{OBJECT_TAB}: RA, Dec, Direction uncertainty, Distance, Distance min and max, Distance basis and Light "
         "front distance of the signals, messages and messengers",
         "The papers and reports in each row's Links, read " + read + " (data/special_objects/research/"
         "signals.json): Ehman's Big Ear report for the Wow! signal; Bird et al. 1995 for the Oh-My-God particle; "
         "IceCube et al. 2018 and Paiano et al. 2018; Abbott et al. 2017; Panagia 2005; NED for positions. GW170817 "
         "takes its position and distance from this workbook's own GRB 170817A row, BLC1 from its Proxima Cen row. "
         "INFERRED (orange): the Wow! signal's two distance bounds; a Light front distance, the years since the "
         "start date; the Oh-My-God particle's position, precessed from epoch 1950; IceCube-170922A's distance, "
         "comoving from the blazar's redshift in the burst tabs' cosmology; kpc and Mpc turned to light years",
         "High for directions. NO DISTANCE IS MEASURED FOR THE WOW! SIGNAL: Distance min is the nearest Gaia DR3 "
         "star in each horn's box and Distance max the 4.9 +/- 1.8 kpc of one hypothesis (Mendez et al. 2024), both "
         "WEAK. The owner ruled (" + lst.get("ruled", "") + ") that both horns are drawn from minimum to maximum, "
         "so labelled, with Ehman's positions; the other published figures are in Distance basis. The Human radio "
         "shell's start date is a choice, ruled as 10 Jan 1946 (Distance basis lists the others). The Oh-My-God particle's "
         "30 Mpc is a theoretical upper bound and its direction need not point at its source",
         "The row's Links; research/wow_gaia.json for the Gaia stars"],
    ]


def sp_lines(plans, lst, n_orange):
    r = lst["report"]
    return [
        "",
        f"SPECIAL OBJECT TABS ADDED, {DATE} (data/special_objects/, log write_log.json).",
        "Why: notable objects to show in the views they touch, each behind a switch under Even more features. They "
        "are not a model of their own: a row's Views cell names where it belongs. "
        + "; ".join(f"{t['tab']}: {len(t['rows'])} rows in {len(t['headers'])} columns" for t in plans) + ".",
        "The cast: " + "; ".join(f"{n} {k}" for k, n in r["kinds"].items()) + ". The Wow! signal is two rows, one "
        "for each horn it may have entered by.",
        f"Trajectories: JPL Horizons, {r['with_trajectory']} objects, {r['dense']:,} samples thinned to "
        f"{r['trajectory_rows']:,} (within {r['tol'] * 100:g}% of the Sun-centred distance), with {r['encounters']} "
        "encounters found in them. Sun-centred, ecliptic of J2000, AU and AU a day.",
        "Elements: the JPL Small-Body Database. Everything else: the agency pages and papers in each row's Links, "
        f"read {lst['read']}; each row's Checked says what it was compared with, and its Notes what was not "
        "confirmed. Method: validation.md.",
        f"Orange (inferred) cells: {n_orange}. Each cell's note gives the method. No Wikipedia-derived cell.",
        "Known limits: no distance is measured for the Wow! signal (its two bounds are a proposal); the radio "
        "shell's start date is a choice; Mariner 10 has no trajectory; statuses are as of the day read; a craft in "
        "orbit of a planet is not resolved from it; departure directions ignore the Galaxy.",
    ]


def legend():
    return (
        f"SPECIAL OBJECTS ({DATE}): the tab '{OBJECT_TAB}' lists notable objects that the viewer can show in other "
        "views: spacecraft, the three interstellar objects, the Solar System's outer boundaries and a few distant "
        "bodies, unexplained and explained radio signals, humanity's own messages, and single messengers (a cosmic "
        "ray, a neutrino, a gravitational wave, a supernova). Views names the views a row belongs in; Depicted as "
        "says how (trajectory, orbit, direction ray, shell, point). Orbits and trajectories are Sun-centred on the "
        "ecliptic of J2000; directions are RA and Dec (ICRS) with galactic l and b; distances beyond the Solar "
        f"System are light years. '{TRACK_TAB}' holds each trajectory as dated positions and velocities from JPL "
        "Horizons, thinned; Sample is the row's own name and Event marks a flyby, an arrival or the closest point "
        "to the Sun. A Light front distance grows by a light year a year. Orange cells are computed. Sources on "
        f"Sources & Provenance under 'SPECIAL OBJECT TABS ADDED, {DATE}'.")


def rulings_lines(log, lst):
    return [
        "",
        f"SPECIAL OBJECTS, THE OWNER'S RULINGS, {DATE} (data/special_objects/build.py rulings, log write_log.json).",
        "Why: validation.md left four questions for the owner, answered on " + lst["ruled"] + ". No value changed: "
        f"{log['cells_changed']} text cells on '{OBJECT_TAB}' now record the rulings ("
        + "; ".join(log["changed"]) + ").",
        "1. The Wow! signal's distance: both horns are drawn, each from its Distance min, labelled minimum, to its "
        "Distance max, labelled maximum. The bounds remain inferred and WEAK: nothing measures the distance.",
        "2. The Wow! signal's positions: Ehman's are kept; the 2025 preprint's revision (Arecibo Wow! II) is noted "
        "in Notes and not adopted.",
        "3. The Human radio shell starts on 10 Jan 1946 (Project Diana); the 1901, 1920 and 1936 starts stay "
        "listed in Distance basis and are not drawn.",
        "4. Mariner 10 keeps its row, with no trajectory and nothing to draw.",
    ]


def rulings(plans, lst, write):
    """Rewrite the text cells the owner's rulings changed. Each is expected to hold what plan.json says."""
    old = {p["tab"]: p for p in json.loads(PLAN.read_text(encoding="utf-8"))}
    new = {p["tab"]: p for p in plans}
    assert new[TRACK_TAB] == old[TRACK_TAB], "the trajectories are not part of a ruling"
    o, p = old[OBJECT_TAB], new[OBJECT_TAB]
    assert o["headers"] == p["headers"] and o["inferred"] == p["inferred"]
    assert [r[0] for r in o["rows"]] == [r[0] for r in p["rows"]]
    cells = [(i + 2, j, a, c) for i, (ra, rc) in enumerate(zip(o["rows"], p["rows"]))
             for j, (a, c) in enumerate(zip(ra, rc)) if a != c]
    changed = [f"{p['rows'][i - 2][0]}: {p['headers'][j]}" for i, j, _, _ in cells]
    print(len(cells), "cells:", "; ".join(changed))
    assert all(isinstance(c, str) and p["headers"][j] in ("Distance basis", "Checked", "Notes") for _, j, _, c in cells)
    if not write or not cells:
        return
    gs, sid, api = sheets()
    meta = {s["properties"]["title"]: s["properties"] for s in
            api.get(spreadsheetId=sid, fields="sheets.properties").execute()["sheets"]}
    at = lambda i, j: f"{q(OBJECT_TAB)}!{letter(j)}{i}"
    names = {f"{q(OBJECT_TAB)}!A{i}": p["rows"][i - 2][0] for i in {i for i, _, _, _ in cells}}
    gs.update_cells(sid, {at(i, j): [[c]] for i, j, _, c in cells},
                    expect={**names, **{at(i, j): a for i, j, a, _ in cells}})
    back = gs.read_cells(sid, [at(i, j) for i, j, _, _ in cells])
    for i, j, _, c in cells:
        assert back[at(i, j)][0][0] == c, at(i, j)
    log = {"at": now(), "cells_changed": len(cells), "changed": changed}
    sp = api.values().get(spreadsheetId=sid, range=f"{q(SP)}!A1:A200").execute()["values"]
    for row in sp_column_rows(lst):
        hit = [i + 1 for i, r in enumerate(sp) if r and str(r[0]) == row[0]]
        assert len(hit) == 1, row[0][:60]
        live = gs.read_cells(sid, [f"{q(SP)}!C{hit[0]}"])[f"{q(SP)}!C{hit[0]}"][0][0]
        if live != row[2]:
            gs.update_cells(sid, {f"{q(SP)}!C{hit[0]}": [[row[2]]]}, expect={f"{q(SP)}!A{hit[0]}": row[0]})
            log.setdefault("sp_rows", []).append(hit[0])
    log["sp_block"] = gal.append_rows(gs, api, sid, SP, rulings_lines(log, lst))
    log["title"] = gs.rename_workbook(None, gs.versioned_title())
    gs.invalidate_cache(sid)
    PLAN.write_text(dump(plans), encoding="utf-8")
    history = json.loads(LOG.read_text(encoding="utf-8"))
    history.setdefault("revisions", []).append(log)
    LOG.write_text(json.dumps(history, indent=1, ensure_ascii=False), encoding="utf-8")
    print("done:", json.dumps(log, ensure_ascii=False))


def dump(plans):
    """plan.json with a row to a line: eight thousand rows indented a cell to a line is twice the file."""
    nl, parts = chr(10), []
    for p in plans:
        rows = ("," + nl).join("   " + json.dumps(r, ensure_ascii=False) for r in p["rows"])
        head = json.dumps({k: v for k, v in p.items() if k != "rows"}, indent=1, ensure_ascii=False)
        parts.append(head[:-2] + "," + nl + ' "rows": [' + nl + rows + nl + " ]" + nl + "}")
    return "[" + nl + ("," + nl).join(parts) + nl + "]" + nl


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    write = "write" in sys.argv[1:]
    lst = json.loads(LIST.read_text(encoding="utf-8"))
    plans = tabs(lst)
    for p in plans:
        print(f"{p['tab']}: {len(p['rows'])} rows x {len(p['headers'])} columns; {len(p['inferred'])} orange cells")
    if "rulings" in sys.argv[1:]:
        return rulings(plans, lst, write)
    if not write:
        return PLAN.write_text(dump(plans), encoding="utf-8") and None
    PLAN.write_text(dump(plans), encoding="utf-8")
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
    gs.update_cells(sid, {f"{q(LG)}!A{row}": [[legend()]]}, expect={f"{q(LG)}!A{row}": ""})
    log["legend_row"] = row
    log["title"] = gs.rename_workbook(None, gs.versioned_title())
    gs.invalidate_cache(sid)
    LOG.write_text(json.dumps(log, indent=1, ensure_ascii=False), encoding="utf-8")
    print("done:", json.dumps(log, ensure_ascii=False))


if __name__ == "__main__":
    main()
