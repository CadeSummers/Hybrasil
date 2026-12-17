# SPDX-FileCopyrightText: 2026 Cade Summers
# SPDX-License-Identifier: AGPL-3.0-or-later
"""Corrections, step 5: HD 101930 has a second star, which the sheet held only as a bare Known-tab entry.

    python write_hd101930.py [write]
"""
import json
import sys

from common import DATE, HERE, WRITE, load_log, save_log, gs

PAPER = "Gonzalez-Payo et al. 2024, 'Multiplicity of stars with planets in the solar neighbourhood' (arXiv:2407.20138), table B"
GAIA = ("Gaia DR3 5341793904317279488: parallax 33.268 +/- 0.012 mas, proper motion (19.13, 350.55) mas/yr, against the host's "
        "33.381 +/- 0.018 and (16.68, 349.13)")
TITLE = f"MULTI-STARS: HD 101930 B, {DATE.upper()} (data/corrections_2026_12/write_hd101930.py)"
SP = [{
    "system": "HD 101930", "action": "new_system", "old_count": 1, "new_count": 2,
    "rows": [{"after": "HD 101930", "values": {
        "Star (component)": "HD 101930 B",
        "Role in system": "companion (TYC 8638-366-1; common proper motion and parallax)",
        "Star data source": "no mass, class or Teff taken: none is in the paper. Gaia DR3: G 9.89 against the host's 7.98, BP-RP "
                            "1.72, the colour of a star near K7-M1.",
        "Radial velocity (km/s)": 17.65,
        "Proper motion in RA, μα·cos δ (mas/yr)": 19.135, "Proper motion in Dec, μδ (mas/yr)": 350.55,
        "Total proper motion, μ (arcsec/yr)": 0.3511, "Space velocity (km/s)": 53.048,
        "Kinematics source": "RV: SIMBAD (2018yCat.1345....0G); PM: Gaia DR3",
        "Gaia DR3 source_id": "5341793904317279488",
        "Orbit source": "none: no orbit is solved",
        "Separation from": "HD 101930", "Separation (AU)": 2187, "Separation type": "projected",
        "Separation source": f"{PAPER}: 73.01 arcsec, 2187 au projected, position angle 8 deg"}}],
    "systems_text": "HD 101930: K2 V (host)\nHD 101930 B: near K7-M1 by colour (TYC 8638-366-1, 73 arcsec, 2187 au projected)",
    "stars_note": f"{DATE}: 1 -> 2. {PAPER} pairs it with TYC 8638-366-1 at 73 arcsec; the NASA archive counts 2 stars. Was 1.",
    "sp_paragraph": f"HD 101930 B (TYC 8638-366-1): {PAPER}: 73.01 arcsec, 2187 au projected. {GAIA}. Both were read on {DATE}.",
    "flags": [], "sources_checked": [PAPER, "Gaia DR3"],
}]


def main():
    log = load_log()
    assert "hd101930" not in log["steps"]
    f = HERE / "hd101930_spec.json"
    f.write_text(json.dumps(SP, indent=1, ensure_ascii=False), encoding="utf-8")
    sys.argv = [sys.argv[0], str(f)] + (["write"] if WRITE else [])
    import apply_specs as ap
    ap.DATE, ap.LOG = DATE, HERE / "hd101930_apply_log.json"
    ap.sp_lines = lambda s: ["", TITLE] + [x["sp_paragraph"] for x in s]
    ap.legend_lines = lambda s: [f"ONE STAR ADDED TO MULTI-STARS -- {DATE.upper()}",
                                 f"HD 101930 gains a companion; citations on Sources & Provenance under '{TITLE.split(' (')[0]}'."]
    ap.main()
    if WRITE:
        log["steps"].append("hd101930")
        log["title"] = gs.rename_workbook(None, gs.versioned_title())
        save_log(log)


if __name__ == "__main__":
    main()
