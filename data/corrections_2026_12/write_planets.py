# SPDX-FileCopyrightText: 2026 Cade Summers
# SPDX-License-Identifier: AGPL-3.0-or-later
"""Corrections, step 1: planet values, their hosts' luminosities and habitable zones.

    python write_planets.py          plan: print every write; touches nothing
    python write_planets.py write    write, note, box, log, rename

Every archive value was read again from the NASA Exoplanet Archive's ps table on 17 Dec 2026 (TAP), not taken from
the verification's notes.
"""
import math

from common import DATE, KN, MS, PN, RJ, SO, SY, UN, EX, Batch

ARCH = "NASA Exoplanet Archive, ps table, read 17 Dec 2026"
AD17 = f"Astudillo-Defru et al. 2017 ({ARCH})"
R_EARTH_CELL = "'Planets within 100 ly'!$C$554"
COPIED = ("The old number is TOI-6662 b's radius, copied down with the row this one was made from.")
# Kopparapu et al. 2013 with its erratum: the coefficients that reproduce the limits already on the tab.
KOP = [(1.7763, 1.4335e-4, 3.3954e-9, -7.6364e-12, -1.1950e-15), (1.0385, 1.2456e-4, 1.4612e-8, -7.6345e-12, -1.7511e-15),
       (0.3507, 5.9578e-5, 1.6707e-9, -3.0058e-12, -5.1925e-16), (0.3207, 5.4471e-5, 1.5275e-9, -2.1709e-12, -3.8282e-16)]
HZ = ["HZ inner, optimistic (au)", "HZ inner, conservative (au)", "HZ outer, conservative (au)", "HZ outer, optimistic (au)"]


def hz(lum, teff):
    t = teff - 5780
    return [math.sqrt(lum / sum(c * t ** i for i, c in enumerate(k))) for k in KOP]


def main():
    b = Batch("planets")
    P = lambda n, c, old, new, why, **k: b.edit(PN, n, c, old, new, why, **k)  # noqa: E731
    M, T, A, E, R = ("Mass (M-earth)", "Mass type", "Semi-major axis (au)", "Eccentricity", "Radius (R-Jup)")

    P("LTT 1445 A c", A, 0.0396, 0.02661, f"Winters et al. 2022 ({ARCH}). With P 3.12 d the old axis needed a 0.85 M-sun star.")
    P("GJ 3138 b", M, 1.78, 4.18, f"{AD17}: this row's orbit is the 5.974 d planet, which the archive calls c; its Msini is 4.18. b and c had each other's mass.")
    P("GJ 3138 c", M, 4.18, 1.78, f"{AD17}: this row's orbit is the 1.22 d planet, which the archive calls b; its Msini is 1.78. b and c had each other's mass.")
    P("GJ 3293 d", M, 7.6, 21.09, f"{AD17}: this row's orbit is the 123 d planet, which the archive calls c. c and d had each other's mass.")
    P("GJ 3293 c", M, 21.09, 7.6, f"{AD17}: this row's orbit is the 48 d planet, which the archive calls d. c and d had each other's mass.")
    U21 = f"Unger et al. 2021 ({ARCH})"
    P("HD 96700 c", "Orbital period (d)", 103.49, 19.88, f"{U21}. The old orbit was planet d's, so d was drawn twice and c not at all.")
    P("HD 96700 c", A, 0.422, 0.141, f"{U21}. The old orbit was planet d's.")
    P("HD 96700 c", E, 0.37, "", f"{U21} gives only an upper limit, e < 0.293, so none is written. The old orbit was planet d's.")
    P("HD 155918 b", E, -0.079533, 0.194, f"Feng et al. 2022 ({ARCH}). An eccentricity cannot be negative.")
    P("HIP 12961 b", A, 0.13, 0.25, f"Forveille et al. 2011 ({ARCH}); Kepler's third law with P 57.435 d agrees.")
    PEPE = f"Msini, Pepe et al. 2007 ({ARCH}), the source of this row's orbit"
    for n, old, new, what in (("b", 1367, 532.7, "for this planet"), ("c", 1398, 10.55, "for the archive's c, the 3947 d planet; this row is the 9.64 d one, the archive's d"),
                              ("e", 2225, 576.5, "for the archive's e, the 308 d planet; this row is the 4206 d one, the archive's c")):
        P(f"HD 160691 {n}", M, old, new, f"{PEPE}. The old number was an upper limit (Benedict et al. 2022) {what}.")
        P(f"HD 160691 {n}", T, "Mass", "Msini", PEPE + ".")
    P("51 Eri b", M, 3464, 1303.1, f"Elliott et al. 2024 ({ARCH}). The old number was an upper limit (Dupuy et al. 2022).")
    for n, m in (("HD 63433 b", 21.75), ("TOI-6008 b", 4), ("TOI-4529 b", 4.9), ("K2-415 b", 7.5), ("TOI-1080 b", 10.7)):
        assert abs(b.tab(PN).row(b.tab(PN).find(n))[M] - m) < 0.01
        P(n, T, "Mass", "Mass (upper limit)", f"{ARCH} flags {m} M-earth as an upper limit.")
    # Eccentricity limits that were stored as values: a measurement where one exists, else none.
    for n, old, new, why in (
            ("GJ 1061 b", 0.31, 0.05, "Dreizler et al. 2025, whose mass this row already holds"),
            ("GJ 1061 c", 0.29, 0.02, "Dreizler et al. 2025, whose mass this row already holds"),
            ("GJ 1061 d", 0.53, 0.04, "Dreizler et al. 2025, whose mass this row already holds"),
            ("GJ 1132 b", 0.22, 0.0118, "Xue et al. 2024, whose mass this row already holds"),
            ("L 168-9 b", 0.21, 0, "Hobson et al. 2024 (circular), whose mass this row already holds"),
            ("HD 189733 b", 0.0041, 0, "Stassun et al. 2017 (circular), whose mass this row already holds"),
            ("LHS 1140 c", 0.274, "", "no measurement: every published value is an upper limit, the latest e < 0.05 (Cadieux et al. 2024)"),
            ("LHS 1140 b", 0.096, "", "no measurement: every published value is an upper limit, the latest e < 0.043 (Cadieux et al. 2024)"),
            ("GJ 1132 c", 0.27, "", "no measurement: every published value is an upper limit, the latest e < 0.19 (Weisserman et al. 2026)"),
            ("DMPP-4 b", 0.063, "", "no measurement: Barnes et al. 2023 give only this upper limit")):
        P(n, E, old, new, f"The old number was an upper limit stored as a value. {why[0].upper() + why[1:]} ({ARCH}).")
    # The repeated radius.
    for n, rad, why in (
            ("TOI-2267 b", 1.00, "R 1.00 +/- 0.11 R-earth round A, the host drawn (Zuniga-Fernandez et al. 2025, arXiv:2508.14176, Table 11)."),
            ("TOI-2267 c", 1.14, "R 1.14 +/- 0.13 R-earth round A, the host drawn (Zuniga-Fernandez et al. 2025, arXiv:2508.14176, Table 11)."),
            ("TOI-2267 d", 1.77, "R 1.77 +/- 0.43 R-earth round B, the host drawn (Greklek-McKeon et al. 2026, arXiv:2512.10007, Table 2).")):
        P(n, R, ..., f"={rad}/{R_EARTH_CELL}", f"{why} {COPIED}")
    P("TOI-2427 c", R, ..., "", f"No radius is published: the planet does not transit (Schmerling et al. 2025). {COPIED}")
    for n in ("eps Ind Ba", "HD 3651 B", "GJ 570 G", "ksi UMa D", "GJ 867 Bb", "GJ 569 Bb", "alf Gem Cc", "pi1 Cnc Ea",
              "GJ 9829 C", "BD+37 1091 Ab", "VHS J125601.92-125723.9 B", "GJ 310.1 Bb"):
        P(n, R, ..., "", f"No source on file gives this brown dwarf a radius (they are about Jupiter's size). {COPIED}")
    for n in ("Gaia-ASOI-008", "Gaia-ASOI-003", "Gaia-ASOI-037", "Gaia-ASOI-054", "Gaia-ASOI-025"):
        b.edit(RJ, n, R, ..., "", "Gaia astrometry gives no radius. The old number is TOI-6276.03's, copied with a template row.")
    b.edit(RJ, "GJ 275.2 Ab", R, ..., "", "No source gives a radius for this object. The old number came with a template row.")

    # Host luminosities, and the habitable zones that hang on them.
    pn, sy = b.tab(PN), b.tab(SY)
    lum = {"GJ 806": (0.0026, 0.026, "Palle et al. 2023: 0.02598; Gaia DR3 FLAME 0.02608; TIC 0.02654. The old value was a decimal slip, a tenth of every source."),
           "HD 189567": (2.11, 1.048, "Gaia DR3 FLAME 1.048; its absolute magnitude, 4.65, is the Sun's.")}
    rows = {r: pn.row(r) for r in range(2, pn.last_data_row() + 1)}
    for r, row in rows.items():
        if row["Planet-host star"] in lum:
            old, new, why = lum[row["Planet-host star"]]
            P(row["Planet"], "Host luminosity (L-sun)", old, new, why)
    teff = {sy.v[i][0]: sy.row(i + 1) for i in range(1, len(sy.v)) if sy.v[i]}
    stale = {"TOI-2443", "HR 810", "HD 70642", "HD 4308", "HD 33564", "HD 216437", "HD 160691", "HD 150706", "14 Her"} | set(lum)
    filled, limits = {}, {}
    for r, row in rows.items():
        host = row["Planet-host star"]
        L = lum[host][1] if host in lum else row["Host luminosity (L-sun)"]
        s = teff.get(row["Host system (primary star)"])
        if not s or host != row["Host system (primary star)"] or str(s["Stellar Class"]).startswith("D"):
            continue                                    # the Teff on file is the primary's, and no white dwarfs
        Te = s["Effective temp (K)"]
        if not isinstance(L, (int, float)) or not isinstance(Te, (int, float)) or not 2600 <= Te <= 7200:
            continue
        if row[HZ[0]] != "" and host not in stale:
            continue
        z = hz(L, Te)
        limits[host] = z
        for h, v in zip(HZ, z):
            P(row["Planet"], h, ..., round(v, 6), f"Kopparapu et al. 2013 (with erratum) from this host's L {L:g} L-sun and Teff "
              f"{Te:g} K" + ("." if row[h] != "" else "; the cell was empty and the Systems row said the limits did not apply."), note=h == HZ[0])
        filled.setdefault(host, []).append(row["Planet"])
    # Systems: which of its planets are inside (* conservative, plain optimistic; the Legend's own marks).
    new_a = {e["name"]: e["new"] for e in b.rows if e["column"] == A}
    for host, z in limits.items():
        s = teff[host]
        inside = []
        for row in rows.values():
            a = new_a.get(row["Planet"], row[A])
            if row["Planet-host star"] == host and isinstance(a, (int, float)) and z[0] <= a <= z[3]:
                inside.append(row["Planet"] + ("*" if z[1] <= a <= z[2] else ""))
        have = [x.strip() for x in str(s["HZ planet names"]).replace("—", "").split(",") if x.strip()]
        want = inside
        # Entries already there were judged by hand (the Legend's dagger rule), so only a host with none is filled.
        if want and not have:
            why = f"From the limits {z[0]:.3f}-{z[3]:.3f} au (conservative {z[1]:.3f}-{z[2]:.3f}) and each planet's axis."
            b.edit(SY, host, "Planets in HZ", ..., len(want), why)
            b.edit(SY, host, "HZ planet names", ..., ", ".join(want) or "—", why, note=False)

    # Systems: the text list of planet masses.
    for host, subs in {
            "HD 160691": [("b:1367 (4.30 MJ)", "b:533 (1.68 MJ)"), ("c:1398 (4.40 MJ)", "c:10.55"), ("e:2225 (7.00 MJ)", "e:577 (1.81 MJ)")],
            "GJ 3138": [("b:1.78", "b:4.18"), ("c:4.18", "c:1.78")], "GJ 3293": [("c:21.09", "c:7.60"), ("d:7.60", "d:21.09")],
            "51 Eri": [("b:3464 (10.90 MJ)", "b:1303 (4.10 MJ)")]}.items():
        old = new = str(teff[host]["Planet masses (M-earth)"])
        for x, y in subs:
            assert f"{host} {x}" in old, (host, x, old)
            new = new.replace(f"{host} {x}", f"{host} {y}")
        b.edit(SY, host, "Planet masses (M-earth)", old, new, "As on the planet tab; see those cells' notes.")
    b.edit(SY, "HD 160691", "Mass type", "Mass", "Msini", "As on the planet tab.")
    b.edit(SY, "RR Cae", "Host mass (M-sun)", 0.622, 0.440, "The white dwarf's own mass, 0.440 +/- 0.022 (Maxted et al. 2007, arXiv:astro-ph/0702005). The old value was the pair's sum; the red dwarf is 0.182. This row's Teff and luminosity are the white dwarf's.")
    b.edit(SY, "GJ 4042", "Age (Gyr)", 13.5, "", "No source: not in the NASA archive, TIC, Gaia DR3 or DR4, or SIMBAD.")

    # Multi-stars and the rest.
    b.edit(MS, "GJ 1177 A", "Luminosity (L-sun)", "", 0.1234, "TIC v8.2 30175418. The cell was empty, so the map gave A its companion's 0.0835.")
    b.edit(MS, "GJ 65 A", "Class (sort key)", 65, 65.5, "Class M5.5, as every other decimal class is keyed.")
    PROX = "Gaia DR3 parallax 768.0665 +/- 0.0499 mas, so 4.2465 ly. The old value was Alpha Centauri AB's."
    for t, n in ((MS, "Proxima Cen"), (KN, "Proxima Cen")):
        b.edit(t, n, "Distance (ly)", 4.344, 4.2465, PROX)
    b.edit(SO, "BLC1", "Distance (ly)", 4.344, 4.2465, "Proxima Centauri's distance, where the telescope pointed: " + PROX)
    b.edit(SO, "BLC1", "Distance basis", ..., "The distance of Proxima Centauri, where the telescope pointed: Gaia DR3 parallax 768.0665 mas, 4.2465 ly. The signal did not come from there.", PROX, note=False)

    # Candidates and moons.
    G = "G 217-18 candidate P=0.674d"
    b.edit(UN, G, A, 0.0043, 0.0094, "INFERRED: Kepler's third law with P 0.674146 d and the host's 0.246 M-sun. The submitter's 0.0043 (CTOI 272230783.01) would need a 0.023 M-sun star.", box="orange")
    un = b.tab(UN)
    flags = "Orbit data source / flags"
    f = un.row(un.find(G))[flags]
    assert "a 0.0043 AU and Teq 1200 K are the submitter's" in f
    b.edit(UN, G, flags, f, f.replace("a 0.0043 AU and Teq 1200 K are the submitter's", f"the submitter's a 0.0043 AU and Teq 1200 K do not fit P (corrected {DATE}: a 0.0094 by Kepler's law)"), "Text follows the axis.", note=False)
    ex = b.tab(EX)
    f = ex.row(ex.find("eps Ind Bb"))[flags]
    assert "P 4024.2 d" in f
    b.edit(EX, "eps Ind Bb", flags, f, f.replace("P 4024.2 d", "P 4024.95 d"), "11.0197 yr is 4024.95 d, as in the period cell.", note=False)

    print("HZ filled or redone for", len(filled), "hosts,", sum(map(len, filled.values())), "planets")
    b.commit(verbose=False)
    for e in b.rows:
        if not e["column"].startswith("HZ "):
            print(f"  {e['tab'][:14]:14} {e['name'][:26]:26} {e['column'][:24]:24} {str(e['old'])[:40]!r} -> {str(e['new'])[:60]!r}")


if __name__ == "__main__":
    main()
