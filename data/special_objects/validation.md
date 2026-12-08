# Special objects: what was read, what was computed, what is not known

Two tabs written 6 Dec 2026 (`write_log.json`, workbook `hybrasil-20261206-2300`, and the rulings below
as `hybrasil-20261206-2330`):
`Special Objects` (45 rows, 60 columns, 200 orange cells) and `Special Object Trajectories`
(8,013 rows, 12 columns, 111 orange cells). No Wikipedia-derived cell.

The objects are not a model. Each row's `Views` names the views it belongs in; the viewer
feature that draws them (a switch under Even more features) is not built (`TODO.md`).

## The cast

| Kind | Rows |
| --- | --- |
| Spacecraft, leaving the Solar System | Voyager 1, Voyager 2, Pioneer 10, Pioneer 11, New Horizons |
| Spacecraft | Parker Solar Probe, Cassini-Huygens, Europa Clipper, Galileo, Juno, Ulysses, JUICE, Lucy, Psyche, Rosetta, Dawn, MESSENGER, BepiColombo, Solar Orbiter, Mariner 2, Mariner 10, OSIRIS-REx, Hayabusa2 |
| Interstellar object | 1I/'Oumuamua, 2I/Borisov, 3I/ATLAS |
| Solar System boundary | Termination shock, Heliopause, Oort cloud (inner edge, outer edge), Solar gravitational lens focus |
| Distant minor planet, comet | Sedna, 2012 VP113, 1P/Halley, Hale-Bopp, Bernardinelli-Bernstein |
| Radio signal | Wow! signal (two rows, one a horn), BLC1 |
| Human message | Arecibo message, Human radio shell |
| Messenger | Oh-My-God particle, IceCube-170922A, GW170817, SN 1987A |

## Sources read

| What | Source | How |
| --- | --- | --- |
| Trajectories, encounters, state today, departure asymptotes | JPL Horizons API, vector tables, Sun-centred (and barycentric for the asymptotes), ecliptic of J2000 | `horizons.py`; 447,345 samples fetched, cached in `research/horizons/` |
| Orbital elements | JPL Small-Body Database API | `research/sbdb.json` |
| Launch, status, events, boundaries, the interstellar objects' discovery and published asymptotes | NASA Science, NSSDCA, ESA, JAXA, the Minor Planet Center and the papers named in each row | `research/craft.json`: 459 facts, each with its address and the sentence it was read in |
| Signals, messages, messengers | Ehman's Big Ear report, the papers named in each row, NED | `research/signals.json`: 138 facts, the same way |
| Stars in the Wow! beams | Gaia DR3 (ESA archive, `gaiadr3.gaia_source`) | `research/wow_gaia.json` |

`research/` is git-ignored. `craft.json` and `signals.json` were gathered by two research
agents told to record only what a page opened that day says; every quote was checked by them
against the fetched text. The values on the sheet were then spot-checked against the
trajectories (below), which are independent of them.

## What passed

- **Encounters against the agencies' dates.** 99 encounters were found in the Horizons
  trajectories. Each craft's `Checked` cell counts how many fall within a day of a date the
  agency pages give for the same body. Examples: Voyager 1 at Jupiter 5 Mar 1979 12:04 UTC,
  348,436 km from its centre, and at Saturn 12 Nov 1980, 184,031 km; Voyager 2 at Neptune 25
  Aug 1989, 29,241 km; New Horizons at Pluto 14 Jul 2015 11:48, 13,680 km; Cassini's arrival 1
  Jul 2004; Parker's seven Venus flybys.
- **Parker Solar Probe's closest pass**: 0.0459 AU at 190.7 km/s on 24 Dec 2024 11:58 UTC
  (NASA: 6.2 million km above the surface, about 430,000 mph, 24 Dec 2024).
- **Voyager 1 today**: 172.56 AU from the Sun on 6 Dec 2026 (NASA: 164.7 AU from Earth on 21
  Aug 2024, gaining about 3.6 AU a year).
- **The asymptote method** (two-body, about the barycentre, from a state far out) against
  Bailer-Jones & Farnocchia 2019: Voyager 1 RA 262.898, Dec 12.337, 16.605 km/s here against
  262.8760, 12.3199, 16.6048; the other three as close. The sheet holds the paper's values for
  those four and this method's for New Horizons, which the paper leaves out.
- **The interstellar objects' arrival**: 1I RA 279.499, Dec 33.865, 26.39 km/s here against
  279.4752, 33.8595, 26.42 (Bailer-Jones et al. 2018); 2I RA 32.803, Dec 59.442, 32.284 against
  32.7972, 59.44014, 32.287 (Bailer-Jones et al. 2020). The sheet holds the papers' arrivals and
  this method's departures, which no paper gives as coordinates.
- **Links**: 127 addresses, 123 returned 200 on 6 Dec 2026; one PubMed address was rate-limited
  and three `jpl.nasa.gov` pages refuse scripts (403). All four were opened during the research.

## What the trajectories are, and are not

- Horizons' own state vectors, thinned: a straight line in time between neighbouring rows stays
  within 0.5% of the Sun-centred distance of every sample dropped. Perihelia, aphelia and
  encounters are always kept. 8,013 rows from 447,345.
- A craft in orbit of a planet rides with the planet at this tolerance; its orbits are not
  resolved. An "arrival" is the first closest approach after which the craft stayed in reach.
- BepiColombo's computed "Mercury arrival" (26 Oct 2026) is the first slow approach in the
  ephemeris; ESA's orbit insertion was 21 Nov 2026. The `Checked` cell says it is unmatched.
- After last contact (the Pioneers, Ulysses) and for every future date, Horizons is a prediction.
- Dawn's trajectory stops at the end of its mission; Cassini's is the orbiter's, not Huygens'.
- **Mariner 10 has no Horizons ephemeris**, so it has a row and no trajectory, and `Views` is `none`.

## The owner's rulings (6 Dec 2026)

Four questions were left open and answered the same day (`build.py rulings write`, workbook
`hybrasil-20261206-2330`: eight text cells, no value changed).

1. **The Wow! signal's distance.** Nothing measures it. Both horns are drawn, each from its
   minimum, labelled minimum, to its maximum, labelled maximum. Minimum: the nearest Gaia DR3
   star in each horn's box (294 ly and 308 ly). Maximum: 4.9 kpc (16,000 ly), the kinematic limit
   of one hypothesis (Mendez et al. 2024, a hydrogen cloud lit by a flare). Both stay orange and
   WEAK. `Distance basis` lists the published figures that are not drawn: 544 ly and 1,801 ly
   (Caballero 2022's Sun-like stars), 0.5 to 1.2 kpc and 2 kpc (Mendez et al.).
2. **The Wow! positions.** Ehman's are kept (J2000 19h25m31s and 19h28m22s, -26d57m). A 2025
   preprint (Arecibo Wow! II) moves them by about 28 s of RA, inside the beam, and the frequency
   to 1420.726 MHz; it is noted in `Notes` and not adopted.
3. **The radio shell's start.** 10 Jan 1946 (Project Diana, the first signal shown to cross the
   ionosphere): 80.9 ly today. 1901, 1920 and 1936 would give 125, 106 and 90 ly; they stay
   listed in `Distance basis` and are not drawn.
4. **Mariner 10** keeps its row, with no trajectory and nothing to draw.

`Flybys and events` holds both the computed encounters and the published events, labelled.

## Sources that disagree, as found

- Voyager 1's heliopause: 122 AU in Stone et al. 2013 and on NASA's page (121.6 was not found).
- Voyager 1 and Gliese 445: NASA says 1.7 ly in AD 40,272; Bailer-Jones & Farnocchia 2019 give
  0.575 pc in 44 kyr, and a closer pass of TYC 3135-52-1 (0.30 pc, 303 kyr), which the row uses.
- 3I/ATLAS perihelion: 29 Oct 2025 at 1.352 AU (JPL) against "Oct. 30" and 1.4 AU (NASA's page).
- Hale-Bopp's period: 2,364 yr from the JPL elements, 2,534 yr on NASA's page.
- C/2014 UN271's aphelion: 69,942 AU osculating (JPL) against 40,400 AU (its discovery paper).
- M13's distance: 7.42 kpc (Baumgardt, used), 7.1 kpc (Harris), 21,000 and 25,000 ly (the pages).
- BLC1's pointing is printed in Smith et al. 2021 with a declination 41 arcmin from Proxima's;
  the row uses this workbook's Proxima Cen.
- GW170817: the row takes position and distance from this workbook's GRB 170817A row (130 Mly).

## Not confirmed

Each row's `Notes` ends with what could not be confirmed. The larger items: Juno's status after
September 2025; the Icarus paper on the Arecibo message (only its catalogue record was opened);
the date of the 1936 television broadcasts; NSSDCA records for nine craft (the catalogue
returned an error page); the Oort cloud beyond NASA's stated ranges.
