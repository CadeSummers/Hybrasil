# SPDX-FileCopyrightText: 2026 Cade Summers
# SPDX-License-Identifier: AGPL-3.0-or-later
"""Corrections, step 2: rows that change tab.

    python write_moves.py          plan
    python write_moves.py write    move the rows, log, rename

GJ 4274 and GJ 518's Gaia DR4 candidates to Rejected: withdrawn by the paper's own second version. Castor Cc (alf Gem
Cc) from Planets to Unconfirmed: its discoverers call it a possible companion.
"""
import sys

from common import (API, DATE, ISO, PL, PN, RJ, SID, UN, WRITE, Wide, delete_rows, gs, load_log, mb, save_log)

STEP = "moves"
KERV = "Gaia Collaboration, Kervella et al. 2026, 'Gaia DR4: High-accuracy dynamics of the nearest stars' (arXiv:2612.03619)"
FLAGS = "Orbit data source / flags"


def withdrawn(star, what):
    return (f"WITHDRAWN BY ITS AUTHORS. {KERV}: {what} is in Table A.8 of version 1 and gone from version 2 (11 Dec 2026, "
            f"'correction of two candidate photocentric orbits'). Both versions were opened and compared on {DATE}. The row had "
            f"been added from version 1 on 13 Dec 2026. The star itself, {star}, is not in doubt.")


WOLF = ("Wolf et al. 2018, A&A 620, A72 (doi:10.1051/0004-6361/201833708), titled 'Possible substellar companions in "
        "low-mass eclipsing binaries', lists it among 'possible third bodies'; the Multiple Star Catalog marks the pair 'E*?'")
MOVES = [
    ("GJ 4274 (Gaia DR4 candidate)", UN, RJ, {"Confidence tier": "unlikely", "Rejected because": withdrawn("GJ 4274", "this orbit (L 788-34, P 5152 d)")},
     f"MOVED FROM UNCONFIRMED {DATE} (was tiered ambiguous). || "),
    ("GJ 518 (Gaia DR4 candidate)", UN, RJ, {"Confidence tier": "unlikely", "Rejected because": withdrawn("GJ 518", "this orbit (Wolf 489, P 7737 d)")},
     f"MOVED FROM UNCONFIRMED {DATE} (was tiered unlikely). || "),
    ("alf Gem Cc", PN, UN, {"Confidence tier": "ambiguous"},
     f"MOVED FROM PLANETS {DATE} (was tiered confirmed): NOT CONFIRMED. It is inferred from eclipse timing alone. {WOLF}. || "),
]


def move_spec(src, r, dst, over):
    """The typed cells of a row, re-keyed for another planet tab, with its notes and boxes."""
    row = src.row(r)
    spec = {h: row[h] for h in dst.h if h in src.col and not str(src.formula(r, h)).startswith("=")}
    spec.update(over)
    notes, orange = {}, {}
    for (_, h), (colour, note) in mb.marks(src, [r]).items():
        assert colour != mb.PINK, (row["Planet"], h, "pink")
        if h in dst.col and h not in over and (colour == mb.ORANGE or note):
            (orange if colour == mb.ORANGE else notes)[h] = note
    return spec, orange, notes


def main():
    log = load_log()
    assert STEP not in log["steps"]
    log.setdefault("moved", {})
    for name, src_t, dst_t, over, prefix in MOVES:
        src, dst = Wide(src_t), Wide(dst_t)
        r = src.find(name)
        assert name not in {x[0] for x in dst.v[1:] if x}
        over = {**over, "Vetting date / last updated": ISO, FLAGS: prefix + str(src.row(r)[FLAGS])}
        spec, orange, notes = move_spec(src, r, dst, over)
        print(f"{name}: {src_t} row {r} -> {dst_t}; {len(spec)} typed cells, orange {list(orange)}, notes {list(notes)}")
        if not WRITE:
            continue
        props = {s["properties"]["title"]: s["properties"] for s in API.get(spreadsheetId=SID, fields="sheets.properties").execute()["sheets"]}
        if dst.last_data_row() + 1 > props[dst_t]["gridProperties"]["rowCount"]:
            API.batchUpdate(spreadsheetId=SID, body={"requests": [{"appendDimension": {
                "sheetId": props[dst_t]["sheetId"], "dimension": "ROWS", "length": 10}}]}).execute()
            props[dst_t]["gridProperties"]["rowCount"] += 10
        sub = {"planet_rows": {}}
        mb.add_rows(dst_t, [((), spec, orange, notes, {})], props, sub)
        new = Wide(dst_t)
        n = new.find(name)
        # add_rows keeps the template row's formulas, and the template's radius can be a formula holding a number
        # ('=0.937285/...'): that is how one planet's radius reached 17 rows. Every typed cell is set from the source.
        fix = {new.a1(h, n): src.row(r).get(h, "") if h not in over else over[h] for h in new.h
               if h in src.col and not str(src.formula(r, h)).startswith("=") and not mb_same(new.row(n)[h], spec.get(h, ""))}
        rad = "Radius (R-Jup)"
        fix[new.a1(rad, n)] = src.row(r)[rad]
        gs.update_cells(SID, fix)
        log["moved"][name] = {"from": f"{src_t} row {r}", "to": f"{dst_t} row {n}"}
        save_log(log)
        delete_rows(src_t, [name], log, STEP)
        print("   moved to row", n)
    if not WRITE:
        print("PLAN only.")
        return
    pl = Wide(PL)
    upd = {pl.a1("Confirmed planets", i): 0 for i in pl.rows_of("alf Gem")}
    gs.update_cells(SID, upd, expect={k: 1 for k in upd})
    log["castor_rows"] = list(upd)
    log["steps"].append(STEP)
    log["title"] = gs.rename_workbook(None, gs.versioned_title())
    save_log(log)
    print("written:", log["title"])


def mb_same(a, b):
    from common import same
    return same(a, b)


if __name__ == "__main__":
    main()
