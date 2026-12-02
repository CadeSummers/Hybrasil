# SPDX-FileCopyrightText: 2026 Cade Summers
# SPDX-License-Identifier: AGPL-3.0-or-later
"""Rewrite the FRB and GRB tabs in place from list.json, after `build.py` made them.

    python data/bursts/revise.py          what it would do; touches nothing
    python data/bursts/revise.py write    rewrite the two tabs, re-mark them, record it, rename the workbook

`build.py` adds the tabs and refuses where they exist. This is the path for a later change
to their rows or columns (1 Dec 2026: the GRB rulings, the FRB discovery-burst columns;
6 Dec 2026: what each distance rests on, the cells Greiner's table fills, and Links).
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
    rep = lst["report"]
    book = json.loads((HERE / "research" / "links.json").read_text(encoding="utf-8"))
    moved = [(n, d[0], d[1]) for n, _, _, d, _ in rep["grb_traced"] if isinstance(d, list)]
    insecure = [t["name"] for t in json.loads((HERE / "research" / "grb_redshift_sources.json").read_text(
        encoding="utf-8"))["bursts"] if not t["secure"]]
    n_links = sum(len(r["links"]) for k in ("frb", "grb", "flare") for r in lst[k])
    return [
        "",
        f"BURST TABS: WHAT EACH DISTANCE RESTS ON, AND LINKS, {bld.DATE} (data/bursts/revise.py, log write_log.json).",
        "Why: 57 rows carried a distance from the owner's sheet with no redshift and no citation ('Distance adopted "
        "from original atlas'), 36 gamma-ray bursts had no Found by, 7 no duration, and no row had an address a "
        "reader could open.",
        f"{bld.GRB_TAB}, new column Redshift source: each of the {len(rep['grb_traced'])} bursts with no redshift on "
        "the owner's sheet was traced to the GCN circular or paper that measured it, every one opened on 2 DEC 2026 "
        "(data/bursts/research/grb_redshift_sources.json). The published redshift is now in Redshift z and the "
        "distance is its comoving distance; the owner's distance is kept where the two agree to 1 Mly or 0.2%, and "
        "recomputed for " + (", ".join(f"{n} ({a:,.0f} to {b:,.0f} Mly)" for n, a, b in moved) or "none") + ". GRB "
        "170817A keeps a measured distance of its host, NGC 4993 (40.7 Mpc, surface brightness fluctuations, Cantiello "
        "et al. 2018), with no Redshift z. For the fifty rows that had a redshift, the cell names the owner's "
        "catalogue and says whether GRBweb and Greiner's table give the same value.",
        "A redshift that is a galaxy's, where the burst's link to that galaxy is in doubt, says 'Not secure' and why "
        "in Redshift source: " + ", ".join(insecure) + ". Distance confidence is unchanged from the owner's sheet.",
        f"{bld.FRB_TAB}, new column Distance source: the paper whose redshift the distance comes from, and for the "
        "seven sources with no redshift the paper that gives the host's distance and how it was measured "
        "(data/bursts/research/frb_distance_sources.json): " + "; ".join(
            f"{n} {a:g} Mly (paper {b:g})" for n, a, b, _, _ in rep["frb_direct"]) + ". Each agrees with the owner's "
        "value to 5% or lies in the published range, and the owner's value is kept.",
        f"{bld.GRB_TAB}, Found by: Greiner's table flags a short burst 'S' and an X-ray flash 'X' after its name, "
        "which hid 34 bursts from the first match; matched without the flag, every row but one has his instrument. "
        "GRB 261010A, not yet in his table: Swift, from GCN 45889 as GCN 45912 cites it. Duration T90: GRB 030329, GRB "
        "031203, GRB 050709, XRF 020903 and GRB 250806A from the circular or paper in T90 source; GRB 150518A and GRB "
        "251129A have no published T90, and T90 source says what was reported (data/bursts/research/grb_t90.json).",
        f"All three tabs, new column Links: {n_links} 'label: address' lines, built from each row's own source cells "
        f"by data/bursts/links.py. {len(book['papers'])} journal papers are linked by DOI, looked up at Crossref and "
        "kept only where one record has the cited journal, volume and first page; "
        f"{len(book['unresolved'])} citations had no such record and stay unlinked ("
        + "; ".join(book["unresolved"]) + f"). {book['checked']}.",
        "RESOURCES USED for the burst tabs, with where to open them:",
        "GCN circulars, NASA General Coordinates Network: https://gcn.nasa.gov/circulars (a circular is "
        "https://gcn.nasa.gov/circulars/<number>)",
        "J. Greiner's table of localized GRBs and his page for each burst: https://www.mpe.mpg.de/~jcg/grbgen.html",
        "GRBweb summary table (IceCube): https://user-web.icecube.wisc.edu/~grbweb_public/Summary_table.txt",
        "Wang & Fang 2026, Table A1: https://arxiv.org/abs/2611.31805 ; Zhang et al. 2026, Appendix A: "
        "https://arxiv.org/abs/2606.29761",
        "CHIME/FRB Catalog 2: https://arxiv.org/abs/2601.09399 ; CHIME/KKO Outrigger catalogue: "
        "https://arxiv.org/abs/2502.11217 ; Shannon et al. 2025: https://arxiv.org/abs/2408.02083 ; Law et al. 2024: "
        "https://arxiv.org/abs/2307.03344",
        "Transient Name Server (an FRB source is https://www.wis-tns.org/object/FRB<name>): https://www.wis-tns.org",
        "McGill Online Magnetar Catalog: https://www.physics.mcgill.ca/~pulsar/magnetar/main.html",
        "Crossref, for each paper's DOI: https://api.crossref.org ; arXiv, for each paper read: https://arxiv.org",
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
