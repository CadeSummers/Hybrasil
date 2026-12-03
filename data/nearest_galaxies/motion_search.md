# The galaxies with no full velocity: a search for their motion (2 Dec 2026)

Hand-written; `validation.md` is rebuilt by `plan.py` and points here. Every finding, every
source with its address and DOI, and how far each source was read are in
`research/still_galaxies_motion.json`.

The Nearest Galaxies view's Play left 33 rows still, because the tab had no proper motion for
them (23), no radial velocity (5), or neither (5). The literature was searched for the missing
half of each.

## What changed on the tab

- **Andromeda XVI has a space velocity** (the owner's decision, 2 Dec 2026): Patel et al. 2026,
  ApJ 999, 174, Table 1, (108 +/- 85, -36 +/- 74, 247 +/- 99) km/s Galactocentric, radial
  -204 +/- 5, tangential 180 +/- 98, total 272 +/- 71.
  - It is a published vector, not one computed on the tab: the proper motion behind it is
    "Sohn et al., in prep." (HST GO-13028 and GO-16273, 8 years apart). The six cells are
    plain, not orange, and each carries a CHECK note saying so. The proper-motion cells stay
    empty.
  - The paper's frame is McMillan's solar position and Schonrich et al.'s solar motion, not the
    tab's astropy defaults. Its position is the tab's to 1 kpc, its distance (517.6 kpc) is the
    tab's, and its radial part is the tab's own rest-frame radial velocity, so the two agree to
    a few km/s against errors of 74 to 99.
  - The tangential part is under 2 sigma. The view draws its orbit dashed.
  - Replace it when the proper motion is published.
- **Nothing else.** Cetus II's radial velocity is one star's (Webber et al. 2023, ApJ 959, 141:
  -81.4 and -81.9 km/s at two epochs; the Local Volume Database lists -81.64 +/- 10.01, the 10
  being its own allowance). The owner ruled that too much of a stretch: not adopted.

## What the search found

- **No galaxy has a published proper motion that the tab lacks.** The Local Volume Database
  (main branch, 2 Dec 2026) has one for 8 of its 43 M31 satellites, none of them these. Gaia
  cannot measure one at M31's distance, and Battaglia et al. 2022 holds no M31 satellite.
- **Measured and not yet published**: Andromeda II, XV and XXVIII (HST GO-16273, with XVI);
  Messier 32 (GO-15658; direction only so far, southward relative to M31); Perseus I (GO-18029,
  second epoch taken Oct 2026). Lacerta I's second epoch is planned for July 2027.
- **Nothing at all**: Carina IV, Pictor I, Virgo III and Bootes IV have no spectroscopy; Virgo I,
  Virgo II, Sextans II, Leo K, Leo M, Pegasus V and Pegasus VII have neither half; the other
  fourteen M31 satellites are in no proper-motion programme found.
- **Confirmed on the way**: the five proper motions the tab holds for the Milky Way candidates
  match their source to the digit, and all 21 M31-satellite radial velocities match the Local
  Volume Database.

## The three follow-up checks

- **Journal references**: every one was looked up, on arXiv's record and Crossref's record of
  the DOI, four through the ADS record. Eight were corrected or completed (listed in the JSON
  under `references_checked`). Two papers have no journal reference yet: Cerny et al. 2026
  (arXiv:2610.07182) and Geha et al. 2026 Paper II (arXiv:2602.10202).
- **The unread lead**: Sohn et al. 2023 (Proceedings of the IAU 19, S379, 101-109) was read in
  full. It prints no number for any satellite: the seven preliminary proper motions appear
  only as arrows and total speeds in two figures, with uncertainties of 50 to 100 km/s.
- **ADS**: seven searches through the ADS search page (scixplorer.org), newest first, found
  nothing the first search had missed. Two 2026 AAS meeting abstracts were seen by title only.

## Traps met

- Battaglia et al. 2022 prints a proper-motion row for Virgo I that its own text calls no
  determination.
- A search summary gave Bootes IV a velocity that belongs to Aquarius III.
- Merrow, Oman & Fattahi 2026 predict transverse speeds for most of these M31 satellites from
  simulated orbits. They have no direction and are not measurements.

## When to look again

- Sohn, Patel et al. (in prep.): Andromeda II, XV, XVI, XXVIII.
- Fardal et al. (in prep.): Messier 32.
- HST GO-18029: Perseus I (epoch taken Oct 2026), Lacerta I (July 2027).
- Even then they will be marginal: at 780 kpc 0.01 mas/yr is 37 km/s, and the best
  M31-satellite proper motions have errors of 40 to 135 km/s.
