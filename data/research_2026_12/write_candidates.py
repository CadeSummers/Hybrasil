# SPDX-FileCopyrightText: 2026 Cade Summers
# SPDX-License-Identifier: AGPL-3.0-or-later
"""December 2026 refresh, step 8: the Gaia DR4 candidates within 100 ly, onto Unconfirmed.

    python write_candidates.py          plan
    python write_candidates.py write

Every candidate of agent_output/V2.json tiered strong, ambiguous or unlikely (the owner's decision of 13 Dec
2026: all of them, the unlikely ones tiered as such and so never drawn), except Gaia-9 b, which the Gaia paper
itself validates and which went on Planets in step 2. 88 are rows of gaiadr4.gaia_exoplanet_candidates; 15 are
only in Table A.8 of the nearest-stars paper (arXiv:2612.03619).

The mass is Gaia's lower bound for a DARK companion; a semi-major axis that is not in a Gaia table is Kepler's
third law on Gaia's period and masses, orange, with the sum on the cell. Hosts come from hosts_map.json
(write_hosts.py).
"""
import json
import sys

from common import DATE, ISO, OUT, PL, PN, SID, SY, UN, fix_distance, gs, load_log, mb, props, save_log, tab

PLAN = "write" not in sys.argv[1:]
V2 = json.loads((OUT / "V2.json").read_text(encoding="utf-8"))
HMAP = json.loads((OUT.parent / "hosts_map.json").read_text(encoding="utf-8"))
SOZZETTI = "Gaia Collaboration, Sozzetti et al. 2026, 'Gaia DR4: The Exoplanet Candidate Catalogue', A&A accepted (arXiv:2612.15775)"
KERVELLA = "Gaia Collaboration, Kervella et al. 2026, 'Gaia DR4: High-accuracy dynamics of the nearest stars' (arXiv:2612.03619), Table A.8"
# Hosts already in the workbook: V2 host name -> (System / Host, star the candidate is round)
ON_FILE = {
    "HD 199509": ("HD 199509", "HD 199509"), "G 272-61A": ("GJ 65", "GJ 65 A"), "L 788-34": ("GJ 4274", "GJ 4274"),
    "L 499-56": ("GJ 4248", "GJ 4248"), "HD 40397": ("GJ 3376", "GJ 3376 Aa"),
    "HD 33632B": ("BD+37 1091", "BD+37 1091 Ba"), "HD 52265": ("HD 52265", "HD 52265"),
    "Wolf 28": ("Van Maanen 2", "Van Maanen 2"),
}
HELD = {k for k, _, _ in json.loads((OUT.parent / "write_log.json").read_text(encoding="utf-8")).get("hosts", {}).get("skipped", [])}
SKIP = {"* sig CrB B": "Gaia-9 b, on Planets since step 2",
        "HD 33636": "written as HD 33636 b in step 9, from the Gaia paper's own text"}


def g(d, *keys):
    for k in keys:
        d = (d or {}).get(k)
    return d


def fnum(x, nd=3):
    return "?" if x is None else (f"{x:.{nd}g}" if isinstance(x, float) else str(x))


def spec_for(c, host, names):
    system, star = host["system"], host["star"]
    name = f"{star} (Gaia DR4 candidate)"
    if name in names:
        name = f"{star} (Gaia DR4 candidate, P {c['period_d']:.0f} d)"
    a8 = c.get("nearest_stars_paper_A8")
    in_table = c["in_gaia_exoplanet_candidates"]
    orb, fl = c.get("gaia_adopted_orbit") or {}, c.get("gaia_flags") or {}
    orange = {}
    if in_table:
        a = g(c, "a_au_inferred", "value")
        if a is not None:
            orange["Semi-major axis (au)"] = f"INFERRED: {g(c, 'a_au_inferred', 'method')}. Not in any Gaia table."
        mtype = (f"lower bound for a DARK companion (Gaia DR4 nss_masses m2_lower); up to "
                 f"{fnum(fl.get('m2_upper_mjup'), 4)} M-Jup if the companion shines")
        meas = (f"Gaia DR4 {orb.get('table', 'nss_two_body_orbit')} ({orb.get('solution_type') or c.get('solution_type')}): "
                f"P {fnum(orb.get('period_d'), 7)} +/- {fnum(orb.get('period_err_d'))} d, e {fnum(orb.get('e'))} +/- "
                f"{fnum(orb.get('e_err'))}, i {fnum(orb.get('inclination_deg'), 4)} +/- {fnum(orb.get('inclination_err_deg'))} deg, "
                f"photocentre a0 {fnum(orb.get('a0_mas'))} +/- {fnum(orb.get('a0_err_mas'))} mas, significance "
                f"{fnum(fl.get('significance'))}; Pexo {fnum(fl.get('Pexo'))}; nss_masses flag "
                f"{fl.get('nss_masses_flag') or 'none'}; host mass used {fnum(c.get('m1_msun_gaia'), 4)} M-sun")
        ref = (f"{SOZZETTI}; gaiadr4.gaia_exoplanet_candidates {c.get('gaia_candidate_id')} (origin {c.get('origin')}), "
               f"source {c['source_id']}, with nss_two_body_orbit and nss_masses, queried 13 Dec 2026")
        method = f"Astrometry (Gaia DR4, {c.get('solution_type')})"
    else:
        a = (a8 or {}).get("a_companion_au")
        mtype = "true mass IF the companion is dark and the orbit circular (Kervella et al. 2026, Table A.8)"
        meas = (f"{KERVELLA}, class '{(a8 or {}).get('class')}': P {fnum(a8.get('period_d'))} +/- {fnum(a8.get('period_err_d'))} d, "
                f"companion {fnum(a8.get('m_companion_mjup'))} +/- {fnum(a8.get('m_err_mjup'))} M-Jup at "
                f"{fnum(a8.get('a_companion_au'))} au, i {fnum(a8.get('inclination_deg'))} +/- "
                f"{fnum(a8.get('inclination_err_deg'))} deg, star {fnum(a8.get('m_star_msun'), 4)} M-sun; e fixed at 0. "
                "NOT in gaiadr4.gaia_exoplanet_candidates, so it has no Pexo")
        ref = f"{KERVELLA}; Gaia DR4 source {c['source_id']}"
        method = "Astrometry (Gaia DR4 epoch astrometry, circular photocentre orbit)"
    flags = (f"ADDED {DATE} from Gaia DR4 (released 2 Dec 2026). TIER {c['tier'].upper()}: {' | '.join(c.get('tier_basis') or [])}. "
             f"MEASURED: {meas}. COMPANION CHECK: {' | '.join(c.get('binary_check') or ['nothing found'])}."
             + (f" PAPER: {c['paper_note']}." if c.get("paper_note") else "")
             + (f" NOTES: {' | '.join(map(str, c['notes']))}." if c.get("notes") else "")
             + (f" Gaia's host name: {c['host_name']}." if c["host_name"] != star else ""))
    hzb = host.get("hz") or [""] * 4
    spec = {
        "Planet": name, "Host system (primary star)": system,
        "Planet-host star": star if star != system else "", "Planet-host class": host.get("cls") or "" if star != system else "",
        "Host luminosity (L-sun)": host.get("lum") or "",
        "HZ inner, optimistic (au)": hzb[0], "HZ inner, conservative (au)": hzb[1],
        "HZ outer, conservative (au)": hzb[2], "HZ outer, optimistic (au)": hzb[3],
        "Mass (M-earth)": round(c["mass_mjup"] * 317.828, 2), "Mass type": mtype,
        "Orbital period (d)": c["period_d"], "Semi-major axis (au)": a if a is not None else "",
        "Eccentricity": c["e"] if c.get("e") is not None else "",
        "Orbit data source / flags": flags, "Confidence tier": c["tier"],
        "Candidate designation (TOI / KOI / other)": c.get("gaia_candidate_id") or "none (Kervella et al. 2026, Table A.8)",
        "Source / discovery reference": ref, "Vetting date / last updated": ISO,
        "Catalogue distance (ly)": c["distance_ly"], "Detection method": method,
        "Orbit Direction": "Prograde (assumed)",
    }
    return name, spec, orange


def main():
    log = load_log()
    assert "hosts" in log and "candidates" not in log
    un, sy, pl = tab(UN), tab(SY), tab(PL)
    systems = {x[0] for x in sy.v[1:] if x} | {x[0] for x in pl.v[1:] if x}
    existing = {x[0] for x in un.v[1:] if x}
    cands = [c for c in V2["candidates"] if c["tier"] in ("strong", "ambiguous", "unlikely")]
    items, names, missing, skipped = [], set(), [], []
    order = {"strong": 0, "ambiguous": 1, "unlikely": 2}
    for c in sorted(cands, key=lambda c: (order[c["tier"]], c["distance_ly"])):
        if c["host_name"] in SKIP:
            skipped.append((c["host_name"], SKIP[c["host_name"]]))
            continue
        if c["host_name"] in ON_FILE:
            system, star = ON_FILE[c["host_name"]]
            host = dict(HMAP.get(c["source_id"]) or {}, system=system, star=star)
            # the star's luminosity and HZ, as a row already on file holds them
            if star == system and system in {x[0] for x in sy.v[1:] if x}:
                r = sy.find(system)
                lum, teff = sy.row(r)["Host luminosity (L-sun)"], sy.row(r)["Effective temp (K)"]
                host.update(lum=lum if isinstance(lum, (int, float)) else None, cls=sy.row(r)["Stellar Class"])
                import hz
                host["hz"] = list(hz.bounds(lum, teff)) if isinstance(lum, (int, float)) and isinstance(teff, (int, float)) and "white dwarf" not in str(host["cls"]) else None
            else:
                rr = [i + 1 for i, x in enumerate(pl.v) if x and x[1] == star] or [None]
                if rr[0]:
                    host.update(lum=pl.row(rr[0])["Luminosity (L-sun)"] or None, cls=pl.row(rr[0])["Stellar Class"], hz=None)
        else:
            host = HMAP.get(c["source_id"])
            if not host or not host.get("system"):
                (skipped if c["source_id"] in HELD else missing).append((c["host_name"], c["source_id"], c["tier"]))
                continue
        assert host["system"] in systems, (c["host_name"], host)
        name, spec, orange = spec_for(c, host, names | existing)
        names.add(name)
        items.append(((), spec, orange, {}, {}))
        print(f"{c['tier'][:6]:6} {name[:46]:46} host {host['system'][:22]:22} P {c['period_d']:9.2f} d  "
              f"{c['mass_mjup']:7.3f} MJ  a {spec['Semi-major axis (au)']!s:6} L {spec['Host luminosity (L-sun)']!s:8} "
              f"{'ORANGE' if orange else ''}")
    print(f"\n{len(items)} rows; skipped {skipped}; NO HOST DATA: {missing}")
    assert not missing, "hosts_map.json lacks these hosts"
    if PLAN:
        print("PLAN only.")
        return
    sys.path.insert(0, str(mb.ROOT / "data" / "unconfirmed_search" / "pack"))
    log["candidates"] = {"date": ISO, "planet_rows": {}}
    mb.add_rows(UN, items, props(), log["candidates"])
    new = [s["Planet"] for _, s, _, _, _ in items]
    log["candidates"]["distance_fix"] = len(fix_distance(UN, new))
    # A pasted template row can carry a radius formula and the wrong class fallback: clear / repoint them.
    un = tab(UN)
    prim = {x[0]: pl.row(i + 1)["Stellar Class"] for i, x in enumerate(pl.v) if i and x and str(x[2]).startswith("host")}
    clear, form = {}, {}
    for n in new:
        r = un.find(n)
        if un.row(r)["Radius (R-Jup)"] not in ("", None):
            clear[un.a1("Radius (R-Jup)", r)] = ""
        host = un.row(r)["Host system (primary star)"]
        f = str(un.formula(r, "Primary star class"))
        if host in prim and '"~M3"' in f:
            form[un.a1("Primary star class", r)] = f.replace('"~M3"', '"' + str(prim[host]) + '"')
    if clear:
        gs.update_cells(SID, clear)
    if form:
        gs.update_cells(SID, form, value_input="USER_ENTERED")
    log["candidates"].update(radius_cleared=len(clear), class_fallback=len(form),
                             title=gs.rename_workbook(None, gs.versioned_title()))
    save_log(log)
    gs.invalidate_cache(SID)
    print("written:", len(new), "rows;", log["candidates"]["title"])


if __name__ == "__main__":
    sys.path.insert(0, str(mb.ROOT / "data" / "unconfirmed_search" / "pack"))
    main()
