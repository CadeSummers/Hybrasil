<!--
SPDX-FileCopyrightText: 2026 Cade Summers
SPDX-License-Identifier: AGPL-3.0-or-later
-->

# Sources in the info panel

Click an object and its panel lists, under Sources, the workbook and then the papers and catalogues that object rests on.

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

## What a label means

| Label | Meaning |
|---|---|
| `Orbit, mass: <paper>` | the value on file was found there |
| `See also: <paper>` | it lists the object; the value was not compared |
| `Gives a different value (mass): <paper>` | compared, and it disagrees with the value on file |

The wording is the rule that keeps the panel honest: never turn a `See also` into a claim without opening the source, and
when a value is corrected, add the source to `SETTLED` in `data/verification_2026_12/build_object_sources.py` and
rebuild. (`MOVED` is for a row that changes tab, `ADDED` for a new one. `agent_output/` stays as the check left it.)

## Rules

- **The workbook comes first**, then the outside sources. The sheet is private, so where its address is unknown (the
  hosted site, the snapshot) the link is `DATASET_URL`, the published copy on GitHub. A link is never blank.
- **One record is listed once**: `same_record()` treats a mirror of SIMBAD or VizieR as the same page.
- **A row added to the sheet has no outside source until it is researched.** `coverage.py` names such objects;
  `tests/test_object_sources.py` fails for a featured body without one, or when over 5% of catalog bodies lack one.
