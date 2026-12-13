# SPDX-FileCopyrightText: 2026 Cade Summers
# SPDX-License-Identifier: AGPL-3.0-or-later
"""December 2026 refresh, step 5: Multi-stars.

    python write_multistars.py          plan
    python write_multistars.py write

  Two pairs new to the tab, through data/star_counts/apply_specs.py (as data/refuted_pairs/add_pairs.py did):
    EO Psc B      the 10.98 d double-lined companion Gaia DR4 solves; it was the "planet" EO Psc b (Rejected)
    HD 109647 B   a 1.04 arcsec neighbour Gaia DR4 puts at the host's parallax. FLAGGED: no paper on the pair
  Nine orbits, from Gaia DR4 (2 Dec 2026):
    five wide pairs with a first full orbit ("High-accuracy dynamics of the nearest stars", arXiv:2612.03619)
    four close pairs whose Gaia DR3 or assumed orbit DR4 replaces
  APM 89 B keeps its resolved speckle orbit (Vrijmoet et al. 2026); DR4's agrees and is noted beside it.

Semi-major axes here are arithmetic on published numbers (arcsec / parallax, or Kepler's third law): orange.
"""
import json
import sys
from pathlib import Path

from common import DATE, ISO, MS, SID, gs, load_log, save_log

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
WRITE = "write" in sys.argv[1:]
SPEC = HERE / "multistars_spec.json"
DR4 = "Gaia DR4 archive (released 2 Dec 2026; gaiadr4.nss_two_body_orbit, nss_masses; queried 13 Dec 2026)"
NEAR = ("Gaia Collaboration 2026, 'Gaia Data Release 4: High-accuracy dynamics of the nearest stars' "
        "(arXiv:2612.03619), Tables 7-8")

# companion row -> (e, a_au, how a was got, orbit text, extra cells)
WIDE = {  # name: (P yr, a arcsec, e, i deg, parallax mas, what was held fixed)
    "Gl 725 B": (1166, 26.6, 0.400, 73.0, 283.832, "P and T0 held at Izmailov & Khovritchev 2025"),
    "GJ 15 B": (1065, 24.58, 0.734, 36.3, 280.766, "P and T0 held at Izmailov & Khovritchev 2025"),
    "GJ 896 B": (228.061, 4.825, 0.1970, 135.90, 159.835, "P and T0 held at Curiel et al. 2022"),
    "GJ 338 B": (934, 19.35, 0.301, 48.2, 157.921,
                 "P, T0 and the mass ratio held fixed (period from Knapp 2020). The fit's dynamical masses "
                 "(1.07 + 1.04 M-sun) are far above the stars' photometric ones and are NOT taken"),
    "GJ 257 B": (105, 2.49, 0.20, 109.1, 124.549,
                 "T0 and the mass ratio held fixed (Zirm 2003); P 105 +/- 34 yr and e 0.20 +/- 0.20 are loose. "
                 "The paper calls this workbook's GJ 257 B 'A'; only the relative orbit is taken"),
}
CLOSE = {  # name: (P d, e, e err, i deg, note)
    "GJ 4113 B": (210.569, 0.4238, 0.047, 146.12, "solution Orbital, significance 23.5; was Gaia DR3's P 209.3157 d, e 0.4698"),
    "GJ 773 Bb": (411.06, 0.0549, 0.0792, 99.46, "solution Orbital, significance 19.5; was Gaia DR3's P 406.36 d, e 0.1625"),
    "HD 23439 Bb": (48.63231, 0.6665, 0.0074, 97.47,
                    "solution AstroSpectroSB1; nss_masses m2 0.1085 M-sun (0.1062-0.1109), a true mass where 0.12 "
                    "was the SB1 minimum, and m1 0.649. Was Latham et al. 2002: e 0.6614"),
    "GJ 376 Bb": (937.8, 0.512, 0.081, 53.9,
                  "solution OrbitalAlternative (DR4's second-tier orbit set), significance 16.5, photocentre a0 "
                  "5.56 mas: A MEASURED ORBIT where this row held an assumed one (3 au, circular). DR4 bounds the "
                  "companion's mass only to 0.0096-0.163 M-sun, so star or brown dwarf is open and the 0.1 M-sun "
                  "on file stays"),
}


def specs(sy_row):
    eo, hd = sy_row("EO Psc"), sy_row("HD 109647")
    a_eo = round(((10.98357 / 365.25) ** 2 * 1.97) ** (1 / 3), 3)
    sep_hd = round(1.04 / 0.038249, 1)
    eo_src = (f"{DR4}, source 288781167053300480, solution AstroSpectroSB2 (significance 15.2): P 10.98357 +/- "
              "0.00012 d, e 0.0412 +/- 0.0023, i 133.96 +/- 8.25 deg, K1 39.07 +/- 5.42 km/s, flux ratio 0.37, "
              "photocentre a0 0.93 mas; nss_masses m1 1.08 (0.49-2.54), m2 0.89 (0.40-2.08) M-sun.")
    return [{
        "system": "EO Psc", "action": "new_system", "old_count": 1, "new_count": 2,
        "host_overrides": {
            "Role in system": "host (HD 8997; the primary of a 10.98 d double-lined binary)",
            "Star data source": f"host: as the Systems tab's row for EO Psc, in the COMBINED light of the SB2 | {DATE}: "
                                "the pair goes on Multi-stars. No component values are published beyond Gaia DR4's "
                                "loose masses; the Systems values are kept."},
        "rows": [{"after": "EO Psc", "values": {
            "Star (component)": "EO Psc B",
            "Role in system": "companion (SB2 secondary of HD 8997; Gaia DR4 AstroSpectroSB2)",
            "Mass (M-sun)": 0.89,
            "Star data source": f"mass: Gaia DR4 nss_masses m2, 0.89 M-sun with a 16-84% range of 0.40-2.08: LOOSE, and "
                                f"above the {eo['Host mass (M-sun)']} M-sun this workbook holds for the primary, which "
                                "a secondary giving 0.37 of the light cannot be. Read it as 'a K dwarf'. No class, "
                                "Teff or luminosity of its own is published.",
            "Kinematics source": "none of its own: unresolved, shares EO Psc's Gaia entry",
            "Orbital eccentricity (e)": 0.0412,
            "Orbit described": "B relative to A",
            "Orbit source": eo_src + " This photocentre orbit is what inflated the RUWE that 'EO Psc b' was read "
                                     "from (Rejected candidates). An 11-day double-lined binary was reported by "
                                     "Griffin 1987 (Observatory 107, 194), seen as an abstract only.",
            "Separation from": "EO Psc", "Separation (AU)": a_eo, "Separation type": "semi-major axis",
            "Separation source": "COMPUTED here, not published: Kepler III on Gaia DR4's P and m1 + m2. Orange; see cell note.",
        }, "orange": {"Separation (AU)": (
            f"INFERRED: Kepler's third law, P 10.98357 d and m1 + m2 = 1.08 + 0.89 = 1.97 M-sun (Gaia DR4 nss_masses) "
            f"-> {a_eo} au. The masses are loose (total 0.9-4.6 M-sun at 16-84%), so 0.09-0.16 au; with the "
            "workbook's 0.82 M-sun primary and a 0.65 M-sun secondary it is 0.110 au.")}}],
        "systems_text": f"EO Psc: {eo['Stellar Class']} (host; HD 8997, SB2 primary)\nEO Psc B: K dwarf, no class "
                        "published (SB2 secondary, P = 10.98 d; Gaia DR4)",
        "stars_note": f"{DATE}: 1 -> 2. Gaia DR4 (2 Dec 2026) solves the host as a double-lined astrometric + "
                      "spectroscopic binary, P 10.98357 d (nss_two_body_orbit, AstroSpectroSB2). The October 2026 "
                      "audit used the MSC (3+ stars) and Gaia resolved pairs, and missed it. Was 1.",
        "sp_paragraph": f"EO Psc (HD 8997): {eo_src} Semi-major axis {a_eo} au INFERRED (Kepler III on those values; "
                        "the masses are loose, so 0.09-0.16 au). The RUWE-only candidate EO Psc b is this orbit "
                        "and went to Rejected candidates the same day.",
        "flags": [], "sources_checked": [DR4],
    }, {
        "system": "HD 109647", "action": "new_system", "old_count": 1, "new_count": 2,
        "rows": [{"after": "HD 109647", "values": {
            "Star (component)": "HD 109647 B",
            "Role in system": "companion (Gaia DR4 neighbour at 1.04 arcsec with the host's parallax; FLAGGED: no "
                              "paper on the pair, the name B is this workbook's)",
            "Star data source": "no mass, class or Teff published. Gaia DR4: G 12.18 against the host's 8.28, BP-RP "
                                "2.97, the colours of a mid-M dwarf.",
            "Kinematics source": "Gaia DR4 gaia_source 1568610571482928128: parallax 38.553 +/- 0.139 mas, proper "
                                 "motion (111.9, -20.4) mas/yr against the host's (90.9, +20.0); RUWE 9.9",
            "Gaia DR3 source_id": "1568610571482928128",
            "Orbit source": "none: no orbit is solved",
            "Separation from": "HD 109647", "Separation (AU)": sep_hd, "Separation type": "projected",
            "Separation source": "COMPUTED here, not published: 1.04 arcsec x the host's Gaia DR4 distance. Orange; see cell note.",
        }, "orange": {"Separation (AU)": (
            f"INFERRED: 1.04 arcsec / 0.038249 arcsec (host parallax, Gaia DR4) = {sep_hd} au, PROJECTED: a lower "
            "limit on the true separation. The two parallaxes (38.553 +/- 0.139 and 38.249 +/- 0.030 mas) differ "
            "by 2.1 sigma; the 45 mas/yr difference in proper motion is 5.6 km/s, inside the ~6 km/s orbital speed "
            "of a 1.2 M-sun pair at this separation, so it reads as orbital motion.")}}],
        "systems_text": f"HD 109647: {hd['Stellar Class']} (host)\nHD 109647 B: mid-M dwarf by colour (1.04 arcsec, "
                        "27 au projected; Gaia DR4 common parallax, no paper yet)",
        "stars_note": f"{DATE}: 1 -> 2. Gaia DR4 gives the 1.04 arcsec neighbour (source 1568610571482928128) its "
                      "first parallax, 38.553 +/- 0.139 mas against the host's 38.249 +/- 0.030; in DR3 it had a "
                      "position only. FLAGGED: no paper on the pair was found and the WDS could not be checked on "
                      "13 Dec 2026 (CDS down). Was 1.",
        "sp_paragraph": "HD 109647: Gaia DR4 gaia_source 1568610571482444032 (host) and 1568610571482928128 (the "
                        f"neighbour): common parallax, 1.04 arcsec apart, {sep_hd} au projected (INFERRED: "
                        "separation x distance). The star explains several times over the 17 m/s/yr radial-velocity "
                        "trend that is the candidate HD 109647 b (Unconfirmed), which is flagged there.",
        "flags": ["HD 109647 B rests on Gaia DR4 alone; hosts' RUWE rose from 1.31 (DR3) to 2.70 (DR4)."],
        "sources_checked": [DR4],
    }]


def sp_lines(sp):
    return ["", f"MULTI-STARS: TWO PAIRS FROM GAIA DR4, {DATE.upper()} (data/research_2026_12/write_multistars.py)"
            ] + [s["sp_paragraph"] for s in sp]


def legend_lines(sp):
    return [f"TWO STAR PAIRS FROM GAIA DR4 -- {DATE.upper()}",
            "EO Psc and HD 109647 each gain a companion on Multi-stars; citations on Sources & Provenance under "
            f"'MULTI-STARS: TWO PAIRS FROM GAIA DR4, {DATE.upper()}'."]


def main():
    log = load_log()
    assert "masses" in log and "multistars" not in log
    sys.argv = [sys.argv[0], str(SPEC)] + (["write"] if WRITE else [])
    sys.path.insert(0, str(ROOT / "data" / "star_counts"))
    import apply_specs as ap
    ap.DATE, ap.sp_lines, ap.legend_lines = DATE, sp_lines, legend_lines
    ap.LOG = HERE / "multistars_apply_log.json"
    sy = ap.Tab(ap.SY, key="System / Host")

    def sy_row(name):
        r = sy.rows_of(name)[0]
        return {h: sy.get(r, h) for h in sy.col}

    SPEC.write_text(json.dumps(specs(sy_row), indent=1, ensure_ascii=False), encoding="utf-8")
    ap.main()

    # --- the nine orbits
    ms = ap.Tab(ap.MS)
    upd, exp, notes, orange, done = {}, {}, {}, [], {}

    def put(name, e, a, how, text, extra=None):
        r = ms.row_of(name)
        old = {h: ms.get(r, h) for h in ("Orbital eccentricity (e)", "Separation (AU)", "Separation type",
                                         "Orbit source", "Separation source", "Separation from")}
        exp[ms.a1("Star (component)", r)] = name
        exp[ms.a1("Separation (AU)", r)] = old["Separation (AU)"]
        upd[ms.a1("Orbital eccentricity (e)", r)] = e
        upd[ms.a1("Separation (AU)", r)] = a
        upd[ms.a1("Separation type", r)] = "semi-major axis"
        upd[ms.a1("Orbit described", r)] = f"{name} relative to {old['Separation from']}"
        upd[ms.a1("Orbit source", r)] = (
            f"{text} || Before {DATE}: e {old['Orbital eccentricity (e)']!r}, {old['Separation (AU)']} au "
            f"({old['Separation type']}); {old['Orbit source']}").strip()
        upd[ms.a1("Separation source", r)] = f"COMPUTED {DATE}, not published: {how}. Orange; see cell note. Was: {old['Separation source']}"
        notes[ms.a1("Separation (AU)", r)] = f"INFERRED: {how}."
        orange.append(ms.a1("Separation (AU)", r))
        for h, v in (extra or {}).items():
            exp[ms.a1(h, r)] = ms.get(r, h)
            upd[ms.a1(h, r)] = v
        done[name] = {"row": r, "old": {k: old[k] for k in ("Orbital eccentricity (e)", "Separation (AU)", "Separation type")},
                      "e": e, "a_au": a}
        print(f"{name:12} row {r}: e {old['Orbital eccentricity (e)']!r} -> {e}; {old['Separation (AU)']} "
              f"({old['Separation type']}) -> {a} au")

    for name, (p_yr, a_as, e, inc, plx, fixed) in WIDE.items():
        a = round(a_as / (plx / 1000), 1 if a_as > 10 else 2)
        put(name, e, a, f"a = {a_as} arcsec / barycentric parallax {plx} mas = {a} au, both from {NEAR}",
            f"{NEAR}: a first full orbit from Gaia DR4 epoch astrometry of the resolved pair. P {p_yr} yr, a {a_as} "
            f"arcsec, e {e}, i {inc} deg. {fixed}. The tab has no period or inclination column.")
    for name, (p_d, e, e_err, inc, text) in CLOSE.items():
        r = ms.row_of(name)
        m2 = 0.1085 if name == "HD 23439 Bb" else ms.get(r, "Mass (M-sun)")
        m1 = {"HD 23439 Bb": 0.649, "GJ 376 Bb": 0.111}.get(name) or ms.get(r, "Primary mass (M-sun)")
        a = round(((p_d / 365.25) ** 2 * (m1 + m2)) ** (1 / 3), 3 if p_d < 900 else 2)
        whose = {"HD 23439 Bb": "Gaia DR4 nss_masses",
                 "GJ 376 Bb": "Gaia DR4's m1 for GJ 376 B and the 0.1 M-sun assumed on this row: WEAK, the "
                              "companion could be a tenth of that, which gives 0.90 au"}.get(name, "the masses on this row")
        put(name, e, a, f"Kepler's third law, P {p_d} d (Gaia DR4) and M1 + M2 = {m1} + {m2} M-sun ({whose}) -> {a} au",
            f"{DR4}: P {p_d} d, e {e} +/- {e_err}, i {inc} deg; {text}.",
            {"Mass (M-sun)": 0.1085} if name == "HD 23439 Bb" else None)
    r = ms.row_of("APM 89 B")
    old = ms.get(r, "Orbit source")
    exp[ms.a1("Star (component)", r)] = "APM 89 B"
    upd[ms.a1("Orbit source", r)] = (old + f" || {DATE}: {DR4} agrees: P 256.097 +/- 0.452 d, e 0.1115 +/- 0.0394, "
                                           "i 25.27 deg (photocentre orbit). The resolved speckle orbit is kept.")
    if not WRITE:
        print("PLAN only.")
        return
    gs.update_cells(SID, upd, expect=exp)
    gs.set_note(SID, notes)
    gs.set_border(SID, orange, gs.INFERRED_BORDER)
    log["multistars"] = {"date": ISO, "orbits": done, "new": ["EO Psc B", "HD 109647 B"],
                         "title": gs.rename_workbook(None, gs.versioned_title())}
    save_log(log)
    gs.invalidate_cache(SID)
    print("written:", log["multistars"]["title"])


if __name__ == "__main__":
    main()
