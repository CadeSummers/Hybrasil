# December 2026 refresh of the exoplanet tabs

What was published between the last pulls (TOI table 23 Sep 2026, NASA `pscomppars` 26 Sep 2026,
Multi-stars audit 4-6 Oct 2026) and 13 Dec 2026, within 100 ly. Gaia DR4 came out on 2 Dec 2026.

- `BRIEF.md`: the brief every research agent worked from. `pack/`: the tabs as they stood before.
- `agent_output/`: what each agent found, with the address of every source fetched. A archive diff,
  B Gaia DR4, C new planets, D unconfirmed, E retractions, F exomoons, G multi-stars, H upcoming
  releases; V1 re-opened 35 objects, V2 reconciled the Gaia records, S gathered the new hosts' data.
- `REPORT.md`: the findings as put to the owner, and the eight decisions asked of them.
- `write_*.py`: the writers, each plan-by-default and `write` to apply, in the order they ran:
  moves, planets, updates, masses, multistars, notes, hosts, candidates, newplanets, provenance.
  `write_log.json` records every row and cell they wrote; `common.py` is shared.

## What changed in the workbook (13 Dec 2026, `hybrasil-20261213-1608`)

| Tab | Before | After | |
|---|---|---|---|
| Systems | 427 | 527 | 100 new hosts |
| Planets | 541 | 549 | 9 added, 2 moved out (Gliese 48 b, GJ 9404 b), TOI-6981 b promoted |
| Unconfirmed | 178 | 279 | 95 Gaia DR4 candidates, 7 weak published planets, TOI-7931.01, GJ 9404 b in; 3 out |
| Rejected candidates | 103 | 106 | Gliese 48 b, EO Psc b, Van Maanen 2 b |
| Multi-stars | 205 | 209 | EO Psc and HD 109647 pairs; nine orbits from Gaia DR4 |

Also: true masses for 19 planets on file, six parameter updates, dated notes on 13 rows.

## Held back, on purpose

- Six Gaia candidates: five whose host is a brown dwarf (a planet under the model's rule, so not a
  host row) and G 245-25, at 100.12 ly.
- Inclinations for 74 planets where Gaia DR4's own fits disagree.
- HD 168009 b, 51 Eri b, LTT 1445 A b and c: the values were read from garbled PDF text.
- Exomoons: nothing new belongs on the tab.

The rest of what is open is in `TODO.md`, "Left open by the December 2026 pass".

The agents' raw pulls (`agent_output/*_raw/`, 570 MB of fetched tables and paper texts) are not committed.
