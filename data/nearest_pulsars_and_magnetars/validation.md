# The pulsar and magnetar research, checked (5 Dec 2026)

What was checked in the owner's research files, against what, and what came of it.
`research.py` rebuilds `list.json` from the catalogues; `build.py` wrote the two tabs
(`100 Nearest Pulsars`, 102 rows; `Magnetars`, 35 rows; log in `write_log.json`).

## The files as they arrived

Seventeen files were put in `data/`. **Each held another file's contents**: `fetch_catalogs.py`
was the pulsar JSON, `requirements.txt` the unit test, `user_magnetosphere.svg` the sources
note, and so on. They were moved here under the name their contents match:

| Arrived as | Holds, and is now |
|---|---|
| `build_snapshot.py` / `fetch_catalogs.py` | `pulsars_catalogued_partial.csv` / `.json` |
| `magnetar_flare_event_candidates.csv` / `magnetars_candidates.csv` | `pulsars_candidates.csv` / `.json` |
| `magnetars_candidates.json` / `magnetar_like_pulsars.csv` | `magnetars_confirmed.csv` / `.json` |
| `pulsars_catalogued_partial.csv` / `test_calculations.py` | `magnetars_candidates.csv` / `.json` |
| `magnetar_like_pulsars.json` / `pulsars_catalogued_partial.json` | `magnetar_like_pulsars.csv` / `.json` |
| `magnetars_confirmed.csv` / `pulsars_candidates.json` | `magnetar_flare_event_candidates.csv` / `.json` |
| `user_magnetosphere.svg` | `SOURCES.md` |
| `SOURCES.md` | `CALCULATIONS.md` (the name `SOURCES.md` itself gives it) |
| `magnetar_flare_event_candidates.json` | `user_magnetosphere.svg` |
| `requirements.txt` | `test_calculations.py` (an SPDX header added) |
| `Magnetar_Research_Readme.md` | the same; it arrived empty, and the owner supplied its text on 14 Dec 2026 |

Each CSV and JSON pair lists the same names in the same order. **Four things did not arrive at
all**: the contents of `build_snapshot.py`, `fetch_catalogs.py` and `requirements.txt`, and
`code/calculations.py`. `calculations.py` here is rewritten from `CALCULATIONS.md`; it passes the
owner's own test and reproduces all 1,634 derived values in the files (positions, galactic
coordinates, spin quantities) to a part in a million, so the owner's arithmetic is sound.

## Sources read

| Source | Used for | Kept as |
|---|---|---|
| ATNF Pulsar Catalogue 2.9.0, its database file (4,503 pulsars) | every pulsar row; PSR J1119-6127 | `research/psrcat_pkg.tar.gz`, `research/psrcat_tar/` |
| McGill Online Magnetar Catalog, `TabO1.csv` (31 rows, last modified 17 Nov 2020) | every magnetar row it has | `research/mcgill_TabO1.csv` |
| arXiv:2008.06438, 2406.04674, 2005.03517 (abstracts) | the three distances the owner updated | `research/arxiv_abstracts.json` |
| SIMBAD through the CfA Sesame resolver | positions of the three magnetars in neither catalogue | `research/sesame_positions.json` |
| arXiv:2609.26897 (Perera, Zackay & Venumadhav, v2, 29 Oct 2026), HTML | the seven proposed sources | not kept |
| arXiv:2401.17295 (Mayer & Becker 2024), HTML | the 50 Fermi/eROSITA candidates | not kept |
| spacecatalog.org, first page | where PSR J1930+2441's distance came from | not kept |
| GCN Circular 30126 | Swift J1555.2-5402's period | not kept |

Every address in `SOURCES.md` answers. Not opened, because the publisher refuses automated
readers: Chrimes et al. 2026 (doi:10.1051/0004-6361/202659815), D'Aì et al. 2016
(doi:10.1093/mnras/stw2023), doi:10.1093/pasj/psag011 and the two academic.oup.com tables. Not
checked row by row: the 22 FAST candidates (the Pulsar Gleaners page fills its table by script).

## Pulsars: what passed

- **All 57 names are ATNF pulsars**, and 48 of the 57 distances are ATNF's best estimate exactly.
- The secondary catalogue's order is ATNF's order, with the differences below.

## Pulsars: what changed on the tab

- **PSR J1930+2441, the owner's rank 1, is dropped.** spacecatalog.org lists it at 203.8 ly; ATNF
  puts it at 3.265 kpc (10,650 ly), by dispersion measure. The owner's file copied the page
  faithfully; the page is wrong.
- **Eight distances changed** to ATNF's best estimate (J0437-4715, J2144-3933, Geminga, J0108-1431,
  Vela, J1741-2054, J1825-0935, J0630-2834). The owner's values are 1/parallax; ATNF prefers its
  association or bias-corrected distance where it has one. The largest change is Geminga, 0.156 to
  0.19 kpc.
- **46 pulsars added**, to reach every pulsar as near as the hundredth (0.4 kpc; a tie makes it
  102 rows). Ten of them rank inside the owner's 57, among them PSR B1929+10 and PSR B1919+21, the
  first pulsar found.
- **Period, derivative, dispersion measure, both DM distances, parallax, binary and
  associations filled** from ATNF for every row. The owner's file had a period for nine.
- **Positions are ATNF's.** The owner's were read off the J-name.
- **Left out, as the owner's file does**: ATNF's 814 provisional entries (names ending `_P`) and
  the thermal X-ray neutron star J1856-3754; J0720-3125 by the same rule.

## Pulsars: the limit that matters most

**77 of the 102 distances are model values, not measurements** (`Distance confidence: model`).
A dispersion-measure distance needs a model of the Galaxy's electrons, and the models are poor
within a few hundred parsecs. The tab carries both: for rank 1, PSR J1015-5359, YMW16 gives 0.092
kpc and NE2001 1.153 kpc. So the ranking among model rows, which is most of the top of the list,
is a model's output. The 25 measured rows start at rank 14 (PSR J0437-4715, 0.157 kpc).

## Magnetars: what passed

- **Every McGill row is in the owner's files** (31 of 31), and every distance, period and
  derivative agrees with McGill's, apart from the three the owner updated on purpose.
- XTE J1810-197 at 2.5 kpc and SGR 1935+2154 at 6.6 kpc are their papers' values.
- The three BAT sources of arXiv:2609.26897 match its table in position, probability and radius,
  and the paper names subclusters 23, 37, 46 and 79. All 50 Fermi/eROSITA rows are in Mayer &
  Becker's paper with the probability the file gives.

## Magnetars: what changed on the tab

- **Swift J1818.0-1607: 9.4 (+2.0, −1.6) kpc, cited to Ding et al. 2024.** The owner's file gives
  −1.4 and cites Chrimes et al. 2026, which could not be opened; the parallax paper's abstract
  says −1.6.
- **Four positions replaced**: SGR J1830-0645, Swift J1555.2-5402 and 1E 161348-5055 (SIMBAD) and
  PSR J1119-6127 (ATNF). The owner's were approximate, up to 0.17 degrees off.
- Distance errors added from McGill and the three papers.

## Left as the owner's file has it, unverified

- 1E 161348-5055's 3.3 kpc (its source not opened).
- SGR J1830-0645's period and derivative, and Swift J1555.2-5402's derivative. Neither star is in
  McGill (2020) or ATNF 2.9.0.
- SGR 0501+4516's 2 kpc, with the owner's warning that the HB9 association was rejected in 2025.
- Status. The 27 Confirmed are McGill's 24 and the three above; nothing later than McGill was
  searched for beyond what the owner's files hold.

## Not on the sheet

- **The seven proposed sources of arXiv:2609.26897**: no distance, four with no position, and
  none an identified star.
- **The 72 pulsar candidates**: no distance, so nothing a distance model can place.
- **The six extragalactic flare events**: events, not stars. Four were already on `Magnetar Giant
  Flares`; GRB 070222 (M83) and GRB 180128A (NGC 253) were added on 6 Dec 2026
  (`data/bursts/validation.md`, "What changed").

## Since: 17 December 2026

PSR J0646-54 and PSR J1326+33 were removed as duplicates of PSR J0646-5455 (renamed, arXiv:2503.12636) and PSR J1327+3423
(almost certainly: same period and dispersion measure, 0.6 degrees apart; no paper says so in words). The tab has 100 rows, 25 distances measured and 75 a model's. `data/corrections_2026_12/` has the log;
`plan.json` here is what the tab held before.
