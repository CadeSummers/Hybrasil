# Workbook snapshots

A point-in-time copy of the hybrasil catalog workbook, so the repo carries the
data the project reads rather than only a Drive file ID.

**This directory is a supplementary copy, not the source.** The live Google
Sheet is the primary source for every value in this project; see
`docs/hybrasil-instructions.md` section 0. Read the sheet when the answer must
be current, never edit the xlsx to change data, and where the two disagree the
sheet wins.

| File | Workbook name when exported | Drive file ID | Exported | How |
| --- | --- | --- | --- | --- |
| `hybrasil-20261218-1308.xlsx` | `hybrasil-20261218-1308` | private (`sheet_id.txt`) | 2026-12-18 | Google's xlsx export (`docs.google.com/spreadsheets/d/<id>/export?format=xlsx`), by `python -m hybrasil.data.export_snapshot` |

The middle column is the name the workbook carried **at export time**, not its
name now. Every edit renames the live sheet to a fresh timestamp
(`docs/hybrasil-instructions.md` rule 2), so this column drifts by design and
a mismatch is not a fault. The file ID is the stable handle. A snapshot whose
`Exported` date is older than the live workbook's name is simply out of date.
That is the normal state between exports, and step 9 of the checklist is what
fixes it.

## What this is

**This snapshot is Google's own xlsx conversion of the sheet**, downloaded
from the spreadsheet's export URL with the credential `hybrasil/` already
uses. It carries:

- every tab (37 on 13 Dec 2026), every cell, as **formulas with cached values**;
- the provenance borders exactly as the sheet holds them: orange `FFFF9900`
  and pink `FFFF3399`, checked after export with no palette drift;
- hover notes, fills (the luminosity colour ramp), column widths, fonts and
  merged cells.

**How to re-export** (checklist step 9). There are two routes, and they
produce the same file.

- **Automatically.** `.github/workflows/snapshot.yml` runs every Monday and
  can also be run by hand. When the sheet's content has changed, it opens a pull request
  with the new snapshot. Merging that pull request is what publishes the data,
  because hybrasil.app is built from `main`. It signs in without a key
  (`docs/architecture/catalog.md`, Snapshot pull requests).
- **By hand,** with the stored credential:

```bash
python -m hybrasil.data.export_snapshot            # "no change", or a new snapshot
python -m hybrasil.data.export_snapshot --force    # replace it regardless
```

Either way it downloads the export URL, names the file after the workbook,
deletes the previous snapshot and rewrites the table row above. It replaces
nothing when every cell's value, border, fill and note is unchanged. A rename
alone is therefore no change, and neither is the zip's own timestamp. By hand, the
stored credential's `spreadsheets` scope is enough for both the export URL and
the title lookup. The workflow's read-only token needs `drive.readonly`,
because the export URL refuses `spreadsheets.readonly`.

Earlier snapshots were made other ways: `hy-brasil-20260925-1342` through the
Drive connector's `files.export`, and `hy-brasil-20260920-2253` as a Sheets-API
rebuild that had values, borders and notes but no formula text or fills.

## Reading it

The catalog loader reads the live spreadsheet, not this file. That is the
intended direction, not an oversight. **One code path reads it on purpose:**
the Nearby Stellar Motion featured view (`hybrasil/data/snapshot.py`) falls
back to the newest `hybrasil-*.xlsx` here when the live sheet cannot be
reached, so that featured button opens without a Google credential. Setting
`HYBRASIL_NEARBY_SOURCE=snapshot` makes it read this file directly, and the
test suite does. That view is therefore only as current as this snapshot when
the sheet is unreachable, and it names which one it used in its title.

To read the snapshot yourself, open it with `openpyxl`, and pass
**`data_only=True`** to get values: a Drive export stores each computed cell as
a formula plus its cached value, and without the flag you get the formula text.

```python
import openpyxl
wb = openpyxl.load_workbook("data/hy-brasil-20260928-1438.xlsx", data_only=True)
ws = wb["Systems within 100 ly"]
print(ws["A1"].value, ws["J1"].value)
```

## Formatting: what this file is still good for

`google_sheets.get_borders()` reads borders straight off the live sheet, so
auditing the workbook's provenance markings (pink for a Wikipedia value,
orange for an inferred one) does not need an export at all. This file shows
those markings **as of its export date**. It is the right tool for asking what
a marking looked like before a change, not what it looks like now.

That matters more than it sounds. **Provenance borders do not survive a sort,
and this workbook re-sorts whenever a luminosity changes.** The notes travel
with their cells and the borders do not, so a snapshot's borders are only as
trustworthy as the last repair before it was taken.

**A filter's sort moves only the columns inside its range.** Multi-stars' filter
ended at AP after AQ:AT were added, so a re-sort on 3-4 Oct 2026 left the four
Separation columns behind on 105 rows. A tab that gains columns or rows needs its
filter widened in the same edit (`setBasicFilter` with the old filter and a new
range; `tests/test_workbook_sort.py` checks the snapshot). After any re-sort,
`sort_repair/repair.py` (plan, then `write`) re-homes the provenance boxes by
name; set `GOOD_REV`/`GOOD_FILE` to an export taken after the last intended
border change first.

**Matching counts are not evidence of health.** A sort permutes rows without
adding or removing anything, so an audit that checks totals will pass on a
completely scrambled column. Audit by star name.

## Keeping it current

A snapshot is stale the moment the workbook changes, and nothing detects that
automatically. `docs/hybrasil-instructions.md` is the authority on
versioning. Step 9 of its checklist is what refreshes this directory, and it
runs *after* the sheet is edited, never instead of editing it. Keep one
snapshot, named after the version it was exported from.

## `backups/`

Exports kept on purpose, apart from the one current snapshot, and read by no
code: `snapshot.latest_snapshot()` looks only at `data/hybrasil-*.xlsx`.

| File | What | Drive copy |
| --- | --- | --- |
| `backups/hybrasil-20261207-1747-pre-research.xlsx` | The workbook as it stood on 13 Dec 2026, before the December 2026 research refresh (`research_2026_12/`) and before the Research log tab was added | `hybrasil-20261207-1747-backup-1` |

## `research_log/`

`build.py` created the workbook's **Research log** tab (13 Dec 2026): one row
per tab, when its cells last changed and when outside sources were last pulled
for it. The tab is kept by hand from then on
(`docs/hybrasil-instructions.md`, checklist step 3a).

## `Nearby stars within 100 light years.xlsx`

Not a workbook snapshot: the object list behind the **Known within 100ly** tab,
added 28 Sep 2026. 10,711 entries, one per catalogued object within 100 ly by
inverse parallax: ESA Gaia DR3 `gaia_source` (parallax >= 32.6156 mas), plus
CNS5 entries with no selected Gaia source, plus the Sun. Its own "Method and
sources" tab gives both queries. `known_within_100ly/` holds the matcher
(`match.py`: which entry is which plotted star) and the builder (`build.py`)
that wrote the tab; Sources & Provenance carries the full method.

## `four_plus_stars/`

The builder behind the **Planetless 4+ Stars** tab (28 Sep 2026; first named "4+ Stars only"): every system of four
or more stars within 100 ly in the Multiple Star Catalog (Tokovinin 2018, ApJS
235, 6; VizieR `J/ApJS/235/6`, Dec 2023 update), plus nu Sco by request (462 ly).
`fetch_msc.py` pulls the catalogue into `msc.json` (`msc_ReadMe.txt` explains its
codes); `build.py` writes the tab. Sources & Provenance carries the model and the
14 columns it adds to Multi-stars'. `fill.py` then filled its classes and luminosities in
tiers: published values researched per component (`lit/*.json`, each with paper, identifier,
URL and a verbatim quote), else inferred from the Pecaut & Mamajek dwarf sequence
(`EEM_dwarf_UBVIJHK_colors_Teff.txt`, v2022.04.16), orange-boxed. `classes.py` then replaced
the MSC's class for the eight components a paper contradicts (the class cell's note quotes
the paper and names what the MSC had), and made the three tabs' Luminosity class formula
case-sensitive, so an old `dM1` no longer reads as a white dwarf.
`orbits.py` (30 Sep 2026) added six columns for drawing: `Time of periastron (JD)` (the MSC's T), `RA/Dec (deg,
ICRS)` and `Position source`, and on subsystem rows `Barycentre from` / `Barycentre offset (AU)`, where a pair's
centre of mass sits (orange: arithmetic). `castor.py` then completed Castor from the literature (`lit/castor.json`)
for the featured system, corrected its AB-C period (the MSC's is ten times too long) and added `Argument of
periastron refers to`, filled for Castor only.
`research.py` (30 Sep 2026) checked every other system's orbits against three catalogs that postdate or are
independent of the MSC, cached in `cat/` by `fetch_catalogs.py`: ORB6 (`orb6orbits.txt`, 2026-07-09), SB9
(`sb9.tar.gz`, 2024-06-21) and Gaia DR3 non-single-star solutions (`gaia_nss*.json`). An ORB6 orbit replaces the
tab's only at grade 1-5, when newer or when the tab had only an MSC period estimate, and only if Kepler's third law
holds against the tab's masses; SB9 fills e/omega/T only from the paper the tab's orbit came from; Gaia gives
inclination and node for measured orbits that lacked them (orange: Thiele-Innes arithmetic). Two owner decisions
are recorded on Sources & Provenance and in each cell's note: **photocentre orbits** (ksi UMa Aa-Ab, chi Cet Aa-Ab,
HR 2158 Aa-Ab, CD-52 2036 Aa-Ab), whose published 'a' is the light-centre's wobble, carry a from Kepler's third law
(orange, old value in the note), and **GJ 319 A-B and zet1 Cnc AB-C**, whose published a and P cannot both hold,
keep a and take P from Kepler (orange, WEAK). `Argument of periastron refers to` is now filled for every pair with
an omega. `companions.py` then added two single-lined companions the MSC does not list, GJ 187.2 Ab (SB9, Abt 1965)
and GJ 3347 Aa2 (Gaia DR3 SB1), as hypothetical stars with minimum masses from the mass function; both are doubtful
and say why in their notes. Their `Drawing status`, a new last column, reads `hypothetical and model-inferred`;
blank means drawn as confirmed.
`infer.py` (30 Sep 2026) then filled everything nothing measures, all orange and WEAK, by the owner's rules: a wide
pair is a circle in the plane of the sky (a = its projected separation, P from Kepler) phased to the MSC's position
angle at J2016.0; a spectroscopic orbit without a tilt gets i = 60 (90 if eclipsing) and a node from the name hash;
a suspected companion gets 0.3 x its primary's mass (capped at 0.5 M_sun) at 3 AU (astrometric) or 0.3 AU
(spectroscopic) and is `hypothetical and model-inferred`. Every pair on the tab now has a complete orbit, and
`hybrasil/data/planetless_loader.py` draws all of them.

## `brightest_stars/`

The `100 Brightest Stars` tab (26 Nov 2026): the hundred brightest naked-eye points of light,
for a second Stellar Motion model. One row per point, in the Systems tab's columns plus
magnitude, three ranks (apparent, bolometric luminosity, visual luminosity), constellation,
distance error and variability.

| File | What it is |
|---|---|
| `research.py <cache dir>` | Builds `list.json`: Hipparcos V (points within 60 arcsec summed), van Leeuwen 2007 astrometry, SIMBAD class / RV / identifiers, IAU names, the motion columns, and which other tabs hold each star. Writes nothing to the sheet. |
| `BRIEF.md`, `research/in_q*.json`, `research/q*.json` | The research agents' brief, their inputs and their answers: mass, luminosity, Teff, radius, age, [Fe/H], star count, components, variability, better distances, each with its citation. |
| `research/in_check.json`, `research/check.json` | The checking agent: 16 stars whose luminosity disagreed with their radius and Teff by over 20%; 11 corrected. |
| `plan.py` | Merges the three into `plan.json` (rows, formula cells, orange and pink cells, notes) and `ranks.md` (the three ranks, readable). Reads the live sheet. |
| `build.py write` | The one writer: adds the tab after Planetless 4+ Stars, fills and marks it, records it on Sources & Provenance, Wikipedia sources and Legend & Notes, renames the workbook. `write_log.json` is its log. `resume` finishes a run that stopped after the tab was filled. |

Not settled, for a later pass: `Point luminosity` is the host star's alone wherever no source
prints a summed figure; extinction is on file for a minority of rows (0 is assumed elsewhere);
IAU names newer than the 2022 IAU-CSN file (Uridim, Leepwal, Tiansi) are in `Nicknames` only.

## `nearest_galaxies/`

The `100 Nearest Galaxies` tab (27 Nov 2026): the hundred galaxies nearest the Sun, the Milky
Way first, for the first model beyond stars. It began as the owner's table of 100 galaxies
(`pasted_table.tsv`), which this work checked and widened to 75 columns: identity, position,
motion, size and shape, physical properties. M31 falls just outside the hundred by adopted
distance, and many rows on the tab are its satellites, so the ranking runs on to it: 106 rows,
every one ranked, M31 the last.

Three decisions of the owner's, 30 Nov 2026, written to the tab by `revise.py`:

- **NGC 6822** is at 1,650 kly (Parada et al. 2023, carbon stars, m-M = 23.52), not the
  database's 1,860 kly (Higgs et al. 2021), which is the top of the published range.
- **Balbinot 1 and Eridanus III** are listed as disputed, as Draco II, Tucana III and Cetus II
  are. The database files them with compact systems that may be star clusters (`ADOPTED` in
  `research.py`; their research is `research/q6.json`).
- **M31 is ranked**, and the galaxies between the hundredth and it are listed too (`THROUGH` in
  `plan.py`).

| File | What it is |
|---|---|
| `research.py <cache dir>` | Builds `list.json` from the Local Volume Database v1.1.2 (Pace 2025, CC0): every dwarf it marks a real system, plus the Milky Way and M31, nearest first, with the next 17 and the objects left out; two compact systems it files apart are taken in (`ADOPTED`). A batch of research inputs already written is never rewritten. Computes l, b, X Y Z and everything galactocentric. Writes nothing to the sheet. |
| `BRIEF.md`, `research/in_q*.json`, `research/q*.json` | The research agents' brief, their inputs and their answers, 23 galaxies each: an independent re-read of every distance and velocity, type, parent, discovery, ages, masses, orbits, each with its citation. |
| `research/completeness.json` | The completeness check: what is in no list, whether each left-out object is a galaxy, which listed galaxies are candidates or disputed, the database's column definitions, and how firm the 100th place is. |
| `research/check.json` | The checking agent's rulings on the values that came back in doubt, and under `owner_decision` what the owner decided where the agent recommended nothing. |
| `plan.py` | Merges them into `plan.json` (rows, orange and pink cells, notes) and `validation.md`, the owner's table checked row by row. Reads nothing online. |
| `build.py write` | The one writer: adds the tab after 100 Brightest Stars, fills and marks it, records it on Sources & Provenance, Wikipedia sources and Legend & Notes, renames the workbook. `write_log.json` is its log. It aborts once the tab exists. |
| `revise.py "<what changed>" write` | The writer after that: checks the live tab against the snapshot cell for cell, rewrites it whole from a changed `plan.json`, redraws boxes and notes by galaxy name, reads it back, re-points the Wikipedia sources rows, records the change on Sources & Provenance, renames the workbook. Re-export the snapshot afterwards. |

Not settled, for a later pass: the 100th place is decided inside the distance errors (a dozen
M31 satellites and M31 itself overlap it); five listed objects are disputed (Draco II, Tucana
III, Cetus II, Balbinot 1, Eridanus III), and six more compact systems the database files
apart are open either way (`validation.md`); NGC 6822's distance is a live disagreement in the
literature (1,450 to 1,860 kly), and its adopted error is statistical only; orbits and
periods in one row can come from different Milky Way potentials (each source cell says which);
stellar masses not boxed orange are still mostly luminosity times an assumed ratio.

## `bursts/`

The `100 Nearest FRBs`, `100 Nearest GRBs` and `Magnetar Giant Flares` tabs (1 Dec 2026), from the
owner's sheet of the hundred nearest of each with a usable distance, checked and sourced
(`validation.md`). Read by `hybrasil/data/bursts_loader.py`; drawn by the Nearest Bursts view.

| File | What it is |
| --- | --- |
| `extract.py` | Pulls the rows this research needs out of the downloaded catalogues into `research/*.json`. The downloads are not kept. `extract.py greiner <file>` redoes Greiner's table alone. |
| `research/sheet.json`, `frb_paper_a.json`, `frb_paper_b.json`, `grbweb.json`, `greiner.json`, `mcgill.json` | The owner's sheet and what each catalogue says of its rows. |
| `research/grb_rulings.json` | The 33 bursts GRBweb lists nearer than the sheet's hundredth row, each ruled in or out from the circulars. |
| `research/frb_measures.json` | Each FRB source's discovery burst: telescope, fluence, width, frequency. |
| `research/grb_redshift_sources.json`, `frb_distance_sources.json`, `grb_t90.json` | 2 Dec 2026: the circular or paper behind each distance the sheet gave with no redshift, and a duration where GRBweb has none. `read` says whether the page was opened. |
| `links.py`, `research/links.json` | A checked address for every source a row names: circulars, arXiv papers, DOIs from Crossref on an exact volume-and-page match. |
| `research.py` | Builds `list.json`, the three lists, from `research/*.json`. Run it, then `links.py`, then it again. |
| `build.py` | Made the tabs. Its dry run rewrites `plan.json`, so do not run it once the tabs exist. |
| `revise.py [write]` | Rewrites the tabs in place from `list.json`, guarded cell for cell against `plan.json` (the tabs as last written), re-marks the orange cells, records the change on Sources & Provenance and renames the workbook. Re-export the snapshot afterwards. |
| `validation.md` | What was checked against what, what changed, what disagrees and what is still open. |

`nearest_galaxies/research/still_galaxies_motion.json` (2 Dec 2026) is a literature search for the
motion of the 33 galaxies with no full velocity on the tab: what was found, each source with its
address, and how far each was read; `nearest_galaxies/motion_search.md` is its summary. One row
changed as a result: Andromeda XVI's space velocity, a published vector (`plan.py`,
`published_velocities()`).

## `nearest_black_holes/`

The `100 Nearest Black Holes` and `Nearest Black Hole Candidates` tabs (4 Dec 2026), from the
owner's sheet of the hundred nearest confirmed black holes and the hundred nearest including
candidates, checked and sourced (`validation.md`). The first holds 101 ranked rows (110 until
17 Dec 2026: `corrections_2026_12/`). The second ranks 68 and keeps 52 more unranked and undrawn: the
owner's 99, nine nuclei off the first tab, and 12 disputed candidates (clusters with a published, unconfirmed claim of a central black hole;
a thirteenth, NGC 6397, came off the same day, ruled refuted).
Read by `hybrasil/data/black_holes_loader.py` and drawn by the Nearest Black Holes view.

| File | What it is |
| --- | --- |
| `Nearest_Black_Holes.xlsx` | The owner's sheet: Confirmed, Including candidates, Field guide. |
| `Black_hole_atlas.html`, `Black_holes_confirmed.png`, `Black_holes_including_candidates.png` | The owner's renderings of it. Git ignores `*.html` and `*.png`, so these stay local. |
| `build.py` | Rebuilds `list.json` and `plan.json` from the sheet, `research/*.json` and its own `CHANGES`; `build.py write` made the tabs, `build.py revise` rewrites the first in place and `build.py revise-candidates` the second (`write_log.json`). |
| `research/blackcat.json`, `graham.json`, `vdb.json` | BlackCAT's 73 entries, Graham 2026's three tables, van den Bosch 2016's VizieR tables, as fetched. |
| `research/sesame_positions.json` | SIMBAD positions for the rows the sheet leaves without one. |
| `research/check_galactic.json`, `check_extragalactic.json` | Each remaining claim, the source opened for it, what that source prints, and the verdict. |
| `research/g1.json`, `globular_clusters.json` | The disputed candidates (5 Dec 2026): what each paper on G1 and on 22 globular clusters says, which were read in full and which as abstracts, and a verdict. |
| `research/baumgardt_distances.json`, `arxiv_titles.json` | The clusters' distances and positions from the Baumgardt database, and the paper behind each arXiv number cited. |
| `validation.md` | What passed, what changed, what was found and left, and which objects the list leaves out. |

## `nearest_pulsars_and_magnetars/`

The `100 Nearest Pulsars` and `Magnetars` tabs (5 Dec 2026), from the owner's research files of
that day, checked against the ATNF Pulsar Catalogue 2.9.0 and the McGill Online Magnetar Catalog
(`validation.md`). The first holds 100 rows (102 until 17 Dec 2026, two of them duplicates): every pulsar as near as the hundredth by ATNF's
best-estimate distance, 25 of them measured and 75 dispersion-measure model values. The second
holds 35: 27 confirmed magnetars, 2 magnetar-like pulsars and 6 candidates, 28 with a published
distance. Revised 6 Dec 2026 (`build.py revise`): ATNF's proper motions and the speeds inferred
from them on both tabs, and an assumed distance (`Distance standing: assumed`, orange, no rank)
for the seven magnetars with none. Read by `hybrasil/data/pulsars_loader.py` and drawn by the
Nearest Pulsars and Magnetars view (`docs/architecture/pulsars.md`).

| File | What it is |
| --- | --- |
| `pulsars_catalogued_partial`, `pulsars_candidates`, `magnetars_confirmed`, `magnetars_candidates`, `magnetar_like_pulsars`, `magnetar_flare_event_candidates` (`.csv` and `.json`) | The owner's research: 57 nearby pulsars from a secondary catalogue, 72 pulsar candidates, 27 magnetars, 13 candidates, 2 magnetar-like pulsars, 6 extragalactic flare events. Renamed to match their contents (`validation.md`, "The files as they arrived"). |
| `SOURCES.md`, `CALCULATIONS.md`, `Magnetar_Research_Readme.md`, `user_magnetosphere.svg` | The owner's notes: sources, the formulas and field dictionary, the package's readme (it arrived empty; the text came on 14 Dec 2026), a schematic. |
| `calculations.py`, `test_calculations.py` | The formulas of `CALCULATIONS.md`, rewritten because the owner's module did not arrive, and the owner's test of them. |
| `atnf.py` | Reads ATNF's `psrcat.db` without psrcat and reproduces its best-distance rule, naming the basis. |
| `research.py` | Checks the owner's files against the catalogues and writes `list.json`. |
| `build.py` | `build.py write` made the two tabs from `list.json` (`plan.json`, `write_log.json`). |
| `research/` | Git ignores it. `research.py` needs ATNF's `psrcat_pkg.tar.gz` (www.atnf.csiro.au/research/pulsar/psrcat/download.html) unpacked as `research/psrcat_tar/`, McGill's `TabO1.csv` as `research/mcgill_TabO1.csv`, and the two small files `validation.md` names. |
| `validation.md` | What passed, what changed, what is unverified, and what was left off the sheet. |

## `special_objects/`

The `Special Objects` and `Special Object Trajectories` tabs (6 Dec 2026): 45 notable objects
that the viewer is to show in the views they touch, each behind a switch under Even more
features, and the dated positions of the 25 that have a trajectory. Spacecraft (23, five of them
leaving the Solar System), the three interstellar objects, the Solar System's boundaries and five
distant bodies, the Wow! signal and BLC1, the Arecibo message and the radio shell, and four
single messengers. Not a model: a row's `Views` names where it belongs. No loader and no viewer
feature yet (`TODO.md`, "Special objects"); `tests/test_special_objects.py` pins the tabs.

| File | What it is |
| --- | --- |
| `horizons.py` | Fetches each trajectory from JPL Horizons (Sun-centred, ecliptic of J2000), thins it, finds the encounters along it and the asymptote of anything leaving. Writes `research/tracks.json`. |
| `research.py` | Assembles `list.json` from `research/`: the trajectories, the Small-Body Database elements, and what was read of each object. |
| `build.py` | Its dry run writes `plan.json`; `build.py write` made the two tabs (`write_log.json`), and `build.py rulings write` recorded the owner's four rulings in eight text cells. Do not run `write` again: the tabs exist. |
| `research/` | Git ignores it: the Horizons downloads (about 450 MB), `sbdb.json`, `craft.json` and `signals.json` (every value with its address and the sentence it was read in), `wow_gaia.json`, `links_checked.json`. |
| `validation.md` | What was read, what was computed, what passed, and what is left for a ruling. |
