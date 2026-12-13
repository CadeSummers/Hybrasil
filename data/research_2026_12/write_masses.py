# SPDX-FileCopyrightText: 2026 Cade Summers
# SPDX-License-Identifier: AGPL-3.0-or-later
"""December 2026 refresh, step 4: true masses and inclinations for 24 planets on file.

    python write_masses.py          plan
    python write_masses.py write

Gaia DR4 (2 Dec 2026) and the papers built on it give inclinations for about a hundred planets on file, but
Gaia's own fits disagree with each other for half of them. Only the 24 where the reconciliation
(agent_output/V2.json, known_planet_updates) could name one source are touched, by the owner's decision of
13 Dec 2026 ("into the mass cells"):

  DIRECT   the source prints a mass: written as it stands.
  SINI     the source prints an inclination only and the row holds Msini: Msini / sin(i), which is arithmetic on
           published inputs, so the cell is orange and carries the sum.
  NOTE     the mass cell is left alone and the inclination goes in the flags: the row already holds a
           dynamical mass, or the inclination is too loose to divide by, or (ups And d) the featured system is
           drawn from another fit and its test recovers this very Msini.
"""
import json
import math
import sys

from common import DATE, ISO, PN, SID, SY, gs, load_log, save_log, tab

PLAN = "write" not in sys.argv[1:]
HANDLEY = "Handley et al. 2026 (arXiv:2612.06266), Table 4 (California Legacy Survey RVs + Gaia DR4 astrometry)"
RVC1 = "Gaia DR4 archive, gaiadr4.rv_constrained_single_systems (queried 13 Dec 2026)"
RVCM = "Gaia DR4 archive, gaiadr4.rv_constrained_multiple_systems (queried 13 Dec 2026)"
RVCOMB = ("Gaia DR4 archive, gaiadr4.rv_combined_orbital_solutions (Gaia epoch astrometry and archival radial "
          "velocities fitted together; queried 13 Dec 2026)")
LAMMERS = "Lammers, Espinoza-Retamal & Winn 2026 (arXiv:2612.06296)"

DIRECT = {  # planet: (M-Jup, error text, inclination text, source)
    "HD 114386 b": (1.438, "", "119.7 deg", RVC1),
    "HD 33564 b": (9.484, "", "116.0 deg", RVC1),
    "HD 134987 b": (1.815, "", "58.39 deg", RVCM),
    "HD 113538 c": (0.9991, "", "108.6 deg", RVCM),
    "14 Her b": (7.44, " +/- 0.22", "139.6 (+0.4/-0.5) deg", HANDLEY),
    "GJ 876 b": (2.68, " +/- 0.06", "52.4 (+1.0/-0.9) deg", HANDLEY),
    "GJ 876 c": (0.832, " +/- 0.020", "53.1 +/- 1.1 deg", HANDLEY),
    "GJ 317 b": (1.91, " +/- 0.04", "76.4 +/- 3.2 deg", HANDLEY),
    "HD 82943 b": (4.10, " +/- 0.24", "22.2 (+1.3/-1.2) deg", HANDLEY),
    "HD 82943 c": (5.11, " +/- 0.42", "18.6 (+1.5/-1.3) deg", HANDLEY),
    "HD 128311 b": (1.95, " +/- 0.14", "76.1 (+4.8/-4.7) deg", HANDLEY),
    "HD 128311 c": (3.27, " +/- 0.09", "79.1 +/- 1.7 deg", HANDLEY),
}
SINI = {  # planet: (i deg, error text)   all from RVCOMB
    "GJ 3021 b": (97.3, "+9.8/-8.8"),
    "TYC 2187-512-1 b": (87.02, "+15.9/-16.9"),
    "HD 70642 b": (31.87, "+1.56/-1.60"),
    "HD 10647 b": (75.8, "+16.0/-13.5"),
    "HD 164922 b": (98.46, "+16.0/-18.7"),
    "GJ 3512 c": (83.6, "+3.8/-4.2"),
    "HD 60532 c": (74.4, "+19.6/-12.5"),
}
NOTE = {
    "bet Pic c": f"{RVC1}: i 87.83 deg, 9.239 M-Jup. The dynamical mass on file is kept; the two agree within 7%.",
    "HD 154345 b": f"{RVCOMB}: i 93.31 (+5.0/-5.2) deg. The row already holds a mass, so nothing is divided.",
    "HD 190360 b": f"{RVCOMB}: i 89.9 (+21.4/-23.0) deg. The row already holds a mass, so nothing is divided.",
    "HD 218566 b": f"{RVCOMB}: i 63.9 (+83.0/-46.3) deg: unconstrained, so the Msini on file is not divided by it.",
    "ups And d": (
        f"{LAMMERS}: i 102 (+7/-8) deg, and four Gaia DR4 fits agree (100-105 deg). THIS CONTRADICTS the 24.55 deg "
        "of Deitrick et al. 2015 / McArthur et al. 2010 (HST astrometry) that the featured Upsilon Andromedae is "
        "drawn from, and with it the mutual inclination the system is known for. Planet c is unconstrained in "
        "DR4. The Msini on file is left alone and the featured system is not changed in this pass: see TODO.md."),
}


def fmt(me):
    return f"{me:.0f}" if me >= 100 else f"{me:.2f}"


def main():
    log = load_log()
    assert "updates" in log and "masses" not in log
    pn, sy = tab(PN), tab(SY)
    last = pn.last_data_row()
    mj = next(v for r in range(last + 1, last + 12) for v in [pn.row(r).get("Distance (ly)")]
              if isinstance(v, (int, float)) and 317 < v < 318.5)
    upd, exp, notes, orange, done, new_mass = {}, {}, {}, [], {}, {}

    def flag(r, text):
        upd[pn.a1("Orbit data source / flags", r)] = f"UPDATED {DATE}: {text} || " + str(pn.row(r)["Orbit data source / flags"])
        upd[pn.a1("Vetting date / last updated", r)] = ISO
        exp[pn.a1("Planet", r)] = pn.row(r)["Planet"]

    for n, (m, err, inc, src) in DIRECT.items():
        r = pn.find(n)
        row = pn.row(r)
        old, typ = row["Mass (M-earth)"], row["Mass type"]
        me = round(m * mj, 1)
        upd[pn.a1("Mass (M-earth)", r)] = me
        upd[pn.a1("Mass type", r)] = "Mass (RV + astrometry)"
        exp[pn.a1("Mass (M-earth)", r)] = old
        flag(r, f"TRUE MASS {m}{err} M-Jup at i = {inc}, from {src}; on file was {old} M-earth ({typ}). "
                "The tab has no inclination column.")
        new_mass[n] = me
        done[n] = {"row": r, "old": old, "old_type": typ, "new": me, "kind": "direct"}
        print(f"DIRECT {n:18} row {r}: {old} ({typ}) -> {me} M-earth = {m} MJ   [{old / mj:.3f} MJ on file]")
    for n, (i, err) in SINI.items():
        r = pn.find(n)
        row = pn.row(r)
        old, typ = row["Mass (M-earth)"], row["Mass type"]
        assert "sini" in str(typ).lower().replace(" ", "") and "mass," not in str(typ).lower(), (n, typ)
        me = round(old / math.sin(math.radians(i)), 2)
        upd[pn.a1("Mass (M-earth)", r)] = me
        upd[pn.a1("Mass type", r)] = "Mass (Msini / sin i, inferred)"
        exp[pn.a1("Mass (M-earth)", r)] = old
        note = (f"INFERRED: Msini {old} M-earth (as on file until {DATE}) / sin({i} deg) = {me}. Inclination "
                f"{i} ({err}) deg from {RVCOMB}; the table gives no mass. The inclination's error is not "
                "propagated: near edge-on it changes the mass little, and where it does (i far from 90) it is "
                "tight.")
        notes[pn.a1("Mass (M-earth)", r)] = note
        orange.append(pn.a1("Mass (M-earth)", r))
        flag(r, f"TRUE MASS BY ARITHMETIC: Msini {old} M-earth / sin i, i = {i} ({err}) deg from {RVCOMB}. "
                "Orange cell; the sum is on it.")
        new_mass[n] = me
        done[n] = {"row": r, "old": old, "old_type": typ, "new": me, "kind": "sini", "i": i}
        print(f"SINI   {n:18} row {r}: {old} ({typ}) -> {me} M-earth  (x{me / old:.3f})")
    for n, text in NOTE.items():
        r = pn.find(n)
        flag(r, "INCLINATION, MASS CELL UNCHANGED. " + text)
        done[n] = {"row": r, "kind": "note"}
        print(f"NOTE   {n:18} row {r}: {pn.row(r)['Mass (M-earth)']} ({pn.row(r)['Mass type']}) kept")

    # Systems rows repeat each planet's mass on a line of its own.
    sy_upd, sy_exp = {}, {}
    hosts = {}
    for n in new_mass:
        hosts.setdefault(pn.row(pn.find(n))["Host system (primary star)"], []).append(n)
    for host, planets in hosts.items():
        sr = sy.find(host)
        line = str(sy.row(sr)["Planet masses (M-earth)"])
        out = []
        for part in line.split("\n"):
            name = part.split(":")[0]
            out.append(f"{name}:{fmt(new_mass[name])}" if name in new_mass else part)
        assert sum(p.split(":")[0] in new_mass for p in line.split("\n")) == len(planets), (host, line, planets)
        cell = sy.a1("Planet masses (M-earth)", sr)
        sy_upd[cell], sy_exp[cell] = "\n".join(out), line
        types = set()
        for x in pn.v[1:last]:
            if x[1] == host:
                t = "Mass" if x[0] in new_mass else str(x[pn.col["Mass type"]])
                types |= {"Mass"} if t.lower().startswith("mass") and "msini" not in t.lower() else (
                    {"Mass", "Msini"} if t.lower().startswith("mass") else {"Msini"} if "sin" in t.lower() else set())
        sy_upd[sy.a1("Mass type", sr)] = "Mass, Msini" if types == {"Mass", "Msini"} else "".join(types)
        print(f"Systems {host}: {line!r} -> {sy_upd[cell]!r}; Mass type {sy.row(sr)['Mass type']!r} -> "
              f"{sy_upd[sy.a1('Mass type', sr)]!r}")
    if PLAN:
        print("PLAN only.", len(DIRECT), "+", len(SINI), "mass cells,", len(NOTE), "notes only")
        return
    gs.update_cells(SID, upd, expect=exp)
    gs.set_note(SID, notes)
    gs.set_border(SID, orange, gs.INFERRED_BORDER)
    gs.update_cells(SID, sy_upd, expect=sy_exp)
    log["masses"] = {"date": ISO, "planets": done, "systems": {k: v for k, v in sy_upd.items()},
                     "title": gs.rename_workbook(None, gs.versioned_title())}
    save_log(log)
    print("written:", log["masses"]["title"])


if __name__ == "__main__":
    main()
