<!--
SPDX-FileCopyrightText: 2026 Cade Summers
SPDX-License-Identifier: AGPL-3.0-or-later
-->

# The corrections of 17 December 2026

What was changed in the workbook, and in the hardcoded systems, after the December 2026 verification
(`data/verification_2026_12/REPORT.md`). The owner approved the list on 17 December 2026. Workbook before:
`hybrasil-20261213-1608`; after: `hybrasil-20261217-1616`.

Every edit named its row by the object, checked the value it expected to find, and left a hover note. `write_log.json`
keeps every old value, every deleted row whole, and the reason for each.

## What changed in the workbook

| Tab | Change |
|---|---|
| Planets, Systems | values on the wrong row, upper limits stored as measurements, radii filled down a column; habitable zones for 128 hosts recomputed from Kopparapu 2013's erratum |
| Unconfirmed | alf Gem Cc (Castor's candidate brown dwarf) moved here from Planets: one eclipse-timing claim |
| Rejected | GJ 4274's and GJ 518's Gaia DR4 candidates (in version 1 of arXiv:2612.03619, gone from version 2); GJ 119 C, GJ 187.2 Ab and GJ 2130 C (no such star; their hierarchies have 3, 4 and 3 stars now); 19 rows marked `NO PUBLISHED REFUTATION` |
| Multi-stars, Planetless | HD 101930 B added; GJ 586 C at its real 1,212 arcsec |
| Known within 100ly | 8 duplicate rows merged, 8 failed radial velocities cleared, 67 more rows marked unconfirmed |
| 100 Nearest Black Holes | nine galactic nuclei taken off: 101 rows |
| Nearest Black Hole Candidates | M63 added as disputed; 44 candidates `Contradicted by Gaia DR4` and 8 nuclei `Upper limit only`, kept on the tab with no rank and **not drawn** (`black_holes_loader.NOT_DRAWN`) |
| 100 Nearest Pulsars | two duplicates removed: 100 rows |
| Galaxies, Bursts, Photosynthesis, Special Objects, Legend, chemistry tabs | single cells; see the log |

## What changed in the code

`hybrasil/data/builtin_systems.py`: Earth was 105 degrees from its place (its mean longitude typed in as its mean
anomaly); the moons of Jupiter, Saturn and Neptune were drawn in the ecliptic with angles measured from their planets'
equators, and with periods rounded enough to lose them in a few years; five of 55 Cancri's phases were wrong; TRAPPIST-1's
radii and Proxima b's period were not their sources'. `tests/test_builtin_elements.py` compares each with a JPL Horizons
position or a second paper.

## Left as it was

- psi1 Dra A's 2.21 L-sun: the column holds the planet host B's value by design.
- Sulfuric acid's boiling points at 0.1 and 0.5 bar: estimates outside the fit's range, with no better one found.
- About 3,000 orange or pink borders that are missing or misplaced (REPORT.md, "Marks and citations").
- 20 hosts whose habitable-zone limits on file do not follow the formula the other 305 do.
- The Wow! signal's nearest distance: the owner ruled on 6 December 2026 to draw it.
- Gaia DR4's 23 new black holes, not added: separate work.
- SIMBAD could not be reached that day; three identifiers were settled by coordinates instead.

## Files

| File | What it is |
|---|---|
| `common.py` | the guarded writer every script uses |
| `write_*.py` | one step each; run without `write` it prints its plan |
| `write_log.json` | every old and new value, deleted and moved rows |
| `dr4_orbits_of_candidates.json` | Gaia DR4's orbits for the 44 contradicted candidates |
| `hd101930_spec.json`, `hd101930_apply_log.json` | the companion added to HD 101930 |
| `audit.py` | compares two exports of the workbook and lists every difference |
