<!--
SPDX-FileCopyrightText: 2026 Cade Summers
SPDX-License-Identifier: AGPL-3.0-or-later
-->

# References and estimates, 18 December 2026

Three things the December 2026 verification left open (`data/verification_2026_12/REPORT.md`, "Marks and citations").
Workbook before: `hybrasil-20261217-1616`; after: `hybrasil-20261218-0015`.

## In the workbook (`write.py`, `write_log.json`)

- **Source / discovery reference** filled where it was blank: 518 rows of Planets within 100 ly, 12 of Unconfirmed and
  7 of Rejected candidates. Each cell lists what the verification found the row's values in, as
  `hybrasil/data/object_sources.json` holds it: what the source supports, the source, its address. A source that gives
  a different value from the one on file is left out of the cell; the info panel lists it, labelled.
- **Sulfuric acid's boiling points at 0.1 and 0.5 bar** (Liquid Range vs Pressure C7, D7; Orbital Bands D41, F41) are
  boxed orange with a note. The values, ~230 and ~290 C, are unchanged: no method for them is on file. The note cites
  what is published either side (10.31 C and 337 C at 760 mmHg, CRC Handbook via HSDB on PubChem; 1 mmHg at 145.8 C,
  Sax; Ayers et al. 1980, measured at 338 to 445 K only). A straight Clausius-Clapeyron line through the CRC and Sax
  points gives about 254 and 309 C, so the estimates may be 20 C low; that line is a check, not a source.
- Found while checking: source S12 (NOAA CAMEO `chris/SAC.pdf`) is the sheet for *spent* sulfuric acid. Its critical
  point, "Not pertinent", is as cited; it gives no melting point. S12 itself was not edited.

## In the app

- `build_marks.py` writes `hybrasil/data/object_marks.json` from the snapshot: what is boxed pink and orange, per
  object. The info panel lists a Wikipedia value's article and the source it cites, and puts estimates in a footnote
  under `Sources*` (`docs/architecture/sources.md`).
- Sulfuric acid's band is named `(0.5 bar, estimated)` below 1 bar, and the description says what the estimate rests on
  (`Solvent.estimated_below_bar` in `mechanics/solvent_bands.py`; the viewer reads `estimated_below`).

## Still open

- 20 hosts whose habitable-zone limits do not follow the formula the other 305 do.
- The 28,870 cells the verification did not check.
- About 3,000 orange or pink borders missing or misplaced, mostly on Planetless 4+ Stars.
