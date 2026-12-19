# SPDX-FileCopyrightText: 2026 Cade Summers
# SPDX-License-Identifier: AGPL-3.0-or-later
"""Corrections, step 4: wording on the candidate and rejected tabs, and one note copied onto 90 cells by mistake.

    python write_text.py          plan
    python write_text.py write    write, log, rename

Rejected rows whose own text says nothing in print refutes them now open with those words (owner's decision, 17 Dec
2026: they stay on the tab, marked).
"""
import re

from common import RJ, SID, UN, WRITE, Batch, gs, letter, load_log, q, save_log

MARK = "NO PUBLISHED REFUTATION. "
SAYS = re.compile(r"\b(?:Not|Never)(?: formally)? refuted\b")
F = "Orbit data source / flags"
COPIED = "Published as 0.029 M-Jup (Msini); stored in M-earth as 0.029 x 317.828 (Planets C543)."
TUOMI = "Tuomi et al. 2019 (arXiv:1906.04644), table of candidates: {}. The counts were right, the instruments were not."
TEXT = [
    ("GJ 1177 B b", "18 HARPS RVs", "18 PFS RVs", TUOMI.format("18 PFS")),
    ("GJ 3325 b", "(30 RVs, HARPS+UVES)", "(30 RVs: 9 HARPS, 21 HIRES)", TUOMI.format("9 HARPS + 21 HIRES")),
    ("GJ 553.1 b", "35 RVs (UVES+HIRES)", "35 RVs (9 HARPS, 26 HIRES)", TUOMI.format("9 HARPS + 26 HIRES")),
    ("GJ 784 b", "72 RVs (HARPS+UVES)", "72 RVs (39 HARPS, 33 PFS)", TUOMI.format("39 HARPS + 33 PFS")),
    ("GJ 821 b", "148 RVs of PFS/HARPS/HIRES", "148 RVs (106 UVES, 11 HARPS, 31 HIRES)", TUOMI.format("106 UVES + 11 HARPS + 31 HIRES")),
    ("LSPM J1703+2433 (Gaia DR4 candidate)", "MEASURED: Gaia DR4", "MEASURED, the candidate's own orbit (the second): P 593.694 d, e 0.4134. The star's "
     "other orbit: Gaia DR4", "gaiadr4.nss_multiple_orbits, period2 and eccentricity2. The text gave the first orbit as if it were the candidate's."),
    ("PM J05434-3041 (Gaia DR4 candidate)", "MEASURED: Gaia DR4", "MEASURED, the candidate's own orbit (the second): P 1564.675 d, e 0.1485. The star's "
     "other orbit: Gaia DR4", "gaiadr4.nss_multiple_orbits, period2 and eccentricity2. The text gave the first orbit as if it were the candidate's."),
]


def main():
    b = Batch("text")
    un, rj = b.tab(UN), b.tab(RJ)
    for n, old, new, why in TEXT:
        have = un.row(un.find(n))[F]
        assert old in have, (n, old)
        b.edit(UN, n, F, have, have.replace(old, new), why, note=False)
    for n, cls in (("GJ 119 C", "M1.0V"), ("GJ 187.2 Ab", "F0V"), ("GJ 2130 C", "M2.5"), ("GJ 275.2 Ab", "M4")):
        b.edit(RJ, n, "Primary star class", "~M1", cls, "This system is not on Systems, so the cell's lookup fell back to a class copied from a Gaia candidate's row.", note=False)
    marked = []
    for r in range(2, rj.last_data_row() + 1):
        row = rj.row(r)
        why = row["Rejected because"]
        if SAYS.search(why) and "REFUTED" not in why:
            marked.append(row["Planet"])
            b.edit(RJ, row["Planet"], "Rejected because", why, MARK + why, "Owner's decision: kept here, marked.", note=False)
    print(len(marked), "marked:", marked)
    L = letter(un.col["Mass (M-earth)"])
    notes = gs.get_notes(SID, f"{q(UN)}!{L}1:{L}{len(un.v)}")
    wrong = [a for a, v in notes.items() if v.strip() == COPIED and un.row(int(re.sub("[A-Z]", "", a)))["Planet"] != "HD 23439 A b"]
    print(len(wrong), "copied notes to remove;", "other notes on the column kept:", len(notes) - len(wrong))
    b.commit()
    if WRITE:
        gs.set_note(SID, {f"{q(UN)}!{a}": "" for a in wrong})
        log = load_log()
        log["copied_note"] = {"text": COPIED, "removed_from": [un.row(int(re.sub('[A-Z]', '', a)))["Planet"] for a in wrong]}
        save_log(log)


if __name__ == "__main__":
    main()
