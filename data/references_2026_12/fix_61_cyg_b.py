# SPDX-FileCopyrightText: 2026 Cade Summers
# SPDX-License-Identifier: AGPL-3.0-or-later
"""61 Cyg b's row carried 61 Cyg A's luminosity and habitable-zone limits; give it its own host's (18 Dec 2026).

    python data/references_2026_12/fix_61_cyg_b.py          what it would do
    python data/references_2026_12/fix_61_cyg_b.py write    write it, record it, rename the workbook

The row's Planet-host star is 61 Cyg B. Its Host luminosity (0.1507) and its four limits were the primary's, 61 Cyg A's
(Teff 4353.7 K). B's own values are already on the Multi-stars tab: 4040 K and 0.085 L-sun, Kervella et al. 2008
(A&A 488, 667, arXiv:0806.4049, Table 5; its radius 0.595 R-sun at 4040 K gives 0.085 L-sun). The limits are
Kopparapu et al. 2013 with its erratum, the formula the rest of the column follows.
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "corrections_2026_12"))
from common import API, MS, RL, SID, SP, UN, Wide, gs, q, same  # noqa: E402
from write_planets import HZ, hz  # noqa: E402

DATE, ISO = "18 Dec 2026", "2026-12-18"
LOGF = HERE / "fix_61_cyg_b_log.json"
L = "Host luminosity (L-sun)"
KERVELLA = "Kervella et al. 2008, A&A 488, 667 (arXiv:0806.4049), Table 5, as on the Multi-stars tab"


def main():
    assert not LOGF.exists(), "already written"
    un, ms = Wide(UN), Wide(MS)
    r, b = un.find("61 Cyg b"), ms.row(ms.find("61 Cyg B"))
    row = un.row(r)
    assert row["Planet-host star"] == "61 Cyg B" and same(row[L], 0.1507)
    lum, teff = b["Luminosity (L-sun)"], b["Effective temp (K)"]
    assert (lum, teff) == (0.085, 4040)
    old = hz(0.1507, 4353.7)                                        # what is there is the primary's
    assert all(same(row[h], round(v, 6)) or abs(row[h] - v) < 1e-6 for h, v in zip(HZ, old))
    new = [round(v, 6) for v in hz(lum, teff)]
    upd = {un.a1(L, r): lum, **{un.a1(h, r): v for h, v in zip(HZ, new)}}
    exp = {un.a1("Planet", r): "61 Cyg b", un.a1(L, r): row[L]}
    notes = {un.a1(L, r): f"CORRECTED {DATE}: was 0.1507, the luminosity of 61 Cyg A. This row's host is 61 Cyg B: 0.085 L-sun, {KERVELLA}."}
    for h, v, o in zip(HZ, new, old):
        notes[un.a1(h, r)] = (f"INFERRED. CORRECTED {DATE}: was {o:.4f}, computed from 61 Cyg A's 0.1507 L-sun and 4353.7 K. Now Kopparapu et al. "
                              f"2013 (with erratum, arXiv:1301.6674) from 61 Cyg B's own {lum} L-sun and {teff} K ({KERVELLA}). The fit holds for 2600 to 7200 K.")
    for a1, v in upd.items():
        print(a1, "<-", v)
    if "write" not in sys.argv[1:]:
        print("PLAN only.")
        return
    gs.update_cells(SID, upd, expect=exp, value_input="RAW")
    gs.set_note(SID, notes)
    gs.set_border(SID, [un.a1(h, r) for h in HZ], gs.INFERRED_BORDER)
    rl = Wide(RL)
    changed = {UN: "61 Cyg b: its host 61 Cyg B's own luminosity and habitable-zone limits, in place of 61 Cyg A's",
               SP: "Entry for 61 Cyg b's host values", RL: "Rows updated for 61 Cyg b's host values"}
    rupd, rexp = {}, {}
    for tab, what in changed.items():
        k = rl.find(tab)
        rexp[rl.a1("Tab", k)] = tab
        rupd[rl.a1("Last changed", k)], rupd[rl.a1("What changed", k)] = ISO, what
    gs.update_cells(SID, rupd, expect=rexp)
    text = [f"61 CYG B ({DATE}; data/references_2026_12/fix_61_cyg_b.py). Unconfirmed within 100 ly, 61 Cyg b (host 61 Cyg B): Host luminosity "
            f"0.1507 -> 0.085 and the four HZ limits recomputed. They were 61 Cyg A's. B's 4040 K and 0.085 L-sun are {KERVELLA}. INFERRED (orange): "
            "the limits, Kopparapu et al. 2013 with its erratum (arXiv:1301.6674), valid 2600 to 7200 K; the scatter is the paper's fit, well under "
            f"the difference corrected here. New limits: {new[0]} / {new[1]} / {new[2]} / {new[3]} au."]
    meta = API.get(spreadsheetId=SID, ranges=[f"{q(SP)}!A1"], fields="sheets(properties(sheetId,gridProperties))").execute()["sheets"][0]["properties"]
    end = meta["gridProperties"]["rowCount"]
    assert gs.read_cells(SID, [f"{q(SP)}!A{end}"])[f"{q(SP)}!A{end}"][0][0].strip()
    API.batchUpdate(spreadsheetId=SID, body={"requests": [{"appendDimension": {"sheetId": meta["sheetId"], "dimension": "ROWS", "length": 1}}]}).execute()
    gs.update_cells(SID, {f"{q(SP)}!A{end + 1}": text[0]}, expect={f"{q(SP)}!A{end + 1}": ""})
    log = {"old": {a1: (row[L] if a1 == un.a1(L, r) else o) for a1, o in zip(upd, [row[L], *old])}, "new": upd,
           "title": gs.rename_workbook(None, gs.versioned_title())}
    LOGF.write_text(json.dumps(log, indent=1), encoding="utf-8")
    gs.invalidate_cache(SID)
    print("written:", log["title"])


if __name__ == "__main__":
    main()
