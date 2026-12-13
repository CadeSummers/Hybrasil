# SPDX-FileCopyrightText: 2026 Cade Summers
# SPDX-License-Identifier: AGPL-3.0-or-later
"""December 2026 refresh, step 2: three new planets round stars already on file.

    python write_planets.py          plan
    python write_planets.py write

  Gaia-9 b      round sig1 CrB (the workbook's sig CrB B, on Planetless 4+ Stars): 1.29 M-Jup, P 932 d
  HD 361 b      3.76 M-Jup, P 20.26 yr
  HD 127506 B   a brown dwarf, so a planet (docs/hybrasil-instructions.md section 6): 50.3 M-Jup, P 2662 d

Each was re-opened by an independent verifier (agent_output/V1.json). The three semi-major axes are
Kepler's third law on the published period and masses: orange, with the arithmetic on the cell.
"""
import json
import sys

from common import (DATE, ISO, PL, PN, SID, SY, fix_distance, gs, load_log, mb, props, save_log, tab)

PLAN = "write" not in sys.argv[1:]
sys.path.insert(0, str(mb.ROOT / "data" / "unconfirmed_search" / "pack"))
import hz  # noqa: E402  the sheet's own Kopparapu recipe

GAIA_EXO = "Gaia Collaboration, Sozzetti et al. 2026, A&A, accepted (arXiv:2612.15775)"
GAIA_BD = "Gaia Collaboration, Segransan, Delisle et al. 2026 (arXiv:2612.06171)"
WU = "Wu et al. 2026, submitted to AJ (arXiv:2611.35711)"
LI = "Li, Currie et al. 2026, submitted to AJ (arXiv:2611.31419)"
ARCHIVE = "Gaia DR4 archive (gaiadr4.nss_two_body_orbit, nss_masses; queried 13 Dec 2026)"


def kepler_a(p_d, m_sun):
    return round(((p_d / 365.25) ** 2 * m_sun) ** (1 / 3), 3)


def main():
    log = load_log()
    assert "moves" in log and "planets" not in log
    pn, sy, pl = tab(PN), tab(SY), tab(PL)
    last = pn.last_data_row()
    mj = next(v for r in range(last + 1, last + 12) for v in [pn.row(r).get("Distance (ly)")]
              if isinstance(v, (int, float)) and 317 < v < 318.5)            # the sheet's M-Jup in M-earth
    for n in ("Gaia-9 b", "HD 361 b", "HD 127506 B"):
        assert n not in [x[0] for x in pn.v[1:] if x], n

    # --- Gaia-9 b
    sig = next(i + 1 for i, x in enumerate(pl.v) if x and x[0] == "sig CrB" and x[1] == "sig CrB B")
    sb = pl.row(sig)
    g9_m, g9_p, g9_e, g9_m1 = 1.29, 932.205, 0.232, 1.04
    g9_a = kepler_a(g9_p, g9_m1 + g9_m / 1047.57)
    gaia9 = ({
        "Planet": "Gaia-9 b", "Host system (primary star)": "sig CrB", "Planet-host star": "sig CrB B",
        "Planet-host class": sb["Stellar Class"], "Host luminosity (L-sun)": sb["Luminosity (L-sun)"],
        "Mass (M-earth)": round(g9_m * mj, 1), "Mass type": "Mass (astrometric)",
        "Orbital period (d)": g9_p, "Semi-major axis (au)": g9_a, "Eccentricity": g9_e,
        "Confidence tier": "confirmed", "Vetting date / last updated": ISO, "Catalogue distance (ly)": 73.98,
        "Detection method": "Astrometry (Gaia DR4), validated by radial velocity (Keck/HIRES)",
        "Orbit Direction": "Prograde (assumed)",
        "Source / discovery reference": (
            f"{GAIA_EXO}, 'Gaia DR4: The Exoplanet Candidate Catalogue', Sect. 6.5.1 and Table 4, which names it "
            "Gaia-9: a candidate round sigma1 CrB, 'one of the components of the notable quintuple stellar system "
            "sigma CrB', Mc = 1.1 M-Jup, P = 932 d, validated with 105 HIRES radial velocities over 22 yr (K = 11 +/- "
            f"2 m/s, P = 952 +/- 9 d, e = 0.22 +/- 0.15). {ARCHIVE}, source 1328866562170960384: P 932.205 +/- "
            "25.5 d, e 0.232 +/- 0.175, i 50.75 +/- 8.7 deg, a0 0.0987 mas (significance 8.2), m2 0.0012288 M-sun = "
            "1.29 M-Jup (1.12-1.45), parallax 44.085 mas."),
        "Orbit data source / flags": (
            f"ADDED {DATE}. The host is sigma1 CrB, this workbook's 'sig CrB B' on Planetless 4+ Stars (G1V, 1.02 "
            "M-sun there; Gaia's own isochrone mass is 1.04): the planet makes the sig CrB quintuple a planetary "
            "system. P, e and the mass are the Gaia DR4 archive's (solution OrbitalAlternativeAcceleration: an "
            "orbit plus acceleration terms that absorb the 736-yr orbit about sigma2 CrB); the paper prints 1.1 "
            "M-Jup and the radial velocities give P 952 +/- 9 d, so the period is good to about 2%. Elements the "
            "tab has no column for: i 50.75 +/- 8.7 deg. The Gaia id on file against 'sig CrB Aa' "
            "(1328866562170960512) is the other star's."),
    }, {"Semi-major axis (au)": (
        f"INFERRED: Kepler's third law, P {g9_p} d and M1 + M2 = {g9_m1} + {g9_m / 1047.57:.4f} M-sun (Gaia DR4 "
        f"nss_masses) -> {g9_a} au. Not in any Gaia table.")})

    # --- HD 361 b
    sr = sy.find("HD 361")
    s = sy.row(sr)
    lum, teff, m1 = s["Host luminosity (L-sun)"], s["Effective temp (K)"], s["Host mass (M-sun)"]
    b = hz.bounds(lum, teff)
    h_m, h_pyr, h_e = 3.76, 20.26, 0.07
    h_p = round(h_pyr * 365.25)
    h_a = kepler_a(h_p, m1 + h_m / 1047.57)
    hd361 = ({
        "Planet": "HD 361 b", "Host system (primary star)": "HD 361", "Planet-host star": "HD 361",
        "Planet-host class": s["Stellar Class"], "Host luminosity (L-sun)": lum,
        "HZ inner, optimistic (au)": b[0], "HZ inner, conservative (au)": b[1],
        "HZ outer, conservative (au)": b[2], "HZ outer, optimistic (au)": b[3],
        "Mass (M-earth)": round(h_m * mj, 1), "Mass type": "Mass (RV + astrometry)",
        "Orbital period (d)": h_p, "Semi-major axis (au)": h_a, "Eccentricity": h_e,
        "Confidence tier": "confirmed", "Vetting date / last updated": ISO,
        "Catalogue distance (ly)": s["Distance (ly)"],
        "Detection method": "Radial velocity + astrometry (Hipparcos-Gaia)",
        "Orbit Direction": "Prograde (assumed)",
        "Source / discovery reference": (
            f"{WU}, 'Long-period Giant Companions to HD 361, HD 196068, and HD 203432: Joint RV and Astrometric "
            "Constraints': P 20.26 (+0.65/-0.62) yr, true mass 3.76 (+0.44/-0.30) M-Jup, e 0.07 (+0.04/-0.03). "
            f"Independently: {LI} (HARPS + Hipparcos-Gaia): 4.37 (+1.2/-0.91) M-Jup, a 8.6 (+3.6/-1.2) au, e 0.17 "
            "(+0.24/-0.12), P 24.4 (+18/-3.7) yr, i 61 or 116 deg."),
        "Orbit data source / flags": (
            f"ADDED {DATE}. TWO PREPRINTS, NEITHER ACCEPTED YET, reporting the same planet independently; the row "
            "takes Wu et al., the tighter fit, and the two agree within Li et al.'s errors. Not yet in the NASA "
            "archive; exoplanet.eu lists it as HIP 669 b with Wu et al.'s values. The period is longer than the "
            "radial-velocity baseline. The single-transit CTOI on Unconfirmed (CTOI 289624436.01) is a different "
            "object. P written as 20.26 Julian yr x 365.25."),
    }, {"Semi-major axis (au)": (
        f"INFERRED: Kepler's third law, P {h_pyr} yr (Wu et al. 2026) and M1 + M2 = {m1} (this workbook's Systems "
        f"row) + {h_m / 1047.57:.4f} M-sun -> {h_a} au. exoplanet.eu prints 7.35 au; the paper's own value was "
        "not read.")})

    # --- HD 127506 B
    sib = pn.row(pn.find("HD 127506 b"))
    b_m, b_p, b_e, b_m1 = 50.3, 2661.88, 0.6876, 0.705
    b_a = kepler_a(b_p, b_m1 + b_m / 1047.57)
    hd127506 = ({
        "Planet": "HD 127506 B", "Host system (primary star)": "HD 127506", "Planet-host star": "HD 127506",
        "Planet-host class": sib["Planet-host class"], "Host luminosity (L-sun)": sib["Host luminosity (L-sun)"],
        **{h: sib[h] for h in ("HZ inner, optimistic (au)", "HZ inner, conservative (au)",
                               "HZ outer, conservative (au)", "HZ outer, optimistic (au)")},
        "Mass (M-earth)": round(b_m * mj, 1), "Mass type": "Mass (astrometric + spectroscopic)",
        "Orbital period (d)": b_p, "Semi-major axis (au)": b_a, "Eccentricity": b_e,
        "Confidence tier": "confirmed", "Vetting date / last updated": ISO,
        "Catalogue distance (ly)": sy.row(sy.find("HD 127506"))["Distance (ly)"],
        "Detection method": "Astrometry + radial velocity (Gaia DR4 AstroSpectroSB1)",
        "Orbit Direction": "Prograde (assumed)",
        "Source / discovery reference": (
            f"{ARCHIVE}, source 1480314599451475712, solution AstroSpectroSB1 (significance 67): P 2661.88 +/- "
            "39.82 d, e 0.6876 +/- 0.0064, i 131.80 +/- 0.38 deg, a0 9.275 mas, K1 0.916 +/- 0.054 km/s; nss_masses "
            f"m1 0.705, m2 0.048046 M-sun (0.04500-0.05118) = 50.3 M-Jup (47.1-53.6). {GAIA_BD}, 'Gaia DR4: "
            "Exploring the brown-dwarf desert and the architectures of multiple systems': 2660 +/- 37 d, 48.1 "
            "M-Jup, i 131.8 +/- 0.4 deg, labelled 'Known'."),
        "Orbit data source / flags": (
            f"ADDED {DATE}: a brown dwarf is a planet under the model's rule (docs/hybrasil-instructions.md section "
            "6). 50.3 M-Jup is the archive's combined astrometric + spectroscopic value; the Gaia paper prints "
            "48.1 from the astrometry-only solution, inside the archive's own 1-sigma range. The paper calls the "
            "companion 'Known': a long-period companion of this star is in the older radial-velocity literature, "
            "which was NOT opened, so the designation 'B' is this workbook's, not a published one. Not in the "
            "NASA archive, which has only HD 127506 b (65.78 d). Elements the tab has no column for: i 131.80 "
            "+/- 0.38 deg (retrograde on the sky, which says nothing of its direction against the star's spin)."),
    }, {"Semi-major axis (au)": (
        f"INFERRED: Kepler's third law, P {b_p} d and M1 + M2 = {b_m1} + {b_m / 1047.57:.4f} M-sun (Gaia DR4 "
        f"nss_masses) -> {b_a} au. Not in any Gaia table.")})

    items = [gaia9, hd361, hd127506]
    r361, r127 = sy.find("HD 361"), sy.find("HD 127506")
    line = str(sy.row(r127)["Planet masses (M-earth)"])
    sy_upd = {
        sy.a1("Confirmed planets", r361): 1,
        sy.a1("Planet masses (M-earth)", r361): f"HD 361 b:{h_m * mj:.0f} ({h_m} MJ)",
        sy.a1("Mass type", r361): "Mass",
        sy.a1("Confirmed planets", r127): 2,
        sy.a1("Planet masses (M-earth)", r127): line + f"\nHD 127506 B:{b_m * mj:.0f} ({b_m} MJ, brown dwarf)",
        sy.a1("Mass type", r127): "Mass, Msini",
    }
    # Every row of a Planetless 4+ Stars system that has a planet carries its count (as GJ 570 and alf Gem do).
    sig_rows = [i + 1 for i, x in enumerate(pl.v) if i and x and x[0] == "sig CrB"]
    pl_upd = {pl.a1("Confirmed planets", r): 1 for r in sig_rows}
    pl_exp = {pl.a1("Confirmed planets", r): "" for r in sig_rows}
    sy_exp = {sy.a1("Confirmed planets", r361): 0, sy.a1("Planet masses (M-earth)", r361): "",
              sy.a1("Confirmed planets", r127): 1, sy.a1("Planet masses (M-earth)", r127): line}
    for spec, orange in items:
        print("\n", json.dumps({k: (v if not isinstance(v, str) else v[:90]) for k, v in spec.items()},
                               ensure_ascii=False, indent=0)[:1500])
        print("  orange:", orange)
    print("\nSystems:", sy_upd, "\n expect:", sy_exp)
    print("Planetless:", pl_upd)
    print("M-Jup =", mj, "| HD 361 HZ", b, "| sig CrB B row", sig, sb["Stellar Class"], sb["Luminosity (L-sun)"],
          "| mass types in use:", sorted({str(x[sy.col["Mass type"]]) for x in sy.v[1:] if len(x) > sy.col["Mass type"]})[:12])
    print("Planetless rows of hosts that have planets (Confirmed planets cell):",
          [(x[1], x[pl.col["Confirmed planets"]]) for x in pl.v[1:] if x and x[0] in ("GJ 570", "alf Gem")][:12])
    if PLAN:
        print("\nPLAN only.")
        return
    log["planets"] = {"date": ISO, "planet_rows": {}}
    mb.add_rows(PN, [((), spec, orange, {}, {}) for spec, orange in items], props(), log["planets"])
    log["planets"]["distance_fix"] = fix_distance(PN, [s["Planet"] for s, _ in items])
    gs.update_cells(SID, sy_upd, expect=sy_exp)
    gs.update_cells(SID, pl_upd, expect=pl_exp)
    log["planets"]["planetless"] = list(pl_upd)
    log["planets"]["systems"] = {k: str(v) for k, v in sy_upd.items()}
    log["planets"]["title"] = gs.rename_workbook(None, gs.versioned_title())
    save_log(log)
    print("done:", json.dumps(log["planets"], ensure_ascii=False))


if __name__ == "__main__":
    main()
