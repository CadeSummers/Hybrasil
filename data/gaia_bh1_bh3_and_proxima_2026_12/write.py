# SPDX-FileCopyrightText: 2026 Cade Summers
# SPDX-License-Identifier: AGPL-3.0-or-later
"""Gaia BH1, BH2 and BH3 on Gaia DR4's values, and Proxima's planets at Proxima's own distance (19 Dec 2026, the
owner's decision).

    python data/gaia_bh1_bh3_and_proxima_2026_12/write.py          what it would do; touches nothing
    python data/gaia_bh1_bh3_and_proxima_2026_12/write.py write    write the cells, their notes and boxes, record it, rename the workbook

Gaia BH1 to BH3 (100 Nearest Black Holes) held their discovery papers' mass, period and distance. They take Gaia DR4's
now, each from its row of the archive table gaiadr4.bh_two_body_orbit as data/gaia_dr4_black_holes/ read it on 18 Dec
2026, worked out by that directory's own `spec()`: the three rows are written the way BH4 to BH26 were. What each row
held before stays on it: in Mass detail, Distance basis, Source and Checked, and in a hover note on every changed cell.
The position is left as it was (README.md). No row changes place: each stays between the same two neighbours.

Proxima Cen b, c and d showed 4.344 ly, Alpha Centauri AB's distance: Distance (ly) on the planet tabs is a formula that
looks the row's host system up on Systems within 100 ly, and their host system is alf Cen A. The star's own rows were
corrected to Gaia DR3's 4.2465 on 17 Dec 2026 (data/corrections_2026_12/); here the three formulas are replaced by that
value, each kept in write_log.json and named in the cell's hover note. The Systems row is right for Alpha Centauri AB
and is not touched.
"""
import datetime
import importlib.util
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "corrections_2026_12"))
from common import API, BH, PN, RL, SID, SP, UN, Wide, gs, q, same  # noqa: E402
from fill import letter  # noqa: E402

_spec = importlib.util.spec_from_file_location("gaia_dr4_write", HERE.parent / "gaia_dr4_black_holes" / "write.py")
dr4 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(dr4)

TODAY = datetime.date.today()
DATE, ISO = f"{TODAY.day} {TODAY:%b %Y}", TODAY.isoformat()
READ = dr4.DATE                                         # the day the archive table was read: 18 Dec 2026
WRITE = "write" in sys.argv[1:]
LOGF = HERE / "write_log.json"
ORANGE = gs.INFERRED_BORDER[2:]
# What each row held, to be found there before anything is written, and the paper those values agree with: the
# citation is the row's verified source (hybrasil/data/object_sources.json), the agreement its Checked cell's.
HELD = {
    "Gaia BH1": dict(n=1, pc=477, ly=1555.77, mass=9.62, period=185.59,
                     paper="El-Badry et al. 2023, MNRAS 518, 1057",
                     said="its mass and period; 477 pc is Nagarajan & El-Badry's Table 1, and the discovery paper prints 480 pc"),
    "Gaia BH2": dict(n=2, pc=1160, ly=3783.41, mass=8.94, period=1276.7,
                     paper="El-Badry et al. 2023, MNRAS 521, 4323", said="all three, as does Nagarajan & El-Badry's Table 1"),
    "Gaia BH3": dict(n=3, pc=590.6, ly=1926.28, mass=32.7, period=4253.1,
                     paper="Gaia Collaboration (Panuzzo et al.) 2024, A&A 686, L2", said="all three"),
}
# Proxima: Gaia DR3 parallax, as the 17 Dec correction of the star's own rows took it (corrections_2026_12/write_log.json).
PLX, PLX_ERR, PROXIMA_LY, AB_LY = 768.0665, 0.0499, 4.2465, 4.344
PROXIMA = [(UN, "Proxima Cen c"), (PN, "Proxima Cen b"), (PN, "Proxima Cen d")]
LOOKUP = "=ARRAY_CONSTRAIN(ARRAYFORMULA(IFERROR(INDEX('Systems within 100 ly'!$D$2:$D$528,MATCH($B"   # the cells' formula


def black_holes(t):
    """[(name, column, old, new, hover note or None)] for the three rows, and each row's new orange cell."""
    import csv
    table = {r["gaia_black_hole_name"]: r for r in csv.DictReader(
        open(HERE.parent / "gaia_dr4_black_holes" / "gaiadr4_bh_two_body_orbit.csv", encoding="utf-8"))}
    order = [(t.row(r)[t.h[0]], t.row(r)["Distance (pc)"]) for r in range(2, len(t.v) + 1)]
    edits, boxed, facts = [], [], {}
    for name, held in HELD.items():
        arch = table[f"Gaia-BH{held['n']}"]
        assert arch["confidence_level"] == "1" and arch["gaia_black_hole_candidate_id"] == f"Gaia-BHOI-00{held['n']}"
        made, new, notes = dr4.spec(arch, True)             # checks the corrected parallax against the paper's Table 1
        assert made == name
        r = t.find(name)
        row = t.row(r)
        for h, k in (("Distance (pc)", "pc"), ("Distance (ly)", "ly"), ("Mass (Msun)", "mass"), ("Orbital period (days)", "period")):
            assert same(row[h], held[k]), (name, h, row[h], held[k])
        assert row["Status"] == "Confirmed" and row["Distance basis"] == "Gaia orbital distance, rounded."
        # The row keeps its place: still farther than the row above it and nearer than the row below.
        i = [n for n, _ in order].index(name)
        assert order[i - 1][1] < new["Distance (pc)"] < order[i + 1][1], (name, order[i - 1], new["Distance (pc)"], order[i + 1])
        # The position is left alone; Gaia DR4's is the same star, a little along its proper motion.
        off = max(abs(new["RA (deg, ICRS)"] - row["RA (deg, ICRS)"]), abs(new["Dec (deg, ICRS)"] - row["Dec (deg, ICRS)"])) * 3600
        assert off < 0.1, (name, off)
        lon, lat = row["Galactic longitude l (deg)"], row["Galactic latitude b (deg)"]
        assert [same(a, b) for a, b in zip(dr4.xyz(lon, lat, row["Distance (ly)"]), (row[h] for h in dr4.XYZ))] == [True] * 3
        was = f"{held['mass']} Msun, {held['period']} d, {held['pc']} pc ({held['ly']} ly)"
        values = {
            "Distance (pc)": new["Distance (pc)"], "Distance (ly)": new["Distance (ly)"],
            "Mass (Msun)": new["Mass (Msun)"], "Orbital period (days)": new["Orbital period (days)"],
            **dict(zip(dr4.XYZ, dr4.xyz(lon, lat, new["Distance (ly)"]))),
            "Mass detail or limit": f"{new['Mass detail or limit']}. Until {DATE} the tab held {row['Mass detail or limit']}, "
                                    f"which agrees with {held['paper']}.",
            "Distance basis": f"{new['Distance basis']} Until {DATE} the tab held {held['pc']} pc: "
                              f"'{row['Distance basis']}'",
            "Notes": f"{row['Notes']} Gaia DR4 source {arch['source_id']}; {arch['gaia_black_hole_candidate_id']} in the "
                     "archive table gaiadr4.bh_two_body_orbit.",
            "Source": f"{dr4.CITE}, confidence level 1 (solid). Before {DATE}, for the values held until then: {row['Source']}",
            "Checked": f"UPDATED {DATE} on the owner's decision: mass, period and distance are Gaia DR4's "
                       f"(gaiadr4.bh_two_body_orbit, read {READ}; its corrected parallax agrees with Table 1 of "
                       f"arXiv:2612.04279). EARLIER VALUES, held until then: {was}. {held['paper']} gives {held['said']}. "
                       f"The position is still the owner's sheet's; Gaia DR4's is {off:.3f} arcsec from it. "
                       f"What the December 2026 check found for the earlier values: {row['Checked']}",
            "Links": f"{row['Links']}\nMazeh et al. 2026: {dr4.PAPER}\nGaia archive: {dr4.ARCHIVE}",
        }
        hover = {
            "Distance (pc)": f"{dr4.N_PC}\n\nUPDATED {DATE} to Gaia DR4: was {held['pc']} ('{row['Distance basis']}').",
            "Mass (Msun)": f"UPDATED {DATE} to Gaia DR4's m2 (gaiadr4.bh_two_body_orbit, read {READ}): was {held['mass']} "
                           f"({row['Mass detail or limit']}), which agrees with {held['paper']}.",
            "Orbital period (days)": f"UPDATED {DATE} to Gaia DR4's period (gaiadr4.bh_two_body_orbit, read {READ}): was "
                                     f"{held['period']}, which agrees with {held['paper']}.",
        }
        for h, v in values.items():
            assert not str(t.formula(r, h)).startswith("="), (name, h)
            assert not same(row[h], v), (name, h, "nothing to change")
            edits.append((name, h, row[h], v, hover.get(h)))
        boxed.append((name, "Distance (pc)"))
        facts[name] = dict(new={h: values[h] for h in ("Distance (pc)", "Distance (ly)", "Mass (Msun)", "Orbital period (days)")},
                           detail=new["Mass detail or limit"], basis=new["Distance basis"], offset_arcsec=round(off, 3), was=was)
    return edits, boxed, facts


def proxima(tabs):
    edits = []
    assert round(1000 / PLX * 3.261563777, 4) == PROXIMA_LY
    for title, name in PROXIMA:
        t = tabs[title]
        r = t.find(name)
        row = t.row(r)
        assert row["Planet-host star"] == "Proxima Cen" and same(row["Distance (ly)"], AB_LY), (name, row["Distance (ly)"])
        formula = str(t.formula(r, "Distance (ly)"))
        assert formula.startswith(LOOKUP) and row["Host system (primary star)"] == "alf Cen A", (name, formula)
        edits.append((title, name, "Distance (ly)", AB_LY, PROXIMA_LY,
                      f"CORRECTED {DATE}: was {AB_LY}, Alpha Centauri AB's distance, by this column's formula (the "
                      f"distance Systems within 100 ly gives the host system, alf Cen A). A value now, not the formula: "
                      f"Proxima's own, Gaia DR3 parallax {PLX} +/- {PLX_ERR} mas, so {PROXIMA_LY} ly, as its star's rows "
                      "hold since 17 Dec 2026.", formula))
    return edits


def sp_lines(facts):
    out = [
        f"GAIA BH1, BH2 AND BH3 ON GAIA DR4'S VALUES ({DATE}, the owner's decision; data/gaia_bh1_bh3_and_proxima_2026_12/). "
        f"Source: {dr4.CITE} ({dr4.PAPER}); the Gaia archive ({dr4.ARCHIVE}), the table as read {READ} "
        "(data/gaia_dr4_black_holes/gaiadr4_bh_two_body_orbit.csv).",
        "  100 Nearest Black Holes: the three rows held their discovery papers' mass, period and distance; they now hold the "
        "archive table's, worked out exactly as Gaia BH4 to BH26 were on 18 Dec. No rank changed and no row moved.",
    ]
    for name, f in facts.items():
        n = f["new"]
        out.append(f"  {name}: {n['Mass (Msun)']} Msun ({f['detail']}), {n['Orbital period (days)']} d, {n['Distance (pc)']} pc "
                   f"({n['Distance (ly)']} ly). {f['basis']} EARLIER, held until {DATE}: {f['was']}; {HELD[name]['paper']} gives "
                   f"{HELD[name]['said']}. The earlier values stay on the row, in Mass detail, Distance basis, Source, "
                   "Checked and the cells' hover notes.")
    out += [
        "  INFERRED (orange): Distance (pc) = 1000 / (the Gaia DR4 parallax less the table's tentative parallax bias, in mas), "
        "newly boxed on these three rows; Distance (ly) = Distance (pc) x 3.261563777; X, Y, Z = Distance (ly) x the unit "
        "vector toward the row's own (l, b), which did not change. Arithmetic on the archive's values and no fitted relation, "
        "so no scatter of its own: the parallax error (under 1 per cent on all three) carries straight through. No distance "
        "prior. Valid for as long as the table's parallax and its tentative bias stand.",
        "  Not changed: RA, Dec, l and b. They are the owner's sheet's Gaia DR3 position; Gaia DR4's is the same star within "
        f"{max(f['offset_arcsec'] for f in facts.values())} arcsec. HOW TO VERIFY: SELECT m2, m2_lower, m2_upper, period, "
        "parallax, tentative_parallax_bias FROM gaiadr4.bh_two_body_orbit WHERE gaia_black_hole_name IN ('Gaia-BH1', "
        "'Gaia-BH2', 'Gaia-BH3').",
        f"PROXIMA'S PLANETS AT PROXIMA'S OWN DISTANCE ({DATE}, the owner's decision). Unconfirmed within 100 ly: Proxima Cen c; "
        f"Planets within 100 ly: Proxima Cen b and d. Distance (ly) {AB_LY} -> {PROXIMA_LY}. The old value was Alpha Centauri "
        "AB's: the column is a formula that looks the host system (alf Cen A) up on Systems within 100 ly, and on these three "
        "cells it is replaced by a value (the formulas are kept in that directory's write_log.json; the Systems row is right "
        f"for Alpha Centauri AB and is unchanged). Gaia DR3 parallax {PLX} +/- {PLX_ERR} mas (source 5853498713190525696), so {PROXIMA_LY} ly: the value the "
        "star's own rows took on 17 Dec 2026 (Multi-stars, Known within 100ly, and BLC1 on Special Objects). The owner named "
        "Proxima Cen c; b and d held the same value and were corrected with it, so the three agree. Catalogue distance (ly) on "
        "Proxima Cen c is left at what that catalogue gave.",
    ]
    return out


def main():
    log = json.loads(LOGF.read_text("utf-8")) if LOGF.exists() else {}
    assert not log.get("title"), f"already written: {log['title']}"
    tabs = {title: Wide(title) for title in (BH, UN, PN)}
    bh_edits, boxed, facts = black_holes(tabs[BH])
    edits = [(BH, *e) for e in bh_edits] + proxima(tabs)
    upd, exp, hover, record = {}, {}, {}, []
    for title, name, column, old, new, note, *formula in edits:
        t = tabs[title]
        r = t.find(name)
        a1 = t.a1(column, r)
        upd[a1], exp[a1], exp[t.a1(t.key, r)] = new, old, name          # the right row, holding what it held
        if note:
            hover[a1] = note
        record.append(dict(tab=title, name=name, column=column, cell=a1.split("!")[1], old=old, new=new,
                           **({"old_formula": formula[0]} if formula else {})))
        print(f"  {title[:26]:26} {name:14} {column[:24]:24} {str(old)[:44]!r} -> {str(new)[:70]!r}")
    box = [tabs[BH].a1(h, tabs[BH].find(name)) for name, h in boxed]
    text = sp_lines(facts)
    changed = {
        BH: "Gaia BH1, BH2 and BH3 take Gaia DR4's mass, period and distance (gaiadr4.bh_two_body_orbit); their earlier "
            "values stay on each row. No rank changed",
        UN: f"Proxima Cen c: Distance {AB_LY} -> {PROXIMA_LY} ly, Proxima's own (Gaia DR3), not Alpha Centauri AB's",
        PN: f"Proxima Cen b and d: Distance {AB_LY} -> {PROXIMA_LY} ly, Proxima's own (Gaia DR3), not Alpha Centauri AB's",
        SP: "Entries for Gaia BH1 to BH3 on Gaia DR4's values and for the distance of Proxima's planets"}
    print(f"{len(upd)} cells; {len(hover)} hover notes; boxed orange: {box}")
    print("\n".join(text))
    if not WRITE:
        print("PLAN only.")
        return
    rl = Wide(RL)                                                       # looked at before anything is written
    rupd, rexp = {}, {}
    for tab, what in changed.items():
        k = rl.find(tab)
        rexp[rl.a1("Tab", k)] = tab
        rupd[rl.a1("Last changed", k)], rupd[rl.a1("What changed", k)] = ISO, what
    sp = lambda: API.get(spreadsheetId=SID, ranges=[f"{q(SP)}!A1"],                             # noqa: E731
                         fields="sheets(properties(sheetId,gridProperties))").execute()["sheets"][0]["properties"]
    end = sp()["gridProperties"]["rowCount"]
    assert gs.read_cells(SID, [f"{q(SP)}!A{end}"])[f"{q(SP)}!A{end}"][0][0].strip()
    earlier = {}
    for title in {a1.split("!")[0] for a1 in hover}:
        for a1 in (a for a in hover if a.split("!")[0] == title):
            earlier.update({a1: n for n in gs.get_notes(SID, a1).values()})
    gs.update_cells(SID, upd, expect=exp, value_input="RAW")
    # From here on nothing stops the run: the values are in, so the edit is finished and what is off is reported.
    gs.set_note(SID, {a1: n + (f"\n\nEarlier note: {earlier[a1]}" if earlier.get(a1) else "") for a1, n in hover.items()})
    gs.set_border(SID, box, gs.INFERRED_BORDER)
    wrong = []
    for a1 in box:
        sides = next(iter(gs.get_borders(SID, a1).values()), {})
        if {c for c, _ in sides.values()} != {ORANGE} or len(sides) != 4:
            wrong.append(f"{a1}: not boxed orange on four sides: {sides}")
    gs.update_cells(SID, rupd, expect=rexp)
    meta = sp()
    end = meta["gridProperties"]["rowCount"]
    API.batchUpdate(spreadsheetId=SID, body={"requests": [{"appendDimension": {
        "sheetId": meta["sheetId"], "dimension": "ROWS", "length": len(text)}}]}).execute()
    a, z = end + 1, end + len(text)
    gs.update_cells(SID, {f"{q(SP)}!A{a}:A{z}": [[x] for x in text]}, expect={f"{q(SP)}!A{i}": "" for i in (a, z)})
    log.update(edits=record, earlier_notes={k.split("!")[1]: v for k, v in earlier.items()}, boxed=[b.split("!")[1] for b in box],
               research_log=changed, sp_rows=[a, z], wrong=wrong, title=gs.rename_workbook(None, gs.versioned_title()))
    LOGF.write_text(json.dumps(log, indent=1, ensure_ascii=False), encoding="utf-8")
    gs.invalidate_cache(SID)
    print("written:", log["title"])
    print(f"{gs.spreadsheet_url(SID)}#gid={gs._sheet_ids(SID)[BH]}&range=A{tabs[BH].find('Gaia BH1')}")
    for line in wrong:
        print("CHECK BY HAND:", line)


if __name__ == "__main__":
    main()
