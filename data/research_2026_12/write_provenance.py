# SPDX-FileCopyrightText: 2026 Cade Summers
# SPDX-License-Identifier: AGPL-3.0-or-later
"""December 2026 refresh, step 10: Sources & Provenance, and the Research log rows of every tab touched.

    python write_provenance.py          plan
    python write_provenance.py write
"""
import sys

from common import DATE, ISO, RL, SID, append_sp, gs, load_log, save_log
from fill import q

PLAN = "write" not in sys.argv[1:]
D = "data/research_2026_12"
SP_LINES = [
    "",
    f"DECEMBER 2026 REFRESH OF THE EXOPLANET TABS, {DATE.upper()} ({D}/; report in REPORT.md, every write in write_log.json)",
    "Scope: what was published between the last pulls (TOI table 23 Sep 2026, NASA pscomppars 26 Sep 2026, Multi-stars audit "
    "4-6 Oct 2026) and 13 Dec 2026, within 100 ly. Eight research agents and two verifiers; their findings, with the address "
    f"of every source fetched, are in {D}/agent_output/ (A-H, V1, V2, S). Nothing was taken from Wikipedia. Each row "
    "written carries its own citation in its Source and flags cells; this entry lists the sources and the methods.",
    "SOURCES PULLED 13 Dec 2026: NASA Exoplanet Archive pscomppars, ps and TOI tables (TAP); Gaia DR4 archive (released 2 Dec "
    "2026: gaiadr4.gaia_exoplanet_candidates, nss_two_body_orbit, nss_masses, nss_acceleration_astro, "
    "rv_constrained_single_systems, rv_constrained_multiple_systems, rv_combined_orbital_solutions, nearest_stars_dynamics, "
    "gaia_source); Gaia Collaboration, Sozzetti et al. 2026 (arXiv:2612.15775, the Exoplanet Candidate Catalogue); Gaia "
    "Collaboration, Kervella et al. 2026 (arXiv:2612.03619, dynamics of the nearest stars); Gaia Collaboration, Segransan et "
    "al. 2026 (arXiv:2612.06171, brown-dwarf desert); Handley et al. 2026 (arXiv:2612.06266); Lammers et al. 2026 "
    "(arXiv:2612.06296); arXiv astro-ph.EP and astro-ph.SR listings 10 Sep - 10 Dec 2026; exoplanet.eu; SIMBAD (Harvard "
    "mirror), Gaia DR3 gaia_source and astrophysical_parameters, TIC v8.2 for host stars. NOT REACHED: CDS (SIMBAD "
    "Strasbourg, VizieR, SB9, WDS, ORB6) was down all day; ADS was not searched.",
    "MOVED: Gliese 48 b (Planets -> Rejected: Gaia DR4 shows a stellar companion's orbit); EO Psc b and Van Maanen 2 b "
    "(Unconfirmed -> Rejected); GJ 9404 b (Planets -> Unconfirmed); TOI-6981.01 (Unconfirmed -> Planets as TOI-6981 b, Scott et "
    "al. 2026, arXiv:2609.37597). Reasons are in each row's 'Rejected because' or flags cell.",
    "ADDED TO PLANETS (9): Gaia-9 b (round sig CrB B on Planetless 4+ Stars), HD 361 b, HD 127506 B, TOI-4616 b, G 268-110 b, "
    "SPECULOOS-3 b, HIP 88962 b, HD 126053 b, 2MASS J19262435-1045398 b. ADDED TO UNCONFIRMED (103): 95 Gaia DR4 candidates "
    "(tiers from agent_output/V2.json: Pexo, solution type, significance, period, companion checks; 'unlikely' rows are never "
    "drawn), seven published planets held back as resting on one unrefereed paper or a weak orbit (HD 114853 b, del Eri b, HD "
    "35854 b, GJ 393 c, HD 38973 b, HD 33636 b, HD 150433 b: owner's decision of 13 Dec 2026), and TOI-7931.01. HELD: six "
    "Gaia candidates whose host is a brown dwarf (a planet under section 6) or lies beyond 100 ly (G 245-25, 100.12 ly).",
    "INFERRED VALUES (orange, the sum on each cell): (1) semi-major axes by Kepler's third law, a^3 = P^2 (M1 + M2) in au, yr and "
    "M-sun, from the source's period and masses, where the source prints none (Gaia candidates: Gaia's nss_masses m1 and the "
    "dark-companion m2; exact for the inputs, whose own errors dominate: Gaia's isochrone m1 is good to about 10%, so a to "
    "about 3%). (2) Seven true masses as Msini / sin i with i from gaiadr4.rv_combined_orbital_solutions; valid only where i "
    "is constrained, which is why HD 218566 b was left alone. (3) Multi-stars semi-major axes as a(arcsec) / parallax "
    "(arXiv:2612.03619, Tables 7-8) or by Kepler's third law on the Gaia DR4 period and the masses on the row. (4) Galactic "
    "l/b and direction of motion on the new Systems rows, by astropy from the row's own position, distance, proper motion and "
    "radial velocity. A Gaia candidate's mass is Gaia's LOWER bound for a dark companion, published, not inferred.",
    "NEW SYSTEMS ROWS (100): host data from agent_output/S.json, each field with its catalogue: distance from the Gaia "
    "parallax, class from SIMBAD, mass, Teff and luminosity from TIC v8.2 or Gaia DR3 FLAME / GSP-Phot (Gaia's nss_masses "
    "isochrone m1 where nothing else exists, flagged), HZ bounds by the column's own Kopparapu 2013 recipe. 20 rows have no "
    "luminosity: none is published and none was estimated. A candidate round the secondary of a pair has a row named for "
    "that star, with its primary in 'System stars'; those companions have no Multi-stars rows yet.",
    "PARAMETER UPDATES: GJ 143 b and c (Hobson et al. 2026, A&A 711, A198), HD 39091 c and d (Larsen et al. 2026, AJ 172, 159), "
    "TOI-4324 b and TOI-2540 b (Collier et al. 2026, arXiv:2608.21560, via the archive's row); true masses for 19 planets "
    "(12 printed by Handley et al. 2026 or the Gaia DR4 rv_constrained tables, 7 by arithmetic) and inclinations noted on 5 "
    "more. MULTI-STARS: EO Psc B and HD 109647 B added; nine orbits from Gaia DR4. Dated notes on 13 further rows.",
]
LOG = {  # tab: (what changed, researched?, scope, sources, next check, notes)
    "Systems within 100 ly": ("100 new host rows; planet counts and masses for the hosts changed in the December refresh", True,
                              "Hosts of every new planet and candidate, from catalogues (agent S); existing hosts not re-pulled",
                              "SIMBAD (Harvard mirror), Gaia DR3/DR4, TIC v8.2 (13 Dec 2026)",
                              "With the planet tabs", "New rows of secondaries have no Multi-stars companions yet"),
    "Multi-stars within 100 ly": ("EO Psc B and HD 109647 B added; nine orbits updated from Gaia DR4", True,
                                  "Gaia DR4 orbits and resolved pairs for stars on file; arXiv since Oct 2026",
                                  "Gaia DR4 nss tables; arXiv:2612.03619 (13 Dec 2026). SB9, WDS, ORB6, MSC not reached (CDS down)",
                                  "Retry SB9 / WDS / ORB6 / MSC; Gaia DR4 SB2 papers during 2027", ""),
    "Planets within 100 ly": ("9 planets added, 2 moved out, 1 promoted; 19 true masses; 6 parameter updates", True,
                              "Everything published 26 Sep - 13 Dec 2026 within 100 ly; Gaia DR4 for planets on file",
                              "NASA pscomppars / ps (13 Dec 2026); Gaia DR4 (2 Dec 2026 release); arXiv 10 Sep - 10 Dec 2026; exoplanet.eu",
                              "Monthly (NASA archive is folding DR4 in to about Feb 2027); see major-upcoming-publications.md",
                              "74 planets have DR4 inclinations that disagree between fits: not written"),
    "Unconfirmed within 100 ly": ("103 candidates added (95 from Gaia DR4), 3 moved out, 1 moved in; notes on 10 rows", True,
                                  "Gaia DR4 candidate catalogue within 100 ly; status of every row on file; TOI table",
                                  "gaiadr4.gaia_exoplanet_candidates (9595 rows) and nss tables; NASA TOI table; arXiv (13 Dec 2026)",
                                  "Monthly; Gaia DR4 follow-up papers during 2027", "GD 140 b still open"),
    "Rejected candidates": ("Gliese 48 b, EO Psc b and Van Maanen 2 b moved in", True, "As Unconfirmed and Planets",
                            "As Unconfirmed", "With the planet tabs", ""),
    "Exomoons": (None, True, "Exomoon candidate literature since 26 Sep 2026: nothing new that belongs on the tab",
                 "arXiv listing 10 Sep - 10 Dec 2026 (13 Dec 2026)", "With the planet tabs", ""),
    "Planetless 4+ Stars": ("sig CrB rows count a planet (Gaia-9 b)", False, None, None, None, None),
    "Sources & Provenance": ("Entry for the December 2026 refresh", False, None, None, None, None),
    "Legend & Notes": ("Note on the two star pairs from Gaia DR4", False, None, None, None, None),
    "Research log": ("Rows updated for the December 2026 refresh", False, None, None, None, None),
}


def main():
    log = load_log()
    assert "newplanets" in log and "provenance" not in log
    rng = f"{q(RL)}!A1:H60"
    rows = gs.read_cells(SID, [rng])[rng]
    upd, exp = {}, {}
    for i, r in enumerate(rows, 1):
        if r and r[0] in LOG:
            what, researched, scope, sources, nxt, notes = LOG[r[0]]
            exp[f"{q(RL)}!A{i}"] = r[0]
            if what:
                upd[f"{q(RL)}!B{i}"], upd[f"{q(RL)}!C{i}"] = ISO, what
            if researched:
                upd[f"{q(RL)}!D{i}"] = ISO
            for col, v in (("E", scope), ("F", sources), ("G", nxt), ("H", notes)):
                if v is not None:
                    upd[f"{q(RL)}!{col}{i}"] = v
    assert len(exp) == len(LOG), set(LOG) - {r[0] for r in rows if r}
    print(len(SP_LINES), "S&P lines;", len(upd), "Research log cells")
    for k, v in upd.items():
        print("  ", k, "=", str(v)[:90])
    if PLAN:
        print("PLAN only.")
        return
    sp = append_sp(SP_LINES)
    gs.update_cells(SID, upd, expect=exp, value_input="RAW")
    log["provenance"] = {"date": ISO, "sp": sp, "research_log": len(upd),
                         "title": gs.rename_workbook(None, gs.versioned_title())}
    save_log(log)
    print("written:", log["provenance"])


if __name__ == "__main__":
    main()
