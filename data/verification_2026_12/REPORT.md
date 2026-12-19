<!--
SPDX-FileCopyrightText: 2026 Cade Summers
SPDX-License-Identifier: AGPL-3.0-or-later
-->

# Is the data true, and where does it come from? December 2026 verification

Nine agents compared the workbook (`hybrasil-20261213-1608`) and the hardcoded featured systems with outside sources on
17 December 2026. `BRIEF.md` has the method and the verdicts, `FINDINGS.md` every finding, `agent_output/` the evidence.
The check itself changed nothing in the workbook. **What was corrected afterwards, the same day, is in
`data/corrections_2026_12/`**; the findings below are as they stood before that.

## Result

**No drawn object was found to be invented, and all 1,376 distinct DOIs and arXiv ids in the sources built here exist.**
What is wrong is mostly copying: a value on the wrong row, one number filled down a column, an upper limit stored as a
measurement.

| Cells | Count |
|---|---|
| Verified against a source | 194,141 |
| Inferred by a stated method | 77,318 |
| Differs from another published value | 2,214 |
| Wrong | 451 |
| Unsourced on file; a source was found for nearly all | 108 |
| Unsubstantiated (the owner's definition of a hallucination) | 108 |
| Bad citation | 69 |
| Not checked | 28,870 |

Counts are the agents' own and some groupings are approximate. Spacecraft samples and the 10,711 stars of Known within
100ly are most of the verified cells. "Verified" often means agreement with a catalogue's transcription of a paper.

Checked a second time, apart from the agents: the Solar System positions, the repeated radius and swapped planet masses,
Proxima's distance, the satellite distances, the filmy fern value, the black hole papers' abstracts, the code's DOIs, the
displaced orange borders.

## Unsubstantiated

- **M63's black hole**: "Confirmed", but its paper offers it as one of two readings of the gas motions.
- **GJ 119 C, GJ 187.2 Ab, GJ 2130 C**: probably not real stars; the catalogue cited marks the first two doubtful.
- **67 faint Gaia sources** on Known within 100ly called "confirmed" when only Gaia, or a copy of Gaia, lists them.
- **Proxima b, c and d**: radii nobody has measured and starting positions that are placeholders, neither labelled.
  **TRAPPIST-1**: placeholder starting positions for all seven planets, and placeholder periapsis angles for five.
- **The Wow! signal's "minimum distance"**: only the nearest catalogued star in that patch of sky.
- **Sulfuric acid's boiling point below 1 bar** and **formamide's 180 C ceiling**: both shape a drawn band.
- Not drawn: GJ 4042's age, GJ 275.2 Ab's radius, three statements on the chemistry tabs.

## Wrong, most visible first

1. **Earth is drawn 105 degrees from its true place.** Its mean longitude (100.464) was entered as its mean anomaly
   (357.53). The Moon is 20 degrees off.
2. **The large moons** (Titan, Triton, the Galilean four) use elements measured from their planet's equator as if from
   the ecliptic. Titan's orbit is tilted about 28 degrees wrong.
3. **55 Cancri e, b, c, f and d** start 11 to 145 degrees from where the cited paper puts them, under a comment that
   says "the phases are real". **Proxima b's period** is 11.2186 d; every paper has 11.18 to 11.19.
4. **TRAPPIST-1 c, d, g and h** are 6 to 18% larger than in the paper cited.
5. **Proxima Centauri's distance** is Alpha Centauri's, 4.344 ly; its own parallax gives 4.247. BLC1 repeats it.
6. **One radius, 0.937285 Earths, fills 17 rows** and belongs to one of them (TOI-6662 b): 12 of the others are brown dwarfs.
7. **Planet masses on the wrong planet**: GJ 3138 b/c, GJ 3293 c/d, mu Ara c/e. **HD 96700 c** repeats d's orbit; the
   real c (19.88 d) is missing. Wrong axes: LTT 1445 A c, HIP 12961 b. HD 155918 b has a negative eccentricity.
8. **Eight "confirmed" galaxy-centre black holes are upper limits** (NGC 7331, 4203, 5005, 4143, 4278, 3992, 3953, 4698),
   the mass on file being the middle of two limits.
9. **GJ 806's luminosity** is ten times too low, so its bands are 3.2 times too close. psi1 Dra A, HD 189567 and
   GJ 1177 A also carry wrong luminosities.
10. **GJ 4274 and GJ 518 candidates** were withdrawn in version 2 of their paper, two days before they were added.
11. **58 or 59 Milky Way satellites** give their distance from the Sun as their distance from the Milky Way
    (`data/nearest_galaxies/plan.py` puts the Milky Way at the Sun).
12. **The filmy fern ring**: 3.9 on file, 1.45 in the table cited; the ring belongs at 37 AU, not 22.6.
13. **Two pulsars are listed twice**: J0646-54 is J0646-5455; J1326+33 is almost certainly J1327+3423.
14. **GJ 586 C** is a real star 20 arcminutes away, drawn at 3 AU. Eight Known stars have impossible radial velocities.

## Out of date since 2 December 2026

Gaia DR4 lists 23 new black holes, two of them nearer than Gaia BH1, and its orbits contradict 44 of the 92 Müller-Horn
candidates. Spacecraft statuses (Parker, BepiColombo, Juno) and Parker's path from 2027 have moved on too.

## Marks and citations

- **Planetless 4+ Stars**: orange borders no longer sit on the inferred cells, about 1,460 extra and 1,500 missing, after
  a sort. The notes are right.
- **Source / discovery reference** is blank on 518 of 549 planets. 43 burst redshifts cite only "the owner's sheet".
  Sources for all of these are in `agent_output/*_sources.json`.
- Five DOIs in `builtin_systems.py` opened another paper or none, and two NASA pages were gone. **Fixed with this work**, as
  they are the links a reader clicks.

## Inferred, noted only

Galactic coordinates, XYZ, space velocities and ranks (arithmetic, rechecked by script); luminosities from photometry;
about 150 orbits on Planetless 4+ Stars; masses and temperatures of faint S-stars (S5, S14 and S31's contradict their
own published class); bodies' phases where nothing measures them. Each agent's `inferred_methods` has the list.

## Not checked

Ages, metallicities and habitable-zone columns on some tabs; the papers behind 623 radial velocities and about 238
Wikipedia-sourced values; notes on the black hole tabs; most of the uncited biochemistry, which the app does not show.
SIMBAD's and VizieR's main sites were down, so their mirrors were used.

## For the owner to decide

1. Apply the corrections above to the workbook and the code?
2. Remove the nine black hole nuclei, and add Gaia DR4's 23?
3. Keep the Müller-Horn candidates that Gaia DR4 contradicts?
4. Keep the Wow! signal's "minimum distance"?
5. 19 Rejected rows have nothing in print refuting them: keep them there?
