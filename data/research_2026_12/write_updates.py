# SPDX-FileCopyrightText: 2026 Cade Summers
# SPDX-License-Identifier: AGPL-3.0-or-later
"""December 2026 refresh, step 3: parameter updates to planets on file.

    python write_updates.py          plan
    python write_updates.py write

Only values that are the NASA Exoplanet Archive's default (pscomppars) on 13 Dec 2026, from rows the archive
released after the last pull (26 Sep 2026), each read back from the archive by this script's author the same
day. Four further updates an agent read from garbled PDF text (HD 168009 b, 51 Eri b, LTT 1445 A b and c) are
NOT written: see REPORT.md.
"""
import json
import sys

from common import ISO, DATE, PN, SID, SY, gs, load_log, save_log, tab

PLAN = "write" not in sys.argv[1:]
HOBSON = "Hobson et al. 2026, A&A 711, A198 (arXiv:2605.27002)"
LARSEN = "Larsen et al. 2026, AJ 172, 159 (arXiv:2607.12088)"
COLLIER = "Collier et al. 2026 (arXiv:2608.21560)"
ARCH = "NASA Exoplanet Archive pscomppars, read 13 Dec 2026"

# name candidates on file -> ({header: new value}, why)
UPDATES = [
    (("GJ 143 b", "HD 21749 b"), {"Mass (M-earth)": 25.9, "Eccentricity": 0.122, "Radius (R-earth)": 2.809,
                                  "Orbital period (d)": 35.613442, "Semi-major axis (au)": 0.1904},
     f"{HOBSON} (ESPRESSO), Table 2: mass 25.94 +/- 1.3 M-earth, e 0.122 +/- 0.022, R 2.809 +/- 0.062 R-earth. {ARCH}."),
    (("GJ 143 c", "HD 21749 c"), {"Eccentricity": 0.25, "Radius (R-earth)": 0.984,
                                  "Orbital period (d)": 7.789787, "Semi-major axis (au)": 0.0691},
     f"{HOBSON}: e 0.25 (+0.20/-0.13), R 0.984 +/- 0.038 R-earth. {ARCH}. THE MASS IS LEFT AS IT WAS: the paper's "
     "1.43 +/- 0.80 M-earth is a 1.8-sigma best fit with a 3-sigma upper limit of 3.83, which the archive stores as "
     "a measurement; the value on file is itself an earlier upper limit."),
    (("pi Men c", "HD 39091 c"), {"Mass (M-earth)": 3.5, "Mass type": "Mass", "Eccentricity": 0.03},
     f"{LARSEN}, Table 3: mass 3.50 +/- 0.25 M-earth (K 1.16 +/- 0.08 m/s), e 0.03 (+0.04/-0.02). {ARCH}."),
    (("pi Men d", "HD 39091 d"), {"Orbital period (d)": 123.1, "Eccentricity": 0.41, "Semi-major axis (au)": 0.506},
     f"{LARSEN}, Table 3 (three-planet model): P 123.1 +/- 0.2 d, e 0.41 +/- 0.05 (with an informative prior). {ARCH}. "
     "The authors still call pi Men d tentative ('consistent with the existence of pi Men d', more data required); "
     "it stays on Planets as before."),
    (("TOI-4324 b",), {"Radius (R-earth)": 1.23},
     f"{COLLIER}: R 1.23 +/- 0.06 R-earth, as the archive's row for that paper gives it ({ARCH}); the paper's own "
     "table was not read. The 0.937285 R-earth on file was not this planet's: the same figure sat on five rows."),
    (("TOI-2540 b",), {"Radius (R-earth)": 2.29},
     f"{COLLIER}: R 2.29 +/- 0.26 R-earth, as the archive's row for that paper gives it ({ARCH}); the paper's own "
     "table was not read. On file was the TOI table's 2.592."),
]


def main():
    log = load_log()
    assert "planets" in log and "updates" not in log
    pn = tab(PN)
    names = [x[0] for x in pn.v[1:] if x]
    last = pn.last_data_row()
    rj_per_re = next(v for r in range(last + 1, last + 12) for v in [pn.row(r).get("Distance (ly)")]
                     if isinstance(v, (int, float)) and 11.1 < v < 11.3)
    const_row = next(r for r in range(last + 1, last + 12) if pn.row(r).get("Distance (ly)") == rj_per_re)
    upd, exp, formulas, done = {}, {}, {}, {}
    for cands, new, why in UPDATES:
        hit = [n for n in cands if n in names]
        assert len(hit) == 1, (cands, hit)
        r = pn.find(hit[0])
        row = pn.row(r)
        exp[pn.a1("Planet", r)] = hit[0]
        old = {}
        for h, v in new.items():
            old[h] = row[h]
            if h == "Radius (R-earth)":                    # a formula on Radius (R-Jup): write it there, as older rows do
                assert str(pn.formula(r, h)).startswith("="), hit
                formulas[pn.a1("Radius (R-Jup)", r)] = f"={v}/'{PN}'!$C${const_row}"
            else:
                assert not str(pn.formula(r, h)).startswith("="), (hit, h)
                upd[pn.a1(h, r)] = v
        changes = "; ".join(f"{h} {old[h]!r} -> {v}" for h, v in new.items())
        upd[pn.a1("Orbit data source / flags", r)] = (
            f"UPDATED {DATE}: {changes}. {why} || " + str(row["Orbit data source / flags"]))
        upd[pn.a1("Vetting date / last updated", r)] = ISO
        done[hit[0]] = {"row": r, "old": old, "new": new}
        print(f"{hit[0]} (row {r}): {changes}")
    print("R-Jup in R-earth:", rj_per_re, "at C", const_row)
    if PLAN:
        print("PLAN only.")
        return
    gs.update_cells(SID, upd, expect=exp)
    gs.update_cells(SID, formulas, value_input="USER_ENTERED")
    # The hosts' Systems rows repeat the masses.
    sy = tab(SY)
    r1, r2 = sy.find("GJ 143"), sy.find("HD 39091")
    l1, l2 = sy.row(r1)["Planet masses (M-earth)"], sy.row(r2)["Planet masses (M-earth)"]
    assert "GJ 143 b:22.70" in l1 and "HD 39091 c:\u2014" in l2, (l1, l2)
    c1, c2 = sy.a1("Planet masses (M-earth)", r1), sy.a1("Planet masses (M-earth)", r2)
    gs.update_cells(SID, {c1: l1.replace("GJ 143 b:22.70", "GJ 143 b:25.90"),
                          c2: l2.replace("HD 39091 c:\u2014", "HD 39091 c:3.50")}, expect={c1: l1, c2: l2})
    log["updates"] = {"date": ISO, "planets": done, "title": gs.rename_workbook(None, gs.versioned_title())}
    save_log(log)
    pn = tab(PN)
    for n, d in done.items():
        print(n, {h: pn.row(d["row"])[h] for h in d["new"]})


if __name__ == "__main__":
    main()
