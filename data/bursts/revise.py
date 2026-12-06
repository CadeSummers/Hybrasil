# SPDX-FileCopyrightText: 2026 Cade Summers
# SPDX-License-Identifier: AGPL-3.0-or-later
"""Rewrite the FRB and GRB tabs in place from list.json, after `build.py` made them.

    python data/bursts/revise.py          what it would do; touches nothing
    python data/bursts/revise.py write    rewrite the two tabs, re-mark them, record it, rename the workbook

`build.py` adds the tabs and refuses where they exist. This is the path for a later change
to their rows or columns (1 Dec 2026: the GRB rulings, the FRB discovery-burst columns;
6 Dec 2026: what each distance rests on, the cells Greiner's table fills, and Links;
4 Dec 2026: a light-travel time for every row, `revision_lines` being each revision's own text;
6 Dec 2026: two candidate flares added to the flares tab, the one tab a revision may lengthen, `GROWS`).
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
GROWS = (bld.FLARE_TAB,)               # a tab that is not a nearest hundred, so a revision may add rows to it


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
    added = [r for r in lst["flare"] if r["name"] in log["tabs"][bld.FLARE_TAB]["rows_added"]]
    return [
        "",
        f"MAGNETAR GIANT FLARES: TWO CANDIDATES ADDED, {bld.DATE} (data/bursts/revise.py, log write_log.json).",
        "Why: the owner's pulsar and magnetar research of 5 Dec 2026 lists six extragalactic giant-flare "
        "candidates (data/nearest_pulsars_and_magnetars/magnetar_flare_event_candidates.json); the tab held four. "
        f"The owner ruled on 5 Dec that the other two go on it. The tab now holds {len(lst['flare'])} rows.",
        *(f"{r['name']} ({r['date']}), {r['host']}, Confidence candidate. Distance {r['kly']:g} kly "
          f"({r['kly_low']:g} to {r['kly_high']:g}): {r['distance_source']}. Position: {r['position']}. Event "
          f"source: {r['cite']}. Light-travel time {r['lookback_kyr']:g} kyr." for r in added),
        "Read 6 Dec 2026. GRB 070222: Burns et al. 2021 (ApJL 907, L28, arXiv:2101.05144, full text searched) "
        "describe it in their Appendix B ('detected by Konus-Wind, HEND on Mars Odyssey, and both SPI-ACS and "
        "PICsIT on INTEGRAL ... a localization with a 90% containment region of 0.004 deg^2'), associate it to "
        "M83, tabulate a false alarm rate of 7.8e-6 and 4.5 Mpc, and note 'two distinct but overlapping pulses, "
        "which is not known to occur from galactic events'. Their 4.5 Mpc names no source; the tab's 4.5 +/- 0.3 "
        "Mpc is Thim et al. 2003 (ApJ 590, 256, abstract read: distance modulus 28.25 +/- 0.15), the same figure. "
        "M83's centre is SIMBAD's, through the CfA Sesame resolver.",
        "GRB 180128A: Trigg et al. (A&A 694, A323, 2025; read as arXiv:2311.09362 v1, full text searched; the "
        "journal's page refuses automated readers, so the published numbers were NOT checked against it). "
        "'GRB 180128A triggered GBM on January 28th, 2018 at 05:09:56.60 UT', 'standing out against the "
        "background distribution at 3.3 sigma significance'; 'The IPN refined the localization to 9.3 deg^2, "
        "which is centered on NGC 253'. The paper adopts 3.7 Mpc for NGC 253; the tab takes the galaxy as GRB "
        "200415A's row does, 3.5 +/- 0.2 Mpc (Radburn-Smith et al. 2011), so two flares of one galaxy are at one "
        "distance. Position: the galaxy's centre, as that row has it.",
        "Confidence: high that each is its paper's candidate; LOW that either is a magnetar giant flare (Confidence "
        "'candidate'). GRB 180128A's error region is 9.3 square degrees. Neither has an identified magnetar.",
        "INFERRED (orange) on the two rows, as on the others: Distance rank, Distance (kly) and its range, "
        "Light-travel time, Galactic l and b, X Y Z. Distance rank now runs: "
        + ", ".join(f"{r['rank']} {r['name']}" for r in lst["flare"]) + ". Apart from the ranks of the rows "
        "beyond GRB 200415A, no other cell of the three tabs changed.",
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
        grown = len(new[tab]["rows"]) - len(old[tab]["rows"])
        assert grown == 0 or (grown > 0 and tab in GROWS and not changes(old[tab], new[tab])["rows_removed"]),             "a revision keeps the row count, but for a tab that may grow"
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
        old_rows = len(o["rows"]) + 1
        last = f"{letter(ncols - 1)}{nrows}"
        requests = [{"clearBasicFilter": {"sheetId": tid}}]
        if nrows > old_rows:
            assert meta[tab]["gridProperties"]["rowCount"] == old_rows, f"{tab}: a row was added by hand"
            requests.append({"appendDimension": {"sheetId": tid, "dimension": "ROWS", "length": nrows - old_rows}})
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
                                f"{q(tab)}!A{old_rows}": o["rows"][-1][0],
                                **({f"{q(tab)}!A{nrows}": ""} if nrows > old_rows else {})})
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
