# SPDX-FileCopyrightText: 2026 Cade Summers
# SPDX-License-Identifier: AGPL-3.0-or-later
"""Shared by the December 2026 refresh's writers: tabs, a row move between planet tabs, provenance lines.

Row adds go through data/star_counts/migrate_bds.add_rows (a template row's formulas and formats, the
values typed over them), as data/gj229/add_gj229_b.py did.
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "data" / "four_plus_stars"))
sys.path.insert(0, str(ROOT / "data" / "star_counts"))
from hybrasil.data import google_sheets as gs  # noqa: E402
import migrate_bds as mb  # noqa: E402
from fill import letter, q  # noqa: E402

SID, API = mb.SID, mb.API
SY, PN, UN, EX, SP = mb.SY, mb.PN, mb.UN, mb.EX, mb.SP
RJ, MS, PL, RL = "Rejected candidates", "Multi-stars within 100 ly", "Planetless 4+ Stars", "Research log"
DATE, ISO = "13 Dec 2026", "2026-12-13"
OUT = HERE / "agent_output"
LOGF = HERE / "write_log.json"


def load_log():
    return json.loads(LOGF.read_text(encoding="utf-8")) if LOGF.exists() else {}


def save_log(log):
    LOGF.write_text(json.dumps(log, indent=1, ensure_ascii=False, default=str), encoding="utf-8")


def tab(title):
    return mb.Tab(title, "System / Host" if title in (SY, MS, PL) else "Exomoon" if title == EX else "Planet")


def props():
    return {s["properties"]["title"]: s["properties"] for s in
            API.get(spreadsheetId=SID, fields="sheets.properties").execute()["sheets"]}


def move_spec(src, r, dst, overrides):
    """The typed cells of a row, re-keyed for another planet tab, with its notes and orange boxes."""
    row = src.row(r)
    spec = {h: row[h] for h in dst.h if h in src.col and not str(src.formula(r, h)).startswith("=")}
    spec.update(overrides)
    notes_h, orange_h, pink = {}, {}, []
    for (_, h), (colour, note) in mb.marks(src, [r]).items():
        if h not in dst.col or h in overrides:
            continue
        if colour == mb.ORANGE:
            orange_h[h] = note
        elif note:
            notes_h[h] = note
        if colour == mb.PINK:
            pink.append(h)
    return spec, orange_h, notes_h, pink


def delete_row(t, name):
    """Delete the row whose first cell is name, found afresh by name."""
    t2 = tab(t.title)
    r = t2.find(name, t2.h[0])
    API.batchUpdate(spreadsheetId=SID, body={"requests": [{"deleteDimension": {"range": {
        "sheetId": gs._sheet_ids(SID)[t.title], "dimension": "ROWS", "startIndex": r - 1, "endIndex": r}}}]}).execute()
    gs.invalidate_cache(SID)
    assert name not in [x[0] for x in tab(t.title).v[1:] if x]
    return r


def freeze(sy, r, headers):
    """Systems cells that look a value up on a planet tab, typed as the value they show now."""
    upd, exp = {}, {}
    for h in headers:
        if str(sy.formula(r, h)).startswith("="):
            upd[sy.a1(h, r)] = sy.row(r)[h]
    if upd:
        exp[sy.a1("System / Host", r)] = sy.row(r)["System / Host"]
    return upd, exp


def append_sp(lines):
    """Append lines to Sources & Provenance: grow the grid, then write by explicit range (never values.append)."""
    meta = API.get(spreadsheetId=SID, ranges=[f"{q(SP)}!A1"], fields="sheets(properties(sheetId,gridProperties))"
                   ).execute()["sheets"][0]["properties"]
    end = meta["gridProperties"]["rowCount"]
    assert gs.read_cells(SID, [f"{q(SP)}!A{end}"])[f"{q(SP)}!A{end}"][0][0].strip()
    s0, s1 = end + 1, end + len(lines)
    API.batchUpdate(spreadsheetId=SID, body={"requests": [{"appendDimension": {
        "sheetId": meta["sheetId"], "dimension": "ROWS", "length": len(lines)}}]}).execute()
    gs.update_cells(SID, {f"{q(SP)}!A{s0}:A{s1}": [[x] for x in lines]},
                    expect={f"{q(SP)}!A{i}": "" for i in (s0, s1)})
    return [s0, s1]


def fix_distance(title, names):
    """mb.add_rows writes the Distance lookup against Systems column C, which was Distance until the
    Nicknames column went in (26 Nov 2026). Point the new rows at column D, as every older row does."""
    t = tab(title)
    upd = {}
    for n in names:
        r = t.find(n)
        f = str(t.formula(r, "Distance (ly)"))
        if "$C$2:$C$" in f:
            upd[t.a1("Distance (ly)", r)] = f.replace("$C$2:$C$", "$D$2:$D$")
    if upd:
        gs.update_cells(SID, upd, value_input="USER_ENTERED")
    return list(upd)
