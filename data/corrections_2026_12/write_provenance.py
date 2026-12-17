# SPDX-FileCopyrightText: 2026 Cade Summers
# SPDX-License-Identifier: AGPL-3.0-or-later
"""Corrections, last step: the Sources & Provenance entry and the Research log rows.

    python write_provenance.py          plan
    python write_provenance.py write    write, rename
"""
from common import API, DATE, ISO, PL, RL, SID, SP, WRITE, Wide, gs, load_log, q, save_log

STEP = "provenance"
CHANGED = {
    "Systems within 100 ly": "Corrections: habitable-zone text for 3 hosts, planet masses for 4, one age, one mass; HD 101930 counted as 2 stars",
    "Known within 100ly": "Corrections: 8 failed radial velocities cleared, 8 duplicate rows removed, 67 faint Gaia entries marked unconfirmed, host copies refreshed",
    "Multi-stars within 100 ly": "Corrections: HD 101930 B added; GJ 1177 A luminosity, Proxima Centauri distance, one sort key",
    "Planetless 4+ Stars": "Corrections: GJ 119 C, GJ 187.2 Ab and GJ 2130 C to Rejected; GJ 586 C at 1212 arcsec, not 3 AU; three SIMBAD ids",
    "Planets within 100 ly": "Corrections: masses, orbits, eccentricity limits and repeated radii; habitable zones for 128 hosts; Castor Cc to Unconfirmed",
    "Unconfirmed within 100 ly": "Corrections: two withdrawn Gaia DR4 candidates to Rejected, Castor Cc in, a note copied onto 85 cells removed",
    "Rejected candidates": "Corrections: five objects moved in; 19 rows marked NO PUBLISHED REFUTATION; repeated radii cleared",
    "Exomoons": "Correction: one period in the text for eps Ind Bb",
    "100 Nearest Galaxies": "Correction: distance from the Milky Way for its 58 satellites (it held the distance from the Sun)",
    "100 Nearest FRBs": "Correction: FRB 20181119A is a repeater",
    "100 Nearest Black Holes": "Corrections: nine galaxy nuclei taken off (eight upper limits, and M63)",
    "Nearest Black Hole Candidates": "Corrections: 44 marked contradicted by Gaia DR4 and the eight upper limits kept on record, unranked and not drawn; M63 in",
    "100 Nearest Pulsars": "Corrections: two duplicates removed (100 pulsars left), two distance notes",
    "Voyager Pulsar Map": "Corrections: one distance note; ranks",
    "Special Objects": "Correction: BLC1 takes Proxima Centauri's own distance, 4.2465 ly",
    "Photosynthesis limits": "Correction: filmy fern growth limit 3.9 to 1.45",
    "Solvent Compatibility Matrix": "Corrections to four Key Finding texts", "Cosmic Occurrence": "Corrections to three texts",
    "Solar System Reference": "Corrections: solvents liquid at Mars and Jupiter", "Liquid Range vs Pressure": "Formamide's 180 C called a convention",
    "Legend & Notes": "Corrections: lowest metallicity, the habitable-zone paper, the filmy fern line; note on HD 101930 B",
    "Sources & Provenance": "Entry for the December 2026 corrections", "Research log": "Rows updated for the December 2026 corrections",
}
LINES = ["", f"CORRECTIONS FROM THE DECEMBER 2026 VERIFICATION, {DATE.upper()}",
         "  Every tab was checked against outside sources (data/verification_2026_12/REPORT.md) and the owner approved the corrections "
         f"on {DATE}. Each was read against its source again before it was written. Every changed number carries its old value, the "
         "reason and the source in a note on the cell. Every old value and every deleted row, with its formulas and notes, is in "
         "data/corrections_2026_12/write_log.json; the writers are beside it.",
         "  PLANETS: values from the NASA Exoplanet Archive (ps table, 17 Dec 2026), the paper named on each cell. An upper limit is no longer "
         "stored as a value. TOI-6662 b's radius had been copied onto 16 other planets with a template row, and TOI-6276.03's onto five candidates.",
         "  HABITABLE ZONES: filled or redone for 128 hosts whose Systems row said 'Teff outside 2600-7200 K' although it is inside, or whose limits were "
         "stale. Kopparapu et al. 2013 with its erratum, from the L and Teff on file; the coefficients reproduce 305 of the 325 limits already there to 1%.",
         "  MOVED TO REJECTED: the Gaia DR4 candidates of GJ 4274 and GJ 518 (arXiv:2612.03619: in version 1, gone from version 2, 11 Dec 2026), "
         "and the claimed stars GJ 119 C, GJ 187.2 Ab and GJ 2130 C. Their subsystems were collapsed; periods inferred from the old total masses were left.",
         "  MOVED TO UNCONFIRMED: alf Gem Cc (Castor Cc), 'possible' in Wolf et al. 2018 (A&A 620, A72), eclipse timing only.",
         "  19 REJECTED ROWS open with NO PUBLISHED REFUTATION: they are doubtful by their own text, and nothing in print refutes them. Owner's decision: they stay.",
         "  BLACK HOLES: eight 'confirmed' galaxy nuclei were the midpoints of two upper limits (Beifiori et al. 2012, arXiv:1109.6265, Table 1; "
         "Beifiori et al. 2009, arXiv:0809.5103); M63 may be an outflow (Blais-Ouellette et al. 2004, arXiv:astro-ph/0411001). 44 Mueller-Horn "
         "candidates have measured Gaia DR4 orbits with other periods and dark companions of at most 1.4 M-sun (gaiadr4.nss_two_body_orbit, 17 Dec 2026; arXiv:2612.04279, "
         "section 2); the last eight are spectroscopic orbits, which give a minimum mass only. Neither set has a rank, and neither is drawn. "
         "NOT DONE: the 23 new Gaia DR4 black holes, which will change the ranks.",
         "  KNOWN WITHIN 100LY: four APOGEE DR17 and four Gaia velocities between 154 and 567 km/s were failed fits. 67 rows with fidelity_v2 of 0.5 or less "
         "(Rybizki et al. 2022) and nothing but the Gaia entry behind them now read unconfirmed, as 689 did already.",
         "  LEFT ALONE: psi1 Dra A's 2.21 L-sun on Systems and Known (those columns hold the planet host's value, psi1 Dra B's); sulfuric acid's boiling points below "
         "1 bar (still estimates); the Wow! signal's nearest distance (the owner's ruling of 6 Dec 2026 stands until they say otherwise)."]


def main():
    log = load_log()
    assert STEP not in log["steps"]
    touched = {e["tab"] for e in log["edits"]} | {v["to"] for v in log["moved"].values() if "row" not in v["to"]} | {PL}
    assert touched <= set(CHANGED), touched - set(CHANGED)
    rl = Wide(RL)
    upd, exp = {}, {}
    for tab, what in CHANGED.items():
        r = rl.find(tab)
        exp[rl.a1("Tab", r)] = tab
        upd[rl.a1("Last changed", r)], upd[rl.a1("What changed", r)] = ISO, what
    print(len(CHANGED), "Research log rows;", len(LINES), "provenance lines")
    if not WRITE:
        return
    gs.update_cells(SID, upd, expect=exp)
    meta = API.get(spreadsheetId=SID, ranges=[f"{q(SP)}!A1"], fields="sheets(properties(sheetId,gridProperties))").execute()["sheets"][0]["properties"]
    end = meta["gridProperties"]["rowCount"]
    assert gs.read_cells(SID, [f"{q(SP)}!A{end}"])[f"{q(SP)}!A{end}"][0][0].strip()
    API.batchUpdate(spreadsheetId=SID, body={"requests": [{"appendDimension": {"sheetId": meta["sheetId"], "dimension": "ROWS", "length": len(LINES)}}]}).execute()
    a, z = end + 1, end + len(LINES)
    gs.update_cells(SID, {f"{q(SP)}!A{a}:A{z}": [[x] for x in LINES]}, expect={f"{q(SP)}!A{i}": "" for i in (a, z)})
    log["sp_rows"] = [a, z]
    log["steps"].append(STEP)
    log["title"] = gs.rename_workbook(None, gs.versioned_title())
    save_log(log)
    gs.invalidate_cache(SID)
    print("written:", log["title"])


if __name__ == "__main__":
    main()
