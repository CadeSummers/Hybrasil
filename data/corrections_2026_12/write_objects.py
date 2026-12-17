# SPDX-FileCopyrightText: 2026 Cade Summers
# SPDX-License-Identifier: AGPL-3.0-or-later
"""Corrections, step 7: black holes, pulsars, galaxies and one radio burst.

    python write_objects.py          plan
    python write_objects.py write    write, move and delete rows (logged), rename

Owner's decisions, 17 Dec 2026: the nine nuclei leave 100 Nearest Black Holes, M63 to the candidates; the 44 candidates
Gaia DR4 contradicts stay on record but are no longer drawn. A row with a status in NOT_DRAWN has no rank, and
hybrasil/data/black_holes_loader.py skips it. `dr4_orbits_of_candidates.json` is the DR4 query behind the 44.
"""
import json
import math

from common import (API, BC, BH, DATE, FR, GX, HERE, PU, SID, VM, WRITE, Batch, Wide, delete_rows, gs, load_log, save_log)

STEP = "objects"
CONTRADICTED, LIMIT_ONLY = "Contradicted by Gaia DR4", "Upper limit only"
DR4 = "Gaia DR4 (2 Dec 2026), gaiadr4.nss_two_body_orbit, queried 17 Dec 2026"
PANUZZO = "arXiv:2612.04279, section 2"
B12 = "Beifiori et al. 2012 (arXiv:1109.6265), Table 1, 'Upper limits ... from B09'"
LIMITS = {"NGC 7331": (1.6e8, 6.9e7), "NGC 4203": (1.2e8, 3.6e7), "NGC 5005": (3.2e8, 1.1e8), "NGC 4143": (1.9e8, 3.7e7),
          "NGC 4278": (1.7e8, 4.9e7), "NGC 3992": (6.3e7, 1.7e7), "NGC 3953": (4.2e7, 1.1e7), "NGC 4698": (8.3e7, 4.0e7)}
LIM_LINKS = "Beifiori et al. 2012: https://arxiv.org/abs/1109.6265\nBeifiori et al. 2009: https://arxiv.org/abs/0809.5103"
BLAIS = "Blais-Ouellette et al. 2004, A&A 420, 147 (arXiv:astro-ph/0411001)"
RANK = "Distance rank"


def main():
    log = load_log()
    assert STEP not in log["steps"]
    b = Batch(STEP)
    bh, bc = b.tab(BH), b.tab(BC)

    # ---- the 44
    dr4 = json.loads((HERE / "dr4_orbits_of_candidates.json").read_text(encoding="utf-8"))
    out = set()
    for row, sols in dr4.items():
        name = sols[0][4]
        r = bc.find(name)
        assert r == int(row), (name, r, row)
        x = bc.row(r)
        assert x["Status"] == "Survey candidate" and abs(x["Orbital period (days)"] - sols[0][5]) < 0.01 * sols[0][5]
        out.add(name)
        kind, P, how, m2 = sols[0][0], sols[0][1], sols[0][2], sols[0][3]
        mass = (f"a dark companion would weigh {m2:.2f} Msun" if how == "astrometric" else
                f"the companion's minimum mass is {m2:.2f} Msun (a spectroscopic orbit gives no more than a minimum)") if m2 else "no high mass function"
        why = (f"CONTRADICTED: {DR4}, gives this star a measured orbit ({kind}) of {P:.4g} days, not the fitted {x['Orbital period (days)']:.4g}, and "
               f"{mass}, not {x['Mass (Msun)']:.3g}. The Gaia team finds none of this catalogue's stars with a DR4 orbit to have a high mass function, "
               f"but for Gaia BH2 and BH3 ({PANUZZO}).")
        b.edit(BC, name, "Status", "Survey candidate", CONTRADICTED, why)
        b.edit(BC, name, "Checked", ..., f"{why} Kept on record on the owner's decision, {DATE}; not drawn. Before: {x['Checked']}", why, note=False)
        b.edit(BC, name, "Links", ..., f"{x['Links']}\nGaia DR4 black holes: https://arxiv.org/abs/2612.04279", why, note=False)

    # ---- the nine nuclei
    moved = []
    for r in range(2, bh.last_data_row() + 1):
        x = bh.row(r)
        key = next((k for k in LIMITS if str(x["Black hole"]).startswith(k + " ") or x["Black hole"] == k), None)
        if key:
            hi, lo = LIMITS[key]
            assert abs((math.log10(hi) + math.log10(lo)) / 2 - math.log10(x["Mass (Msun)"])) < 0.012, key
            why = (f"UPPER LIMIT ONLY: {B12}, gives {hi:.1e} Msun for a gas disc tilted 33 degrees and {lo:.1e} for 81. The "
                   f"{x['Mass (Msun)']:.3g} Msun on file was the midpoint of those two limits, which van den Bosch 2016 lists as if measured. "
                   f"Off the confirmed tab on the owner's decision, {DATE}; not drawn.")
            moved.append({**x, "Status": LIMIT_ONLY, RANK: "", "Mass (Msun)": "", "Mass detail or limit": f"below {hi:.1e}, or {lo:.1e} for an edge-on disc",
                          "Notes": "The gas allows a black hole of up to this mass and does not show one.", "Checked": f"{why} Before: {x['Checked']}",
                          "Links": f"{LIM_LINKS}\n{x['Links']}", "Source": f"{B12}; {x['Source']}"})
        elif str(x["Black hole"]).startswith("M63"):
            why = (f"MOVED FROM 100 NEAREST BLACK HOLES {DATE}, on the owner's decision. {BLAIS}, the only measurement: the central motions 'can be "
                   "interpreted either as a bipolar outflow or as a counter-rotating disk, possibly hosting a 9 +/- 2 10^8 Msol compact object'.")
            moved.append({**x, "Status": "Disputed candidate", "Mass detail or limit": x["Mass detail or limit"] + ", if the gas is a disc and not an outflow",
                          "Notes": "The gas near the centre is either flowing out or circling a black hole; nobody has settled which.",
                          "Checked": f"{why} Before: {x['Checked']}", "Links": f"Blais-Ouellette et al. 2004: https://arxiv.org/abs/astro-ph/0411001\n{x['Links']}",
                          "Source": f"{BLAIS}; {x['Source']}"})
    assert len(moved) == 9, len(moved)
    moved.sort(key=lambda m: m["Distance (ly)"])

    # ---- ranks
    gone_bh = {m["Black hole"] for m in moved}
    left = [bh.row(r) for r in range(2, bh.last_data_row() + 1) if bh.row(r)["Black hole"] not in gone_bh]
    assert [x[RANK] for x in left] == sorted(x[RANK] for x in left)
    for i, x in enumerate(left, 1):
        if x[RANK] != i:
            b.edit(BH, x["Black hole"], RANK, ..., i, "Ranks closed up.", note=False)
    i = 0
    for r in range(2, bc.last_data_row() + 1):
        x = bc.row(r)
        want = ""
        if x["Candidate"] not in out:
            i += 1
            want = i
        if x[RANK] != want:
            b.edit(BC, x["Candidate"], RANK, ..., want, "Ranks closed up.", note=False)
    last = max(bc.row(r)["Distance (ly)"] for r in range(2, bc.last_data_row() + 1))
    m63 = next(m for m in moved if m["Status"].startswith("Disputed"))
    assert m63["Distance (ly)"] > last
    m63[RANK] = i + 1
    print(len(left), "black holes;", i + 1, "ranked candidates;", len(out), "contradicted;", len(moved), "rows move")

    # ---- pulsars
    pu, vm = b.tab(PU), b.tab(VM)
    dup = {"PSR J0646-54": "PSR J0646-5455", "PSR J1326+33": "PSR J1327+3423"}
    for d, k in dup.items():
        a, c = pu.row(pu.find(d)), pu.row(pu.find(k))
        assert abs(a["Period (s)"] / c["Period (s)"] - 1) < 2e-3 and abs(a["Dispersion measure (pc/cm3)"] - c["Dispersion measure (pc/cm3)"]) < 0.3
    for d, why in (("PSR J0646-54", "Also listed as PSR J0646-54 until 17 Dec 2026, a duplicate: arXiv:2503.12636, section 1, 'PSR J0646-5455, previously known as PSR J0646-54'."),
                   ("PSR J1326+33", "Also listed as PSR J1326+33 until 17 Dec 2026, almost certainly a duplicate: the same period (41.5 ms) and dispersion measure (4.19), 0.6 degrees away with a position good to 0.3; no paper says so in words.")):
        k = dup[d]
        b.edit(PU, k, "Checked", ..., f"{pu.row(pu.find(k))['Checked']} {why}", why, note=False)
        old = pu.row(pu.find(k))["Other name"]
        b.edit(PU, k, "Other name", ..., f"{old}; {d[4:]}" if old else d[4:], why, note=False)
    i, ranks = 0, {}
    for r in range(2, pu.last_data_row() + 1):
        x = pu.row(r)
        if x["Pulsar"] in dup:
            continue
        i += 1
        ranks[x["Pulsar"]] = i
        if x[RANK] != i:
            b.edit(PU, x["Pulsar"], RANK, ..., i, "Ranks closed up.", note=False)
    for r in range(2, vm.last_data_row() + 1):
        x = vm.row(r)
        if x["100 Nearest Pulsars rank"] != "" and x["100 Nearest Pulsars rank"] != ranks[x["Pulsar"]]:
            b.edit(VM, x["Pulsar"], "100 Nearest Pulsars rank", ..., ranks[x["Pulsar"]], "Ranks closed up.", note=False)
    for t, n, text in (
            (PU, "PSR J1836+5925", "MODEL DISTANCE: the midpoint of independent limits, 0.18 to 0.42 kpc (Wang 2011, as ATNF lists them). It has no dispersion measure, so no electron-density model gives one."),
            (PU, "PSR J1741-2054", "MODEL DISTANCE: the lower of ATNF's independent limits, 0.3 to 1.0 kpc (Marelli et al. 2014). The YMW16 electron-density model gives 0.273 kpc, NE2001 0.384."),
            (VM, "PSR J1731-4744", "MODEL DISTANCE: the upper limit for the supernova remnant RCW 114, 0.4 to 0.7 kpc (Shternin et al. 2019, as ATNF lists them). The YMW16 electron-density model gives 5.519 kpc, NE2001 2.785.")):
        w = b.tab(t)
        old = w.row(w.find(n))["Notes"]
        head = old.split("MODEL DISTANCE:")[0]
        assert "MODEL DISTANCE: from the dispersion measure" in old and old.endswith("kpc.") or old.endswith("no value."), old
        b.edit(t, n, "Notes", ..., head + text, "The old note said the distance came from the dispersion measure; the row's own Distance basis says otherwise.")

    # ---- galaxies
    gx = b.tab(GX)
    C, D = "Distance from galactic centre (kly)", "Distance from parent (kly)"
    n = 0
    for r in range(2, gx.last_data_row() + 1):
        x = gx.row(r)
        if x["Parent galaxy"] == "Milky Way" and x[C] != "" and not (x[D] == x[C]):
            assert abs(x[D] - x["Distance (kly)"]) / x["Distance (kly)"] < 0.01, x["Galaxy"]
            b.edit(GX, x["Galaxy"], D, ..., x[C], "The distance from the Milky Way's centre, as the column to its left. The old number was the distance from the Sun.")
            n += 1
    print(n, "satellites")

    f = "FRB 20181119A"
    w = "CHIME/FRB 2019, ApJL 885, L24 (arXiv:1908.03507), source 4 (181119.J12+65), 3 bursts; CHIME/FRB Catalog 2 names it a repeater too."
    b.edit(FR, f, "Class", "one-off so far", "repeater", w)
    b.edit(FR, f, "Class source", "no repeat burst reported in the sources read", w, w, note=False)
    x = b.tab(FR).row(b.tab(FR).find(f))
    b.edit(FR, f, "Links", ..., x["Links"] + "\narXiv:1908.03507: https://arxiv.org/abs/1908.03507", w, note=False)
    b.commit(verbose=False)
    for e in b.rows:
        if e["column"] not in (RANK, "Checked", "Links", D) and not (e["column"] == "Status"):
            print("  ", e["tab"][:20], e["name"], "|", e["column"], "|", str(e["old"])[:70], "->", str(e["new"])[:150])
    print("e.g.", next(e for e in b.rows if e["column"] == "Status")["why"])
    print({k: v for k, v in moved[0].items() if k in ("Black hole", "Status", "Mass detail or limit", "Checked")})
    if not WRITE:
        return

    # ---- the rows that move: appended under the candidates, with the last row's formatting
    log = load_log()
    bc = Wide(BC)
    last = bc.last_data_row()
    meta = next(s["properties"] for s in API.get(spreadsheetId=SID, fields="sheets.properties").execute()["sheets"] if s["properties"]["title"] == BC)
    need = last + len(moved) - meta["gridProperties"]["rowCount"]
    reqs = [{"appendDimension": {"sheetId": meta["sheetId"], "dimension": "ROWS", "length": need}}] if need > 0 else []
    reqs.append({"copyPaste": {"source": {"sheetId": meta["sheetId"], "startRowIndex": last - 1, "endRowIndex": last, "startColumnIndex": 0, "endColumnIndex": len(bc.h)},
                               "destination": {"sheetId": meta["sheetId"], "startRowIndex": last, "endRowIndex": last + len(moved), "startColumnIndex": 0,
                                               "endColumnIndex": len(bc.h)}, "pasteType": "PASTE_FORMAT"}})
    API.batchUpdate(spreadsheetId=SID, body={"requests": reqs}).execute()
    upd = {}
    for j, m in enumerate(moved, 1):
        for h in bc.h:
            upd[bc.a1(h, last + j)] = m["Black hole"] if h == "Candidate" else m[h]
    gs.update_cells(SID, upd, expect={bc.a1("Candidate", last + 1): ""})
    log["moved"].update({m["Black hole"]: {"from": BH, "to": BC, "status": m["Status"]} for m in moved})
    delete_rows(BH, sorted(gone_bh), log, STEP)
    delete_rows(PU, sorted(dup), log, STEP)
    log["title"] = gs.rename_workbook(None, gs.versioned_title())
    save_log(log)
    print("written:", log["title"])


if __name__ == "__main__":
    main()
