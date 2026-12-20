<!--
SPDX-FileCopyrightText: 2026 Cade Summers
SPDX-License-Identifier: AGPL-3.0-or-later
-->

# Sources in the info panel

Click an object and its panel lists, under Sources, the workbook and then the papers and catalogues that object rests on.

The list is folded behind its heading, `Sources (31)`, in both viewers and on a phone as on a desk (19 Dec 2026): a
planet's sources had grown longer than everything above them. A click on the heading opens all of it, estimates
included; the number is how many lines that is. A body shown for the first time starts folded, and so does a panel that
was put away; the same body drawn again while its panel is up (a click, then a double-click) keeps what the reader
chose. Opened in a panel already as tall as the window allows, the heading is scrolled to the top. It is one `<details>`
(`_sa_info_sources`, `band_kit.js` `showInfoPanel`), so a test that reads a source must open it first: a folded list is
not in the panel's `innerText`.

## Where they come from

`hybrasil/data/object_sources.json`: `{tab: {object: [[label, url], ...]}}`, keyed by the workbook's tab and the object's
name there, or by `builtin:<system>` and the body's name for a featured system. It is **built, never edited by hand**:

```bash
python data/verification_2026_12/check_links.py            # every DOI and arXiv id: does it exist, is it that paper?
python data/verification_2026_12/build_object_sources.py   # agent_output/*_sources.json -> object_sources.json
HYBRASIL_DATA_SOURCE=snapshot python data/verification_2026_12/coverage.py   # what still has no outside source
```

`object_sources.add(existing, name, *tabs)` merges it into a body's own list. Each loader or view calls it once:
`catalog_loader`, `planetless_loader`, `sgr_a_loader`, `get_builtin_system()`, `viz/star_motion.py` (`MotionView.source_tabs`),
`galaxies`, `bursts`, `black_holes`, `pulsars`, `special_objects`. The purple cloud of Known within 100ly builds its links in
the browser from each star's identifiers instead (`star_sources.py`).

A caller that holds rows of more than one tab (`black_holes`, `pulsars`, `bursts`, `star_motion`, and `catalog_loader`
for a planet: `PlanetRecord.tab`) also passes `own=`, the
tab the row is on: sources are still read from every tab given, and `Hybrasil dataset: <tab>` names that one. Without it
the tab is the first whose verified sources hold the name, else the first given, so a candidate added after the
verification read `100 Nearest Black Holes` (19 Dec 2026).

## What a label means

| Label | Meaning |
|---|---|
| `Orbit, mass: <paper>` | the value on file was found there |
| `See also: <paper>` | it lists the object; the value was not compared |
| `Gives a different value (mass): <paper>` | compared, and it disagrees with the value on file |

The wording is the rule that keeps the panel honest: never turn a `See also` into a claim without opening the source, and
when a value is corrected, add the source to `SETTLED` in `data/verification_2026_12/build_object_sources.py` and
rebuild. (`MOVED` is for a row that changes tab, drawn or not, `ADDED` for a new one. `agent_output/` stays as the check
left it.)

`tests/test_object_sources.py::TestWhatStillDiffers` fails when that step is skipped: when the file is not what the
build writes, when a row with a `Gives a different value` source has left its tab, when a cell the check set against a
source has changed while the label stayed, or when a featured system's value has. A source that still differs after a
correction is listed in that class, not settled.

On Rejected candidates the paper that disputes a candidate reads `Gives a different value (existence)`, as it does on
Unconfirmed: the check's wording for a paper that disputes a claim, not a disagreement with the tab. No panel draws
that tab.

## Wikipedia values and estimates (18 Dec 2026)

The workbook boxes a value copied from Wikipedia pink and an inferred one orange. The panel shows both, from
`hybrasil/data/object_marks.json`, **built, never edited by hand**, from the snapshot in `data/`:

```bash
python data/references_2026_12/build_marks.py     # after every snapshot export
```

- **Pink**: two more sources, `From Wikipedia (Luminosity): <article>` and `Luminosity, the source Wikipedia cites:
  <paper>`. They come from the Wikipedia sources tab's log, found by the star's name, never by a border.
- **Orange**: the heading reads `Sources*`, folded or open, and under the list a footnote says some of what is shown is an estimate,
  then lists each: the columns, the cell's own hover note cut to a few lines, and a link to the first address the note
  names (else the dataset). All of them are shown once Sources is open. In the data such a row is a source with a third
  item, `object_sources.ESTIMATE`; `found()` and `estimated()` split a list. Code that reads sources must not assume pairs.
  A facts file (`web/facts.py`, what the MCP server answers from) has no footnote to draw, so it gives the two apart:
  `sources` holds pairs only, and `estimates` each value that was worked out, with its method.
- A hover note that says INFERRED counts everywhere. An orange border counts too, except on Planetless 4+ Stars, where a
  sort displaced the borders and the notes are right.
- Not covered: the hardcoded featured systems (their numbers are not workbook cells) and the purple cloud of Known
  within 100ly.

`tests/test_object_sources.py::TestTheMarks` fails when the file was built from a snapshot that is no longer in `data/`.

## Rules

- **The workbook comes first**, then the outside sources. The sheet is private, so where its address is unknown (the
  hosted site, the snapshot) the link is `DATASET_URL`, the published copy on GitHub. A link is never blank.
- **One record is listed once**: `same_record()` treats a mirror of SIMBAD or VizieR as the same page.
- **A row added to the sheet has no outside source until it is researched.** `coverage.py` names such objects;
  `tests/test_object_sources.py` fails for a featured body without one, or when over 5% of catalog bodies lack one.
