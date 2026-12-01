# SPDX-FileCopyrightText: 2026 Cade Summers
# SPDX-License-Identifier: AGPL-3.0-or-later
"""Bring the 100 Nearest Galaxies tab, as it stands in the sheet, to a changed plan.json.

    python data/nearest_galaxies/revise.py "<what changed, one line>"          what it would do
    python data/nearest_galaxies/revise.py "<what changed, one line>" write    do it

`build.py` writes the tab once and aborts if it exists; this is the writer after that. A change
to the list or to an adopted value moves ranks and rows, so the tab is rewritten whole and its
boxes and notes redrawn by galaxy name, never patched cell by cell.

The guard: before anything is written the live tab must equal the committed snapshot's copy of
it cell for cell, so an edit made in the sheet since the last export is never overwritten, and
no galaxy on the tab may be missing from the plan. After the write every value, box and note is
read back (`build.mark_and_check`). Then: the Wikipedia sources rows are re-pointed at their
cells, the list's row of the Sources & Provenance column table is rewritten, a dated block is
appended there, the workbook is renamed, and the run is added to write_log.json. Re-export the
snapshot afterwards (`python -m hybrasil.data.export_snapshot`).
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import build  # noqa: E402
from build import DATE, LG, SP, TAB, WK, letter, now, q, rng, sheets  # noqa: E402

from hybrasil.data.snapshot import load_snapshot_workbook  # noqa: E402

LIST_ROW = f"{TAB}: the list"                    # the column table's row about the list itself
LEGEND = "100 NEAREST GALAXIES ("


def same(x, y) -> bool:
    x, y = ("" if v is None else v for v in (x, y))
    if isinstance(x, (int, float)) and isinstance(y, (int, float)):
        return abs(x - y) <= 1e-9 * max(1.0, abs(y))
    return x == y


def grid(values, ncols) -> list[list]:
    """A values block as full rows, trailing blank rows dropped."""
    rows = [list(r) + [""] * (ncols - len(r)) for r in values]
    while rows and all(c in ("", None) for c in rows[-1]):
        rows.pop()
    return rows


def differences(old: list[list], new: list[list], headers: list[str]) -> list[str]:
    """What the write changes, by galaxy: rows added, and cells that differ other than the rank."""
    was = {r[0]: r for r in old[1:]}
    out = []
    for r in new[1:]:
        if r[0] not in was:
            out.append(f"+ {r[0]} (rank {r[1]})")
            continue
        cells = [h for h, a, b in zip(headers, was[r[0]], r) if not same(a, b) and h != "Distance rank"]
        if cells:
            out.append(f"~ {r[0]}: {', '.join(cells)}")
    moved = sum(1 for r in new[1:] if r[0] in was and not same(was[r[0]][1], r[1]))
    out.append(f"{moved} rows change rank only or as well")
    return out


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    args = [a for a in sys.argv[1:] if a != "write"]
    write = "write" in sys.argv[1:]
    assert len(args) == 1 and args[0].strip(), __doc__
    what = args[0].strip()
    plan = json.loads(build.PLAN.read_text(encoding="utf-8"))
    lst = json.loads(build.LIST.read_text(encoding="utf-8"))
    headers, rows = plan["headers"], plan["rows"]
    ncols, nrows = len(headers), len(rows) + 1
    assert len({r[0] for r in rows}) == len(rows), "a galaxy is named twice"
    new = [headers] + rows
    col = {h: i for i, h in enumerate(headers)}

    snap = grid(load_snapshot_workbook()["tabs"][TAB], ncols)
    assert snap[0] == headers, "the plan's columns are not the tab's: a column change needs its own writer"
    gone = [r[0] for r in snap[1:] if r[0] not in {x[0] for x in rows}]
    assert not gone, f"on the tab and not in the plan: {gone}"
    diff = differences(snap, new, headers)
    print(f"{TAB}: {len(snap) - 1} rows -> {len(rows)} rows; {len(plan['inferred'])} orange cells; "
          f"{len(plan['wikipedia'])} pink cells")
    print("\n".join(diff))
    if not write:
        return

    gs, sid, api = sheets()
    meta = {s["properties"]["title"]: s["properties"] for s in
            api.get(spreadsheetId=sid, fields="sheets.properties").execute()["sheets"]}
    tid, have = meta[TAB]["sheetId"], meta[TAB]["gridProperties"]["rowCount"]
    old_last = f"{letter(ncols - 1)}{max(have, len(snap))}"
    live = grid(api.values().get(spreadsheetId=sid, range=f"{q(TAB)}!A1:{old_last}",
                                 valueRenderOption="UNFORMATTED_VALUE").execute().get("values", []), ncols)
    assert len(live) == len(snap), f"the live tab has {len(live)} rows, the snapshot {len(snap)}: export it first"
    for i, (a, b) in enumerate(zip(live, snap)):
        for j, (x, y) in enumerate(zip(a, b)):
            assert same(x, y), f"row {i + 1} {headers[j]}: the sheet holds {x!r}, the snapshot {y!r}. Nothing written."

    # Room for the new rows, dressed as the rows above them, then every mark cleared: a box or a
    # note belongs to a galaxy's cell, and the galaxies are about to move.
    requests = []
    if nrows > have:
        requests.append({"appendDimension": {"sheetId": tid, "dimension": "ROWS", "length": nrows - have}})
        requests.append({"copyPaste": {"source": rng(tid, 1, 2, 0, ncols), "destination": rng(tid, have, nrows, 0, ncols),
                                       "pasteType": "PASTE_FORMAT"}})
    grey = {"style": "SOLID", "color": gs._hex_to_color(build.GREY_RULE)}
    body = rng(tid, 1, max(nrows, have), 0, ncols)
    requests += [
        {"updateBorders": {"range": body, "top": grey, "bottom": grey, "left": grey, "right": grey,
                           "innerHorizontal": grey, "innerVertical": grey}},
        {"repeatCell": {"range": body, "cell": {}, "fields": "note"}},
        {"repeatCell": {"range": body, "cell": {"userEnteredFormat": {
            "verticalAlignment": "TOP", "wrapStrategy": "CLIP"}},
            "fields": "userEnteredFormat.verticalAlignment,userEnteredFormat.wrapStrategy"}},
        {"setBasicFilter": {"filter": {"range": rng(tid, 0, nrows, 0, ncols)}}},
    ]
    api.batchUpdate(spreadsheetId=sid, body={"requests": requests}).execute()
    last = f"{letter(ncols - 1)}{nrows}"
    gs.update_cells(sid, {f"{q(TAB)}!A1:{last}": new},
                    expect={f"{q(TAB)}!A{i + 1}": r[0] for i, r in enumerate(live)})
    orange, pink, notes, cell = build.mark_and_check(gs, api, sid, plan)

    # The Wikipedia sources tab names each pink cell by row and A1; the rows have moved.
    wiki = [w for w in plan["wikipedia"] if w.get("header") in col]
    wk = api.values().get(spreadsheetId=sid, range=f"{q(WK)}!A1:D600").execute().get("values", [])
    repoint, expect = {}, {}
    for w in wiki:
        label = f"{w['name']} -- {w['header']}"
        hits = [i for i, r in enumerate(wk, 1) if len(r) > 3 and r[0] == TAB and r[3] == label]
        assert len(hits) == 1, f"Wikipedia sources: {label} is listed {len(hits)} times"
        a1 = cell(f"{w['name']}|{w['header']}").split("!")[-1]
        repoint[f"{q(WK)}!B{hits[0]}:C{hits[0]}"] = [[re.sub(r"\D", "", a1), a1]]
        expect[f"{q(WK)}!D{hits[0]}"] = label
    if repoint:
        gs.update_cells(sid, repoint, expect=expect)

    # Sources & Provenance: the list's row of the column table, and a dated block.
    col_a = api.values().get(spreadsheetId=sid, range=f"{q(SP)}!A1:A200").execute()["values"]
    at = [i for i, r in enumerate(col_a, 1) if r and str(r[0]).startswith(LIST_ROW)]
    assert len(at) == 1, f"Sources & Provenance: {len(at)} rows start {LIST_ROW!r}"
    fresh = build.sp_column_rows(lst["cite"], lst["frame"])[0]
    gs.update_cells(sid, {f"{q(SP)}!A{at[0]}:D{at[0]}": [fresh]}, expect={f"{q(SP)}!A{at[0]}": col_a[at[0] - 1][0]})
    far = max(((r[0], float(r[col["Distance (kly)"]])) for r in rows), key=lambda x: x[1])
    sp = build.append_rows(gs, api, sid, SP, [
        "",
        f"100 NEAREST GALAXIES TAB REVISED, {DATE} (data/nearest_galaxies/revise.py, log write_log.json).",
        "What changed: " + what,
        f"The tab now holds {len(rows)} rows, every one ranked by distance from the Sun; the farthest is {far[0]}, "
        f"{far[1]:,.0f} kly. It was rewritten whole from data/nearest_galaxies/plan.json after the live tab was "
        "checked cell for cell against the last export, and read back cell for cell afterwards.",
        "Changed rows: " + "; ".join(d[2:] for d in diff if d[:1] in "+~") + ".",
        f"Orange (inferred) cells: {len(orange)}. Pink (Wikipedia) cells: {len(pink)}; their rows on the Wikipedia "
        "sources tab were re-pointed. The 27 NOV 2026 block above describes the tab as first written.",
    ])
    lv = api.values().get(spreadsheetId=sid, range=f"{q(LG)}!A1:A3000").execute().get("values", [])
    lg = [i for i, r in enumerate(lv, 1) if r and str(r[0]).startswith(LEGEND)]
    assert len(lg) == 1, f"Legend & Notes: {len(lg)} rows start {LEGEND!r}"
    legend = lv[lg[0] - 1][0]
    fixed = legend.replace("lists the hundred galaxies nearest the Sun, the Milky Way first, with where",
                           "lists the hundred galaxies nearest the Sun, the Milky Way first, and the few beyond them "
                           "out to M31, with where")
    if fixed != legend:
        gs.update_cells(sid, {f"{q(LG)}!A{lg[0]}": [[fixed]]}, expect={f"{q(LG)}!A{lg[0]}": legend})

    title = gs.rename_workbook(None, gs.versioned_title())
    gs.invalidate_cache(sid)
    log = json.loads(build.LOG.read_text(encoding="utf-8"))
    log.setdefault("revisions", []).append({
        "at": now(), "what": what, "rows": len(rows), "orange": len(orange), "pink": len(pink), "notes": len(notes),
        "changed": diff, "sp_list_row": at[0], "sp_block": sp, "wikipedia_rows_repointed": len(repoint),
        "legend_row": lg[0], "title": title, "farthest": far})
    build.LOG.write_text(json.dumps(log, indent=1, ensure_ascii=False), encoding="utf-8")
    print("done:", title, f"https://docs.google.com/spreadsheets/d/{sid}/edit#gid={tid}")


if __name__ == "__main__":
    main()
