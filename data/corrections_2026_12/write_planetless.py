# SPDX-FileCopyrightText: 2026 Cade Summers
# SPDX-License-Identifier: AGPL-3.0-or-later
"""Corrections, step 3: Planetless 4+ Stars.

    python write_planetless.py          plan
    python write_planetless.py write    write, log every deleted row, rename

GJ 119 C, GJ 187.2 Ab and GJ 2130 C are not stars anyone can show to exist: to Rejected candidates, their subsystems
collapsed as data/star_counts/settle_watch_list.py collapsed GJ 275.2. GJ 586 C is a real star 1212 arcsec out that was
drawn as a doubtful one at 3 AU. Three SIMBAD ids belonged to other stars.
"""
import math

from common import (API, DATE, ISO, PL, RJ, SID, SY, WRITE, Batch, Wide, delete_rows, gs, load_log, mb, save_log)
import settle_watch_list as swl

STEP = "planetless"
mb.DATE, mb.ISO = DATE, ISO
MSC = "the Multiple Star Catalog's June 2026 edition (Tokovinin, www.ctio.noirlab.edu/~atokovin/stars/)"
NAME, MASS, OFF = "Star (component)", "Mass (M-sun)", "Barycentre offset (AU)"
REJECT = {
    "GJ 119": ("GJ 119 C", "GJ 119 A", "(A,C),(Ba,Bb)", "A,(Ba,Bb)", "Astrometry (suspected perturbation)",
               f"No evidence that it exists: {MSC} marks it doubtful ('a??'), says C is not found, and puts the proper-"
               "motion difference that suggested it down to a wrong Hipparcos position. Its mass and orbit on file were "
               "this workbook's own assumptions."),
    "GJ 187.2": ("GJ 187.2 Ab", "GJ 187.2 Aa", "((Aa,Ab),B),(C,D)", "(Aa,B),(C,D)", "Radial velocity (1965, not confirmed)",
                 f"Probably spurious. The only orbit is Abt 1965 (ApJS 11, 429; SB9 system 295, grade 2, poor), which Abt & "
                 f"Levy 1974 could not confirm; {MSC} marks it 'S1??' and 'SB9_295 false?'."),
    "GJ 2130": ("GJ 2130 C", "GJ 2130 B", "A,((Ba,Bb),C)", "A,(Ba,Bb)", "Catalogue entry (1.33 arcsec pair)",
                "Probably not a separate star. HST (Dieterich et al. 2012) and Gaia DR3 see no third object at 1.33 "
                "arcsec, and SIMBAD gives GJ 2130 A and GJ 2130 C as two names of one star, HD 318327; the entry is "
                "most likely Bb listed twice. Its mass on file was this workbook's own assumption."),
}


def rejected_row(pl, system, name, round_, how, why):
    r = pl.row(pl.find(name))
    host = next(pl.row(i) for i in pl.rows_of(system) if str(pl.row(i)["Role in system"]).startswith("host"))
    el = "; ".join(f"{k} {r[k]}" for k in ("Inclination (deg)", "Ascending node (deg)", "Argument of periastron (deg)",
                                           "Time of periastron (JD)") if r[k] != "")
    try:
        lum = pl.row(pl.find(round_))["Luminosity (L-sun)"]
    except AssertionError:
        lum = ""
    return {
        "Planet": name, "Host system (primary star)": system, "Distance (ly)": r["Distance (ly)"],
        "Primary star class": host["Stellar Class"], "Planet-host star": round_,
        "Orbits the primary?": "No" if system == "GJ 2130" else "yes",
        "Host luminosity (L-sun)": lum,
        "Mass (M-earth)": round(r[MASS] * mb.M_EARTH_PER_M_SUN, 1), "Mass (M-Jup)": round(r[MASS] * mb.MJ_PER_M_SUN, 2),
        "Mass type": "Assumed by this workbook; nothing measures it" if system != "GJ 187.2" else "Minimum mass from the doubted orbit",
        "Orbital period (d)": r["Orbital period (d)"], "Semi-major axis (au)": r["Separation (AU)"],
        "Eccentricity": r["Orbital eccentricity (e)"],
        "Orbit data source / flags": (f"MOVED FROM PLANETLESS 4+ STARS {DATE}: was the star row '{name}' ({r[MASS]} M-sun). A claimed "
                                      f"star, not a planet. Orbit source: {r['Orbit source'] or 'none, model-inferred'}; {el}."),
        "Confidence tier": "unlikely", "Candidate designation (TOI / KOI / other)": name,
        "Source / discovery reference": r["Orbit source"] or MSC, "Vetting date / last updated": ISO,
        "Catalogue distance (ly)": r["Distance (ly)"], "Detection method": how, "Rejected because": why}


def main():
    log = load_log()
    assert STEP not in log["steps"]
    pl, sy = Wide(PL), Wide(SY)
    systems = {r[0] for r in sy.v[1:] if r}
    final, pastes, gone, notes, specs = {}, [], [], {}, []
    for system, (name, round_, old, new, how, why) in REJECT.items():
        assert system not in systems, (system, "is on Systems")
        specs.append((name, rejected_row(pl, system, name, round_, how, why)))
        rows, p, g = mb.collapse_plan(pl, system, [name])
        assert all(r["Hierarchy"] == old for r in rows.values()), system
        n = sum(r["Node type"] == "star" for r in rows.values())
        for r in rows.values():
            r["Hierarchy"], r["Stars in system"] = new, n
        for top in [x for x, r in rows.items() if r["Node type"] == "subsystem" and not r.get("Member of")]:
            for x, (m, off, a_, b_, a, mp, ms) in swl.pair_mass(rows, top).items():
                for h, v, how_ in ((MASS, m, f"{a_} {mp:g} + {b_} {ms:g} M-sun"),
                                   (OFF, off, f"a * M_sec / (M_prim + M_sec) = {a} x {ms:g} / ({mp:g} + {ms:g})")):
                    if abs(float(rows[x][h]) - v) > 1e-6:
                        notes[(x, h)] = f"CORRECTED {DATE}: was {rows[x][h]}, with {name} in it. Re-derived without it: {how_}."
                        rows[x][h] = v
        host = next(x for x, r in rows.items() if str(r["Role in system"]).startswith("host"))
        notes[(host, "Stars in system")] = f"CORRECTED {DATE}: {name} moved to Rejected candidates. Hierarchy was {old}. {why}"
        final[system] = rows
        pastes += p
        gone += g
    mb.check_hierarchies(final, [])
    for s, rows in final.items():
        print(" ", s, [(n, r["Member of"], r["Separation from"], r["Separation (AU)"], r["Hierarchy level"], r[MASS]) for n, r in rows.items()])
    print("deleted:", gone, "pastes:", pastes)
    for (x, h), t in notes.items():
        print("  note", x, "/", h, ":", t[:170])

    b = Batch("planetless cells")
    ab, c = pl.row(pl.find("GJ 586 AB")), pl.row(pl.find("GJ 586 C"))
    RA, DEC = "RA (deg, ICRS)", "Dec (deg, ICRS)"
    pa = math.degrees(math.atan2((c[RA] - ab[RA]) * math.cos(math.radians(ab[DEC])), c[DEC] - ab[DEC])) % 360
    a = round(1212 / 0.0476, 1)
    P = round(math.sqrt(a ** 3 / (ab[MASS] + c[MASS])) * 365.25, 1)
    rule = "WEAK: nothing measures this orbit; only a projected separation and a position angle. INFERRED (model): "
    src = f"C is G 151-61, a common-motion star in {MSC}, pair AB,C: 1212 arcsec. It had been read as a doubtful close companion."
    E = lambda h, v, why, **k: b.edit(PL, "GJ 586 C", h, ..., v, why, **k)  # noqa: E731
    E("Separation (arcsec)", 1212, src, box="plain")
    E("Separation (AU)", a, f"INFERRED: 1212 arcsec / parallax 47.6 mas; projected, a lower bound. {src}", box="orange")
    E("Separation type", "projected", src, box="plain")
    E("Separation source", f"{MSC}: pair AB,C, separation 1212 arcsec; au = arcsec / parallax (47.6 mas)", src, note=False)
    E("Orbital period (d)", P, f"{rule}P = (a^3 / M_tot)^(1/2) with a the projected separation and M_tot {ab[MASS] + c[MASS]:g} M-sun.", box="orange")
    E("Period basis", "model-inferred (face-on, circular)", rule + "see the orbit cells.", box="orange")
    E("Inclination (deg)", 0, rule + "face-on.", box="orange")
    E("Ascending node (deg)", 0, rule + "face-on, the node is undefined.", box="orange")
    J2016 = 2457389.0
    E("Time of periastron (JD)", round(J2016 - pa / 360 * P + (P if pa > 180 else 0), 4),
      f"{rule}T puts C at its observed position angle, {pa:.0f} deg (from the two positions on file), at J2016.0.", box="orange")
    E("Argument of periastron refers to", "secondary (C relative to AB)", rule + "the position angle is the secondary's.", box="orange")
    E("Drawing status", "", "C is a real star, not a hypothetical one. " + src, box="plain")
    pos = "The two positions on file settle it: this row's is that star's, and the old id's star is at {}."
    b.edit(PL, "GJ 644 C", "SIMBAD main_id", "VB 8", "HD 152751C", "This row is GJ 643. VB 8 is GJ 644 F here. " + pos.format("253.897, -8.395"))
    b.edit(PL, "BD+39 496 Aa", "SIMBAD main_id", "V* V450 And", "V* V451 And", "HD 13531. V450 And is HD 13507, BD+39 496 B here. " + pos.format("33.229, +40.668"))
    b.edit(PL, "BD+78 826 E", "SIMBAD main_id", "LP 12-90", "", "LP 12-90 is BD+78 826 C. No id of E's own is known.")
    A = pl.row(pl.find("BD+78 826 A"))
    slip = "The catalogue's record for E repeats C's position, 960 arcsec away, but E is 15.2 arcsec from A."
    for h in (RA, DEC):
        b.edit(PL, "BD+78 826 E", h, ..., A[h], slip + " A's position stands in, good to 15 arcsec.")
    b.edit(PL, "BD+78 826 E", "Position source", ..., "Component A's position: " + slip, slip, note=False)
    b.commit()
    if not WRITE:
        for n, s in specs:
            print("Rejected:", {k: str(v)[:80] for k, v in s.items()})
        return

    # ---- the Rejected rows
    props = {s["properties"]["title"]: s["properties"] for s in API.get(spreadsheetId=SID, fields="sheets.properties").execute()["sheets"]}
    rj = Wide(RJ)
    need = rj.last_data_row() + len(specs) + 1 - props[RJ]["gridProperties"]["rowCount"]
    if need > 0:
        API.batchUpdate(spreadsheetId=SID, body={"requests": [{"appendDimension": {
            "sheetId": props[RJ]["sheetId"], "dimension": "ROWS", "length": need}}]}).execute()
    mb.add_rows(RJ, [((), s, {}, {}, {}) for _, s in specs], props, {"planet_rows": {}})
    rj = Wide(RJ)
    gs.update_cells(SID, {rj.a1("Radius (R-Jup)", rj.find(n)): "" for n, _ in specs})     # never the template row's radius

    # ---- collapse, then the final values, then the deletions
    sid, pl = props[PL]["sheetId"], Wide(PL)
    reqs = []
    for x, k in pastes:
        rx, rk = pl.find(x), pl.find(k)
        for h in mb.ORBIT_COLS:
            c0 = pl.col[h]
            cell = lambda r: {"sheetId": sid, "startRowIndex": r - 1, "endRowIndex": r, "startColumnIndex": c0, "endColumnIndex": c0 + 1}  # noqa: E731
            reqs.append({"copyPaste": {"source": cell(rx), "destination": cell(rk), "pasteType": "PASTE_NORMAL"}})
    API.batchUpdate(spreadsheetId=SID, body={"requests": reqs}).execute()
    pl = Wide(PL)
    upd, exp, nt = {}, {}, {}
    for rows in final.values():
        for n, want in rows.items():
            r = pl.find(n)
            exp[pl.a1(NAME, r)] = n
            have = pl.row(r)
            for h in ["Stars in system", "Hierarchy", "Hierarchy level", "Role in system", "Barycentre from", MASS, OFF,
                      "Member of"] + mb.ORBIT_COLS:
                if not str(pl.formula(r, h)).startswith("=") and want.get(h, "") != have.get(h, ""):
                    upd[pl.a1(h, r)] = want.get(h, "")
            nt.update({pl.a1(h, r): t for (x, h), t in notes.items() if x == n})
    gs.update_cells(SID, upd, expect=exp)
    from common import _notes
    was = {}
    for a1 in nt:
        was.update(_notes([a1]))
    gs.set_note(SID, {a1: t + (f"\n\nEarlier note: {was[a1]}" if was.get(a1) else "") for a1, t in nt.items()})
    log = load_log()
    delete_rows(PL, gone, log, STEP)
    log["steps"].append(STEP)
    log["collapsed"] = {s: {"hierarchy": [REJECT[s][2], REJECT[s][3]]} for s in REJECT}
    log["title"] = gs.rename_workbook(None, gs.versioned_title())
    save_log(log)
    print("written:", log["title"])


if __name__ == "__main__":
    main()
