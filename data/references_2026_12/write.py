# SPDX-FileCopyrightText: 2026 Cade Summers
# SPDX-License-Identifier: AGPL-3.0-or-later
"""18 Dec 2026: the planet tabs' blank 'Source / discovery reference' cells, and sulfuric acid's two estimates.

    python data/references_2026_12/write.py          plan
    python data/references_2026_12/write.py write    write, rename

1. Every planet-tab row whose Source / discovery reference is blank takes the papers and catalogues the December 2026
   verification found for it: the lines of hybrasil/data/object_sources.json, each with its address.  A source that
   gives a different value from the one on file is left out of the cell (the info panel still lists it, labelled).
2. Sulfuric acid's boiling points at 0.1 and 0.5 bar are boxed orange, with a note saying they are estimates and what
   is published either side of them.  No value changes.
3. The Sources & Provenance entry and the Research log rows.

`write_log.json` keeps every cell written.  Each row is found by its name and checked against the live sheet first.
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(ROOT / "data" / "corrections_2026_12")]
from common import API, PN, RJ, RL, SID, SP, UN, Wide, gs, q  # noqa: E402

DATE, ISO = "18 Dec 2026", "2026-12-18"
WRITE = "write" in sys.argv[1:]
LOGF = HERE / "write_log.json"
COLUMN = "Source / discovery reference"
LR, OB = "Liquid Range vs Pressure", "Orbital Bands"
SOURCES = json.loads((ROOT / "hybrasil" / "data" / "object_sources.json").read_text("utf-8"))

PUBCHEM = "https://pubchem.ncbi.nlm.nih.gov/compound/1118"
ESTIMATE = (
    "INFERRED, WEAK: an estimate. No method or source for it is on file, and no measured vapour-pressure curve of "
    "sulfuric acid reaches this pressure. {which} What is published either side of it: melting point 10.31 C and boiling "
    "point 337 C at 760 mmHg (CRC Handbook of Chemistry and Physics, 95th ed., p. 4-92, as given by HSDB on PubChem, "
    f"{PUBCHEM}); vapour pressure 1 mmHg at 145.8 C (Sax's Dangerous Properties of Industrial Materials, 12th ed., "
    "p. 4107, same page); decomposition at 340 C (ILO-WHO International Chemical Safety Card 0362, "
    "https://chemicalsafety.ilo.org/dyn/icsc/showcard.display?p_card_id=0362). Ayers, Gillett & Gras 1980 "
    "(Geophys. Res. Lett. 7, 433, https://doi.org/10.1029/GL007i006p00433) measured the vapour pressure between 338 "
    "and 445 K only, far below this. CHECK, not a source: a straight Clausius-Clapeyron line through the two CRC and "
    "Sax points gives about {line} C here, some 20 C above the value on file. The acid is also a range of "
    f"concentrations that loses SO3 as it boils, so no single curve is exact. Marked {DATE}; the value is unchanged.")
SULFURIC = {    # cell -> (value expected, the note)
    f"{q(LR)}!C7": ("~10 to ~230", ESTIMATE.format(which="The upper bound, ~230 C at 0.1 bar, is the estimate.", line="254")),
    f"{q(LR)}!D7": ("~10 to ~290", ESTIMATE.format(which="The upper bound, ~290 C at 0.5 bar, is the estimate.", line="309")),
    f"{q(OB)}!D41": (230, ESTIMATE.format(which="Boiling point at 0.1 bar, as on Liquid Range vs Pressure.", line="254")),
    f"{q(OB)}!F41": (290, ESTIMATE.format(which="Boiling point at 0.5 bar, as on Liquid Range vs Pressure.", line="309")),
}


def reference(rows):
    """One cell's text: what each source supports, the source, its address."""
    return "; ".join(f"{label}, {url}" for label, url in rows if not label.startswith("Gives a different value"))


def plan_references():
    upd, exp, per_tab = {}, {}, {}
    for title in (PN, UN, RJ):
        t = Wide(title)
        k, c = t.col[t.key], t.col[COLUMN]
        for i, row in enumerate(t.v[1:], start=2):
            name = str(row[k]).strip() if len(row) > k else ""
            have = str(row[c]).strip() if len(row) > c else ""
            text = reference(SOURCES.get(title, {}).get(name, ()))
            if not name or have or not text:
                continue
            upd[t.a1(COLUMN, i)] = text
            exp[t.a1(t.key, i)] = row[k]
            exp[t.a1(COLUMN, i)] = ""
            per_tab[title] = per_tab.get(title, 0) + 1
    return upd, exp, per_tab


def lines(per_tab):
    n = ", ".join(f"{v} on {k}" for k, v in per_tab.items())
    return ["", f"SOURCE / DISCOVERY REFERENCE FILLED, AND SULFURIC ACID'S ESTIMATES MARKED, {DATE.upper()}",
            f"  SOURCE / DISCOVERY REFERENCE was blank on most planet rows. It is filled on {n}: the papers and catalogues the December 2026 "
            "verification found each row's values in (data/verification_2026_12/agent_output/*_sources.json, as built into "
            "hybrasil/data/object_sources.json after the corrections of 17 Dec 2026). Each entry says what it supports ('Orbit, mass: ...'), names the "
            "source and gives its address; 'See also' marks a source that lists the object without its values having been compared. A source "
            "found to give a different value from the one on file is not in the cell; the app's info panel lists it, labelled as such. Looked up, "
            "not inferred: no border. Writer and log: data/references_2026_12/.",
            "  SULFURIC ACID, boiling point at 0.1 and 0.5 bar (Liquid Range vs Pressure C7, D7; Orbital Bands D41, F41): boxed orange, values unchanged "
            "(~230 and ~290 C). They are estimates with no method on file. Published either side: melting point 10.31 C and boiling point 337 C at 760 mmHg "
            f"(CRC Handbook, 95th ed., p. 4-92, via HSDB, {PUBCHEM}); vapour pressure 1 mmHg at 145.8 C (Sax, 12th ed., p. 4107, same page); "
            "decomposition 340 C (ICSC 0362). Ayers, Gillett & Gras 1980 (GRL 7, 433, doi:10.1029/GL007i006p00433) covers 338-445 K only. Scatter: a "
            "Clausius-Clapeyron line through the CRC and Sax points gives about 254 and 309 C, so the estimates may be 20 C low; valid range: none "
            "established below 1 bar. The band's inner edge below 1 bar moves with them.",
            "  NOTED WHILE CHECKING: source S12 (NOAA CAMEO, chris/SAC.pdf) is the sheet for SPENT sulfuric acid (specific gravity 1.39, boiling point "
            "100 C). Its 'Not pertinent' critical point is as cited, but it gives no melting point: the 10.3 C on Reference Constants is the CRC's 10.31 C."]


def main():
    log = json.loads(LOGF.read_text("utf-8")) if LOGF.exists() else {}
    assert not log.get("title"), f"already written: {log['title']}"
    upd, exp, per_tab = plan_references()
    for a1, text in list(upd.items())[:3]:
        print(a1, "<-", text[:240])
    print(per_tab, "longest", max(map(len, upd.values())))
    changed = {t: f"Source / discovery reference filled for {n} rows from the December 2026 verification" for t, n in per_tab.items()}
    changed[LR] = "Sulfuric acid's boiling points at 0.1 and 0.5 bar boxed orange as estimates, with a note; values unchanged"
    changed[OB] = changed[LR]
    changed[SP], changed[RL] = "Entry for the references and the sulfuric acid estimates", "Rows updated for the references and the sulfuric acid estimates"
    text = lines(per_tab)
    if not WRITE:
        print("PLAN only.", len(upd), "cells;", len(SULFURIC), "notes;", len(text), "provenance lines")
        return

    keys = list(exp)                                           # the guard: every name, and every blank
    for i in range(0, len(keys), 100):
        got = API.values().batchGet(spreadsheetId=SID, ranges=keys[i:i + 100], valueRenderOption="UNFORMATTED_VALUE").execute()["valueRanges"]
        for a1, block in zip(keys[i:i + 100], got):
            have = (block.get("values") or [[""]])[0]
            assert (have[0] if have else "") == exp[a1], (a1, have, exp[a1])
    gs.update_cells(SID, upd)

    live = gs.read_cells(SID, list(SULFURIC))
    for a1, (want, _) in SULFURIC.items():
        assert live[a1][0][0] == want, (a1, live[a1], want)
    old = {a1: gs.get_notes(SID, a1) for a1 in SULFURIC}
    assert not any(old.values()), old
    gs.set_note(SID, {a1: note for a1, (_, note) in SULFURIC.items()})
    gs.set_border(SID, list(SULFURIC), gs.INFERRED_BORDER)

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

    log = {"references": upd, "sulfuric": {a1: note for a1, (_, note) in SULFURIC.items()}, "research_log": changed, "sp_rows": [a, z],
           "title": gs.rename_workbook(None, gs.versioned_title())}
    LOGF.write_text(json.dumps(log, indent=1, ensure_ascii=False), encoding="utf-8")
    gs.invalidate_cache(SID)
    print("written:", log["title"])


if __name__ == "__main__":
    main()
