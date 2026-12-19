# SPDX-FileCopyrightText: 2026 Cade Summers
# SPDX-License-Identifier: AGPL-3.0-or-later
"""Corrections, step 6: Known within 100ly.

    python write_known.py          plan
    python write_known.py write    write, delete the duplicate rows (logged), rename
"""
import re

from common import DATE, ISO, KN, MS, SY, WRITE, Batch, Wide, delete_rows, gs, load_log, same, save_log

STEP = "known"
NAME, SRC, REFS = "System / Host", "Kinematics source", "Kinematics refs"
RV = ["Radial velocity (km/s)", "Space velocity (km/s)", "Motion toward l (deg, heliocentric)", "Motion toward b (deg, heliocentric)"]
APO = "The APOGEE DR17 fit failed: an ultracool dwarf fitted as a 4,600-4,700 K star at the edge of the template grid ([Fe/H] -2.5). A velocity near {} km/s is not real."
BAD_RV = {
    "GJ 10611": APO.format(491), "Gaia DR3 1329300388227708800": APO.format(567),
    "Gaia DR3 5671384265738137984": APO.format(562), "Gaia DR3 4572719468075516288": APO.format(524),
    "GJ 1087": "A magnetic white dwarf (EGGR 290): Gaia fitted it with cool-star templates. SIMBAD adopts no velocity.",
    "GJ 11192": "A magnetic white dwarf (UPM J0812-3529): Gaia fitted it with cool-star templates.",
    "GJ 277 C": "Its bound companions A and B move at -0.8 km/s; 154 km/s is a failed or blended Gaia fit.",
    "GJ 851.5 B": "Its bound companion A moves at +20 km/s; -351 km/s is a failed Gaia fit.",
}
DUPLICATES = {"GJ 10292": "5151358868307074432", "GJ 12032": "1226624350292337792", "GJ 417 BC": "761918578311083264",
              "GJ 10067": "2800081221135505536", "GJ 11706": "3896357089270247168", "GJ 10490": "3264130653394056320",
              "GJ 10034": "2361294885296927488", "GJ 11113": "3056233482992410496"}
# Below a fidelity of 0.5, as the 689 already marked, except these real objects: known from papers of their own.
REAL = {"NAME Kelu-1", "RX J0936.9-2610A", "2MASS J03454743+5137159", "2MASS J07414279-0506464", "Gaia DR2 1938960722332184704"}
FID = re.compile(r"fidelity_v2 ([\d.]+)")


def main():
    log = load_log()
    assert STEP not in log["steps"]
    b = Batch(STEP)
    k, sy = b.tab(KN), Wide(SY)
    for n, why in BAD_RV.items():
        x = k.row(k.find(n))
        assert abs(x[RV[0]]) > 100
        for h in RV:
            b.edit(KN, n, h, ..., "", why, note=h == RV[0])
        pm = str(x[SRC]).split("PM:", 1)[1].split("|")[0].strip()
        b.edit(KN, n, SRC, ..., f"RV: rejected {DATE} (was {x[RV[0]]:g} km/s, a failed fit); PM: {pm}", why, note=False)
        b.edit(KN, n, REFS, ..., "PM: " + str(x[REFS]).split("PM:", 1)[1].strip(), why, note=False)
    gone = []
    for gj, gid in DUPLICATES.items():
        a, g = k.row(k.find(gj)), k.row(k.find("Gaia DR3 " + gid))
        sep = ((a["RA (deg, ICRS)"] - g["RA (deg, ICRS)"]) ** 2 + (a["Dec (deg, ICRS)"] - g["Dec (deg, ICRS)"]) ** 2) ** 0.5 * 3600
        assert sep < 0.6 and not g["CNS5 id"]
        why = f"The same object had two rows {sep:.2f} arcsec apart, {gj} (CNS5, no Gaia id) and this Gaia row. One kept."
        gone.append((gj, k.find("Gaia DR3 " + gid)))
        b.edit(KN, "Gaia DR3 " + gid, "CNS5 id", "", a["CNS5 id"], why)
        b.edit(KN, "Gaia DR3 " + gid, "Existence", ..., "confirmed: SIMBAD, CNS5, Gaia DR3", why, note=False)
    taken = {"Gaia DR3 " + g for g in DUPLICATES.values()}
    marked = []
    for i in range(1, len(k.v)):
        x = k.row(i + 1)
        m = FID.search(str(x[SRC]))
        if x["Plotted"] is not False or not m or x["SIMBAD main_id"] in REAL or x[NAME] in taken:
            continue
        if float(m.group(1)) <= 0.5 and str(x["Existence"]).startswith("confirmed") and "Gaia DR3" in x["Existence"]:
            marked.append(x[NAME])
            b.edit(KN, x[NAME], "Existence", ..., f"unconfirmed: only cited in Gaia DR3 (fidelity_v2 {m.group(1)})",
                   "Its Gaia astrometry is probably spurious and SIMBAD only repeats the Gaia entry.", note=False, row=i + 1)
    print(len(marked), "marked unconfirmed, e.g.", marked[:5])
    # The typed copies of the Systems rows this pass changed.
    hosts = {e["name"] for e in log["edits"] if e["tab"] == SY} | {"HD 101930", "GJ 806", "HD 189567"}
    pn = {e["name"] for e in log["edits"] if e["column"].startswith("HZ inner, opt")}
    p = Wide("Planets within 100 ly")
    hosts |= {p.row(r)["Planet-host star"] for r in range(2, p.last_data_row() + 1) if p.row(r)["Planet"] in pn}
    hz = ["HZ distance", "Planets in HZ", "HZ planet names"]
    full = [h for h in k.h if "band, " in h] + ["Host luminosity (L-sun)", "Planet masses (M-earth)", "Mass type", "Host mass (M-sun)",
                                               "Age (Gyr)", "Stars in system", "System stars"]
    typed = {e["name"] for e in log["edits"] if e["tab"] == SY} | {"HD 101930", "GJ 806", "HD 189567"}
    n = 0
    names = {r[0]: i + 1 for i, r in enumerate(k.v) if r}
    for host in sorted(hosts):
        if host not in names or host not in {r[0] for r in sy.v if r}:
            continue
        s, x = sy.row(sy.find(host)), k.row(names[host])
        for h in hz + (full if host in typed else []):
            if not same(s[h], x[h]):
                b.edit(KN, host, h, ..., s[h], "As on Systems within 100 ly.", note=False)
                n += 1
    b.edit(KN, "Gaia DR3 5341793904317279488", "Plotted", False, True, "It is HD 101930 B, on Multi-stars now.")
    print(n, "cells copied again from Systems;", len(gone), "duplicate rows to delete")
    b.rows = [e for e in b.rows]
    b.commit(verbose=False)
    if not WRITE:
        return
    log = load_log()
    delete_rows(KN, [g for g, _ in gone], log, STEP)
    k = Wide(KN)
    upd, exp = {}, {}
    for gj, gid in DUPLICATES.items():
        c = k.a1(NAME, k.find("Gaia DR3 " + gid))
        upd[c], exp[c] = gj, "Gaia DR3 " + gid
    gs.update_cells(__import__("common").SID, upd, expect=exp)
    log["renamed_rows"] = {"Gaia DR3 " + g: n for n, g in DUPLICATES.items()}
    log["title"] = gs.rename_workbook(None, gs.versioned_title())
    save_log(log)
    print("written:", log["title"], ISO)


if __name__ == "__main__":
    main()
