# SPDX-FileCopyrightText: 2026 Cade Summers
# SPDX-License-Identifier: AGPL-3.0-or-later
"""Write the Voyager Pulsar Map tab from list.json (`research.py` makes it).

    python data/voyager_pulsar_map/build.py          what it would do; touches nothing
    python data/voyager_pulsar_map/build.py write    add the tab, mark it, record it, rename

The pattern and the helpers are `data/nearest_pulsars_and_magnetars/build.py`'s: the tab is
new, so every cell is expected blank before it is written and a tab of that name already
there aborts the run; orange boxes and notes are keyed by the row's name, re-read from column A.
"""
from __future__ import annotations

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


nb = _module("nearest_pulsars_build", ROOT / "data" / "nearest_pulsars_and_magnetars" / "build.py")
bursts, gal = nb.bursts, nb.gal
letter, q, sheets, now, b, links_cell = nb.letter, nb.q, nb.sheets, nb.now, nb.b, nb.links_cell

LIST, PLAN, LOG = HERE / "list.json", HERE / "plan.json", HERE / "write_log.json"
TAB, AFTER = "Voyager Pulsar Map", nb.MAGNETAR_TAB
SP, LG, SYS, DATE = nb.SP, nb.LG, nb.SYS, nb.DATE
MAP = ["Map period (hydrogen units)", "Map period (s)", "Map period less ATNF's (ppm)",
       "Map angle from the Galactic centre line (deg)", "Map longitude (deg)", "Map length (Galactic centre = 100)",
       "100 Nearest Pulsars rank"]
HEADERS = ["Pulsar", "Map line", "Name on the map (Sagan et al. 1972)", "Other name", "Class", "Distance confidence",
           "Distance (ly)", "Distance (kpc)", "Distance basis", "Parallax (mas)", "Parallax error (mas)",
           "DM distance, YMW16 (kpc)", "DM distance, NE2001 (kpc)", "Dispersion measure (pc/cm3)", *nb.POSITION,
           *nb.XYZ, "Period (s)", "Period derivative (s/s)", *nb.SPIN, "Binary", "Associations", *MAP, *nb.MOTION,
           *nb.TAIL]
WIDE = {**nb.WIDE, "Name on the map (Sagan et al. 1972)": 130, **{h: 140 for h in MAP}}
N_MAP_S = "INFERRED: Map period (hydrogen units) / 1420405751.768 Hz, the hyperfine transition of neutral hydrogen, " \
          "which is the unit of time the map itself defines."
N_PPM = "INFERRED: (Map period (s) - Period (s)) / Period (s), in parts per million. The map's period is of about " \
        "1970 and the catalogue's is later, so a pulsar that slows quickly (the Crab, Vela) differs most."
N_LON = "INFERRED: the map is drawn as seen from the north galactic pole with the Galactic centre to the right, so a " \
        "line clockwise of the Galactic centre line (lines 1 to 8) is at longitude 360 - angle and the rest at the " \
        "angle itself. Compare Galactic longitude l."


def tabs(lst):
    rows, inferred = [], {}
    for r in lst["pulsars"]:
        g = nb.gal_xyz(r)
        rows.append([r["name"], r["map_line"], r["sagan_name"], r["other"], r["cls"], r["confidence"], r["ly"],
                     r["kpc"], r["basis"], b(r["px"]), b(r["px_err"]), b(r["dm_kpc"]), b(r["ne2001_kpc"]), b(r["dm"]),
                     r["l"], r["b"], r["ra"], r["dec"], *g, b(r["period"]), b(r["pdot"]), b(r["b_dipole"]),
                     b(r["age"]), b(r["edot"]), r["binary"], r["assoc"], r["map_units"], r["map_period"],
                     r["period_ppm"], r["map_angle"], r["map_longitude"], r["map_length"], b(r["nearest_rank"]),
                     *nb.motion_cells(r), r["checked"], r["notes"], r["position_source"], r["distance_source"],
                     r["timing_source"], links_cell(r["links"])])
        k = r["name"] + "|"
        inferred[k + "Distance (ly)"] = nb.N_LY
        for h in nb.POSITION[:2]:
            inferred[k + h] = nb.N_LB
        for h in nb.XYZ:
            inferred[k + h] = nb.N_XYZ
        if r["basis"] == "parallax":
            inferred[k + "Distance (kpc)"] = nb.N_PX
        if r["cls"] == "millisecond pulsar":
            inferred[k + "Class"] = nb.N_MSP
        inferred[k + "Map period (s)"] = N_MAP_S
        inferred[k + "Map period less ATNF's (ppm)"] = N_PPM
        inferred[k + "Map longitude (deg)"] = N_LON
        nb.spin_notes(inferred, k, r, nb.N_OBSERVED)
        nb.motion_notes(inferred, k, r, nb.W_MODEL if r["confidence"] == "model" else "")
    assert all(len(r) == len(HEADERS) for r in rows) and len({r[0] for r in rows}) == len(rows) == 14
    return [dict(tab=TAB, headers=HEADERS, rows=rows, inferred=inferred)]


def sp_column_rows(lst):
    p, read = lst["report"], lst["read"].upper()
    return [
        [f"{TAB}: the list, Map line, Name on the map, Map period (hydrogen units), Map angle from the Galactic "
         "centre line, Map length",
         "W. R. Johnston, 'Reading the Pioneer/Voyager Pulsar Map' (www.johnstonsarchive.net/astro/pulsarmap.html, "
         "updated 30 Oct 2007), read " + read + ": his tables 1, 3 and 5. He read the fourteen binary periods, the "
         "angles and the lengths off the diagram on p. 58 of Murmurs of Earth (Sagan et al. 1978) and matched each "
         "line to a catalogued pulsar; his table 5 gives the names used by the map's designers (Sagan, Salzman "
         "Sagan & Drake 1972, Science 175, 881), which agree for all fourteen. The 1972 paper itself was not "
         "opened (its publisher refused the request). The fourteen integers are also OEIS A350136 "
         "(oeis.org/A350136), read the same day, and agree.",
         "High for which pulsar each line is: the period written along each line is within "
         f"{p['worst_period_ppm']:.4g} parts per million of the catalogue's (the worst is the Crab, which slows "
         f"fast), and each line's direction is within {p['worst_longitude_deg']:.2g} deg of the pulsar's longitude. "
         "Medium for the angles and LOW for the lengths: both are one reader's measurements of a printed diagram, "
         "the angles to a degree, the lengths in units where the Galactic centre line is 100; the map's distances "
         "are of 1971 and off by factors of several",
         "Open the page; data/voyager_pulsar_map/research.py holds its tables as typed and checks them against "
         "OEIS and ATNF"],
        [f"{TAB}: every other looked-up column (Distance (kpc), Distance basis, Parallax, the two DM distances, "
         "Dispersion measure, RA, Dec, Period, Period derivative, Binary, Associations, the proper-motion and "
         "source columns)",
         f"The ATNF Pulsar Catalogue, version {p['atnf_version']} (Manchester et al. 2005, AJ 129, 1993), its "
         "database file psrcat.db as read on 5 Dec 2026 for the 100 Nearest Pulsars tab, through that tab's own row "
         "builder (data/nearest_pulsars_and_magnetars/research.py, pulsar_row): the distance is the catalogue's "
         f"best estimate by the same rule. {len(p['on_nearest'])} of the fourteen are on 100 Nearest Pulsars too "
         f"({', '.join(p['on_nearest'])}) and hold the same values there.",
         f"As for 100 Nearest Pulsars: high for the {p['measured']} rows whose Distance confidence is 'measured', "
         f"LOW for the {len(p['model'])} 'model' rows ({', '.join(p['model'])}), whose distance is a "
         "dispersion-measure model's, or an association's limit where the model falls outside it",
         "data/voyager_pulsar_map/research.py rebuilds list.json from the ATNF database"],
        [f"{TAB}: Map period (s), Map period less ATNF's (ppm), Map longitude (deg); and Distance (ly), Galactic l "
         "and b, X Y Z, the spin proxies, Transverse speed and Sky-plane velocity, as on 100 Nearest Pulsars",
         "INFERRED (orange). Map period (s): the integer / 1420405751.768 Hz. Difference: (map - catalogue) / "
         "catalogue, in parts per million. Map longitude: 360 - angle for lines 1 to 8, which are drawn clockwise "
         "of the Galactic centre line, and the angle itself for lines 9 to 14 (the map is seen from the north "
         "galactic pole). The rest: the methods recorded for 100 Nearest Pulsars "
         "(data/nearest_pulsars_and_magnetars/calculations.py).",
         "The arithmetic is exact. The period difference mixes the 1970 measurement's error with fifty years of "
         "spin-down, so it tests the identification and nothing finer. Map longitude carries the diagram reading's "
         "one-degree step. Valid for these fourteen lines only",
         "Recompute from the row's Map period (hydrogen units), Period (s) and Map angle"],
    ]


def sp_lines(plans, lst, n_orange):
    p = lst["report"]
    return [
        "",
        f"VOYAGER PULSAR MAP TAB ADDED, {DATE} (data/voyager_pulsar_map/, log write_log.json).",
        "Why: the Nearest Pulsars and Magnetars view opens on NASA's photograph of the Voyager Golden Record cover "
        "and draws the cover's pulsar map as real lines from the Sun, so it needs the map's fourteen pulsars. "
        f"{plans[0]['tab']}: {len(plans[0]['rows'])} rows in {len(plans[0]['headers'])} columns.",
        "The fourteen were chosen in 1971 for well-timed periods and a spread of directions, not for nearness: "
        f"{len(p['on_nearest'])} are on 100 Nearest Pulsars and the other {p['rows'] - len(p['on_nearest'])} lie "
        f"beyond its cut, the farthest ({p['farthest']}) at {p['farthest_ly']:,.0f} light years.",
        "Identification: Johnston (2007), checked against OEIS A350136 for the integers and against ATNF 2.9.0 for "
        "each period and direction. Everything else is ATNF's, by the 100 Nearest Pulsars tab's method.",
        f"Orange (inferred) cells: {n_orange}. Each cell's note gives the method. No Wikipedia-derived cell.",
    ]


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    write = "write" in sys.argv[1:]
    lst = json.loads(LIST.read_text(encoding="utf-8"))
    plans = tabs(lst)
    for p in plans:
        print(f"{p['tab']}: {len(p['rows'])} rows x {len(p['headers'])} columns; {len(p['inferred'])} orange cells")
    if not write:
        return
    PLAN.write_text(json.dumps(plans, indent=1, ensure_ascii=False), encoding="utf-8")
    gs, sid, api = sheets()
    meta = {s["properties"]["title"]: s["properties"] for s in
            api.get(spreadsheetId=sid, fields="sheets.properties").execute()["sheets"]}
    p = plans[0]
    assert TAB not in meta, f"{TAB} already exists"
    source, log = meta[SYS], {"at": now(), "tabs": {}}
    grey = {"style": "SOLID", "color": gs._hex_to_color(nb.GREY_RULE)}
    headers, rows = p["headers"], p["rows"]
    nrows, ncols = len(rows) + 1, len(headers)
    last = f"{letter(ncols - 1)}{nrows}"
    res = api.batchUpdate(spreadsheetId=sid, body={"requests": [{"addSheet": {"properties": {
        "title": TAB, "index": meta[AFTER]["index"] + 1,
        "gridProperties": {"rowCount": nrows, "columnCount": ncols, "frozenRowCount": 1,
                           "frozenColumnCount": 1}}}}]}).execute()
    tid = res["replies"][0]["addSheet"]["properties"]["sheetId"]
    gs.invalidate_cache(sid)
    api.batchUpdate(spreadsheetId=sid, body={"requests": [
        {"copyPaste": {"source": gal.rng(source["sheetId"], 0, 1, 0, 1),
                       "destination": gal.rng(tid, 0, 1, 0, ncols), "pasteType": "PASTE_FORMAT"}}]}).execute()
    gs.update_cells(sid, {f"{q(TAB)}!A1:{last}": [headers] + rows},
                    expect={f"{q(TAB)}!A1": "", f"{q(TAB)}!A2": "", f"{q(TAB)}!{last}": ""})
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
    log["tabs"][TAB] = {"sheet_id": tid, "rows": len(rows), "cols": ncols, "orange": orange, "notes": notes}
    LOG.write_text(json.dumps(log, indent=1, ensure_ascii=False), encoding="utf-8")
    log["sp_column_rows"] = gal.column_table_rows(gs, api, sid, meta, sp_column_rows(lst))
    log["sp_block"] = gal.append_rows(gs, api, sid, SP, sp_lines(plans, lst, orange))
    lv = api.values().get(spreadsheetId=sid, range=f"{q(LG)}!A1:A3000").execute().get("values", [])
    row = len(lv) + 2
    gs.update_cells(sid, {f"{q(LG)}!A{row}": [[
        f"VOYAGER PULSAR MAP ({DATE}): the tab '{TAB}' lists the fourteen pulsars of the map on the Pioneer plaques "
        "and the Voyager Golden Record cover, one row per line of the map, numbered clockwise from the line to the "
        "Galactic centre. The Map columns are what the diagram shows (the period in units of the hydrogen "
        "hyperfine period, the line's angle and length); the rest of a row is the ATNF catalogue's, as on '100 "
        "Nearest Pulsars', where three of the fourteen also appear. The map's pulsars were chosen for their timing "
        "and directions, not their nearness. Orange cells are computed. Sources on Sources & Provenance under "
        f"'VOYAGER PULSAR MAP TAB ADDED, {DATE}'."]]},
        expect={f"{q(LG)}!A{row}": ""})
    log["legend_row"] = row
    log["title"] = gs.rename_workbook(None, gs.versioned_title())
    gs.invalidate_cache(sid)
    LOG.write_text(json.dumps(log, indent=1, ensure_ascii=False), encoding="utf-8")
    print("done:", json.dumps(log, ensure_ascii=False))


if __name__ == "__main__":
    main()
