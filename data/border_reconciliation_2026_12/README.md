# The orange and pink borders, put back on their cells (19 December 2026)

A sort moves a row's values and notes and leaves its borders behind. `data/verification_2026_12/REPORT.md` found
Planetless 4+ Stars with about 1,460 orange boxes on cells that should have none and about 1,500 inferred cells
without one. The owner ruled the notes right, so the borders were made to follow the notes, every cell found by
its row's name and its column's header.

`reconcile.py` plans without arguments and writes with `write`. `write_log.json` holds, for every cell whose border
was changed, the four sides it wore before. Workbook before: `hybrasil-20261218-1308`; after: `hybrasil-20261219-0052`.

| Tab | Marking taken off | Boxed orange | Boxed pink | Read back |
|---|---|---|---|---|
| Planetless 4+ Stars | 1,463 | 1,509 (1,468 had no side, 41 lacked one) | 0 | 2,764 boxes, all whole; no other cell marked |
| Multi-stars within 100 ly | 3 pink | 0 | 3 | the three values the Wikipedia sources tab lists, and only they |
| 100 Nearest Black Holes | 0 (414 cells re-ruled grey) | 77 completed | 0 | 951 boxes whole, no black rule |
| Nearest Black Hole Candidates | 0 (522 cells re-ruled grey) | 68 completed | 0 | 1,170 boxes whole, no black rule |
| Sgr A* S-stars | 0 | 9 completed | 0 | 565 boxes whole |

A second run of the plan against the written sheet finds nothing to change on any of them. No value or note changed.

## Planetless 4+ Stars

A cell is boxed orange for one of five reasons, and no other cell is:

| Rule | Cells |
|---|---|
| 1. Its note says INFERRED before any "Earlier note:" (as `references_2026_12/build_marks.py` reads it) | 2,710 |
| 2. `Drawing status` reads `hypothetical and model-inferred` (`four_plus_stars/infer.py` boxes it; its note says WEAK) | 26 |
| 3. `Separation (AU)` whose ORB6 note ends `au = a" / parallax`: arithmetic, boxed with the whole au column by `build.py` | 17 |
| 4. Its note opens `FLOOR -- WEAK` (7 luminosities, `fill_missing_lum.py`) or `WEAK: ASSUMED` (1, `castor.py`) | 8 |
| 5. Re-derived on 17 Dec 2026 by `corrections_2026_12/write_planetless.py`, which left the box on | 3 |

Rules 2 to 5 are 54 cells whose notes do not carry the word, so `build_marks.py` does not count them as estimates.

**The check.** `presort_marks.json` is the tab as exported at 09:29 on 9 October 2026, before that day's sort
(`hy-brasil-20261009-0929.xlsx`, from the private archive): which cells were boxed, by name and header. On the 3,193
cells whose value and note have not changed since, the plan agrees with it on 3,161 and differs on 32: empty
`Drawing status` cells with no note that were boxed then, because the column was added with its left neighbour's
format. They are not boxed now.

**What was wrong.** Only the columns the filter covered on 9 October (A to BL then) were displaced. The eight columns
`realign_planetless_sort.py` moved by copy and paste, and every column added since, had their boxes on the right rows.

**The plain rule.** A cell that lost its marking got the tab's own rule back, thin grey (`BFBFBF`, `SOLID`), the one
131,000 sides of the tab wear. `gs.PLAIN_RULE` is black, which is the planet tabs' rule and not this one's.

## The black hole tabs

The 23 and 29 Gaia DR4 rows inserted on 18 December were ruled black on a grey tab, and ruling a row takes the facing
side off the boxes above and below it. Eleven rows of the confirmed tab had seven boxes each without a top or bottom
(Gaia BH1, Gaia BH3, A0620-00, Gaia BH2, OGLE-2011-BLG-0462, XTE J1118+480, GS 2000+25, Cygnus X-1, V404 Cygni,
XTE J1650-500, MAXI J1820+070), and nine rows of the candidates tab seven or eight each. Those boxes are whole again,
and the 18 unboxed cells of each Gaia row wear the tab's grey rule.

**A row inserted later** should be ruled grey (`BFBFBF`, `SOLID`), then have its own boxes drawn, then have the boxes
of the rows above and below it drawn again. `reconcile.py` stops at a black rule on a row it does not know.

## What an edge can hold

An edge has one colour. Drawing a box drops the touching side of the cell next door, so the script re-rules strays
first, draws every box that must stand, reads the tab back and draws again what lost a side. An orange box beside a
pink one therefore reads back with three sides and is whole as it stands. 100 Brightest Stars has eight of those
(bet Cen, alf Cru, del Vel, tet Cen, eta Oph); the first run tried to complete them, could not, and left the tab
exactly as it was. The script now counts such a box as whole.

## Left alone

Counted on 19 December 2026 and not changed, because no record names the cell without doubt:

| Tab | INFERRED note, no box | Orange, no INFERRED note | Why not |
|---|---|---|---|
| Systems within 100 ly | 63 | 72 (23 of them empty) | One luminosity note, written for Wolf 359, sits on 49 stars |
| Known within 100ly | 79, and 18 boxes lacking a side | 81 (15 empty) | The same note on 49 stars |
| Multi-stars within 100 ly | 114 (11 empty) | 134 (32 empty) | Alpha Centauri's separation note sits on 39 cells, 22 of them empty |

These look like a sort's damage, but their notes are not all their own cell's, so the notes cannot be the record
there. `python reconcile.py audit` counts them again.

Boxed orange with no INFERRED note, by design or with no record either way, and not displaced:

- Nearest Black Hole Candidates: 63 cells on 9 rows with no note at all.
- 100 Nearest Galaxies: 58 `Distance from parent (kly)`, re-derived on 17 December (the note opens CORRECTED).
- Planets within 100 ly 11 and Unconfirmed 1 (a lower limit or a chosen value, noted WEAK); Magnetars 7 (an
  assumed distance, noted WEAK).
- Rejected candidates: 6 empty `Semi-major axis (au)` cells with no note.
- Known within 100ly: one pink box (Gl 725 B, `Host luminosity`) the Wikipedia sources table does not list; its
  note says Wikipedia.

Not marks at all: 14 brown dwarfs on the planet tabs carry their old star row's notes on the name cell, and those
notes quote the word INFERRED. `build_marks.py` reads each name as an estimate.

Clean, every box on a cell whose own note says so: 100 Brightest Stars (230 pink, by the Wikipedia sources tab) and
100 Nearest Galaxies (9 pink, the same way); the three burst tabs, 100 Nearest Pulsars, Voyager Pulsar Map, both
Special Objects tabs, Exomoons, Orbital Bands, Photosynthesis limits, Liquid Range vs Pressure.

Planetless 4+ Stars still has 124 black sides on unmarked cells. They are not marks and were not touched.

`Last changed` on the Research log reads 2026-12-19 for the five tabs above and the log itself. `What changed` was
not touched.
