# Brief: the nearest galaxies

You are a research agent. Your batch is one file of 23 galaxies, `research/in_qN.json`; write
your answers to `research/qN.json` in the same directory. Each input record is one galaxy with
the values the Local Volume Database (Pace 2025, release v1.1.2) adopts for it and, under
`sources`, the paper each was taken from (author, year and ADS bibcode). `rank` is its place by
distance from the Sun; a record with `rank: null` is a runner-up just outside the nearest 100.
The list itself is settled: do not add or drop galaxies.

Save your output file after every five galaxies. If it already exists, keep what is in it and
carry on with the galaxies it lacks.

## What to find, per galaxy

| Key | Meaning |
|---|---|
| `distance_check` | **Always.** The heliocentric distance as printed in a paper you opened: `value` in kpc (convert a distance modulus, and say so in `source`), with `"error_kpc"` beside `value`. Open the paper the input cites if you can; otherwise the best recent one. This is an independent re-read of the input's `distance_kpc` |
| `vlos_check` | The heliocentric systemic radial velocity, km/s, as printed in a paper you opened, with `"error_kms"`. Null if none is published |
| `other_names` | List of other names and catalogue designations in real use ("Sgr dSph", "DDO 209", "PGC 3085", "And XXXIII") |
| `simbad_id` | SIMBAD's main identifier, only where the input's `simbad` is empty |
| `type` | One of `SB` (barred spiral), `SA` (spiral), `Irr` (irregular), `dIrr` (dwarf irregular), `dSph` (dwarf spheroidal), `UFD` (ultra-faint dwarf, M_V fainter than about -7.7), `dE` (dwarf elliptical), `cE` (compact elliptical), `dTrans` (transitional dwarf) |
| `classification` | `"confirmed"`, or `"candidate: <why>"` (found in imaging, no spectroscopy yet), or `"disputed: <why>"` (a published case that it is a star cluster, a tidal remnant or not a bound system). Cite the paper that settles or disputes it |
| `parent` | The galaxy it is a satellite of (`"Milky Way"`, `"Large Magellanic Cloud"`, `"Andromeda Galaxy (M31)"`, `"Triangulum Galaxy (M33)"`), or `"none (isolated Local Group member)"`. Say in `source` if membership is uncertain (a first-infall or backsplash object, an LMC satellite by orbit modelling) |
| `association` | A named structure it belongs to, if a paper says so: `"Vast Polar Structure (VPOS)"`, `"M31 Great Plane of Satellites"`, `"Magellanic group"`, `"Sagittarius stream"`, `"NGC 147/185 pair"`. Null if none |
| `discovery_year`, `discovery` | Year of the discovery paper, and in `discovery` the survey or instrument (`"SDSS"`, `"DES"`, `"DELVE"`, `"Pan-STARRS1"`, `"PAndAS"`, `"UNIONS"`, `"photographic plates"`). For a galaxy known since antiquity, `discovery_year` null and `discovery` `"known since antiquity"` |
| `age_gyr` | Mean or dominant stellar age in Gyr, from a star-formation-history or isochrone study. One number |
| `star_formation_history` | One short phrase: `"old only, formed before reionization"`, `"old with an intermediate-age population to 2 Gyr ago"`, `"still forming stars"` |
| `quenching_gyr_ago` | How long ago star formation stopped, Gyr (0 if still forming stars) |
| `sfr_msun_yr` | Current star formation rate, solar masses per year, only for a galaxy still forming stars |
| `stellar_mass_msun` | Stellar mass in solar masses from a paper that measures or fits it (not M_V times an assumed ratio, unless that is all there is: then say so in `source`) |
| `dynamical_mass_msun`, `dynamical_mass_radius_pc` | Dynamical mass in solar masses and the radius it is within (usually the half-light radius) |
| `halo_mass_msun` | Total (dark matter halo, virial or M200) mass in solar masses. State in `source` how it was got: rotation curve, orbit modelling, abundance matching, a fit to the dispersion profile |
| `mass_to_light` | Dynamical mass-to-light ratio within the half-light radius, solar units, V band |
| `pericentre_kpc`, `apocentre_kpc`, `eccentricity` | Of its orbit round its parent, from a paper that integrates the orbit. All three from the same paper and the same potential; name the potential (and whether the LMC was included) in `source` |
| `orbital_period_gyr`, `infall_gyr_ago` | Orbital period, and how long ago it first fell into its parent's halo |
| `hi_mass_msun` | Neutral hydrogen mass in solar masses, or an upper limit as `{"value": 1100, "upper_limit": true, ...}` |
| `globular_clusters` | Number of globular clusters it holds (0 is a fine answer if a paper says so) |
| `black_hole_mass_msun` | Mass of its central black hole in solar masses, where one is measured or claimed. Say which in `source`. An upper limit as `"upper_limit": true` |
| `inclination_deg`, `rotation_kms` | Disc inclination to the line of sight and maximum rotation velocity, for a galaxy that rotates (the spirals, the Magellanic Clouds, the dwarf irregulars, NGC 147/185) |
| `diameter_kly` | A published full extent in thousands of light years, only where the half-light radius is the wrong measure (a spiral's disc, the Magellanic Clouds). Say what the figure is (D25, stellar disc, tidal radius) in `source` |
| `tidal_features` | One phrase if it is being disrupted or has a stream or extended halo; null if not |
| `better` | An object of sub-keys `distance_kpc`, `distance_err_kpc`, `vlos`, `vlos_err`, `pmra`, `pmra_err`, `pmdec`, `pmdec_err`, `rhalf_arcmin`, `ellipticity`, `position_angle`, `apparent_v`, `sigma`, `feh`, each a full value record. Fill a sub-key ONLY where the input is null, or where a paper published after the input's source supersedes it. For the Milky Way and M31 the input is nearly empty, so this is where their data goes. Proper motions in mas/yr, `pmra` being μα cos δ; `sigma` the stellar velocity dispersion in km/s; `feh` the mean [Fe/H] |
| `notes` | Anything a reader of the table must know, one or two sentences: a disagreement between papers, a doubt about the object, a value that depends on a model |

Every key except `notes` and `better` is an object, or null:

```json
"halo_mass_msun": {"value": 1.38e11, "source": "Erkal et al. 2019, MNRAS 487, 2685 (fit to the Orphan stream)", "url": "https://doi.org/10.1093/mnras/stz1371", "wikipedia": false}
```

## The Milky Way

Its record has no distance. Give `distance_check` as null, and under `better` nothing; put its
facts in the ordinary keys (`type`, `stellar_mass_msun`, `halo_mass_msun`, `sfr_msun_yr`,
`black_hole_mass_msun`, `globular_clusters`, `diameter_kly`, `rotation_kms`, `age_gyr`,
`hi_mass_msun`) and add these, same record shape: `sun_distance_from_centre_kpc`,
`absolute_magnitude_v`, `disc_scale_length_kpc`.

## Rules

1. **Never guess.** A value you could not source is `null`. A null is a good answer; an
   invented number is the one thing that makes the batch worthless. Most ultra-faint dwarfs
   will have many nulls: no orbit, no halo mass, no gas detection. That is expected.
2. **Cite the paper the number is printed in**, with author, year, journal, volume, page, and a
   DOI or ADS link. Prefer a dedicated study of the galaxy over a compilation, and a recent one
   over an old one. A compilation (McConnachie 2012, Simon 2019, Battaglia et al. 2022, Pace et
   al. 2022, Putman et al. 2021, Weisz et al. 2014, Savino et al. 2022 and 2025) is a fine source
   when the number is in its table: cite the compilation and the table.
3. **Wikipedia may point you to the paper, but read the number from the paper.** Only if you
   cannot reach the paper may you take the number from Wikipedia; then set `"wikipedia": true`,
   put the Wikipedia article URL in `url`, and put the citation Wikipedia gives in `source`.
   The owner marks these cells differently, so this flag must be honest.
4. **Do not compute values yourself**, except unit conversions (distance modulus to kpc,
   pc to kpc, log M to M, Myr to Gyr). If you converted, say so in `source` ("m-M = 19.4").
5. Values as published, not rounded further. One value per key: where papers disagree, take the
   best-founded recent one and name the other in `notes`.
6. Web requests carry no names or project details: search for the galaxy and the quantity only.
7. Do not write anywhere except your output file. Do not touch the workbook, git, or other files.

## Output

A JSON list, one object per galaxy, in input order, each starting
`{"key": "<the input's key>", "name": "<the input's name>", ...}` and carrying every key in the
table above (null where you found nothing).

Finish by replying with: how many galaxies are complete, how many values are null (by key), how
many are flagged `wikipedia: true`, every galaxy whose `distance_check` differs from the input's
`distance_kpc` by more than the input's error, and any galaxy where sources disagree badly.
