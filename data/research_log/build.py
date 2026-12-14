# SPDX-FileCopyrightText: 2026 Cade Summers
# SPDX-License-Identifier: AGPL-3.0-or-later
"""Create the workbook's Research log tab (13 Dec 2026).

One row per tab: when its cells last changed, and when outside sources were
last pulled for it.  The dates were established on 13 Dec 2026 from the
nineteen snapshots in git (a per-tab hash of cell values, 10 Oct to 7 Dec
2026), the dated headings on Sources & Provenance, unconfirmed_search.md and
the READMEs and write logs under data/.  A tab whose values are the same in
every snapshot is dated from Sources & Provenance, or "on or before 10 Oct
2026" where nothing there dates it.

    python data/research_log/build.py          # print the rows
    python data/research_log/build.py write    # create the tab, rename the workbook

After this, the tab is kept by hand: every edit to a tab updates its row
(docs/hybrasil-instructions.md, checklist).
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from hybrasil.data import google_sheets as gs  # noqa: E402

TAB = "Research log"

HEADER = ["Tab", "Last changed", "What changed", "Last researched",
          "Scope of that research", "Sources pulled (with pull dates)",
          "Next check due", "Notes"]

MONTHLY = "monthly (major-upcoming-publications.md)"
PASS = "In progress: Dec 2026 refresh (data/research_2026_12/)"
BEFORE = "on or before 2026-10-10"
NONE = "no schedule"

# (tab, last changed, what changed, last researched, scope, sources, next, notes)
ROWS = [
    ("Systems within 100 ly", "2026-11-26",
     "Nicknames; star pairs with no planet; GJ 229 (25 Nov)",
     "2026-09-27",
     "Every host: class, mass, Teff, luminosity gaps filled (run 4). Later passes were "
     "single columns: existence links 9 Oct, nicknames 26 Nov",
     "SIMBAD, Gaia DR3, NASA Exoplanet Archive stellarhosts (Sep 2026)",
     PASS, "Hosts follow the planet tabs: a new planet's host is added here"),
    ("Known within 100ly", "2026-11-26",
     "Nicknames and pair bookkeeping",
     "2026-10-08",
     "Whole tab compiled 26 Sep 2026; motion columns filled for unplotted objects 8 Oct",
     "ESA Gaia DR3 and the sources in 'Nearby stars within 100 light years.xlsx' "
     "(26 Sep 2026); SIMBAD bulk pass (8 Oct 2026)",
     "When Gaia DR4 is matched in (not part of the Dec 2026 refresh)",
     "Reference tab; built on DR3, and DR4 came out 2 Dec 2026"),
    ("Multi-stars within 100 ly", "2026-11-26",
     "Refuted pairs revisited; star pairs with no planet",
     "2026-10-06",
     "Star-count audit of all 427 hosts (4-6 Oct); separations for every companion (23 Sep); "
     "43 star rows added (27 Sep)",
     "Gonzalez-Payo et al. 2024, Gaia DR3, WDS, MSC (Sep-Oct 2026)",
     PASS, ""),
    ("Planetless 4+ Stars", "2026-11-26",
     "Nicknames; Castor and GJ 229 bookkeeping",
     "2026-10-12",
     "Every pair given a complete orbit, measured or model-inferred",
     "MSC, ORB6, SB9, Gaia DR3 (data/four_plus_stars/research.py, Oct 2026)",
     "When MSC or ORB6 next update; Gaia DR4 orbits",
     "TODO.md: 'Check Gaia DR4 when it is out' for 17 Cyg and others"),
    ("Planets within 100 ly", "2026-11-25",
     "GJ 229 B added as a planet",
     "2026-09-28",
     "Whole tab: archive orbits for 95 of 99 blank rows (26 Sep); refuted rows moved, orbits "
     "corrected (run 3, 27 Sep); 26 contested planets ruled (run 5, 28 Sep). "
     "Orbit Direction column from the literature 10 Oct; GJ 229 B alone 25 Nov",
     "NASA Exoplanet Archive pscomppars (26 Sep 2026); OEC; exoplanet.eu; arXiv/ADS",
     PASS, ""),
    ("Unconfirmed within 100 ly", "2026-10-10",
     "Orbit Direction column added",
     "2026-09-28",
     "Full candidate search, runs 2-7 (unconfirmed_search.md), finished 27-28 Sep",
     "NASA TOI table (23 Sep 2026); Gaia DR3 nss_two_body_orbit; exoplanet.eu statuses; "
     "OEC; arXiv/ADS",
     PASS, "Open: Tschudi 2026 false positives; Van Maanen 2 b and GD 140 b"),
    ("Rejected candidates", "2026-10-10",
     "Sirius Bb marked refuted",
     "2026-09-28",
     "Refuted rows moved from Planets and Unconfirmed (24-28 Sep); Sirius Bb alone 10 Oct",
     "As Unconfirmed", PASS, ""),
    ("Exomoons", "2026-11-25",
     "GJ 229 B's companion added",
     "2026-09-26",
     "Tab built from the exomoon candidate literature (26 Sep); one row 25 Nov",
     "Papers per row (Source column); Wikipedia's exomoon list as a pointer",
     PASS, ""),
    ("100 Brightest Stars", "2026-11-26", "Tab created", "2026-11-27",
     "Whole tab (data/brightest_stars/)", "See data/brightest_stars/", NONE, ""),
    ("100 Nearest Galaxies", "2026-12-02", "Ranks and rows out to M31", "2026-12-02",
     "Whole tab (data/nearest_galaxies/)", "See data/nearest_galaxies/", NONE, ""),
    ("100 Nearest FRBs", "2026-12-04", "Light-travel times", "2026-12-04",
     "Whole tab (data/bursts/)", "See data/bursts/", NONE, "Fast-moving field"),
    ("100 Nearest GRBs", "2026-12-02", "Distance bases and links", "2026-12-02",
     "Whole tab (data/bursts/)", "See data/bursts/", NONE, ""),
    ("Magnetar Giant Flares", "2026-12-06", "Two candidate giant flares added", "2026-12-06",
     "Whole tab (data/bursts/)", "See data/bursts/", NONE, ""),
    ("100 Nearest Black Holes", "2026-12-04", "Tab created", "2026-12-05",
     "Owner's sheet, checked (data/nearest_black_holes/)", "See data/nearest_black_holes/",
     "Gaia DR4 black-hole papers (Dec 2026 onward)",
     "DR4 (2 Dec 2026) reports new dormant black holes; not yet matched in"),
    ("Nearest Black Hole Candidates", "2026-12-05", "Cluster candidates; NGC 6397 removed",
     "2026-12-05", "Owner's sheet, checked; cluster papers read in full",
     "See data/nearest_black_holes/", "Gaia DR4 black-hole papers (Dec 2026 onward)", ""),
    ("100 Nearest Pulsars", "2026-12-06", "Tab created and revised", "2026-12-06",
     "Owner's research, checked (data/nearest_pulsars_and_magnetars/)",
     "See data/nearest_pulsars_and_magnetars/", NONE, ""),
    ("Magnetars", "2026-12-06", "Tab created and revised", "2026-12-06",
     "Owner's research, checked", "See data/nearest_pulsars_and_magnetars/", NONE, ""),
    ("Voyager Pulsar Map", "2026-12-07", "Tab created", "2026-12-07",
     "Whole tab (data/voyager_pulsar_map/)", "See data/voyager_pulsar_map/", NONE,
     "Historical; not expected to change"),
    ("Special Objects", "2026-12-06", "Tab created", "2026-12-07",
     "Whole tab (data/special_objects/)", "See data/special_objects/", NONE, ""),
    ("Special Object Trajectories", "2026-12-06", "Tab created", "2026-12-07",
     "Whole tab (data/special_objects/)", "See data/special_objects/", NONE, ""),
    ("Sgr A* S-stars", "2026-10-10",
     "S301, six von Fellenberg 2022 stars, G1 and G2 added", "2026-10-10",
     "Whole tab (data/sgr_a/)", "See data/sgr_a/", NONE, ""),
    ("Legend & Notes", "2026-12-07", "Notes for the Voyager Pulsar Map tab", "n/a",
     "Documentation tab", "", "With every tab it describes", ""),
    ("Sources & Provenance", "2026-12-07", "Entries for the Voyager Pulsar Map tab", "n/a",
     "Record of every other tab's research; changes with every edit", "",
     "With every edit", ""),
    ("Wikipedia sources", "2026-11-30", "Rows for the brightest stars and galaxies tabs", "n/a",
     "Record of Wikipedia-derived cells", "", "With every pink-bordered cell", ""),
    ("Photosynthesis limits", BEFORE, "Unchanged in every snapshot since 10 Oct 2026",
     BEFORE, "Whole tab (data/photosynthesis/)", "See data/photosynthesis/", NONE, ""),
] + [
    (t, BEFORE, "Unchanged in every snapshot since 10 Oct 2026", BEFORE,
     "Solvent chemistry reference; not dated more closely by anything on file",
     "Sources for Solvent Chemistry tab", NONE, "")
    for t in ("Solvent Compatibility Matrix", "Vehicle & Redox Requirements",
              "Molecular Currency Assessment", "Cosmic Occurrence",
              "Solvent Chemistry Reference", "Orbital Bands", "Liquid Range vs Pressure",
              "Reference Constants", "Solar System Reference", "CALCULATOR",
              "Sources for Solvent Chemistry")
] + [
    (TAB, "2026-12-13", "Tab created", "n/a",
     "This tab. 'Last changed' is the last change to a tab's cell values; 'Last researched' "
     "is the last time outside sources were systematically pulled for the whole tab",
     "git snapshots 10 Oct - 7 Dec 2026; Sources & Provenance; data/ READMEs",
     "With every edit", "Built by data/research_log/build.py"),
]


def main(argv: list[str]) -> int:
    api = gs._sheets_api()
    sid = gs.resolve_spreadsheet_id()
    meta = api.get(spreadsheetId=sid, fields="sheets.properties.title").execute()
    tabs = [s["properties"]["title"] for s in meta["sheets"]]
    listed = [r[0] for r in ROWS]
    missing = [t for t in tabs if t not in listed]
    extra = [t for t in listed if t not in tabs and t != TAB]
    print(f"{len(tabs)} tabs live, {len(ROWS)} rows; missing={missing} extra={extra}")
    if missing or extra or len(set(listed)) != len(listed):
        return 1
    if "write" not in argv:
        for r in ROWS:
            print(" | ".join(r[:4]))
        return 0
    if TAB in tabs:
        print("tab exists already; nothing written")
        return 1
    api.batchUpdate(spreadsheetId=sid, body={"requests": [{"addSheet": {"properties": {
        "title": TAB, "index": len(tabs),
        "gridProperties": {"rowCount": len(ROWS) + 20, "columnCount": len(HEADER),
                           "frozenRowCount": 1}}}}]}).execute()
    values = [HEADER] + [list(r) for r in ROWS]
    api.values().update(spreadsheetId=sid, range=f"'{TAB}'!A1", valueInputOption="RAW",
                        body={"values": values}).execute()
    new_id = gs._sheet_ids(sid)[TAB]
    api.batchUpdate(spreadsheetId=sid, body={"requests": [
        {"repeatCell": {"range": {"sheetId": new_id, "startRowIndex": 0, "endRowIndex": 1},
                        "cell": {"userEnteredFormat": {"textFormat": {"bold": True}}},
                        "fields": "userEnteredFormat.textFormat.bold"}},
        {"repeatCell": {"range": {"sheetId": new_id, "startRowIndex": 1},
                        "cell": {"userEnteredFormat": {"wrapStrategy": "WRAP",
                                                       "verticalAlignment": "TOP"}},
                        "fields": "userEnteredFormat(wrapStrategy,verticalAlignment)"}},
        {"updateDimensionProperties": {
            "range": {"sheetId": new_id, "dimension": "COLUMNS", "startIndex": 0,
                      "endIndex": len(HEADER)},
            "properties": {"pixelSize": 230}, "fields": "pixelSize"}},
    ]}).execute()
    title = gs.rename_workbook(None, gs.versioned_title())
    print(title)
    print(gs.spreadsheet_url(sid) + f"#gid={new_id}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
