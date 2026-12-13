# SPDX-FileCopyrightText: 2026 Cade Summers
# SPDX-License-Identifier: AGPL-3.0-or-later
"""December 2026 refresh, step 1: five rows change tab.

    python write_moves.py          plan: print every write; touches nothing
    python write_moves.py write    move the rows, fix the host Systems cells, log

Every claim was re-opened by an independent verifier (agent_output/V1.json, V2.json):

  Gliese 48 b     Planets -> Rejected       its authors withdrew the paper (arXiv:2605.11123v3, 29 Oct 2026)
  GJ 9404 b       Planets -> Unconfirmed    Stefanov et al. 2026 (arXiv:2611.26667): activity, no planet preferred
  EO Psc b        Unconfirmed -> Rejected   Gaia DR4: the host is a double-lined binary, P 10.984 d
  Van Maanen 2 b  Unconfirmed -> Rejected   the proper-motion anomaly it rested on is not there in Gaia DR4
  TOI-6981.01     Unconfirmed -> Planets    validated as TOI-6981 b (Scott et al. 2026, arXiv:2609.37597)

The Sources & Provenance entry for the whole refresh is written by the last step (write_provenance.py).
"""
import json
import sys

from common import (API, DATE, ISO, PN, RJ, SID, SY, UN, delete_row, freeze, gs, load_log, mb, move_spec, props,
                    save_log, tab)

PLAN = "write" not in sys.argv[1:]

CONZO = "Conzo, Moriconi & Correa Jr. 2026, OEJV 273 (arXiv:2605.11123)"
STEFANOV = "Stefanov et al. 2026, RNAAS, accepted (arXiv:2611.26667)"
SCOTT = "Scott et al. 2026, MNRAS, accepted (arXiv:2609.37597)"
GAIA_EXO = "Gaia Collaboration, Sozzetti et al. 2026, A&A, accepted (arXiv:2612.15775)"
KERVELLA26 = "the Gaia DR4 nearest-stars paper (arXiv:2612.03619)"

MOVES = [
    dict(name="Gliese 48 b", src=PN, dst=RJ, set={
        "Confidence tier": "unlikely", "Vetting date / last updated": ISO,
        "Rejected because": (
            f"WITHDRAWN BY ITS AUTHORS. {CONZO}: version 3 of 29 Oct 2026 is a withdrawal, 'due to an error identified "
            "in the input dataset extraction and processing, which renders the reported planetary signal "
            "unconfirmed'. The NASA Exoplanet Archive made it a False Positive Planet on 19 Nov 2026 (archive news; "
            "Removed Targets page). Nothing else ever supported it: CARMENES DR1 had flagged the star's 43.5 d "
            "signal as activity. exoplanet.eu lists it as Unconfirmed."),
    }, prefix=f"MOVED FROM PLANETS {DATE} (was tiered confirmed). || "),
    dict(name="GJ 9404 b", src=PN, dst=UN, set={
        "Confidence tier": "ambiguous", "Vetting date / last updated": ISO,
    }, prefix=(
        f"MOVED FROM PLANETS {DATE} (was tiered confirmed): ARGUED AGAINST, NOTHING REBUTTING. {STEFANOV}, "
        "'Stellar activity demotes GJ 9404 b to a planetary candidate', re-analyses the same 54 HARPS-N radial "
        "velocities with the star's rotation modelled jointly: 'Current evidence supports the existence of planets "
        "in the period range 2-100 d by at most Delta ln Z = -0.4 for any considered stellar-activity model, which "
        "is insufficient for a widely accepted planet detection.' One accepted research note; exoplanet.eu changed "
        "its status to Controversial on 23 Nov 2026; the NASA archive still lists it as confirmed. The orbit and "
        "mass below are the claim's (Baycroft et al. 2023). || ")),
    dict(name="EO Psc b", src=UN, dst=RJ, set={
        "Confidence tier": "unlikely", "Vetting date / last updated": ISO,
        "Rejected because": (
            "IT IS A STAR. The candidate was a minimum mass read from Gaia DR3's RUWE excess alone (Kiefer et al. "
            "2025). Gaia DR4 (2 Dec 2026) resolves the excess: EO Psc is a double-lined spectroscopic and astrometric "
            "binary (nss_two_body_orbit, AstroSpectroSB2, significance 15.2): P 10.98357 +/- 0.00012 d, e 0.0412 "
            "+/- 0.0023, i 134.0 +/- 8.3 deg, K1 39.07 and K2 47.49 km/s, the secondary's velocity measured from 28 "
            "spectra; nss_masses gives the secondary 0.89 M-sun (16-84%: 0.40-2.09). The secondary is on Multi-stars "
            "as EO Psc B. This is archive data read by this project; no paper says it of EO Psc by name."),
    }, prefix=f"MOVED FROM UNCONFIRMED {DATE} (was tiered ambiguous). || "),
    dict(name="Van Maanen 2 b", src=UN, dst=RJ, set={
        "Confidence tier": "unlikely", "Vetting date / last updated": ISO,
        "Rejected because": (
            "THE ANOMALY IT RESTED ON IS NOT THERE. The row was a proper-motion anomaly that two catalogues disagreed "
            "on (Kervella et al. 2022 against Brandt 2021's HGCA). The HGCA's chi2 of 1620.7 is almost wholly its "
            "non-linear (perspective) correction, computed with the star's radial velocity of 263 km/s (this "
            "project's reading of the catalogue's own columns, not a published statement). With Gaia DR4, "
            f"{KERVELLA26} puts the Hipparcos-Gaia anomaly below S/N 1. Gaia DR4 separately lists a 6.24 d candidate "
            "of at least 10 M-Jup round the same star (Gaia-ASOI, OrbitalAlternativeJerk); that is a different "
            "claim, on Unconfirmed as 'Van Maanen 2 (Gaia DR4 candidate)', tiered unlikely: a white-dwarf host and "
            "a period under 10 d are both cautions in the Gaia paper."),
    }, prefix=f"MOVED FROM UNCONFIRMED {DATE} (was tiered ambiguous). || "),
    dict(name="TOI-6981.01", src=UN, dst=PN, new_name="TOI-6981 b", set={
        "Planet": "TOI-6981 b", "Confidence tier": "confirmed", "Vetting date / last updated": ISO,
        "Orbital period (d)": 60.778853, "Semi-major axis (au)": 0.1997, "Eccentricity": "",
        "Radius (R-earth)": 2.51, "Mass (M-earth)": "", "Mass type": "",
        "Candidate designation (TOI / TIC / other)": "TOI-6981.01",
        "Source / discovery reference": (
            f"{SCOTT}, 'TOI-6981 b: a transiting sub-Neptune at the water ice line', Table 3: P 60.778853 "
            "(+0.000055/-0.000077) d, R 2.51 +/- 0.11 R-earth, a 0.1997 (+0.0132/-0.0140) au, e <= 0.58 (95% upper "
            "limit); statistically validated (FPP and NFPP <= 4.2e-5) with TESS and ground-based transits. Host M4, "
            "0.296 M-sun, 3215 K, parallax 39.48 +/- 0.03 mas."),
        "Detection method": "Transit",
    }, prefix=(
        f"MOVED FROM UNCONFIRMED {DATE} (was TOI-6981.01, tiered strong): VALIDATED. THE PERIOD CHANGED: the TOI "
        "table's 425.4507 d was an alias of a duo-transit; the true period is 60.778853 d, the seventh harmonic, and "
        "the semi-major axis 0.1997 au, not 0.718. NO ECCENTRICITY IS WRITTEN: the paper gives only a 95% upper "
        "limit, e <= 0.58, which the NASA archive stores as if it were a value. NO MASS IS WRITTEN: the paper's "
        "6.84 +/- 0.52 M-earth is a mass-radius estimate (Chen & Kipping), not a measurement. The TOI table still "
        "listed TOI-6981.01 as PC at 425.45 d on 13 Dec 2026. || ")),
]


def main():
    log = load_log()
    assert "moves" not in log, "moves already written"
    tabs = {t: tab(t) for t in (PN, UN, RJ, SY)}
    sy = tabs[SY]
    plan = []
    for m in MOVES:
        src, dst = tabs[m["src"]], tabs[m["dst"]]
        r = src.find(m["name"])
        new = m.get("new_name", m["name"])
        assert new not in [x[0] for x in dst.v[1:] if x], (new, "already on", dst.title)
        over = dict(m["set"])
        over["Orbit data source / flags"] = m["prefix"] + str(src.row(r)["Orbit data source / flags"])
        spec, orange_h, notes_h, pink = move_spec(src, r, dst, over)
        if "Radius (R-earth)" in over and str(dst.formula(dst.last_data_row(), "Radius (R-earth)")).startswith("="):
            # the template's Radius (R-earth) is a formula on Radius (R-Jup): give the paper's value there
            rj_per_re = gs.read_cells(SID, [f"'{PN}'!C546"])[f"'{PN}'!C546"][0][0]   # R-Jup in R-earth, the sheet's own
            assert 11.1 < rj_per_re < 11.3, rj_per_re
            spec.pop("Radius (R-earth)")
            spec["Radius (R-Jup)"] = round(over["Radius (R-earth)"] / rj_per_re, 5)
        host = src.row(r)["Host system (primary star)"]
        sr = sy.find(host)
        srow = sy.row(sr)
        plan.append((m, r, new, spec, orange_h, notes_h, pink, host, sr, srow))
        print(f"\n{m['name']}: {src.title} row {r} -> {dst.title} as {new!r}; host {host} = Systems row {sr} "
              f"(planets {srow['Confirmed planets']}, masses {srow['Planet masses (M-earth)']!r})")
        print("   typed cells carried:", len(spec), "| orange:", list(orange_h), "| notes:", list(notes_h),
              "| pink:", pink)
        for h, v in m["set"].items():
            print(f"   {h}: {str(src.row(r).get(h, ''))[:60]!r} -> {str(v)[:110]!r}")
    if PLAN:
        print("\nPLAN only. Run with 'write' to apply.")
        return

    pr = props()
    log["moves"] = {"date": ISO, "planet_rows": {}, "deleted": {}, "systems": {}}
    lg = log["moves"]
    for m, r, new, spec, orange_h, notes_h, pink, host, sr, srow in plan:
        assert not pink, (m["name"], "pink cells need carrying by hand", pink)
        # Systems cells first, while the lookups still resolve.
        sy = tab(SY)
        sr = sy.find(host)
        upd, exp = {}, {sy.a1("System / Host", sr): host}
        n = sy.row(sr)["Confirmed planets"]
        if m["src"] == PN:
            u, _ = freeze(sy, sr, ["Host luminosity (L-sun)", "HZ distance"])
            upd.update(u)
            line = str(sy.row(sr)["Planet masses (M-earth)"])
            kept = [x for x in line.split("\n") if not x.startswith(m["name"] + ":")]
            assert len(kept) == len(line.split("\n")) - 1, (host, line)
            upd[sy.a1("Confirmed planets", sr)] = n - 1
            upd[sy.a1("Planet masses (M-earth)", sr)] = "\n".join(kept)
            if not kept:
                upd[sy.a1("Mass type", sr)] = ""
        elif m["dst"] == PN:
            upd[sy.a1("Confirmed planets", sr)] = n + 1
        if upd:
            gs.update_cells(SID, upd, expect=exp)
            lg["systems"][host] = {k: str(v)[:80] for k, v in upd.items()}
        dst = tab(m["dst"])
        if dst.last_data_row() + 1 > pr[m["dst"]]["gridProperties"]["rowCount"]:      # no spare row under the data
            API.batchUpdate(spreadsheetId=SID, body={"requests": [{"appendDimension": {
                "sheetId": pr[m["dst"]]["sheetId"], "dimension": "ROWS", "length": 20}}]}).execute()
            pr = props()
        mb.add_rows(m["dst"], [((), spec, orange_h, notes_h, {})], pr, lg)
        lg["deleted"][m["name"]] = f"{m['src']} row {delete_row(tab(m['src']), m['name'])}"
        save_log(log)
        print("moved", m["name"], "->", lg["planet_rows"][new])
    gs.invalidate_cache(SID)
    print("done:", json.dumps(lg, ensure_ascii=False)[:1500])


if __name__ == "__main__":
    main()
