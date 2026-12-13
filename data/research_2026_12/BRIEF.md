<!--
SPDX-FileCopyrightText: 2026 Cade Summers
SPDX-License-Identifier: AGPL-3.0-or-later
-->

# Research brief, December 2026 refresh (common to every agent)

Today is 13 December 2026. hybrasil keeps a workbook of stars and planets **within 100
light years (30.66 pc)** of the Sun. Its exoplanet tabs were last researched
systematically between **23 and 28 September 2026** (TOI table pulled 23 Sep, NASA
Exoplanet Archive `pscomppars` pulled 26 Sep, literature search finished 27-28 Sep),
with single items on 10 Oct (Sirius Bb refuted) and 25 Nov (GJ 229 B). This pass finds
what is **new since then**. Do not re-derive what is already on file.

## Facts established before you started

- **Gaia DR4 was released on 2 December 2026** (66 months of data, epoch astrometry,
  exoplanet and non-single-star tables). Papers using it are appearing now.
- **The Nancy Grace Roman Space Telescope launched 30 August 2026** and is in
  commissioning; science operations begin around January 2027. It has published no
  planet data. Its microlensing planets will be thousands of light years away.

## What is on file (read these, do not edit them)

`data/research_2026_12/pack/*.csv`, one per tab, exported 13 Dec 2026, header row first:

| File | Tab | Rows |
|---|---|---|
| `systems.csv` | Systems within 100 ly (one row per host system) | 427 |
| `multi_stars.csv` | Multi-stars within 100 ly (one row per star of a multiple) | 205 |
| `planets.csv` | Planets within 100 ly (confirmed) | 581 |
| `unconfirmed.csv` | Unconfirmed within 100 ly (candidates, tiered strong / ambiguous / unlikely) | 178 |
| `rejected.csv` | Rejected candidates (refuted; last column says why) | 103 |
| `exomoons.csv` | Exomoons (candidates round planets on file) | 31 |
| `planetless_4plus.csv` | Planetless 4+ Stars (hierarchical multiples) | 503 |

Earlier research, for what was already consulted: `unconfirmed_search.md` (repo root),
`TODO.md`, `data/unconfirmed_search/`.

## Rules

1. **Read-only.** Do not write to the Google Sheet, do not run anything under
   `hybrasil/data/google_sheets.py` that writes, do not edit any file outside
   `data/research_2026_12/agent_output/`, do not use git.
2. **100 ly limit.** Anything beyond 100 ly (parallax under 32.6 mas) is not proposed
   for the workbook. List notable ones separately under `beyond_100ly`, briefly.
3. **A star fuses protium, or once did (white dwarfs count). A brown dwarf is a planet,
   whatever its mass**: it belongs on a planet tab, never Multi-stars.
4. **An address is looked up and fetched, never guessed.** Every finding carries a
   source you actually opened in this session: arXiv id, DOI or bibcode, and the URL
   fetched. Take numbers from the paper or the catalogue table, not from a news
   article or a search snippet, and never from memory. If you could not open the
   source, say so in the finding (`"verified": false`) rather than dropping it.
5. **Wikipedia may point you to a source; a value copied from it must say so**
   (`"from_wikipedia": true`).
6. **Match names before calling something new.** Hosts are spelled many ways (GJ / Gl /
   HD / HIP / TOI / LHS / proper name). Check the pack by every alias, and by Gaia DR3
   source id where there is one.
7. Record what you could not reach (a service down, a table not yet public) under
   `not_reached`. An honest gap is worth more than a guess.
8. Network etiquette: no user name, email or project name in any request header or
   URL. Use a generic client name. Space out arXiv API calls (3 s).

## Output

Write `data/research_2026_12/agent_output/<your letter>.json`, UTF-8:

```json
{
  "agent": "A",
  "scope": "one line",
  "sources_pulled": [{"what": "pscomppars", "url": "...", "pulled": "2026-12-13", "rows": 0}],
  "findings": [
    {
      "object": "name as published",
      "host": "System / Host as the workbook spells it, or the new host's name",
      "aliases": [],
      "distance_ly": 0.0,
      "action": "add | retract | move | update | new_system | no_change_notable",
      "from_tab": null,
      "to_tab": "Planets | Unconfirmed | Rejected | Exomoons | Multi-stars | Systems",
      "values": {"period_d": null, "a_au": null, "e": null, "mass": null,
                 "mass_unit_and_type": "", "radius_rearth": null, "method": ""},
      "tier": "strong | ambiguous | unlikely | n/a",
      "what_changed": "one or two sentences; for an update, old value on file -> new value",
      "source": {"cite": "Author et al. 2026, journal", "arxiv": "", "doi": "", "url": ""},
      "verified": true,
      "from_wikipedia": false,
      "confidence": "high | medium | low",
      "notes": ""
    }
  ],
  "beyond_100ly": [],
  "not_reached": [],
  "judgement_calls": ["things the owner should decide"]
}
```

Keep raw downloads (CSV, VOTable) beside it in `agent_output/<letter>_raw/`.
Your final message: at most 250 words: counts by action, the three or four most
important findings, what you could not reach.
