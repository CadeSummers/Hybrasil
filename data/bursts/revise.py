# SPDX-FileCopyrightText: 2026 Cade Summers
# SPDX-License-Identifier: AGPL-3.0-or-later
"""Rewrite the FRB and GRB tabs in place from list.json, after `build.py` made them.

    python data/bursts/revise.py          what it would do; touches nothing
    python data/bursts/revise.py write    rewrite the two tabs, re-mark them, record it, rename the workbook

`build.py` adds the tabs and refuses where they exist. This is the path for a later change
to their rows or columns (1 Dec 2026: the GRB rulings, the FRB discovery-burst columns;
6 Dec 2026: what each distance rests on, the cells Greiner's table fills, and Links;
4 Dec 2026: a light-travel time for every row, `revision_lines` being each revision's own text).
plan.json is the tabs as last written: each live tab must still equal it, cell for cell,
before anything is touched. Then the tab's notes and orange boxes are cleared, the new rows
written, and the marks put back by the row's name, as `build.py` does. The two rows of the
Sources & Provenance column table that describe these tabs are rewritten to `build.py`'s
current text, found by their first words, and a dated block is appended.
"""
from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def _module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


bld = _module("bursts_build", HERE / "build.py")
gal, q, letter, sheets, now = bld.gal, bld.q, bld.letter, bld.sheets, bld.now
REVISED = (bld.FRB_TAB, bld.GRB_TAB, bld.FLARE_TAB)


def same(x, y):
    return x == y or (isinstance(x, (int, float)) and isinstance(y, (int, float))
                      and abs(x - y) <= 1e-9 * max(1.0, abs(y)))


def changes(old, new):
    """What differs between two plans of one tab, for the log and the dry run."""
    was, now_ = {r[0] for r in old["rows"]}, {r[0] for r in new["rows"]}
    return {"rows_added": sorted(now_ - was), "rows_removed": sorted(was - now_),
            "columns_added": [h for h in new["headers"] if h not in old["headers"]],
            "columns_removed": [h for h in old["headers"] if h not in new["headers"]]}


def revision_lines(log, lst):
    direct = [r for r in lst["frb"] if r.get("lookback_from_distance")]
    return [
        "",
        f"BURST TABS: A LIGHT-TRAVEL TIME FOR EVERY ROW, {bld.DATE} (data/bursts/revise.py, log write_log.json).",
        "Why: the Nearest Bursts view now plays each burst's light from its source to the Sun and lands it on the "
        f"date it was detected, so every row needs the time its light took. {len(direct)} fast radio burst sources "
        f"and all {len(lst['flare'])} magnetar giant flares had none, because their distance is a host galaxy's or "
        "a magnetar's measured distance and not from a redshift.",
        f"{bld.FRB_TAB}, Light-travel time (Myr), filled for " + "; ".join(
            f"{r['name']} {r['lookback_myr']:g} Myr (Distance {r['mly']:g} Mly)" for r in direct) + ".",
        f"{bld.FLARE_TAB}, new column Light-travel time (kyr): " + "; ".join(
            f"{r['name']} {r['lookback_kyr']:g} kyr (Distance {r['kly']:g} kly)" for r in lst["flare"]) + ".",
        f"INFERRED (orange), all {len(direct) + len(lst['flare'])} cells. Method: the lookback time to the redshift "
        f"whose comoving distance in {lst['cosmology']} equals the row's Distance (data/bursts/research.py, "
        "travel_myr; bisection on the redshift, Simpson's rule for both integrals), kept to four figures. It is "
        "the same relation the other rows' Light-travel time comes from, entered from the distance end. Scatter: "
        "none of its own; it carries the Distance's uncertainty whole (15 to 20% for the three known magnetars, "
        "the host's distance error for the rest). It assumes the source moves with the expansion and ignores its "
        "own motion, which nearer than about 300 Mly can be as large; the effect on the time is under 1% nearer "
        "than 100 Mly, where the time is the distance in light years to that accuracy. Valid range: any distance "
        "on these tabs (the relation is exact for the cosmology; the farthest row filled is 207 Mly).",
        "The view draws the lines of these rows, and of GRB 170817A whose time has rested on a measured distance "
        "since the tab was made, dotted in Play (hybrasil/viz/bursts.py, travel_inferred).",
        "No other cell of the three tabs changed. No new external source was read: the inputs are the tabs' own "
        "Distance cells.",
        "Orange (inferred) cells after the revision: "
        + "; ".join(f"{t}: {v['orange']}" for t, v in log["tabs"].items()) + ". No Wikipedia-derived cell.",
    ]


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    write = "write" in sys.argv[1:]
    lst = json.loads(bld.LIST.read_text(encoding="utf-8"))
    old = {p["tab"]: p for p in json.loads(bld.PLAN.read_text(encoding="utf-8"))}
    plans = bld.tabs(lst)
    new = {p["tab"]: p for p in plans}
    for tab in REVISED:
        print(tab, json.dumps(changes(old[tab], new[tab]), ensure_ascii=False))
        assert len(new[tab]["rows"]) == len(old[tab]["rows"]), "a revision keeps the row count"
        assert len(new[tab]["headers"]) >= len(old[tab]["headers"]), "a revision never narrows a tab"
    other = [p["tab"] for p in plans if p["tab"] not in REVISED]
    assert all(old[t]["rows"] == new[t]["rows"] and old[t]["headers"] == new[t]["headers"] for t in other), other
    if not write:
        return
    gs, sid, api = sheets()
    meta = {s["properties"]["title"]: s["properties"] for s in
            api.get(spreadsheetId=sid, fields="sheets.properties").execute()["sheets"]}
    source = meta[bld.SYS]
    grey = {"style": "SOLID", "color": gs._hex_to_color(bld.GREY_RULE)}
    # Every tab is checked against the plan it was written from before any is touched.
    for tab in REVISED:
        o = old[tab]
        nrows, ncols = len(o["rows"]) + 1, len(o["headers"])
        live = api.values().get(spreadsheetId=sid, range=f"{q(tab)}!A1:{letter(ncols - 1)}{nrows}",
                                valueRenderOption="UNFORMATTED_VALUE").execute()["values"]
        assert len(live) == nrows, f"{tab}: {len(live)} rows live, {nrows} planned"
        for i, (got, want) in enumerate(zip(live, [o["headers"]] + o["rows"])):
            got = list(got) + [""] * (ncols - len(got))
            for j, (x, y) in enumerate(zip(got, want)):
                assert same(x, y), f"{tab} row {i + 1} {o['headers'][j]}: plan {y!r}, live {x!r}"
        assert meta[tab]["gridProperties"]["columnCount"] == ncols, f"{tab}: a column was added by hand"
    log = {"at": now(), "tabs": {}}
    for tab in REVISED:
        o, p, tid = old[tab], new[tab], meta[tab]["sheetId"]
        headers, rows = p["headers"], p["rows"]
        nrows, ncols, was = len(rows) + 1, len(headers), len(o["headers"])
        last = f"{letter(ncols - 1)}{nrows}"
        requests = [{"clearBasicFilter": {"sheetId": tid}}]
        if ncols > was:
            requests.append({"appendDimension": {"sheetId": tid, "dimension": "COLUMNS", "length": ncols - was}})
        requests += [
            {"copyPaste": {"source": gal.rng(source["sheetId"], 0, 1, 0, 1),
                           "destination": gal.rng(tid, 0, 1, 0, ncols), "pasteType": "PASTE_FORMAT"}},
            # Every note and every orange box goes: the marks are put back by name below.
            {"repeatCell": {"range": gal.rng(tid, 0, nrows, 0, ncols), "cell": {}, "fields": "note"}},
            {"updateBorders": {"range": gal.rng(tid, 1, nrows, 0, ncols), "top": grey, "bottom": grey, "left": grey,
                               "right": grey, "innerHorizontal": grey, "innerVertical": grey}},
            {"repeatCell": {"range": gal.rng(tid, 1, nrows, 0, ncols), "cell": {"userEnteredFormat": {
                "verticalAlignment": "TOP", "wrapStrategy": "CLIP"}},
                "fields": "userEnteredFormat.verticalAlignment,userEnteredFormat.wrapStrategy"}},
        ] + [{"updateDimensionProperties": {
            "range": {"sheetId": tid, "dimension": "COLUMNS", "startIndex": i, "endIndex": i + 1},
            "properties": {"pixelSize": bld.WIDE.get(h, 115)}, "fields": "pixelSize"}} for i, h in enumerate(headers)]
        api.batchUpdate(spreadsheetId=sid, body={"requests": requests}).execute()
        gs.invalidate_cache(sid)
        gs.update_cells(sid, {f"{q(tab)}!A1:{last}": [headers] + rows},
                        expect={f"{q(tab)}!A1": o["headers"][0], f"{q(tab)}!A2": o["rows"][0][0],
                                f"{q(tab)}!A{nrows}": o["rows"][-1][0]})
        api.batchUpdate(spreadsheetId=sid, body={"requests": [
            {"setBasicFilter": {"filter": {"range": gal.rng(tid, 0, nrows, 0, ncols)}}}]}).execute()
        orange, notes = bld.mark_and_check(gs, api, sid, p)
        log["tabs"][tab] = dict(changes(o, p), sheet_id=tid, rows=len(rows), cols=ncols, orange=orange, notes=notes)
    # The column table's rows for these tabs, found by their first words and rewritten whole.
    sp = api.values().get(spreadsheetId=sid, range=f"{q(bld.SP)}!A1:A200").execute()["values"]
    log["sp_rows"] = []
    fresh = []
    for row in bld.sp_column_rows(lst):
        head = row[0][:60]
        at = [i + 1 for i, r in enumerate(sp) if r and str(r[0])[:60] == head]
        if not at:
            fresh.append(row)                      # a row for columns this revision adds
            continue
        assert len(at) == 1, (head, at)
        gs.update_cells(sid, {f"{q(bld.SP)}!A{at[0]}:D{at[0]}": [row]},
                        expect={f"{q(bld.SP)}!A{at[0]}": sp[at[0] - 1][0]})
        log["sp_rows"].append(at[0])
    if fresh:
        log["sp_rows_added"] = gal.column_table_rows(gs, api, sid, meta, fresh)
    log["sp_block"] = gal.append_rows(gs, api, sid, bld.SP, revision_lines(log, lst))
    log["title"] = gs.rename_workbook(None, gs.versioned_title())
    gs.invalidate_cache(sid)
    bld.PLAN.write_text(json.dumps(plans, indent=1, ensure_ascii=False), encoding="utf-8")
    history = json.loads(bld.LOG.read_text(encoding="utf-8"))
    history.setdefault("revisions", []).append(log)
    bld.LOG.write_text(json.dumps(history, indent=1, ensure_ascii=False), encoding="utf-8")
    print("done:", json.dumps(log, ensure_ascii=False))


if __name__ == "__main__":
    main()
