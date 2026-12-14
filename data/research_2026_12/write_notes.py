# SPDX-FileCopyrightText: 2026 Cade Summers
# SPDX-License-Identifier: AGPL-3.0-or-later
"""December 2026 refresh, step 6: what the new literature says about rows that stay where they are.

    python write_notes.py          plan
    python write_notes.py write

A dated line goes on the front of each row's 'Orbit data source / flags'. Three candidates also take revised
transit values from their own survey's v2.0 tables. No tier changes, no moves: those were step 1.
"""
import sys

from common import DATE, ISO, PN, SID, UN, gs, load_log, save_log, tab

PLAN = "write" not in sys.argv[1:]
NEAR = "Gaia Collaboration, Kervella et al. 2026, 'Gaia DR4: High-accuracy dynamics of the nearest stars' (arXiv:2612.03619)"
TSCHUDI = ("Tschudi, mdwarf-transit-survey repository v2.0 (revision tables of Nov 2026, runs to 9 Dec 2026; Zenodo "
           "doi:10.5281/zenodo.25040999); the revised paper is not on arXiv yet (arXiv:2607.23781v3 is the old list)")
XUAN = "Xuan, Gan, Feng et al. 2026 (arXiv:2611.31057)"
DESTRIEZ = "Destriez, Lagrange et al. 2026, 'Searching for substellar companions with Gaia V', A&A accepted (arXiv:2610.31006)"

# (tab, row name, note, {header: new value})
NOTES = [
    (PN, "GJ 896 A b",
     "NOT RECOVERED BY GAIA DR4. Gaia Collaboration, Sozzetti et al. 2026 (arXiv:2612.15775), Sect. 5.1.2: the planet "
     "'is not detected by Gaia: the archive contains only nss_acceleration_astro solutions for both GJ 896 A and GJ "
     "896 B, despite the expectedly well-sampled period' and an expected orbit of ~0.5 mas. One sentence in a "
     "catalogue paper, with no upper limit, about a close active M-dwarf pair that is hard for Gaia: not a "
     "refutation, so the row stays on Planets, flagged. Re-check when a dedicated paper appears.", {}),
    (PN, "HIP 79431 b",
     f"TRUE MASS CLAIMED, NOT WRITTEN: {XUAN} fit the radial velocities with Hipparcos and Gaia DR2/DR3 astrometry "
     "and find a nearly face-on orbit, i 176.3 (+0.7/-1.6) deg, true mass 31.3 (+8.5/-9.7) M-Jup, P 109.919 d, a "
     "0.358 au, e 0.332: a brown dwarf they rename HIP 79431 B (still a planet by this model's rule). "
     f"{DESTRIEZ} read the same star as two companions and find a massive face-on b 'less likely'; Gaia DR4's own "
     "joint fit gives i 90.5 (+18/-18) deg. The three do not agree, so the Msini on file is kept.", {}),
    (PN, "eps Eri b",
     f"GAIA DR4 INCLINATIONS DISAGREE: {NEAR}, Table A.8 (circular photocentric fit): 1.20 +/- 0.27 M-Jup, i 45.7 +/- "
     "6.4 deg, P 2824 +/- 376 d; the archive's rv_combined_orbital_solutions gives i 32.4 deg and another solution "
     "type 54.2 deg. Nothing on the row is changed.", {}),
    (UN, "HD 109647 b",
     "THE TREND NOW HAS A STAR TO EXPLAIN IT: Gaia DR4 puts a neighbour 1.04 arcsec away at the host's parallax (27 au "
     "projected; HD 109647 B on Multi-stars, added the same day). A 0.35 M-sun star there can accelerate the host by "
     "up to ~90 m/s/yr (this workbook's arithmetic), several times the 17 m/s/yr trend this candidate is. Kept "
     "ambiguous until someone fits it; likely headed for Rejected candidates.", {}),
    (UN, "61 Cyg b",
     "Sanghi et al. 2026, 'Worlds Next Door V' (arXiv:2609.32893): absolute astrometry, Gaia RUWE, MMT imaging and "
     "four decades of radial velocities are all compatible with a companion of about 8 +/- 3 M-Jup at about 8 +/- 3 "
     "au (8.5 M-Jup at 8.2 au if round A, 8.2 at 8.5 if round B); 'It cannot be determined which component of the "
     f"binary the candidate orbits'. {NEAR} finds more residual scatter for A (0.43 mas) than B (0.26), a weak hint "
     "for A. The row's 10 M-Jup and its host are left as they were.", {}),
    (UN, "HD 107146 candidate (PMa, a 2.5-20 au)",
     "RANGE TIGHTENED: Lagrange et al. 2026, 'Searching for substellar companions with Gaia IV', A&A accepted "
     "(arXiv:2611.26774): 'a 2-6 MJ planet orbiting between 2 and 10 au, with the bulk of the sma solutions between "
     "2-5 au' (inclination taken as the disc's, e < 0.3). The paper calls it HD 107146 b and exoplanet.eu lists it "
     "as confirmed (4 M-Jup, 6 au); there is still no orbit, so it stays a range and ambiguous here.", {}),
    (UN, "LAWD 37 b",
     f"THE ANOMALY SURVIVES GAIA DR4 AND STRENGTHENS: {NEAR}: Hipparcos-Gaia DR4 proper-motion anomaly 0.453 +/- "
     "0.094 mas/yr (S/N about 5) and a constant-acceleration fit with tangential S/N 8.1 "
     "(gaiadr4.nearest_stars_dynamics). No orbit; not in the Gaia exoplanet-candidate table. Values unchanged.", {}),
    (UN, "Proxima Cen c",
     f"WEAK SUPPORT FROM GAIA DR4: {NEAR}: a tentative photocentric orbit for Proxima, P 2106 +/- 730 d, a 1.60 +/- "
     "0.38 au, dark-companion mass 0.016 +/- 0.012 M-Jup (about 5 M-earth, 1.3 sigma), i 73 +/- 8 deg, 'compatible' "
     "with this candidate. The archive's joint fit gives P 1975.5 d, e 0.159, i 35.0 deg: the two inclinations "
     "disagree. Values and tier unchanged.", {}),
    (UN, "HIP 79431 c",
     f"INDEPENDENT SUPPORT, AND A RIVAL READING: {DESTRIEZ} conclude two companions orbit HIP 79431; the outer one is "
     "allowed a 2.5-30 au and 4.5-80 M-Jup from astrometry alone, or 2.5-4 au and 4-20 M-Jup with radial-velocity "
     f"and imaging limits (i = 90 deg assumed). {XUAN} instead put the whole astrometric signal on b as a 31 M-Jup "
     "face-on brown dwarf. Not reconciled; values unchanged.", {}),
    (UN, "TOI-4353.01",
     f"PERIOD SUPPORTED: {TSCHUDI}: six events through Sector 108 at P 39.89909 d; the last two arrive 138 and 155 "
     "min early (timing variations or a small period error). Aligned-fold false-positive probability 5.6-7.2%, "
     "above the usual 1% for validation. ExoFOP on 2 Dec 2026 still lists 718.18 d.", {"Orbital period (d)": 39.89909}),
    (UN, "TOI-4353 candidate P=2.93d",
     f"DROPPED BY ITS OWN AUTHOR, KEPT HERE FOR NOW: {TSCHUDI}: the v2.0 revision cuts the new-candidate list from 13 "
     "to 8 and this signal (2.927759 d) is no longer in its tables. Repository tables only, so the row waits for "
     "the published revision before it moves to Rejected candidates.", {}),
    (UN, "TOI-6284 candidate P=5.24d",
     f"REVISED VALUES: {TSCHUDI}, where it is TOI-6284.02: P 5.244551 d, R 0.877 (+0.058/-0.060) R-earth, depth 350 "
     "ppm, SDE 21.72.", {"Orbital period (d)": 5.244551, "Radius (R-earth)": 0.877}),
    (UN, "TOI-6284 candidate P=7.35d",
     f"REVISED VALUES: {TSCHUDI}, where it is TOI-6284.03: P 7.349289 d, R 0.987 +/- 0.066 R-earth, depth 474 ppm, "
     "SDE 26.75.", {"Orbital period (d)": 7.349289, "Radius (R-earth)": 0.987}),
]


def main():
    log = load_log()
    assert "multistars" in log and "notes" not in log
    tabs = {PN: tab(PN), UN: tab(UN)}
    upd, exp, formulas, done = {}, {}, {}, []
    for title, name, note, new in NOTES:
        t = tabs[title]
        r = t.find(name)
        row = t.row(r)
        exp[t.a1(t.h[0], r)] = name
        changes = ""
        for h, v in new.items():
            changes += f" {h} {row[h]!r} -> {v}."
            if h == "Radius (R-earth)":
                f = str(t.formula(r, "Radius (R-Jup)"))
                assert f.startswith("=") and "/" in f, (name, f)
                formulas[t.a1("Radius (R-Jup)", r)] = f"={v}/" + f.split("/", 1)[1]
            else:
                upd[t.a1(h, r)] = v
        upd[t.a1("Orbit data source / flags", r)] = (
            f"{DATE}: {note}{changes} || " + str(row["Orbit data source / flags"])).rstrip(" |")
        upd[t.a1("Vetting date / last updated", r)] = ISO
        done.append([title, name, r, new])
        print(f"{title[:11]} row {r:3} {name}:{changes or ' note only'}")
    if PLAN:
        print("PLAN only.")
        return
    gs.update_cells(SID, upd, expect=exp)
    gs.update_cells(SID, formulas, value_input="USER_ENTERED")
    log["notes"] = {"date": ISO, "rows": done, "title": gs.rename_workbook(None, gs.versioned_title())}
    save_log(log)
    print("written:", log["notes"]["title"])


if __name__ == "__main__":
    main()
