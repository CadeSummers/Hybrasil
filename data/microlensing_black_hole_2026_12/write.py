# SPDX-FileCopyrightText: 2026 Cade Summers
# SPDX-License-Identifier: AGPL-3.0-or-later
"""Add the isolated black hole Izanamisia to 100 Nearest Black Holes (19 Dec 2026, the owner's decision).

    python data/microlensing_black_hole_2026_12/write.py          what it would do; touches nothing
    python data/microlensing_black_hole_2026_12/write.py write    insert the row, move the ranks after it, record it, rename the workbook

Source: Kaczmarek, Wyrzykowski, Wicker, Kruszyńska & Rybicki 2026, "Microlensing black holes from Gaia Data Release 4",
arXiv:2612.06217 (v1 of 3 Dec 2026, the only version; "to be submitted to A&A"), read in full as its HTML on 19 Dec 2026.

- `paper_table3.csv` is its Table 3, all 28 lenses, as read that day. Izanamisia's mass, distance and the Gaia DR4 id of
  the lensed star are that table's, and `TEXT` holds the same numbers as sections 4.2 and 5 print them.
- `gaia_dr4_source.csv` is that star's row of gaiadr4.gaia_source, read from the Gaia archive the same day: the position.
  The paper prints none. `SECTION_4_2` checks the row against what the paper says of the star.
- `gaia_dr4_vari_microlensing.csv` is the event's row of gaiadr4.vari_microlensing: when it peaked, for Notes.

Only Izanamisia is added. The paper's three "silver" and four "bronze" candidates are in README.md and are not written.

The row is inserted at its place by distance, as data/gaia_dr4_black_holes/write.py did it: nothing is sorted, and every
rank after it moves down one. Its borders follow data/border_reconciliation_2026_12/README.md, "A row inserted later":
the unboxed cells are ruled the tab's own thin grey (never the black gs.PLAIN_RULE, which cut the boxes beside each Gaia
row on 18 Dec 2026), then the row's own boxes are drawn, then the boxes of the rows above and below are drawn again, and
all three rows are read back, a box counted whole the way that directory's reconcile.py counts one.
"""
import csv
import datetime
import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "corrections_2026_12"))
from common import API, BH, RL, SID, SP, Wide, gs, q  # noqa: E402
from fill import letter  # noqa: E402

READ = "19 Dec 2026"                                    # the day the paper and the archive were read
TODAY = datetime.date.today()
DATE, ISO = f"{TODAY.day} {TODAY:%b %Y}", TODAY.isoformat()
WRITE = "write" in sys.argv[1:]
LOGF = HERE / "write_log.json"
NAME, EVENT, EVENT_DR3 = "Izanamisia", "GaiaDR4-ULENS-0826", "GaiaDR3-ULENS-197"
PAPER, CATALOGUE = "https://arxiv.org/abs/2612.06217", "https://arxiv.org/abs/2612.04044"
ARCHIVE = "https://gea.esac.esa.int/archive/"
CITE = "Kaczmarek et al. 2026, Microlensing black holes from Gaia Data Release 4, arXiv:2612.06217"
CITE_CAT = ("Wyrzykowski et al. 2026, Gaia Data Release 4. Microlensing events from all over the sky with photometry, "
            "astrometry, and lens masses, arXiv:2612.04044")
# The paper's sections 4.2 and 5, to check its Table 3 against: (median, plus, minus).
TEXT = {"mass_msun": ("5.44", "0.82", "0.70"), "d_l_kpc": ("1.51", "0.40", "0.29"), "v_l_kms": ("143", "35", "26")}
# What section 4.2 says of the lensed star, to check the archive row against: RUWE, astrometric excess noise, G.
SECTION_4_2 = {"ruwe": 1.085, "astrometric_excess_noise": 0.41, "phot_g_mean_mag": 18.5}
# The Gaia DR4 microlensing catalogue's own fit of the same event (arXiv:2612.04044, its Table 3 and Figure 10).
CAT_MASS, CAT_KPC = "5.81 (+11.18 / −2.71)", ("1.33", "0.93", "0.47")
GAIA_T0 = 2455197.5                                     # vari_microlensing times are BJD(TCB) less this (arXiv:2612.04044, section 2)
LY_PER_PC = 3.261563777
NOT_DRAWN = ("Contradicted by Gaia DR4", "Upper limit only")
XYZ = ["X (ly, toward galactic centre)", "Y (ly, toward l = 90)", "Z (ly, toward north galactic pole)"]
HEADERS = ["Black hole", "Distance rank", "Status", "Mass class", "Distance (ly)", "Distance (pc)", "Mass (Msun)",
           "Mass detail or limit", "System type", "Identification method", "Companion", "Orbital period (days)",
           "Galactic longitude l (deg)", "Galactic latitude b (deg)", "RA (deg, ICRS)", "Dec (deg, ICRS)", *XYZ,
           "Distance basis", "Notes", "Position source", "Source", "Checked", "Owner's sheet rank", "Links"]
N_RANK = "INFERRED: this row's place by Distance among the ranked rows of this tab; equal distances by name."
N_LY = "INFERRED: Distance (pc) x 3.261563777 light years per parsec."
N_LB = "INFERRED: RA and Dec through the ICRS-to-galactic rotation."
N_XYZ = ("INFERRED: Distance (ly) x the unit vector toward (l, b). X points at the galactic centre, Y at l = 90 deg, "
         "Z at the north galactic pole; the Sun is the origin.")
ORANGE, PINK = gs.INFERRED_BORDER[2:], gs.WIKIPEDIA_BORDER[2:]          # as get_borders() spells them
MARK = {ORANGE: gs.INFERRED_BORDER, PINK: gs.WIKIPEDIA_BORDER}
GREY_RULE = "FFBFBFBF"                                  # this tab's plain rule, thin (data/nearest_black_holes/build.py)
GREY = (GREY_RULE[2:], "SOLID")
FACING = {"top": ("bottom", 0, -1), "bottom": ("top", 0, 1), "left": ("right", -1, 0), "right": ("left", 1, 0)}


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


def one(name):
    rows = list(csv.DictReader(open(HERE / name, encoding="utf-8")))
    assert len(rows) == 1, (name, len(rows))
    return rows[0]


def pm(v, plus, minus, unit=""):
    return f"{v} (+{plus} / −{minus}){unit}" if plus != minus else f"{v} ± {plus}{unit}"


def spec():
    """The row: ({header: value}, {header: orange note}, what else the record needs)."""
    table = list(csv.DictReader(open(HERE / "paper_table3.csv", encoding="utf-8")))
    assert len(table) == 28 and [r["lens"] for r in table if r["sample"] == "golden"] == [NAME]
    p = next(r for r in table if r["lens"] == NAME)
    val = lambda k: (p[k], p[k + "_plus"], p[k + "_minus"])                                     # noqa: E731
    for k, text in TEXT.items():                                    # the table against the paper's own text
        assert val(k) == text, (k, val(k), text)
    star, event = one("gaia_dr4_source.csv"), one("gaia_dr4_vari_microlensing.csv")
    sid = p["dr4_source_id"]
    assert star["source_id"] == event["source_id"] == sid
    for k, said in SECTION_4_2.items():                             # the archive row against section 4.2
        assert round(float(star[k]), len(str(said).split(".")[1])) == said, (k, star[k], said)
    peaks = [datetime.date(2000, 1, 1) + datetime.timedelta(days=GAIA_T0 + float(event[k]) - 2451544.5)
             for k in ("paczynski0_tmax", "paczynski2_tmax")]
    assert {(d.year, d.month) for d in peaks} == {(2016, 8)}, peaks
    pc = round(float(p["d_l_kpc"]) * 1000)
    ly = sig(pc * LY_PER_PC)
    ra, dec = round(float(star["ra"]), 8), round(float(star["dec"]), 8)
    lon, lat = galactic(ra, dec)
    assert abs(lon - float(star["l"])) < 1e-4 and abs(lat - float(star["b"])) < 1e-4       # the archive's own l and b
    row = {
        "Status": "Confirmed", "Mass class": "Stellar mass", "Distance (ly)": ly, "Distance (pc)": pc,
        "Mass (Msun)": float(p["mass_msun"]),
        "Mass detail or limit": pm(*val("mass_msun")) + ", the median and the 16th to 84th percentiles of the fit",
        "System type": "Isolated lens", "Identification method": "Astrometric microlensing",
        "Companion": "", "Orbital period (days)": "",
        "Galactic longitude l (deg)": lon, "Galactic latitude b (deg)": lat, "RA (deg, ICRS)": ra, "Dec (deg, ICRS)": dec,
        **dict(zip(XYZ, xyz(lon, lat, ly))),
        "Distance basis": f"{pm(*val('d_l_kpc'), ' kpc')}: the lens distance from the paper's joint fit to Gaia DR4 photometry "
                          "and astrometry, 1 / (the lensed star's parallax + Einstein radius x microlensing parallax). The "
                          f"Gaia DR4 microlensing catalogue's own fit gives {pm(*CAT_KPC, ' kpc')} (arXiv:2612.04044)" + "{alt}.",
        "Notes": f"The lens of the microlensing event {EVENT} ({EVENT_DR3} in Gaia DR3), which peaked in August 2016. "
                 f"{NAME} is the Gaia DR4 microlensing catalogue's name for the lens; Gaia DR4 source {sid} is the "
                 "background star whose light it magnified and displaced. By the paper, the second isolated black hole with a "
                 f"measured mass, after OGLE-2011-BLG-0462. Einstein radius {pm(*val('theta_e_mas'), ' mas')}, timescale "
                 f"{pm(*val('t_e_days'), ' d')}, transverse velocity {pm(*val('v_l_kms'), ' km/s')}.",
        "Position source": f"Gaia DR4 archive (gaiadr4.gaia_source), {READ}: the lensed background star, source {sid}, "
                           f"epoch {star['ref_epoch']}",
        "Source": f"{CITE}, Table 3 and section 4.2; {CITE_CAT} (the event and its catalogue fit)",
        "Checked": f"ADDED on the owner's decision, {DATE}; not on the owner's sheet. Mass, distance and source id are Table 3 "
                   f"of arXiv:2612.06217v1, read in full {READ}, and agree with its sections 4.2 and 5. The position is the "
                   "Gaia DR4 archive's for that source, whose RUWE (1.085), excess noise (0.41) and G (18.5) are the "
                   "paper's; arXiv:2612.04044 names the same source for event 0826 and fits it "
                   f"{CAT_MASS} Msun. The peak date is the archive's (gaiadr4.vari_microlensing), not the paper's. "
                   "A PREPRINT, 'to be submitted to A&A': not refereed yet, and no independent analysis was found on arXiv.",
        "Owner's sheet rank": "",
        "Links": f"Kaczmarek et al. 2026: {PAPER}\nWyrzykowski et al. 2026: {CATALOGUE}\nGaia archive: {ARCHIVE}"}
    notes = {"Distance (ly)": N_LY, "Galactic longitude l (deg)": N_LB, "Galactic latitude b (deg)": N_LB,
             **{h: N_XYZ for h in XYZ}, "Distance rank": N_RANK}
    return row, notes, {"peaks": [d.isoformat() for d in peaks], "source_id": sid}


def plan(row, log):
    """Where the row goes, and every row's rank afterwards. A blank row a stopped run left behind is taken as the gap."""
    t = Wide(BH)
    key = t.h[0]
    assert sorted(t.h) == sorted(HEADERS), sorted(set(t.h) ^ set(HEADERS))
    old = [dict(name=t.row(r)[key], pc=t.row(r)["Distance (pc)"], rank=t.row(r)["Distance rank"], status=t.row(r)["Status"])
           for r in range(2, len(t.v) + 1)]
    gap = [k for k, o in enumerate(old) if not o["name"]]
    if gap:
        assert gap == [log.get("inserted", 0) - 2] and not any(t.row(gap[0] + 2).values()), ("an unexpected blank row", gap)
        del old[gap[0]]
    assert NAME not in {o["name"] for o in old}, f"{NAME} is on the tab already"
    assert [o["pc"] for o in old] == sorted(o["pc"] for o in old), "the tab is not in distance order"
    i = next((k for k, o in enumerate(old) if o["pc"] > row["Distance (pc)"]), len(old))
    assert not gap or gap[0] == i, (gap, i)
    final = old[:i] + [dict(name=NAME, pc=row["Distance (pc)"], rank=None, status=row["Status"], new=True)] + old[i:]
    ranked = sorted((o for o in final if o["status"] not in NOT_DRAWN), key=lambda o: (o["pc"], o["name"]))
    was = [o["name"] for o in sorted((o for o in old if o["rank"] != ""), key=lambda o: o["rank"])]
    if [o["name"] for o in ranked if "new" not in o] != was:              # keep the tab's own order among its rows
        ranked = [o for o in final if o["status"] not in NOT_DRAWN]
        assert [o["name"] for o in ranked if "new" not in o] == was
    for k, o in enumerate(ranked, 1):
        o["new_rank"] = k
    alt = 1 + sum(o["pc"] < float(CAT_KPC[0]) * 1000 for o in old if o["rank"] != "")
    return t, final, len(ranked), bool(gap), alt


def box(b, col, r):
    """The colour of the box round a cell, ORANGE, PINK or None, as border_reconciliation_2026_12/reconcile.py reads one:
    every side the cell wears is the one marking colour, and a side it lacks is held by a box of the other colour."""
    sides = b.get(f"{letter(col)}{r}", {})
    colours = {c for c, _ in sides.values()}
    if len(colours) != 1 or not colours <= set(MARK):
        return None
    colour = next(iter(colours))
    for side, (facing, dc, dr) in FACING.items():
        if side not in sides:
            theirs = (b.get(f"{letter(col + dc)}{r + dr}", {}).get(facing) or (None,))[0] if col + dc >= 0 else None
            if theirs not in MARK or theirs == colour:
                return None
    return colour


def marks(t, rows):
    """({sheet row: {header: the colour of its box}}, the borders read) for the rows given."""
    lo, hi = max(min(rows) - 1, 1), max(rows) + 1
    b = gs.get_borders(SID, f"{q(BH)}!A{lo}:{letter(len(t.h) - 1)}{hi}")
    return {r: {h: m for c, h in enumerate(t.h) if (m := box(b, c, r))} for r in rows}, b


def neighbours(t, r):
    """The boxes of sheet rows r - 1 and r, and that every other side they wear is the tab's thin grey."""
    before, b = marks(t, [r - 1, r])
    plain = {s for k in (r - 1, r) for c in range(len(t.h)) for s in b.get(f"{letter(c)}{k}", {}).values() if s[0] not in MARK}
    assert plain == {GREY}, ("the neighbours' plain rule is not the tab's grey", plain)
    return before


def apply(t, final, row, notes, was_inserted, log):
    r = next(k for k, o in enumerate(final) if "new" in o) + 2          # the new row's sheet row
    assert 2 < r <= len(final), "the row needs a neighbour on each side"
    above, below = final[r - 3]["name"], final[r - 1]["name"]
    mine = {h: ORANGE for h in notes}
    if not was_inserted:
        before = neighbours(t, r)                                       # the rows that will be beside it
        API.batchUpdate(spreadsheetId=SID, body={"requests": [{"insertDimension": {"range": {
            "sheetId": gs._sheet_ids(SID)[BH], "dimension": "ROWS", "startIndex": r - 1, "endIndex": r},
            "inheritFromBefore": False}}]}).execute()
        log.update(inserted=r, boxed_before={above: before[r - 1], below: before[r]})
        LOGF.write_text(json.dumps(log, indent=1, ensure_ascii=False), encoding="utf-8")
        gs.invalidate_cache(SID)
    live = Wide(BH)
    assert [live.row(k + 2)[t.h[0]] for k in range(len(final))] == ["" if "new" in o else o["name"] for o in final]
    upd, exp = {}, {}
    for k, o in enumerate(final):
        a1, want = live.a1("Distance rank", k + 2), o.get("new_rank", "")
        if "new" in o:
            for h in t.h:
                upd[live.a1(h, r)] = {t.h[0]: NAME, "Distance rank": want}.get(h, row.get(h, ""))
                exp[live.a1(h, r)] = ""                                 # every cell of the new row is blank
        elif o["rank"] != want:
            upd[a1] = want
            exp[live.a1(t.h[0], k + 2)], exp[a1] = o["name"], o["rank"]  # the right row, holding the rank it had
    gs.update_cells(SID, upd, expect=exp, value_input="RAW")
    # From here on nothing stops the run: the values are in, so the edit is finished and what is off is reported.
    cells = {h: live.a1(h, r) for h in notes}
    gs.set_note(SID, {cells[h]: text for h, text in notes.items()})
    # The new row ruled grey where it is not inferred, its own boxes, then the boxes above and below it again: ruling a
    # row takes the facing side off them. Then all three rows are read back, and drawn again where a side is missing.
    want = {r - 1: log["boxed_before"][above], r: mine, r + 1: log["boxed_before"][below]}
    plain = {live.a1(h, r): c for c, h in enumerate(t.h) if h not in mine}
    gs.set_border(SID, list(plain), GREY_RULE, style="SOLID")
    for k in (r, r - 1, r + 1):
        for colour in MARK:
            gs.set_border(SID, [live.a1(h, k) for h, c in want[k].items() if c == colour], MARK[colour])
    passes = []
    for again in range(5):
        after, b = marks(live, list(want))
        cut = [(live.a1(h, k), c) for k in want for h, c in want[k].items() if after[k].get(h) != c]
        stray = [a1 for a1, c in plain.items() if {s for s in b.get(f"{letter(c)}{r}", {}).values()} - {GREY}]
        if not cut and not stray:
            break
        passes.append({"cut": [a1 for a1, _ in cut], "stray": stray})
        gs.set_border(SID, stray, GREY_RULE, style="SOLID")
        for colour in MARK:
            gs.set_border(SID, [a1 for a1, c in cut if c == colour], MARK[colour])
    wrong = [f"row {k} ({live.row(k)[t.h[0]] or NAME}), {h}: boxed {after[k].get(h)}, should be {want[k].get(h)}"
             for k in want for h in t.h if after[k].get(h) != want[k].get(h)]
    wrong += [f"{a1}: not the tab's grey rule" for a1 in stray]
    whole = f"{q(BH)}!A{r}:{letter(len(t.h) - 1)}{r}"
    if gs.get_notes(SID, whole) != {a1.split("!")[1]: notes[h] for h, a1 in cells.items()}:
        wrong.append(f"row {r}: its notes are not the {len(notes)} written")
    return r, {"ruled grey": len(plain), "boxed": {live.row(k)[t.h[0]] or NAME: len(v) for k, v in want.items()},
               "redrawn after the read-back": passes, "wrong": wrong}


def sp_lines(row, extra, rank, total, moved):
    return [
        f"MICROLENSING BLACK HOLE {NAME.upper()} ({DATE}; data/microlensing_black_hole_2026_12/). Source: {CITE} ({PAPER}), v1, "
        f"read in full {READ}; {CITE_CAT} ({CATALOGUE}); the Gaia archive ({ARCHIVE}), read {READ}.",
        f"  100 Nearest Black Holes: one row added, {NAME}, the lens of {EVENT}: Confirmed, Isolated lens, rank {rank} of "
        f"{total}. Inserted at its place by distance; nothing was sorted. The {moved} ranks after it each moved down one.",
        f"  From the paper's Table 3 (medians, 16th to 84th percentiles): mass {row['Mass detail or limit'].split(',')[0]} Msun, "
        f"lens distance {row['Distance basis'].split(':')[0]}, and the Gaia DR4 id of the lensed star, {extra['source_id']}. The "
        "distance is the paper's own (its Eq. 10), so Distance (pc) is not boxed. The Gaia DR4 microlensing catalogue's fit "
        f"of the same event is {CAT_MASS} Msun at {pm(*CAT_KPC, ' kpc')}; the paper's later joint fit is the one used.",
        f"  RA and Dec: gaiadr4.gaia_source for that id (epoch 2017.5), read {READ}: the lensed star's position, taken as the "
        f"lens's; the paper prints none. HOW TO VERIFY: SELECT ra, dec, l, b FROM gaiadr4.gaia_source WHERE source_id = "
        f"{extra['source_id']}. The archive's RUWE 1.085, excess noise 0.41 and G 18.46 are those of the paper's section 4.2.",
        "  INFERRED (orange): Distance (ly) = Distance (pc) x 3.261563777; l and b from RA and Dec by the ICRS-to-galactic "
        "rotation (within 0.0001 deg of the archive's own l and b); X, Y, Z = Distance (ly) x the unit vector toward (l, b); "
        "Distance rank. Arithmetic on the values above and no fitted relation, so no scatter of its own: the distance's "
        "+26% / −19% carries straight into Distance (ly), X, Y and Z. Valid for as long as the paper's distance stands.",
        f"  Notes: the peak, August 2016, is the archive's (gaiadr4.vari_microlensing, times of maximum {' and '.join(extra['peaks'])} "
        "at fit levels 0 and 2); the paper prints no date.",
        "  Standing: a preprint ('to be submitted to A&A'), not refereed yet; no independent analysis was found on arXiv. The "
        "paper's three 'silver' and four 'bronze' candidates were not added (the README of that directory lists them).",
    ]


def main():
    log = json.loads(LOGF.read_text("utf-8")) if LOGF.exists() else {}
    assert not log.get("title"), f"already written: {log['title']}"
    row, notes, extra = spec()
    t, final, total, was_inserted, alt = plan(row, log)
    row["Distance basis"] = row["Distance basis"].format(alt=f", where it would rank {alt}")
    new = next(o for o in final if "new" in o)
    r, moved = final.index(new) + 2, [o for o in final if "new" not in o and o["rank"] != o.get("new_rank", "")]
    assert all(o["new_rank"] == o["rank"] + 1 for o in moved)
    print(f"{BH}: rows {len(final)}, ranked {total}")
    print(f"   {NAME}: sheet row {r}, rank {new['new_rank']}, between {final[r - 3]['name']} ({final[r - 3]['pc']} pc) and "
          f"{final[r - 1]['name']} ({final[r - 1]['pc']} pc)")
    print(f"   {len(moved)} ranks move down one: {moved[0]['name']} {moved[0]['rank']} -> {moved[0]['new_rank']} ... "
          f"{moved[-1]['name']} {moved[-1]['rank']} -> {moved[-1]['new_rank']}")
    for h in t.h:
        v = {t.h[0]: NAME, "Distance rank": new["new_rank"]}.get(h, row.get(h, ""))
        print(f"   {'[orange] ' if h in notes else '         '}{h}: {v!r}")
    if not was_inserted:
        before = neighbours(t, r)
        print("   boxed now, the row above:", sorted(before[r - 1]), "\n   boxed now, the row below:", sorted(before[r]))
    text = sp_lines(row, extra, new["new_rank"], total, len(moved))
    changed = {BH: f"{NAME} added, the isolated black hole of {EVENT} (arXiv:2612.06217); {total} ranked rows, "
                   f"the {len(moved)} ranks after it moved down one",
               SP: f"Entry for the microlensing black hole {NAME}", RL: f"Rows updated for the microlensing black hole {NAME}"}
    print("\n".join(text))
    if not WRITE:
        print("PLAN only.")
        return
    rl = Wide(RL)                                                       # both looked at before anything is written
    rupd, rexp = {}, {}
    for tab, what in changed.items():
        k = rl.find(tab)
        rexp[rl.a1("Tab", k)] = tab
        rupd[rl.a1("Last changed", k)], rupd[rl.a1("What changed", k)] = ISO, what
    sp = lambda: API.get(spreadsheetId=SID, ranges=[f"{q(SP)}!A1"],                             # noqa: E731
                         fields="sheets(properties(sheetId,gridProperties))").execute()["sheets"][0]["properties"]
    end = sp()["gridProperties"]["rowCount"]
    assert gs.read_cells(SID, [f"{q(SP)}!A{end}"])[f"{q(SP)}!A{end}"][0][0].strip()
    placed, borders = apply(t, final, row, notes, was_inserted, log)
    gs.update_cells(SID, rupd, expect=rexp)
    meta = sp()
    end = meta["gridProperties"]["rowCount"]
    API.batchUpdate(spreadsheetId=SID, body={"requests": [{"appendDimension": {
        "sheetId": meta["sheetId"], "dimension": "ROWS", "length": len(text)}}]}).execute()
    a, z = end + 1, end + len(text)
    gs.update_cells(SID, {f"{q(SP)}!A{a}:A{z}": [[x] for x in text]}, expect={f"{q(SP)}!A{i}": "" for i in (a, z)})
    log.update(row=placed, rank=new["new_rank"], ranked=total, ranks_moved=len(moved), borders=borders,
               research_log=changed, sp_rows=[a, z], title=gs.rename_workbook(None, gs.versioned_title()))
    LOGF.write_text(json.dumps(log, indent=1, ensure_ascii=False), encoding="utf-8")
    gs.invalidate_cache(SID)
    print("written:", log["title"])
    print(f"{gs.spreadsheet_url(SID)}#gid={gs._sheet_ids(SID)[BH]}&range=A{placed}")
    for line in borders["wrong"]:
        print("CHECK BY HAND:", line)


if __name__ == "__main__":
    main()
