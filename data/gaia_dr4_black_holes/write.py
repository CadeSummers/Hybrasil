# SPDX-FileCopyrightText: 2026 Cade Summers
# SPDX-License-Identifier: AGPL-3.0-or-later
"""Add Gaia DR4's dormant black holes to the two black hole tabs (18 Dec 2026, the owner's decision).

    python data/gaia_dr4_black_holes/write.py          what it would do; touches nothing
    python data/gaia_dr4_black_holes/write.py write    insert the rows, re-rank both tabs, record it, rename the workbook

Source: Gaia Collaboration (Mazeh et al.) 2026, "Gaia Data Release 4: Dormant black holes discovered in binaries",
arXiv:2612.04279, and its archive table gaiadr4.bh_two_body_orbit (126 rows, saved here as read on 18 Dec 2026).

- confidence_level 1, the paper's 26 "solid" black holes: the 23 new ones (Gaia BH4 to BH26) go on 100 Nearest Black
  Holes as Confirmed. Gaia BH1, BH2 and BH3 are on the tab already and are left as they are.
- confidence_level 2, its 29 "uncertain" candidates: Nearest Black Hole Candidates, status "Gaia DR4 candidate".
- confidence_level 3, the 71 the Gaia team itself calls unreliable or refuted: not added.

Each new row is inserted at its place by distance, so nothing is sorted and no existing mark moves. A distance is
1000 / (parallax - tentative_parallax_bias): the paper's Table 1 prints that corrected parallax and no distance, so the
distance is inferred and boxed orange. `TABLE1` is the paper's own column, to check the archive against.
"""
import csv
import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "corrections_2026_12"))
from common import API, BC, BH, RL, SID, SP, Wide, gs, q  # noqa: E402
from fill import letter  # noqa: E402

DATE, ISO = "18 Dec 2026", "2026-12-18"
WRITE = "write" in sys.argv[1:]
LOGF = HERE / "write_log.json"
PAPER = "https://arxiv.org/abs/2612.04279"
ARCHIVE = "https://gea.esac.esa.int/archive/"
CITE = ("Gaia Collaboration (Mazeh et al.) 2026, Gaia Data Release 4: Dormant black holes discovered in binaries, "
        "arXiv:2612.04279; archive table gaiadr4.bh_two_body_orbit")
LY_PER_PC = 3.261563777
NOT_DRAWN = ("Contradicted by Gaia DR4", "Upper limit only")
CANDIDATE_STATUS = "Gaia DR4 candidate"
XYZ = ["X (ly, toward galactic centre)", "Y (ly, toward l = 90)", "Z (ly, toward north galactic pole)"]
N_RANK = "INFERRED: this row's place by Distance among the ranked rows of this tab; equal distances by name."
N_LY = "INFERRED: Distance (pc) x 3.261563777 light years per parsec."
N_LB = "INFERRED: RA and Dec through the ICRS-to-galactic rotation."
N_XYZ = ("INFERRED: Distance (ly) x the unit vector toward (l, b). X points at the galactic centre, Y at l = 90 deg, "
         "Z at the north galactic pole.")
N_PC = ("INFERRED: 1000 / (the Gaia DR4 parallax less the table's tentative parallax bias), in mas (Distance basis). "
        "The paper's Table 1 prints this corrected parallax and no distance. No distance prior; the parallax error "
        "carries straight through, a few per cent for most rows and more for the farthest.")
# The paper's Table 1: corrected parallax (mas), as read from its HTML on 18 Dec 2026.
TABLE1 = {1: 2.114, 2: 0.848, 3: 1.715, 4: 1.327, 5: 0.704, 6: 1.251, 7: 0.472, 8: 0.656, 9: 0.380, 10: 0.439, 11: 0.876,
          12: 1.818, 13: 0.464, 14: 0.555, 15: 0.369, 16: 1.235, 17: 1.281, 18: 0.901, 19: 0.821, 20: 0.832, 21: 5.019,
          22: 1.044, 23: 0.730, 24: 0.664, 25: 0.689, 26: 3.387}
METHOD = {"AstroSpectroSB1": "Astrometric and spectroscopic orbit", "Orbital": "Astrometric orbit", "SB1": "Spectroscopic orbit"}


def sig(x, n=6):
    return 0 if not x else round(x, n - 1 - int(math.floor(math.log10(abs(x)))))


def galactic(ra, dec):
    """ICRS -> galactic (l, b), degrees; as data/nearest_black_holes/build.py."""
    a, d, ag, dg = (math.radians(v) for v in (ra, dec, 192.85948, 27.12825))
    b = math.asin(math.sin(d) * math.sin(dg) + math.cos(d) * math.cos(dg) * math.cos(a - ag))
    lon = 122.93192 - math.degrees(math.atan2(math.cos(d) * math.sin(a - ag),
                                              math.sin(d) * math.cos(dg) - math.cos(d) * math.sin(dg) * math.cos(a - ag)))
    return round(lon % 360.0, 5), round(math.degrees(b), 5)


def xyz(lon, lat, r):
    lo, la = math.radians(lon), math.radians(lat)
    return [sig(r * math.cos(la) * math.cos(lo)), sig(r * math.cos(la) * math.sin(lo)), sig(r * math.sin(la))]


def num(text):
    return float(text) if text.strip() else None


def spec(r, confirmed):
    """One tab row from one archive row: ({header: value}, {header: orange note})."""
    n = int(r["gaia_black_hole_candidate_id"].split("-")[-1])
    plx, bias = float(r["parallax"]), float(r["tentative_parallax_bias"])
    corr = plx - bias
    if confirmed:
        assert abs(corr - TABLE1[n]) < 0.006, (n, corr, TABLE1[n])        # the archive against the paper's own column
    pc = sig(1000 / corr, 5)
    ly = sig(pc * LY_PER_PC)
    ra, dec = round(float(r["ra"]), 8), round(float(r["dec"]), 8)
    lon, lat = galactic(ra, dec)
    m1, m2, lo, hi = (num(r[k]) for k in ("m1", "m2", "m2_lower", "m2_upper"))
    if m2 is not None:
        detail = f"{m2:.2f} ({lo:.2f} to {hi:.2f}, the table's lower and upper values)"
    elif lo is not None and hi is not None:
        detail = f"Between {lo:.2f} and {hi:.2f} (the table's lower and upper values; it gives no central one)"
    elif lo is not None:
        detail = f"At least {lo:.2f} (the table's minimum mass; it gives no central one)"
    else:
        detail = "Not given in the table"
    note = r["notes"].strip()
    companion = ("White dwarf" if "White Dwarf" in note else "Hot subdwarf (sdB)" if "sdB" in note
                 else "Long-period variable (Gaia's classification)" if "long period variable" in note
                 else f"Visible star of about {m1:.2f} Msun (the table's estimate)" if m1 is not None else "")
    name = f"Gaia BH{n}" if confirmed else r["gaia_black_hole_candidate_id"]
    extra = " The nearest known black hole (the paper, section 4.3)." if n == 21 and confirmed else ""
    row = {
        "Status": "Confirmed" if confirmed else CANDIDATE_STATUS, "Mass class": "Stellar mass",
        "Distance (ly)": ly, "Distance (pc)": pc, "Mass (Msun)": "" if m2 is None else sig(m2, 4),
        "Mass detail or limit": detail, "System type": "Detached binary" if confirmed else "Possible detached binary",
        "Identification method": ("" if confirmed else "Gaia DR4: ") + METHOD[r["solution_type"]],
        "Companion": companion, "Orbital period (days)": sig(float(r["period"]), 7),
        "Galactic longitude l (deg)": lon, "Galactic latitude b (deg)": lat, "RA (deg, ICRS)": ra, "Dec (deg, ICRS)": dec,
        **dict(zip(XYZ, xyz(lon, lat, ly))),
        "Distance basis": f"Gaia DR4 parallax {plx:.4f} ± {float(r['parallax_error']):.4f} mas, less the table's "
                          f"tentative parallax bias of {bias:.4f} mas: {corr:.4f} mas.",
        "Notes": f"Gaia DR4 source {r['source_id']}; {r['gaia_black_hole_candidate_id']} in the archive table."
                 + (f" {note}" if note else "") + extra
                 + ("" if confirmed else " One of the 29 the Gaia team calls uncertain: not a confirmed black hole."),
        "Position source": f"Gaia DR4 archive (gaiadr4.bh_two_body_orbit), {DATE}",
        "Source": CITE + (", confidence level 1 (solid)" if confirmed else ", confidence level 2 (uncertain)"),
        "Checked": f"ADDED on the owner's decision, {DATE}; not on the owner's sheet. Every value is the archive table's, "
                   f"read {DATE}." + (" Its corrected parallax agrees with the paper's Table 1." if confirmed else
                                      " The paper's Table 1 lists only the 26 solid ones, so nothing here was checked against it."),
        "Owner's sheet rank": "", "Links": f"Mazeh et al. 2026: {PAPER}\nGaia archive: {ARCHIVE}"}
    notes = {"Distance (pc)": N_PC, "Distance (ly)": N_LY, "Galactic longitude l (deg)": N_LB, "Galactic latitude b (deg)": N_LB,
             **{h: N_XYZ for h in XYZ}, "Distance rank": N_RANK}
    return name, row, notes


def plan(title, new):
    """Where each new row goes, and every row's rank afterwards."""
    t = Wide(title)
    key, n = t.h[0], len(t.v) - 1
    old = [dict(name=t.row(r)[key], pc=t.row(r)["Distance (pc)"], rank=t.row(r)["Distance rank"], status=t.row(r)["Status"])
           for r in range(2, n + 2)]
    assert all(o["name"] for o in old) and not {o["name"] for o in old} & {nm for nm, _, _ in new}, title
    final = list(old)
    for nm, row, notes in sorted(new, key=lambda x: x[1]["Distance (pc)"]):
        i = next((k for k, o in enumerate(final) if o["pc"] > row["Distance (pc)"]), len(final))
        final.insert(i, dict(name=nm, pc=row["Distance (pc)"], rank=None, status=row["Status"], new=(row, notes)))
    ranked = sorted((o for o in final if o["status"] not in NOT_DRAWN), key=lambda o: (o["pc"], o["name"]))
    was = [o["name"] for o in sorted((o for o in old if o["rank"] != ""), key=lambda o: o["rank"])]
    if [o["name"] for o in ranked if "new" not in o] != was:              # keep the tab's own order among its rows
        ranked = [o for o in final if o["status"] not in NOT_DRAWN]
        assert [o["name"] for o in ranked if "new" not in o] == was, title
    for k, o in enumerate(ranked, 1):
        o["new_rank"] = k
    return t, final, len(ranked)


def apply(title, t, final):
    sheet = gs._sheet_ids(SID)[title]
    width = len(t.h)
    rows = [k + 2 for k, o in enumerate(final) if "new" in o]            # sheet rows, ascending
    API.batchUpdate(spreadsheetId=SID, body={"requests": [{"insertDimension": {"range": {
        "sheetId": sheet, "dimension": "ROWS", "startIndex": r - 1, "endIndex": r}, "inheritFromBefore": True}} for r in rows]}).execute()
    gs.invalidate_cache(SID)
    live = Wide(title)
    assert [live.row(k + 2)[t.h[0]] for k in range(len(final))] == ["" if "new" in o else o["name"] for o in final], title
    whole = [f"{q(title)}!A{r}:{letter(width - 1)}{r}" for r in rows]
    gs.set_border(SID, whole, gs.PLAIN_RULE, style="SOLID")            # an inserted row inherits its neighbour's boxes
    upd, notes, orange, exp = {}, {}, [], {}
    for k, o in enumerate(final):
        r = k + 2
        a1 = live.a1("Distance rank", r)
        want = o.get("new_rank", "")
        if "new" in o:
            row, nt = o["new"]
            for h in t.h:
                upd[live.a1(h, r)] = {t.h[0]: o["name"], "Distance rank": want}.get(h, row.get(h, ""))
            for h, text in nt.items():
                notes[live.a1(h, r)] = text
                orange.append(live.a1(h, r))
            exp[live.a1(t.h[0], r)] = ""
        elif o["rank"] != want:
            upd[a1] = want
            exp[live.a1(t.h[0], r)] = o["name"]
    gs.update_cells(SID, upd, expect=exp, value_input="RAW")
    gs.set_note(SID, notes)
    gs.set_border(SID, orange, gs.INFERRED_BORDER)
    return rows


def sp_lines(n_conf, n_cand, total_conf, total_cand):
    return [
        f"GAIA DR4 BLACK HOLES ({DATE}; data/gaia_dr4_black_holes/). Source: {CITE} ({PAPER}; {ARCHIVE}), 126 rows read {DATE}.",
        f"  100 Nearest Black Holes: {n_conf} rows added, Gaia BH4 to BH26, the paper's new 'solid' black holes (confidence_level 1). "
        f"The tab now ranks {total_conf} rows, so it holds more than a hundred; Gaia BH21 is rank 1. Gaia BH1, BH2 and BH3 keep "
        "their earlier values (the paper's differ a little: BH3 31.1 Msun and 4399.6 d).",
        f"  Nearest Black Hole Candidates: {n_cand} rows added, status '{CANDIDATE_STATUS}', the table's 'uncertain' ones "
        f"(confidence_level 2), named by their archive id (Gaia-BHOI-nnn). The tab now ranks {total_cand} rows. The 71 rows the "
        "Gaia team calls unreliable or refuted (confidence_level 3) were not added.",
        "  INFERRED (orange) on each new row. Distance (pc): 1000 / (parallax - tentative_parallax_bias), both the table's; the "
        "paper's Table 1 prints that corrected parallax (checked for all 26 solid rows, agreement within 0.006 mas) and no "
        "distance. Scatter: the parallax error, a few per cent for most rows; valid while the error is small against the "
        "parallax, which holds for every row added. Distance (ly), l, b, X, Y, Z and rank: as on the rest of the tab.",
        "  Mass and its bounds are the table's m2, m2_lower and m2_upper; an uncertain candidate with no m2 has no Mass. "
        "Companion is worded from the table's notes or its m1. Each new row was inserted at its place by distance; nothing was sorted.",
    ]


def main():
    log = json.loads(LOGF.read_text("utf-8")) if LOGF.exists() else {}
    assert not log.get("title"), f"already written: {log['title']}"
    rows = list(csv.DictReader(open(HERE / "gaiadr4_bh_two_body_orbit.csv", encoding="utf-8")))
    assert len(rows) == 126
    conf = [spec(r, True) for r in rows if r["confidence_level"] == "1" and int(r["gaia_black_hole_candidate_id"][-3:]) > 3]
    cand = [spec(r, False) for r in rows if r["confidence_level"] == "2"]
    assert (len(conf), len(cand)) == (23, 29)
    plans = {BH: plan(BH, conf), BC: plan(BC, cand)}
    for title, (t, final, n) in plans.items():
        print(title, "rows", len(final), "ranked", n)
        for k, o in enumerate(final):
            if "new" in o:
                print(f"   row {k + 2:3} rank {o['new_rank']:3} {o['name']:14} {o['pc']:8} pc  {o['new'][0]['Mass detail or limit'][:60]}")
    text = sp_lines(len(conf), len(cand), plans[BH][2], plans[BC][2])
    changed = {BH: f"Gaia DR4: 23 new black holes added (Gaia BH4 to BH26); {plans[BH][2]} ranked rows, every rank redone",
               BC: f"Gaia DR4: its 29 uncertain candidates added; {plans[BC][2]} ranked rows, every rank redone",
               SP: "Entry for the Gaia DR4 black holes", RL: "Rows updated for the Gaia DR4 black holes"}
    if not WRITE:
        print("PLAN only.")
        return
    placed = {title: apply(title, t, final) for title, (t, final, n) in plans.items()}
    rl = Wide(RL)
    rupd, rexp = {}, {}
    for tab, what in changed.items():
        r = rl.find(tab)
        rexp[rl.a1("Tab", r)] = tab
        rupd[rl.a1("Last changed", r)], rupd[rl.a1("What changed", r)] = ISO, what
    gs.update_cells(SID, rupd, expect=rexp)
    meta = API.get(spreadsheetId=SID, ranges=[f"{q(SP)}!A1"], fields="sheets(properties(sheetId,gridProperties))").execute()["sheets"][0]["properties"]
    end = meta["gridProperties"]["rowCount"]
    assert gs.read_cells(SID, [f"{q(SP)}!A{end}"])[f"{q(SP)}!A{end}"][0][0].strip()
    API.batchUpdate(spreadsheetId=SID, body={"requests": [{"appendDimension": {"sheetId": meta["sheetId"], "dimension": "ROWS", "length": len(text)}}]}).execute()
    a, z = end + 1, end + len(text)
    gs.update_cells(SID, {f"{q(SP)}!A{a}:A{z}": [[x] for x in text]}, expect={f"{q(SP)}!A{i}": "" for i in (a, z)})
    log = {"rows": placed, "research_log": changed, "sp_rows": [a, z], "title": gs.rename_workbook(None, gs.versioned_title())}
    LOGF.write_text(json.dumps(log, indent=1, ensure_ascii=False), encoding="utf-8")
    gs.invalidate_cache(SID)
    print("written:", log["title"])


if __name__ == "__main__":
    main()
