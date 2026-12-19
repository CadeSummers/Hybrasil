<!--
SPDX-FileCopyrightText: 2026 Cade Summers
SPDX-License-Identifier: AGPL-3.0-or-later
-->

# Gaia BH1 to BH3 on Gaia DR4's values, and Proxima's planets at Proxima's distance (19 December 2026)

Two corrections the owner ordered on 19 December 2026, written by `write.py` in one edit. Workbook before:
`hybrasil-20261219-0105`; after: `hybrasil-20261219-1317`. `write_log.json` keeps every old value, the three formulas
that were replaced, and the hover notes that were there.

## Gaia BH1, BH2 and BH3 (100 Nearest Black Holes)

The three rows held their discovery papers' values. They now hold Gaia DR4's, from the archive table
`gaiadr4.bh_two_body_orbit` as `data/gaia_dr4_black_holes/` read it on 18 December 2026, worked out by that
directory's own `spec()`: the way Gaia BH4 to BH26 were written.

| | Mass (Suns) | Period (days) | Distance (pc) | Held until 19 Dec 2026 |
|---|---|---|---|---|
| Gaia BH1 | 8.687 (8.49 to 8.89) | 185.4246 | 473.15 | 9.62 ± 0.18, 185.59 d, 477 pc |
| Gaia BH2 | 8.895 (8.74 to 9.05) | 1276.854 | 1179.0 | 8.94 ± 0.34, 1276.7 d, 1160 pc |
| Gaia BH3 | 31.11 (30.50 to 31.73) | 4399.627 | 583.22 | 32.7 ± 0.82, 4253.1 d, 590.6 pc |

- **Distance** is 1000 / (the DR4 parallax less the table's tentative parallax bias), inferred and boxed orange, as on
  every other Gaia DR4 row. Distance (ly), X, Y and Z follow from it; they were orange already.
- **The earlier values stay on each row**: in Mass detail, Distance basis, Source and Checked, and in a hover note on
  every changed cell. Each row's Links gain the Gaia DR4 paper and the archive.
- **No row moved and no rank changed**: each new distance lies between the same two neighbours.
- **Not changed: the position.** RA, Dec, l and b are still the owner's sheet's Gaia DR3 ones. Gaia DR4's is the same
  star within 0.04 arcsec, so X, Y and Z are the new distance along the row's own direction.
- **In the info panel** the discovery paper reads `Discovery, earlier values` and the Gaia DR4 paper
  `Orbit, mass, distance` (`data/verification_2026_12/build_object_sources.py`, `SETTLED`).

## Proxima Cen b, c and d (Planets and Unconfirmed within 100 ly)

`Distance (ly)` 4.344 -> 4.2465: Proxima's own distance (Gaia DR3 parallax 768.0665 ± 0.0499 mas), the value the
star's own rows took on 17 December (`data/corrections_2026_12/`). 4.344 is Alpha Centauri AB's.

- The owner named Proxima Cen c. Proxima Cen b and d held the same value and were corrected with it, so the three agree.
- On the planet tabs `Distance (ly)` is a formula: the distance Systems within 100 ly gives the row's host system,
  which for these three is alf Cen A. The three formulas are replaced by the value. The Systems row is right for
  Alpha Centauri AB and is untouched; `Catalogue distance (ly)` on Proxima Cen c is left at what that catalogue gave.
- To put a formula back, take it from `old_formula` in `write_log.json`.

## Files

| File | What it is |
|---|---|
| `write.py` | plans without arguments; `write` writes the cells, notes and boxes, records them and renames the workbook |
| `write_log.json` | every old and new value, the replaced formulas, the earlier hover notes, the provenance rows |
