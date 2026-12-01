# SPDX-FileCopyrightText: 2026 Cade Summers
# SPDX-License-Identifier: AGPL-3.0-or-later
"""Write the 100 Nearest Galaxies tab from plan.json -- the only writer.

    python data/nearest_galaxies/build.py          what it would do; touches nothing
    python data/nearest_galaxies/build.py write    add the tab, fill it, mark it, record it, rename the workbook
    python data/nearest_galaxies/build.py resume   the tab is there and filled: read it back, record it, rename

Once the tab exists, a changed plan goes to it through `revise.py`, never through here.

The tab is new, so every cell is expected blank before it is written; a tab of that name already
there aborts the run. The pattern is `data/brightest_stars/build.py`'s: addSheet after 100
Brightest Stars, the header's look copied from the Systems tab's first header cell, a grey rule
on every cell, a basic filter, then orange boxes (inferred), pink boxes (Wikipedia) and notes
keyed by the galaxy's name, re-read from column A and never assumed from a row number.
"""
from __future__ import annotations

import datetime
import importlib.util
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
_spec = importlib.util.spec_from_file_location("kinematics_common",
                                               ROOT / "data" / "known_within_100ly" / "kinematics" / "common.py")
kin = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(kin)
letter, q, sheets, now = kin.letter, kin.q, kin.sheets, kin.now

from hybrasil.data.galaxies_loader import TAB  # noqa: E402

PLAN = HERE / "plan.json"
LIST = HERE / "list.json"
LOG = HERE / "write_log.json"
SP, LG, WK = "Sources & Provenance", "Legend & Notes", "Wikipedia sources"
SYS, AFTER = "Systems within 100 ly", "100 Brightest Stars"
GREY_RULE = "FFBFBFBF"
TODAY = datetime.date.today().isoformat()
DATE = datetime.date.today().strftime("%d %b %Y").lstrip("0").upper()
WIDE = {"Galaxy": 190, "Other names": 240, "SIMBAD main_id": 150, "Classification confidence": 260,
        "Parent galaxy": 170, "Group / association": 200, "Discovery": 150, "Distance method": 130,
        "Distance source": 260, "Kinematics source": 300, "Diameter definition": 260, "Star formation history": 260,
        "Tidal features": 240, "Galaxy data source": 460, "Notes": 420}


def sp_column_rows(lvdb: str, frame: str) -> list[list[str]]:
    return [
        [f"{TAB}: the list, Distance rank, Classification confidence",
         f"The galaxies nearest the Sun, the Milky Way first at 0. The list is the dwarf-galaxy table of the {lvdb} "
         "(github.com/apace7/local_volume_database, CC0): every row it marks a real system, plus the Milky Way and "
         "M31, which a list of dwarfs leaves out. The ranking runs past the hundredth galaxy to M31, every row "
         "ranked, because galaxies among the hundred orbit it. Its separate table of faint compact systems that may "
         "be star clusters is left out, except Balbinot 1 and Eridanus III, listed as disputed by the owner's "
         "decision of 30 Nov 2026; data/nearest_galaxies/validation.md lists the rest. A distance the database "
         "adopts is replaced only by a ruling in research/check.json (Eridanus IV, NGC 6822), and the row's Notes "
         "say why. Classification confidence is "
         "'confirmed', 'candidate' (no spectroscopy yet) or 'disputed' (a published case that it is a star cluster "
         "or a remnant), from the research (research/completeness.json).",
         "High for the classical dwarfs. The 100th place is decided inside the distance errors: rows ranked about 85 "
         "to 100 and the dozen just outside overlap. New ultra-faint dwarfs are found every year",
         "data/nearest_galaxies/research.py rebuilds the list from the database's CSV; list.json holds it"],
        [f"{TAB}: RA, Dec, Distance, Distance uncertainty, Distance modulus, Radial velocity, proper motions, "
         "Half-light radius (arcmin), Ellipticity, Position angle, Apparent magnitude, Velocity dispersion, Metallicity",
         f"The measurement the {lvdb} adopts, one per quantity per galaxy, each from the paper named in the row's "
         "Distance source, Kinematics source and Galaxy data source cells (tagged [LVDB]). Distance is from the Sun, "
         "converted from the distance modulus. The Milky Way's and M31's values are a research agent's, each with "
         "its paper. A cell whose note starts CHECK holds a research agent's different reading of a paper.",
         "High for distance (typically 3 to 5%) and radial velocity (1 to 5 km/s). Proper motions of galaxies beyond "
         "about 500 kly are smaller than their errors",
         "ui.adsabs.harvard.edu/abs/<bibcode in the source cell>; the database's dwarf_all.csv by galaxy name"],
        [f"{TAB}: Galactic l and b, X Y Z, Distance from galactic centre, Distance from parent, Redshift z, "
         "Blueshift / redshift, Radial velocity in the galactic rest frame, Tangential velocity, the Galactocentric "
         "velocity columns",
         "INFERRED (orange). l, b and X, Y, Z: RA, Dec and distance through the ICRS-to-galactic rotation, Sun at the "
         "origin. z = radial velocity / c. Everything galactocentric: " + frame + ". The velocity columns need a "
         "proper motion and are blank without one.",
         "Positions as good as the distance. Velocities as good as the proper motion: each cell's note gives the "
         "proper-motion error in km/s and reads WEAK where that is over half the value",
         "Recompute from the row's RA, Dec, Distance, Radial velocity and proper motions (astropy SkyCoord to "
         "Galactocentric)"],
        [f"{TAB}: Half-light radius (ly), Diameter (ly), Absolute magnitude (M_V), Surface brightness, and Stellar "
         "mass, Dynamical mass and HI gas mass where boxed orange",
         "INFERRED (orange). Half-light radius (ly) = angular radius x distance. Diameter = 2 x that, unless Diameter "
         "definition names a paper's figure (the spirals and the Magellanic Clouds). M_V = apparent V - distance "
         f"modulus. Stellar mass: M_V at a V-band mass-to-light ratio of 2 ({lvdb}). Dynamical mass: Wolf et al. 2010 "
         "(MNRAS 406, 1220), 930 x sigma^2 x R_half, inside the half-light radius. HI mass: 2.36e5 x D(Mpc)^2 x the "
         "21 cm flux. A mass not boxed orange is a paper's own (Galaxy data source).",
         "Stellar mass: a factor of about 2 (WEAK). Dynamical mass: valid only for a pressure-supported system in "
         "equilibrium, with 3 or more member velocities; not for a galaxy being pulled apart (Sagittarius, Bootes "
         "III, Tucana III, Antlia II, Crater II)",
         "Recompute from the row's own columns"],
        [f"{TAB}: Type, Parent galaxy, Group / association, Discovery, Age, Star formation history, Quenched, Star "
         "formation rate, Halo mass, Mass-to-light ratio, the Orbit columns, Infall, Rotation, Inclination, Globular "
         "clusters, Central black hole mass, Tidal features",
         f"Literature research, {DATE}: five research agents, 23 galaxies each (data/nearest_galaxies/research/"
         "q1..q5.json, brief BRIEF.md), each value with its paper, then a checking agent on the disagreements "
         "(check.json). The row's Galaxy data source cell lists the citation of every value. Orbits are each from "
         "one paper and one assumed Milky Way potential, named there.",
         "Medium. Halo masses and orbits are model results, not measurements: a different Milky Way mass or the "
         "LMC's pull moves a pericentre by tens of percent. Ages are one number for a history: see Star formation "
         "history",
         "The citation in Galaxy data source; ui.adsabs.harvard.edu"],
        [f"{TAB}: Pasted-table rank",
         "The galaxy's row number in the owner's table of 100 galaxies that this tab was built to check "
         "(data/nearest_galaxies/pasted_table.tsv); blank for a galaxy that table did not have. "
         "validation.md compares the two row by row.",
         "High", "data/nearest_galaxies/validation.md"],
    ]


def rng(sheet_id, r0, r1, c0, c1):
    return {"sheetId": sheet_id, "startRowIndex": r0, "endRowIndex": r1, "startColumnIndex": c0, "endColumnIndex": c1}


def sp_lines(plan, lst, n_orange, n_pink, far):
    return [
        "",
        f"100 NEAREST GALAXIES TAB ADDED, {DATE} (data/nearest_galaxies/, log write_log.json).",
        "Why: the first model beyond stars. The owner's table of 100 galaxies (rank, distance, diameter, age, type) "
        f"was checked against the literature and widened. {len(plan['rows'])} rows in {len(plan['headers'])} columns: "
        "identity, position, motion, size and shape, physical properties. Distances are from the Sun in thousands "
        f"of light years; the farthest row is {far[0]}, {far[1]:,.0f} kly.",
        f"The list and the measured columns: {lst['cite']}, github.com/apace7/local_volume_database, CC0; each value "
        "from the paper it names. Rows beyond the hundredth run on to M31, which galaxies on the tab orbit, and are "
        "ranked like the rest.",
        "The researched columns: five research agents, every value with its paper (research/q1..q5.json), a "
        "completeness check of the list (research/completeness.json) and a checking agent (research/check.json).",
        f"Orange (inferred) cells: {n_orange}. Each cell's note gives the method. Galactocentric values use "
        f"{lst['frame']}. Pink (Wikipedia) cells: {n_pink}"
        + (", listed on the Wikipedia sources tab." if n_pink else "."),
        "What changed from the owner's table: data/nearest_galaxies/validation.md. Its Diameter was twice the "
        "circularised half-light radius; this tab's is twice the major-axis one, with the ellipticity beside it.",
        "Known limits: ranks near the 100th swap within the distance errors; a galaxy with no proper motion has no "
        "space velocity; halo masses and orbits are model-dependent; an upper limit is written '< value' as text.",
    ]


def column_table_rows(gs, api, sid, meta, new_rows):
    vals = api.values().get(spreadsheetId=sid, range=f"{q(SP)}!A1:A120").execute()["values"]
    top = next(i for i, r in enumerate(vals) if r and str(r[0]).startswith("WHERE EACH COLUMN CAME FROM"))
    assert vals[top + 1][0] == "COLUMN", vals[top + 1]
    end = top + 2
    while end < len(vals) and vals[end] and str(vals[end][0]).strip():
        end += 1
    api.batchUpdate(spreadsheetId=sid, body={"requests": [{"insertDimension": {
        "range": {"sheetId": meta[SP]["sheetId"], "dimension": "ROWS", "startIndex": end,
                  "endIndex": end + len(new_rows)}, "inheritFromBefore": True}}]}).execute()
    gs.update_cells(sid, {f"{q(SP)}!A{end + 1}:D{end + len(new_rows)}": new_rows},
                    expect={f"{q(SP)}!A{end + 1}": "", f"{q(SP)}!A{end}": vals[end - 1][0]})
    return [end + 1, end + len(new_rows)]


def append_rows(gs, api, sid, title, lines):
    props = {s["properties"]["title"]: s["properties"] for s in
             api.get(spreadsheetId=sid, fields="sheets.properties").execute()["sheets"]}[title]
    last = props["gridProperties"]["rowCount"]
    start, end = last + 1, last + len(lines)
    api.batchUpdate(spreadsheetId=sid, body={"requests": [{"appendDimension": {
        "sheetId": props["sheetId"], "dimension": "ROWS", "length": len(lines)}}]}).execute()
    gs.update_cells(sid, {f"{q(title)}!A{start}:A{end}": [[x] for x in lines]},
                    expect={f"{q(title)}!A{i}": "" for i in (start, end)})
    return [start, end]


def wikipedia_rows(gs, api, sid, meta, wiki, cell_of):
    """One row per pink cell in the Wikipedia sources tab's VALUES WRITTEN FROM WIKIPEDIA table."""
    vals = api.values().get(spreadsheetId=sid, range=f"{q(WK)}!A1:A600").execute()["values"]
    top = next(i for i, r in enumerate(vals) if r and str(r[0]).startswith("VALUES WRITTEN FROM WIKIPEDIA"))
    end = top + 2
    while end < len(vals) and vals[end] and str(vals[end][0]).strip():
        end += 1
    rows = []
    for w in wiki:
        a1 = cell_of(f"{w['name']}|{w['header']}").split("!")[-1]
        rows.append([TAB, re.sub(r"\D", "", a1), a1, f"{w['name']} -- {w['header']}", w["value"],
                     w["url"].rsplit("/", 1)[-1].replace("_", " "), w["url"], w["source"], "",
                     f"Written {TODAY}; the research agent could not reach the cited paper. "
                     "Row and cell as of that date: find the galaxy by name."])
    api.batchUpdate(spreadsheetId=sid, body={"requests": [{"insertDimension": {
        "range": {"sheetId": meta[WK]["sheetId"], "dimension": "ROWS", "startIndex": end, "endIndex": end + len(rows)},
        "inheritFromBefore": True}}]}).execute()
    gs.update_cells(sid, {f"{q(WK)}!A{end + 1}:J{end + len(rows)}": rows},
                    expect={f"{q(WK)}!A{end + 1}": "", f"{q(WK)}!A{end}": vals[end - 1][0]})
    return [end + 1, end + len(rows)]


def mark_and_check(gs, api, sid, plan, draw=True):
    """Box and annotate the tab's cells by galaxy name, then read every value, box and note back.

    Returns (orange cells, pink cells, notes by cell, the name|header -> A1 function). With
    `draw` false nothing is drawn and the tab is only checked against the plan.
    """
    headers, rows = plan["headers"], plan["rows"]
    col = {h: i for i, h in enumerate(headers)}
    nrows, ncols = len(rows) + 1, len(headers)
    last = f"{letter(ncols - 1)}{nrows}"
    wiki = [w for w in plan["wikipedia"] if w.get("header") in col]
    # Boxes and notes, by name: column A re-read.
    names = [r[0] for r in gs.read_cells(sid, [f"{q(TAB)}!A2:A{nrows}"])[f"{q(TAB)}!A2:A{nrows}"]]
    assert names == [r[0] for r in rows], "column A is not the plan's order"
    at = {n: i + 2 for i, n in enumerate(names)}

    def cell(key):
        name, h = key.split("|", 1)
        return f"{q(TAB)}!{letter(col[h])}{at[name]}"
    pink = [cell(f"{w['name']}|{w['header']}") for w in wiki]
    orange = [cell(k) for k in plan["inferred"] if cell(k) not in pink]
    for s in range(0, len(orange) if draw else 0, 200):
        gs.set_border(sid, orange[s:s + 200], gs.INFERRED_BORDER)
    for s in range(0, len(pink) if draw else 0, 200):
        gs.set_border(sid, pink[s:s + 200], gs.WIKIPEDIA_BORDER)
    notes = {cell(k): n for k, n in plan["inferred"].items()}
    for k, n in plan["notes"].items():                       # a CHECK joins an INFERRED note, never replaces it
        notes[cell(k)] = f"{notes[cell(k)]}\n{n}" if cell(k) in notes else n
    for w in wiki:
        c = cell(f"{w['name']}|{w['header']}")
        notes[c] = (notes[c] + "\n" if c in notes else "") + f"WIKIPEDIA: {w['url']} -- citing {w['source']}"
    items = list(notes.items())
    for s in range(0, len(items) if draw else 0, 300):
        gs.set_note(sid, dict(items[s:s + 300]))

    # Read back: every typed value, and the boxes.
    back = api.values().get(spreadsheetId=sid, range=f"{q(TAB)}!A1:{last}",
                            valueRenderOption="UNFORMATTED_VALUE").execute()["values"]
    for i, (b, w) in enumerate(zip(back, [headers] + rows)):
        b = list(b) + [""] * (ncols - len(b))
        for j, (x, y) in enumerate(zip(b, w)):
            if not (x == y or (isinstance(x, (int, float)) and isinstance(y, (int, float))
                               and abs(x - y) <= 1e-9 * max(1.0, abs(y)))):
                raise AssertionError(f"row {i + 1} {headers[j]}: wrote {y!r}, reads {x!r}")
    borders = {}
    for r0 in range(1, nrows + 1, 10):
        borders.update(gs.get_borders(sid, f"{q(TAB)}!A{r0}:{letter(ncols - 1)}{min(r0 + 9, nrows)}"))
    assert len(gs.get_notes(sid, f"{q(TAB)}!A1:{last}")) == len(notes), "notes differ from the plan"

    def sides(a1):
        return [str((borders[a1].get(x) or (None,))[0] or "").upper() for x in ("top", "bottom", "left", "right")]
    borders = {k.split("!")[-1]: v for k, v in borders.items()}
    want_o, want_p = {c.split("!")[-1] for c in orange}, {c.split("!")[-1] for c in pink}
    # An edge two boxes share holds one colour, and pink was drawn last: an orange cell beside a pink
    # one reads orange on its other sides and nothing on the shared one.
    assert all(set(sides(c)) == {"FF3399"} for c in want_p), "a Wikipedia cell is not boxed pink"
    assert all(sides(c).count("FF9900") >= 2 and set(sides(c)) <= {"FF9900", "FF3399", ""} for c in want_o), \
        "an inferred cell is not boxed orange"
    assert not [c for c in borders if c not in want_o | want_p and set(sides(c)) <= {"FF9900", "FF3399"}], \
        "a cell outside the plan is boxed"
    return orange, pink, notes, cell


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    resume = "resume" in sys.argv[1:]
    write = "write" in sys.argv[1:] or resume
    plan = json.loads(PLAN.read_text(encoding="utf-8"))
    lst = json.loads(LIST.read_text(encoding="utf-8"))
    headers, rows = plan["headers"], plan["rows"]
    col = {h: i for i, h in enumerate(headers)}
    nrows, ncols = len(rows) + 1, len(headers)
    assert len({r[0] for r in rows}) == len(rows), "a galaxy is named twice"
    far = max(((r[0], float(r[col["Distance (kly)"]])) for r in rows), key=lambda x: x[1])
    wiki = [w for w in plan["wikipedia"] if w.get("header") in col]
    print(f"{TAB}: {len(rows)} rows x {ncols} columns; {len(plan['inferred'])} orange cells; "
          f"{len(wiki)} pink cells; {len(plan['notes'])} check notes; farthest {far}")
    if not write:
        return
    gs, sid, api = sheets()
    meta = {s["properties"]["title"]: s["properties"] for s in
            api.get(spreadsheetId=sid, fields="sheets.properties").execute()["sheets"]}
    last = f"{letter(ncols - 1)}{nrows}"
    if resume:
        tid = meta[TAB]["sheetId"]
    else:
        assert TAB not in meta, f"{TAB} already exists"
        after, source = meta[AFTER], meta[SYS]
        res = api.batchUpdate(spreadsheetId=sid, body={"requests": [{"addSheet": {"properties": {
            "title": TAB, "index": after["index"] + 1,
            "gridProperties": {"rowCount": nrows, "columnCount": ncols, "frozenRowCount": 1, "frozenColumnCount": 1}}}}]}
                              ).execute()
        tid = res["replies"][0]["addSheet"]["properties"]["sheetId"]
        gs.invalidate_cache(sid)
        # The header's look: the Systems tab's first header cell, across every column.
        api.batchUpdate(spreadsheetId=sid, body={"requests": [
            {"copyPaste": {"source": rng(source["sheetId"], 0, 1, 0, 1), "destination": rng(tid, 0, 1, 0, ncols),
                           "pasteType": "PASTE_FORMAT"}}]}).execute()
        gs.update_cells(sid, {f"{q(TAB)}!A1:{last}": [headers] + rows},
                        expect={f"{q(TAB)}!A1": "", f"{q(TAB)}!A2": "", f"{q(TAB)}!{last}": ""})
        grey = {"style": "SOLID", "color": gs._hex_to_color(GREY_RULE)}
        widths = [{"updateDimensionProperties": {
            "range": {"sheetId": tid, "dimension": "COLUMNS", "startIndex": i, "endIndex": i + 1},
            "properties": {"pixelSize": WIDE.get(h, 115)}, "fields": "pixelSize"}} for i, h in enumerate(headers)]
        api.batchUpdate(spreadsheetId=sid, body={"requests": widths + [
            {"updateBorders": {"range": rng(tid, 1, nrows, 0, ncols), "top": grey, "bottom": grey, "left": grey,
                               "right": grey, "innerHorizontal": grey, "innerVertical": grey}},
            {"repeatCell": {"range": rng(tid, 1, nrows, 0, ncols), "cell": {"userEnteredFormat": {
                "verticalAlignment": "TOP", "wrapStrategy": "CLIP"}},
                "fields": "userEnteredFormat.verticalAlignment,userEnteredFormat.wrapStrategy"}},
            {"setBasicFilter": {"filter": {"range": rng(tid, 0, nrows, 0, ncols)}}},
        ]}).execute()

    orange, pink, notes, cell = mark_and_check(gs, api, sid, plan, draw=not resume)

    sp_cols = column_table_rows(gs, api, sid, meta, sp_column_rows(lst["cite"], lst["frame"]))
    sp = append_rows(gs, api, sid, SP, sp_lines(plan, lst, len(orange), len(pink), far))
    wk = wikipedia_rows(gs, api, sid, meta, wiki, cell) if wiki else None
    lv = api.values().get(spreadsheetId=sid, range=f"{q(LG)}!A1:A3000").execute().get("values", [])
    row = len(lv) + 2
    gs.update_cells(sid, {f"{q(LG)}!A{row}": [[
        f"100 NEAREST GALAXIES ({DATE}): the tab '{TAB}' lists the hundred galaxies nearest the Sun, the Milky Way "
        "first, and the few beyond them out to M31, with where each is, how it moves and what it is. Distances are "
        "in thousands of light years (kly). "
        "Type codes: SB barred spiral, SA spiral, Irr irregular, dIrr dwarf irregular, dSph dwarf spheroidal, UFD "
        "ultra-faint dwarf, dE dwarf elliptical, cE compact elliptical, dTrans transitional dwarf. Orange cells are "
        "computed, pink ones are from Wikipedia. Sources on Sources & Provenance under '100 NEAREST GALAXIES TAB "
        f"ADDED, {DATE}'."]]},
        expect={f"{q(LG)}!A{row}": ""})
    title = gs.rename_workbook(None, gs.versioned_title())
    gs.invalidate_cache(sid)
    log = {"at": now(), "tab": TAB, "sheet_id": tid, "rows": len(rows), "cols": ncols, "orange": len(orange),
           "pink": len(pink), "notes": len(notes), "sp_column_rows": sp_cols, "sp_block": sp, "wikipedia_rows": wk,
           "legend_row": row, "title": title, "farthest": far}
    LOG.write_text(json.dumps(log, indent=1, ensure_ascii=False), encoding="utf-8")
    print("done:", json.dumps(log, ensure_ascii=False))


if __name__ == "__main__":
    main()
