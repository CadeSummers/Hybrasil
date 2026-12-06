# SPDX-FileCopyrightText: 2026 Cade Summers
# SPDX-License-Identifier: AGPL-3.0-or-later
"""Write the three burst tabs from list.json. `revise.py` rewrites them once they exist.

    python data/bursts/build.py          what it would do; touches nothing (writes plan.json)
    python data/bursts/build.py write    add the tabs, fill them, mark them, record them, rename the workbook

The tabs are new, so every cell is expected blank before it is written; a tab of one of the
names already there aborts the run. The pattern is `data/nearest_galaxies/build.py`'s:
addSheet after 100 Nearest Galaxies, the header's look copied from the Systems tab, a grey
rule on every cell, a basic filter, then orange boxes (inferred) and notes keyed by the
row's name, re-read from column A and never assumed from a row number.
"""
from __future__ import annotations

import datetime
import importlib.util
import json
import math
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


kin = _module("kinematics_common", ROOT / "data" / "known_within_100ly" / "kinematics" / "common.py")
gal = _module("galaxies_build", ROOT / "data" / "nearest_galaxies" / "build.py")
letter, q, sheets, now = kin.letter, kin.q, kin.sheets, kin.now

from hybrasil.data.bursts_loader import FLARE_TAB, FRB_TAB, GRB_TAB  # noqa: E402

LIST, PLAN, LOG = HERE / "list.json", HERE / "plan.json", HERE / "write_log.json"
SP, LG, SYS, AFTER = "Sources & Provenance", "Legend & Notes", "Systems within 100 ly", "100 Nearest Galaxies"
GREY_RULE = "FFBFBFBF"
DATE = datetime.date.today().strftime("%d %b %Y").lstrip("0").upper()
BUILT = "1 DEC 2026"                   # the day the tabs were made and their first sources read
LINKS_CHECKED = "2 DEC 2026"           # the day data/bursts/links.py last fetched every address
POSITION = ["Galactic longitude l (deg)", "Galactic latitude b (deg)", "RA (deg, ICRS)", "Dec (deg, ICRS)"]
XYZ = "X ({u}, toward galactic centre)", "Y ({u}, toward l = 90)", "Z ({u}, toward north galactic pole)"
FRB_HEADERS = ["FRB source", "Distance rank", "Class", "Distance confidence", "Distance (Mly)", "Distance low (Mly)",
               "Distance high (Mly)", "Redshift z", "Light-travel time (Myr)", *POSITION,
               *(h.format(u="Mly") for h in XYZ), "Distance basis", "Host galaxy", "Dispersion measure (pc/cm3)",
               "First detected", "Found by", "Discovery burst fluence (Jy ms)", "Fluence note", "Discovery burst width (ms)",
               "Width kind", "Observing frequency (MHz)", "Notes", "Position source", "Distance source",
               "Class source", "Dispersion measure source", "Discovery burst source", "Owner's sheet rank", "Links"]
GRB_HEADERS = ["GRB event", "Distance rank", "Class", "Distance confidence", "Distance (Mly)", "Redshift z",
               "Redshift implied by distance", "Light-travel time (Myr)", *POSITION,
               *(h.format(u="Mly") for h in XYZ), "Distance basis", "Date", "Time (UTC)", "Duration T90 (s)",
               "Fluence (erg/cm2)", "Found by", "Supernova / kilonova", "Notes", "Position source", "Redshift source",
               "Class source", "T90 source", "Found-by source", "Supernova / kilonova source", "Links"]
FLARE_HEADERS = ["Flare event", "Distance rank", "Magnetar", "Class", "Confidence", "Host galaxy", "Date",
                 "Distance (kly)", "Distance low (kly)", "Distance high (kly)", "Light-travel time (kyr)", *POSITION,
                 *(h.format(u="kly") for h in XYZ), "Distance basis", "Notes", "Position source", "Distance source",
                 "Event source", "Links"]
WIDE = {"Links": 420, "Redshift source": 380, "FRB source": 150, "GRB event": 130, "Flare event": 210, "Notes": 420, "Class source": 380, "Host galaxy": 240,
        "Position source": 260, "Distance source": 300, "Event source": 380, "Dispersion measure source": 300,
        "T90 source": 300, "Found-by source": 300, "Supernova / kilonova": 240, "Supernova / kilonova source": 300,
        "Distance basis": 240, "Class": 150, "Magnetar": 140, "Found by": 150, "Width kind": 220, "Fluence note": 220,
        "Discovery burst source": 380}
N_XYZ = "INFERRED: Distance x the unit vector toward (l, b). X points at the galactic centre, Y at l = 90 deg, Z at " \
        "the north galactic pole; the Sun is the origin."
N_RANK = "INFERRED: this row's place by Distance among the rows of this tab."
N_LB = "INFERRED: RA and Dec through the ICRS-to-galactic rotation."


def b(v):
    return "" if v is None else v


def links_cell(pairs):
    """A row's links as one cell: "label: address", one to a line. `bursts_loader` reads it back."""
    return "\n".join(f"{label}: {url}" for label, url in pairs)


def sig(x, n=5):
    return 0 if not x else round(x, n - 1 - int(math.floor(math.log10(abs(x)))))


def xyz(lon, lat, r):
    lo, la = math.radians(lon), math.radians(lat)
    return [sig(r * math.cos(la) * math.cos(lo)), sig(r * math.cos(la) * math.sin(lo)), sig(r * math.sin(la))]


def tabs(lst):
    cosmo = lst["cosmology"]
    n_dc = f"INFERRED: comoving distance from Redshift z in {cosmo}. It is where the source is now; the light " \
           "travelled for the time in Light-travel time."
    n_lt = f"INFERRED: lookback time to the redshift, in {cosmo}."
    n_lt_d = "INFERRED: the light-travel time of this row's Distance, which is a measured distance and not from a " \
             f"redshift: the lookback time to the redshift whose comoving distance in {cosmo} is that Distance. " \
             "Nearer than about 100 Mly it is the distance in light years to under 1%. As uncertain as the " \
             "distance; the source's own motion is ignored."
    out = []
    # FRBs
    rows, inferred = [], {}
    for r in lst["frb"]:
        rows.append([r["name"], r["rank"], r["cls"], r["confidence"], r["mly"], b(r.get("mly_low")), b(r.get("mly_high")),
                     b(r["z"]), b(r["lookback_myr"]), r["l"], r["b"], r["ra"], r["dec"], *xyz(r["l"], r["b"], r["mly"]),
                     r["basis"], r["host"], b(r["dm"]), r["date"], r["found_by"], b(r["fluence_jy_ms"]), r["fluence_note"], b(r["width_ms"]),
                     r["width_kind"], b(r["frequency_mhz"]), r["notes"], r["position_source"],
                     r["distance_source"], r["class_source"], r["dm_source"], r["burst_source"], b(r["sheet_rank"]),
                     links_cell(r["links"])])
        k = r["name"] + "|"
        inferred[k + "Distance rank"] = N_RANK
        for h in FRB_HEADERS[13:16]:
            inferred[k + h] = N_XYZ
        for h in POSITION[:2]:
            inferred[k + h] = N_LB
        if r["z"] is not None:
            inferred[k + "Distance (Mly)"] = n_dc
            inferred[k + "Light-travel time (Myr)"] = n_lt
        elif r.get("lookback_from_distance"):
            inferred[k + "Light-travel time (Myr)"] = n_lt_d
    out.append(dict(tab=FRB_TAB, headers=FRB_HEADERS, rows=rows, inferred=inferred, distance="Distance (Mly)"))
    # GRBs
    rows, inferred = [], {}
    for r in lst["grb"]:
        rows.append([r["name"], r["rank"], r["cls"], r["confidence"], r["mly"], b(r["z"]), b(r["z_implied"]),
                     b(r["lookback_myr"]), r["l"], r["b"], r["ra"], r["dec"], *xyz(r["l"], r["b"], r["mly"]),
                     r["basis"], r["date"], r["time_utc"], b(r["t90"]), b(r["fluence"]), r["instrument"],
                     r["counterpart"], r["notes"], r["position_source"], r["z_source"], r["class_source"],
                     r["t90_source"], r["instrument_source"], r["counterpart_source"], links_cell(r["links"])])
        k = r["name"] + "|"
        inferred[k + "Distance rank"] = N_RANK
        for h in GRB_HEADERS[12:15]:
            inferred[k + h] = N_XYZ
        for h in POSITION[:2]:
            inferred[k + h] = N_LB
        inferred[k + "Light-travel time (Myr)"] = n_lt
        if r["z"] is not None:
            inferred[k + "Distance (Mly)"] = n_dc
        else:
            inferred[k + "Redshift implied by distance"] = \
                f"INFERRED: the redshift whose comoving distance in {cosmo} is this row's Distance, which is not " \
                "from a redshift (Distance basis, Redshift source)."
    out.append(dict(tab=GRB_TAB, headers=GRB_HEADERS, rows=rows, inferred=inferred, distance="Distance (Mly)"))
    # Flares
    rows, inferred = [], {}
    for r in lst["flare"]:
        rows.append([r["name"], r["rank"], r["source"], r["cls"], r["confidence"], r["host"], r["date"], r["kly"],
                     r["kly_low"], r["kly_high"], r["lookback_kyr"], r["l"], r["b"], r["ra"], r["dec"],
                     *xyz(r["l"], r["b"], r["kly"]),
                     "The magnetar's own distance" if r.get("magnetar") else "The host galaxy's distance",
                     r["notes"], r["position"], r["distance_source"], r["cite"], links_cell(r["links"])])
        k = r["name"] + "|"
        inferred[k + "Distance rank"] = N_RANK
        for h in FLARE_HEADERS[15:18]:
            inferred[k + h] = N_XYZ
        inferred[k + "Light-travel time (kyr)"] = n_lt_d.replace("Mly", "kly")
        for h in POSITION[:2]:
            inferred[k + h] = N_LB
        for h in FLARE_HEADERS[7:10]:
            inferred[k + h] = f"INFERRED: {r['kpc']:g} kpc (-{r['kpc_err'][0]:g}, +{r['kpc_err'][1]:g}) x 3.26156 kly per kpc."
    out.append(dict(tab=FLARE_TAB, headers=FLARE_HEADERS, rows=rows, inferred=inferred, distance="Distance (kly)"))
    for t in out:
        assert all(len(r) == len(t["headers"]) for r in t["rows"]), t["tab"]
        assert len({r[0] for r in t["rows"]}) == len(t["rows"]), t["tab"]
    return out


def sp_column_rows(lst):
    c = lst["cosmology"]
    return [
        [f"{FRB_TAB}, {GRB_TAB}: the lists, Distance (Mly), Redshift z, RA, Dec, Distance confidence, Distance basis",
         "The owner's sheet of the 100 nearest fast radio burst sources and gamma-ray bursts with a usable distance "
         "(data/Burst_distance_rankings.xlsx; its Methods tab names the catalogues: arXiv:2611.31805, "
         "arXiv:2606.29761, J. Greiner's GRB table, GRBweb, the BRIGHT short-burst host catalogue, the Swift table, "
         "GCN circulars). Checked on " + BUILT + " against arXiv:2611.31805 Table A1, arXiv:2606.29761 Appendix A, "
         "GRBweb and Greiner's table (data/bursts/validation.md). Two FRB pairs proved to be one source each and "
         "were merged; the next two by redshift were added. The 33 bursts GRBweb lists nearer than the sheet's "
         "hundredth GRB were each ruled on from the GCN circulars (data/bursts/research/grb_rulings.json): the six "
         "with an arcsecond afterglow position and a redshift of the galaxy or cluster there entered as "
         "'tentative', the sheet's six farthest rows left, and 27 were rejected. 'tentative' is otherwise the "
         "sheet's own flag for an uncertain host or a disputed redshift.",
         "High for the redshifts of confirmed rows. The lists are the nearest KNOWN: most bursts have no distance, "
         "and both follow where telescopes look. The six bursts ruled in rest on a photometric or candidate-host "
         "redshift (validation.md)",
         "data/bursts/research.py rebuilds list.json from data/bursts/research/*.json"],
        [f"{FRB_TAB}, {GRB_TAB}: Distance (Mly) where Distance basis is 'Comoving from redshift', Light-travel "
         "time, Redshift implied by distance, Galactic l and b, X Y Z, Distance rank",
         f"INFERRED (orange). Comoving distance and lookback time from the redshift in {c}. l, b: RA and Dec "
         "through the ICRS-to-galactic rotation. X, Y, Z: distance x the unit vector toward (l, b), Sun at the "
         "origin. Redshift implied: the inverse of the distance relation, for a row whose distance came without "
         "its redshift. Light-travel time of an FRB row with no redshift (its Distance is its host's measured "
         "one): the lookback time to the redshift whose comoving distance is that Distance, which nearer than "
         "about 100 Mly is the distance in light years to under 1%.",
         "As good as the redshift. A different Hubble constant rescales every comoving distance together (67.4 "
         "in place of 70 makes each about 4% larger). Below about 300 Mly a galaxy's own motion matters and the "
         "nearby FRB rows and GRB 170817A use their host's measured distance",
         "Recompute from the row's Redshift z, RA and Dec"],
        [f"{FRB_TAB}: Distance source, Links. {GRB_TAB}: Redshift source, Links. {FLARE_TAB}: Links",
         "What each row's distance rests on, and addresses a reader can open. FRB Distance source: the paper whose "
         "redshift the distance is computed from, or, for the seven sources with no redshift on the owner's sheet, "
         "the paper that gives the host's distance (data/bursts/research/frb_distance_sources.json). GRB Redshift "
         "source: for the fifty rows the owner's sheet gave a distance with no redshift, the GCN circular or paper "
         "that measured it and what was measured (data/bursts/research/grb_redshift_sources.json; the published "
         "value replaced the implied one where the two agree to 0.003); for the others, the owner's sheet's "
         "catalogue and whether GRBweb and Greiner's table give the same value. Links: one 'label: address' per "
         "line, from the row's own source cells: a GCN circular by its number (gcn.nasa.gov/circulars), an arXiv "
         "paper by its ID, a journal paper by its DOI, looked up at Crossref and kept only where one record has "
         "the cited journal, volume and first page (data/bursts/links.py, research/links.json), J. Greiner's page "
         "for the burst, the Transient Name Server page of an FRB, the GRBweb table, the McGill catalogue.",
         "High that an address is the cited work: every one was fetched on " + LINKS_CHECKED + " and a paper is linked "
         "only on an exact volume-and-page match. A citation with no such match has no link (links.json, "
         "'unresolved'). A link shows where a value can be checked, not that it was re-read: the research files "
         "say which sources were opened on the day",
         "Open the row's Links; data/bursts/links.py re-checks every address"],
        [f"{FRB_TAB}: Class, Dispersion measure, Host galaxy, Notes, Found by, Discovery burst fluence and width, "
         f"Observing frequency. {GRB_TAB}: Class, Duration T90, Time, Fluence, Found by, Supernova / kilonova, Notes",
         "FRB class: arXiv:2606.29761's type column (1 or 2 a repeater, 3 not), with the repeaters it misses named "
         "in Class source. Dispersion measure: arXiv:2611.31805 Table A1, else arXiv:2606.29761. GRB class: 'short' "
         "for T90 under 2 s (GRBweb) or a row from the BRIGHT short-burst catalogue, else 'long'; the bursts that "
         "rule gets wrong are named in Class source with their paper. T90, time and fluence: GRBweb. Found by: "
         "Greiner's table, matched by the burst's name without his S and X flags. Supernova / kilonova: the paper in the source column. FRB Found by, Discovery burst "
         "fluence, width and Observing frequency: the first-detected burst of each source, from the table named in "
         "Discovery burst source (CHIME/FRB Catalog 2, arXiv:2601.09399; the CHIME/KKO Outrigger catalogue, "
         "arXiv:2502.11217; Shannon et al. 2025, arXiv:2408.02083; Law et al. 2024, arXiv:2307.03344; discovery "
         "papers; the Blinkverse compilation for 19 sources), read " + BUILT + ". T90 where GRBweb has none, and "
         "Found by for a burst not yet in Greiner's table: the circular or paper in the row's source cell "
         "(data/bursts/research/grb_t90.json), read 2 DEC 2026.",
         "Medium. The classes that are exceptions, the supernova and kilonova names and the notes are the "
         "literature as recalled on " + BUILT + " with the paper named, not re-read that day. 'one-off so far' means "
         "no repeat burst reported, not that the source cannot repeat. FRB fluences are not on one scale: a CHIME "
         "catalogue value is a lower limit (Fluence note), widths are of several kinds (Width kind), and other "
         "bursts of a repeater differ",
         "The paper named in the row's source cell; ui.adsabs.harvard.edu"],
        [f"{FLARE_TAB}: every column",
         "Giant flares of magnetars, which are neither FRBs nor GRBs: the three seen from known magnetars in the "
         "Milky Way and the Large Magellanic Cloud, and six short bursts taken to be giant flares in nearby "
         "galaxies (four from the first build; GRB 070222 and GRB 180128A added 6 Dec 2026). Positions and distances of the three magnetars: McGill Online Magnetar Catalog (Olausen & Kaspi "
         "2014). An extragalactic row takes its host galaxy's distance and, where the burst's error box is "
         "arcminutes wide, the host's centre as its position (Position source says which). Distance in kly is "
         "INFERRED (orange) from kpc. Light-travel time (kyr) is INFERRED (orange) from the Distance: the lookback "
         f"time to the redshift whose comoving distance in {c} is that Distance, which here is the distance in "
         "light years to 0.05% or better.",
         "High for the three known magnetars (distances to 15 to 20%). The six extragalactic rows are 'candidate': "
         "the link to the galaxy is a matter of position and energy. Dates, hosts and papers are as recalled on "
         + BUILT + ", not re-read that day, but for GRB 070222 and GRB 180128A, whose papers were read on 6 Dec "
         "2026",
         "The papers in Event source; www.physics.mcgill.ca/~pulsar/magnetar/main.html"],
    ]


def sp_lines(plans, lst, n_orange):
    rep = lst["report"]
    return [
        "",
        f"BURST TABS ADDED, {DATE} (data/bursts/, log write_log.json).",
        "Why: a model of where fast radio bursts and gamma-ray bursts come from, relative to the Solar System. "
        + "; ".join(f"{p['tab']}: {len(p['rows'])} rows in {len(p['headers'])} columns" for p in plans) + ".",
        "The lists are the owner's sheet (data/Burst_distance_rankings.xlsx), checked against the catalogues it "
        "names. Distances are from the Sun, in million light years (thousands on the flares tab), comoving where "
        "they come from a redshift.",
        "Changed from the owner's sheet: " + "; ".join(f"{a} merged into {b_} (one source)" for a, b_, *_ in rep["merged"])
        + "; added " + ", ".join(f"{n} (z = {z})" for n, z in rep["added"]) + ". Everything else is the sheet's value.",
        f"Orange (inferred) cells: {n_orange}. Each cell's note gives the method. No Wikipedia-derived cell.",
        "Known limits: validation.md. The GRB list's membership is not settled; classes that are exceptions, "
        "supernova names and the flares tab's dates and papers were recalled, not re-read.",
    ]


def mark_and_check(gs, api, sid, plan):
    tab, headers, rows = plan["tab"], plan["headers"], plan["rows"]
    col = {h: i for i, h in enumerate(headers)}
    nrows, ncols = len(rows) + 1, len(headers)
    last = f"{letter(ncols - 1)}{nrows}"
    names = [r[0] for r in gs.read_cells(sid, [f"{q(tab)}!A2:A{nrows}"])[f"{q(tab)}!A2:A{nrows}"]]
    assert names == [r[0] for r in rows], "column A is not the plan's order"
    at = {n: i + 2 for i, n in enumerate(names)}

    def cell(key):
        name, h = key.split("|", 1)
        return f"{q(tab)}!{letter(col[h])}{at[name]}"
    notes = {cell(k): n for k, n in plan["inferred"].items()}
    orange = list(notes)
    for s in range(0, len(orange), 200):
        gs.set_border(sid, orange[s:s + 200], gs.INFERRED_BORDER)
    items = list(notes.items())
    for s in range(0, len(items), 300):
        gs.set_note(sid, dict(items[s:s + 300]))
    back = api.values().get(spreadsheetId=sid, range=f"{q(tab)}!A1:{last}",
                            valueRenderOption="UNFORMATTED_VALUE").execute()["values"]
    for i, (got, want) in enumerate(zip(back, [headers] + rows)):
        got = list(got) + [""] * (ncols - len(got))
        for j, (x, y) in enumerate(zip(got, want)):
            if not (x == y or (isinstance(x, (int, float)) and isinstance(y, (int, float))
                               and abs(x - y) <= 1e-9 * max(1.0, abs(y)))):
                raise AssertionError(f"{tab} row {i + 1} {headers[j]}: wrote {y!r}, reads {x!r}")
    assert len(gs.get_notes(sid, f"{q(tab)}!A1:{last}")) == len(notes), "notes differ from the plan"
    return len(orange), len(notes)


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    write = "write" in sys.argv[1:]
    lst = json.loads(LIST.read_text(encoding="utf-8"))
    plans = tabs(lst)
    PLAN.write_text(json.dumps(plans, indent=1, ensure_ascii=False), encoding="utf-8")
    for p in plans:
        far = max(p["rows"], key=lambda r: r[p["headers"].index(p["distance"])])
        print(f"{p['tab']}: {len(p['rows'])} rows x {len(p['headers'])} columns; {len(p['inferred'])} orange cells; "
              f"farthest {far[0]}")
    if not write:
        return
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
        orange, notes = mark_and_check(gs, api, sid, p)
        n_orange += orange
        log["tabs"][tab] = {"sheet_id": tid, "rows": len(rows), "cols": ncols, "orange": orange, "notes": notes}
    log["sp_column_rows"] = gal.column_table_rows(gs, api, sid, meta, sp_column_rows(lst))
    log["sp_block"] = gal.append_rows(gs, api, sid, SP, sp_lines(plans, lst, n_orange))
    lv = api.values().get(spreadsheetId=sid, range=f"{q(LG)}!A1:A3000").execute().get("values", [])
    row = len(lv) + 2
    gs.update_cells(sid, {f"{q(LG)}!A{row}": [[
        f"BURSTS ({DATE}): the tabs '{FRB_TAB}' and '{GRB_TAB}' list the nearest fast radio burst sources and "
        "gamma-ray bursts with a known distance, in million light years (Mly) from the Sun; a distance from a "
        f"redshift is comoving. '{FLARE_TAB}' lists magnetar giant flares, in thousands of light years (kly). "
        "FRB classes: repeater, one-off so far. GRB classes: long (a collapsing star), short (a merger of neutron "
        "stars), long-duration merger, X-ray flash. 'tentative' or 'candidate' marks a doubtful host, redshift or "
        "origin. Orange cells are computed. Sources on Sources & Provenance under "
        f"'BURST TABS ADDED, {DATE}'."]]}, expect={f"{q(LG)}!A{row}": ""})
    log["legend_row"] = row
    log["title"] = gs.rename_workbook(None, gs.versioned_title())
    gs.invalidate_cache(sid)
    LOG.write_text(json.dumps(log, indent=1, ensure_ascii=False), encoding="utf-8")
    print("done:", json.dumps(log, ensure_ascii=False))


if __name__ == "__main__":
    main()
