# SPDX-FileCopyrightText: 2026 Cade Summers
# SPDX-License-Identifier: AGPL-3.0-or-later
"""December 2026 refresh, step 9: the planets published since September, round stars new to the workbook.

    python write_newplanets.py          plan
    python write_newplanets.py write

Six go on Planets (five were missed or published since the September pull; one is a brown dwarf, so a planet).
Eight go on Unconfirmed by the owner's decision of 13 Dec 2026: seven published "planets" resting on one
unrefereed paper or a weak orbit, and one new TESS candidate. Every number was re-opened by the verifier
(agent_output/V1.json) except TOI-7931.01, which is the NASA TOI table's row. A semi-major axis the paper does
not print is Kepler's third law on its period and the host mass on file: orange.
"""
import json
import sys

from common import DATE, ISO, OUT, PN, SID, SY, UN, fix_distance, gs, load_log, mb, props, save_log, tab

PLAN = "write" not in sys.argv[1:]
HMAP = json.loads((OUT.parent / "hosts_map.json").read_text(encoding="utf-8"))
MJ = 317.828
LI = "Li, Currie et al. 2026, submitted to AJ (arXiv:2611.31419; HARPS radial velocities + Hipparcos-Gaia astrometry)"

# (tab, tier, planet, host key fragment in S.json or a System / Host on file, values, source, flags)
ROWS = [
    (PN, "confirmed", "TOI-4616 b", "TOI-4616",
     dict(P=1.55382, R=1.22, method="Transit (TESS), statistically validated"),
     "Lang et al. 2026, 'TOI-4616 b: a benchmark Earth-sized planet transiting a nearby M4 dwarf', submitted to MNRAS "
     "(arXiv:2603.10905), Table 3: P 1.55382 d, R 1.22 R-earth, e fixed at 0; 28.10 +/- 0.07 pc.",
     "VALIDATED NARROWLY AND NOT YET REFEREED: TRICERATOPS false-positive probability 0.0135 against a 0.015 "
     "threshold; the arXiv comment still reads 'Submitted to MNRAS'. No mass. Missed by the September 2026 pull."),
    (PN, "confirmed", "G 268-110 b", "G 268-110",
     dict(P=1.432630, M=1.52, mtype="Msini", method="Radial velocity (CARMENES)"),
     "Kaminski et al. 2025, A&A 696, A101 (CARMENES), Table 3: P 1.432630 (+0.000072/-0.000076) d, Msini 1.52 +/- 0.25 M-earth.",
     "The paper: 'the RV data suffer from strong aliasing'; the period is the preferred alias. In the NASA archive, "
     "missed in September because the archive row has no distance."),
    (PN, "confirmed", "SPECULOOS-3 b", "SPECULOOS-3",
     dict(P=0.71912603, R=0.977, a=0.007330, method="Transit (SPECULOOS, TESS)"),
     "Gillon et al. 2024, Nature Astronomy 8, 865: P 0.71912603 +/- 0.00000057 d, R 0.977 +/- 0.022 R-earth, a 0.007330 "
     "+/- 0.000055 au, i 89.44 deg; parallax 59.701 +/- 0.043 mas.",
     "No mass measured. In the NASA archive, missed in September because the archive row has no distance."),
    (PN, "confirmed", "HIP 88962 b", "HIP 88962",
     dict(P=7055, M=4.83 * MJ, mtype="Mass (RV + astrometry; i 91 +/- 22 deg, so close to Msini)", a=6.15, e=0.718,
          method="Radial velocity + astrometry (Hipparcos-Gaia)"),
     "Boss, Butler, Teske et al. 2026 (arXiv:2611.16032), Table 1: P 7055 (+688/-481) d, K 94.9 m/s, e 0.718 (+0.032/-0.029), "
     "i 91 (+22/-23) deg; true mass 4.83 M-Jup, a 6.15 +/- 0.5 au; K7V, 0.62 M-sun. Xuan et al. 2026 (arXiv:2611.31057) "
     "give the same joint fit: 4.830 (+0.630/-0.517) M-Jup, a 6.154 au.",
     "Two preprints, one fit. The inclination is weakly constrained, so the 'true' mass is close to Msini. Elements "
     "the tab has no column for: i 91 deg, node 210 deg."),
    (PN, "confirmed", "HD 126053 b", "HD 126053",
     dict(P=10.9145, M=3.60, mtype="Msini", a=0.0933, e=0.07, method="Radial velocity (NEID)"),
     "Gupta et al. 2026, 'The NEID Earth Twin Survey. VI', submitted to AAS Journals (arXiv:2609.32097): P 10.9145 "
     "(+0.0014/-0.0012) d, K 1.11 +/- 0.10 m/s, Msini 3.60 +/- 0.34 M-earth, a 0.0933 +/- 0.0010 au, e 0.07 (+0.08/-0.05).",
     "SUBMITTED, NOT YET ACCEPTED. A 1.1 m/s signal from one instrument."),
    (PN, "confirmed", "2MASS J19262435-1045398 b", "J19262435",
     dict(P=175.47, M=44.5 * MJ, mtype="Mass (astrometry + radial velocity)", a=0.4252, e=0.3150,
          method="Astrometry (Gaia DR4) + radial velocity"),
     "Kalinowski, Albrecht, Marcussen, Winn et al. 2026, submitted to A&A (arXiv:2611.41859), Table 1: P 175.47 +/- 0.12 d, "
     "e 0.3150 +/- 0.0040, i 26.69 (+0.92/-0.86) deg, K1 1.5913 km/s, M2 44.5 (+1.7/-1.6) M-Jup, a 0.4252 +/- 0.0034 au; "
     "host 0.2905 M-sun, parallax 38.698 +/- 0.064 mas.",
     "A BROWN DWARF, so a planet under the model's rule (docs/hybrasil-instructions.md section 6). Submitted, not yet "
     "accepted. Elements the tab has no column for: i 26.69 deg."),
    (UN, "strong", "HD 114853 b", "HD 114853",
     dict(P=74.092, M=0.043 * MJ, mtype="Msini", a=0.3382, e=0.14, method="Radial velocity (HARPS)"),
     f"{LI}: HIP 64550, P 74.092 +/- 0.092 d, K 2.21 +/- 0.23 m/s, Msini 0.043 +/- 0.005 M-Jup, a 0.3382 +/- 0.0003 au, e 0.14 +/- 0.09.",
     "ONE UNREFEREED PAPER; the joint astrometric fit (orvara) did not converge, Octofitter gives 15.9 M-earth. "
     "Published as a planet; held on Unconfirmed until refereed or re-detected (owner, 13 Dec 2026)."),
    (UN, "ambiguous", "del Eri b", "del Eri",
     dict(P=601.6, M=0.103 * MJ, mtype="Msini", a=1.542, e=0.185, method="Radial velocity (HARPS)"),
     f"{LI}: HIP 17378 b, P 601.6 +/- 2.6 d, K 2.07 +/- 0.11 m/s, Msini 0.103 +/- 0.006 M-Jup, a 1.542 +/- 0.004 au, e 0.185 +/- 0.092.",
     "ONE UNREFEREED PAPER, a 2 m/s signal on a subgiant ('a bona fide giant planet at ~1.5 au with a poorly "
     "constrained eccentricity'). Held on Unconfirmed until refereed or re-detected (owner, 13 Dec 2026)."),
    (UN, "ambiguous", "HD 35854 b", "HD 35854",
     dict(P=1936, M=0.102 * MJ, mtype="true mass (orvara), +0.088/-0.037 M-Jup", a=2.81, e=0.18,
          method="Radial velocity + astrometry (Hipparcos-Gaia)"),
     f"{LI}: HIP 25421, radial-velocity signal near 1871 d; orvara: 0.102 (+0.088/-0.037) M-Jup, e 0.18 (+0.22/-0.13), "
     "i 92 +/- 50 deg; adopted a 2.81 (+0.34/-0.37) au, P 5.30 (+2.24/-1.56) yr.",
     "THE ORBIT IS BIMODAL: a second peak at 1.36 au (P 1.78 yr) is not excluded. One unrefereed paper. P written as "
     "5.30 yr x 365.25."),
    (UN, "ambiguous", "GJ 393 c", "GJ 393",
     dict(P=731.6, M=0.052 * MJ, mtype="Msini", a=1.209, e=0.853, method="Radial velocity (HARPS)"),
     f"{LI}: HIP 51317 c, P 731.6 +/- 0.8 d (2.003 yr), K 3.86 +/- 0.45 m/s, Msini 0.052 +/- 0.008 M-Jup, a 1.209 +/- 0.001 au, "
     "e 0.853 +/- 0.036.",
     "A PERIOD OF 2.003 YR AND e = 0.85 from one unrefereed paper: a yearly alias has to be excluded before this is a "
     "planet. The inclination (90 +/- 41 deg) is the prior's."),
    (UN, "ambiguous", "HD 38973 b", "HD 38973",
     dict(P=2733, M=0.22 * MJ, mtype="Msini", a=3.91, e=0.23, method="Radial velocity (AAT, HARPS)"),
     "Errico, Wittenmyer, Horner, Carter & Wallace 2026, 'HD 38973 b -- a cold Saturn orbiting a Sun-like star' "
     "(arXiv:2605.21306): P 2733 (+210/-190) d, Msini 0.22 +/- 0.03 M-Jup, a 3.91 (+0.21/-0.19) au, e 0.23 +/- 0.15, K 3.11 "
     "m/s; a true-mass estimate 0.240 (+0.102/-0.040) M-Jup from the astrometric non-detection.",
     "One paper, a 3 m/s signal with a 7.5 yr period; a preprint of 20 May 2026 that the September pass missed."),
    (UN, "ambiguous", "HD 33636 b", "HD 33636",
     dict(P=1650, M=6.3 * MJ, mtype="true mass (Gaia DR4 astrometry), +/- 2.0 M-Jup", e=0.53,
          method="Astrometry (Gaia DR4), known from radial velocity"),
     "Gaia Collaboration, Sozzetti et al. 2026 (arXiv:2612.15775): solution with acceleration P 1650 +/- 466 d, e 0.53 +/- 0.04, "
     "a0 0.72 +/- 0.29 mas, i 77 +/- 5 deg, Mc about 6.3 +/- 2.0 M-Jup, Pexo 0.95; the plain Orbital solution gives P 1890 "
     "+/- 151 d. 'HD 33636 b is confirmed by Gaia as a planetary-mass companion and should be included again in the "
     "NASA exoplanet archive'.",
     "A REVERSAL: HST astrometry (Bean et al. 2007) had made this companion a 0.14 M-sun star and the archives dropped "
     "it. Gaia's two solutions differ (significance 2.5 and 18.3) and its mass range runs from 6.3 M-Jup to 0.86 "
     "M-sun. Held ambiguous until the two astrometric results are reconciled."),
    (UN, "ambiguous", "HD 150433 b", "HD 150433",
     dict(P=1011.1, M=0.179 * MJ, mtype="close to Msini (inclination prior-dominated), +0.078/-0.040 M-Jup", a=1.96, e=0.082,
          method="Radial velocity (HARPS)"),
     f"{LI}: HIP 81681, radial-velocity period 1011.1 d against a literature 1096.2 d; Octofitter 0.179 (+0.078/-0.040) "
     "M-Jup, a 1.96 (+0.15/-0.18) au, e 0.082, i 91 +/- 40 deg (the prior's).",
     "Known before only from an unrefereed 2011 preprint that NASA never listed; this is its first independent "
     "re-detection, at a different period, in another unrefereed paper."),
    (UN, "ambiguous", "TOI-7931.01", "TOI-7931",
     dict(P=1.7906453, R=0.904, method="Transit (TESS)"),
     "NASA Exoplanet Archive TOI table, row created 6 Nov 2026 and updated 7 Nov 2026 (TIC 140282940); ExoFOP-TESS: "
     "P 1.7906453 d, R 0.904 R-earth, depth 244 ppm, duration 0.73 h, TFOPWG disposition PC.",
     "A fresh, shallow, unvetted planet candidate. THE DISTANCE DISAGREES: the TOI table gives 30.648 pc (99.96 ly), "
     "Gaia DR3's parallax 38.836 +/- 0.128 mas gives 83.98 ly, used here; the large parallax error for G = 10.25 hints "
     "at an unresolved companion."),
]


def host_for(frag, sy):
    keys = [k for k in HMAP if frag in k]
    if len(keys) == 1:
        return HMAP[keys[0]]
    assert not keys, (frag, keys)
    r = sy.find(frag)                               # a host already on Systems
    row = sy.row(r)
    import hz
    lum, teff = row["Host luminosity (L-sun)"], row["Effective temp (K)"]
    ok = isinstance(lum, (int, float)) and isinstance(teff, (int, float))
    return {"system": frag, "star": frag, "lum": lum if ok else None, "cls": row["Stellar Class"],
            "hz": list(hz.bounds(lum, teff)) if ok else None, "distance_ly": row["Distance (ly)"], "new": False}


def fmt(me):
    return f"{me:.0f} ({me / MJ:.2f} MJ)" if me >= 318 else f"{me:.2f}"


def main():
    log = load_log()
    assert "candidates" in log and "newplanets" not in log
    sy = tab(SY)
    T = {PN: tab(PN), UN: tab(UN)}
    last = T[PN].last_data_row()
    rj = next(v for r in range(last + 1, last + 12) for v in [T[PN].row(r).get("Distance (ly)")]
              if isinstance(v, (int, float)) and 11.1 < v < 11.3)
    const_row = next(r for r in range(last + 1, last + 12) if T[PN].row(r).get("Distance (ly)") == rj)
    items = {PN: [], UN: []}
    radius, sy_upd, sy_exp = {}, {}, {}
    for title, tier, name, frag, v, source, flags in ROWS:
        assert name not in {x[0] for x in T[title].v[1:] if x}, name
        host = host_for(frag, sy)
        r = sy.find(host["system"])
        m_host = sy.row(r)["Host mass (M-sun)"]
        orange = {}
        a = v.get("a")
        if a is None and isinstance(m_host, (int, float)):
            a = round(((v["P"] / 365.25) ** 2 * m_host) ** (1 / 3), 4 if v["P"] < 100 else 2)
            orange["Semi-major axis (au)"] = (f"INFERRED: Kepler's third law, P {v['P']} d and the host's {m_host} M-sun "
                                              f"(this workbook's Systems row) -> {a} au. The source prints no semi-major axis.")
        hzb = host.get("hz") or [""] * 4
        spec = {
            "Planet": name, "Host system (primary star)": host["system"],
            "Planet-host star": host["star"] if title == PN or host["star"] != host["system"] else "",
            "Planet-host class": host.get("cls") or "" if title == PN else "",
            "Host luminosity (L-sun)": host.get("lum") or "",
            "HZ inner, optimistic (au)": hzb[0], "HZ inner, conservative (au)": hzb[1],
            "HZ outer, conservative (au)": hzb[2], "HZ outer, optimistic (au)": hzb[3],
            "Mass (M-earth)": round(v["M"], 2) if "M" in v else "", "Mass type": v.get("mtype", ""),
            "Orbital period (d)": v["P"], "Semi-major axis (au)": a if a is not None else "",
            "Eccentricity": v.get("e", ""), "Confidence tier": tier, "Vetting date / last updated": ISO,
            "Catalogue distance (ly)": host["distance_ly"], "Detection method": v["method"],
            "Orbit Direction": "Prograde (assumed)", "Source / discovery reference": source,
            "Orbit data source / flags": f"ADDED {DATE}. {flags}",
        }
        if title == UN:
            spec["Candidate designation (TOI / KOI / other)"] = name
        items[title].append(((), spec, orange, {}, {}))
        if "R" in v:
            radius[(title, name)] = v["R"]
        if title == PN:
            line = f"{name}:" + (fmt(v["M"]) if "M" in v else "—")
            sy_upd[sy.a1("Confirmed planets", r)] = 1
            sy_upd[sy.a1("Planet masses (M-earth)", r)] = line
            sy_upd[sy.a1("Mass type", r)] = ("Msini" if v.get("mtype") == "Msini" else "Mass") if "M" in v else ""
            sy_exp[sy.a1("Confirmed planets", r)] = 0
            sy_exp[sy.a1("System / Host", r)] = host["system"]
        print(f"{title[:9]:9} {tier:9} {name:28} host {host['system'][:24]:24} P {v['P']:<11} a {a!s:8} "
              f"M {spec['Mass (M-earth)']!s:9} L {spec['Host luminosity (L-sun)']!s:8} {'ORANGE a' if orange else ''}")
    if PLAN:
        print("Systems:", len(sy_upd), "cells. PLAN only.")
        return
    log["newplanets"] = {"date": ISO, "planet_rows": {}}
    for title in (PN, UN):
        mb.add_rows(title, items[title], props(), log["newplanets"])
        names = [s["Planet"] for _, s, _, _, _ in items[title]]
        fix_distance(title, names)
        t = tab(title)
        form, clear = {}, {}
        for n in names:
            r = t.find(n)
            if (title, n) in radius:
                form[t.a1("Radius (R-Jup)", r)] = f"={radius[(title, n)]}/'{PN}'!$C${const_row}"
            elif t.row(r)["Radius (R-Jup)"] not in ("", None):
                clear[t.a1("Radius (R-Jup)", r)] = ""
        if clear:
            gs.update_cells(SID, clear)
        if form:
            gs.update_cells(SID, form, value_input="USER_ENTERED")
    gs.update_cells(SID, sy_upd, expect=sy_exp)
    log["newplanets"]["title"] = gs.rename_workbook(None, gs.versioned_title())
    save_log(log)
    gs.invalidate_cache(SID)
    print("written:", log["newplanets"])


if __name__ == "__main__":
    sys.path.insert(0, str(mb.ROOT / "data" / "unconfirmed_search" / "pack"))
    main()
