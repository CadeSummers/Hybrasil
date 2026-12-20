# Hybrasil | Pulsars and magnetars

Research snapshot prepared 2026-12-05. This package extends the project's nearby black-hole, FRB and GRB catalogs and magnetic-field visualizations. It seeks to depict the locations, relative directions, distances, rotational behavior, magnetic environments and energy output of neutron stars relative to the Solar System. It is a research starting point, **not a complete validated census**.

## Contents and completion

| Dataset (CSV and JSON) | Rows | Interpretation |
|---|---:|---|
| `pulsars_catalogued_partial` | 57 | Distance-ordered subset of the first three pages of a secondary catalog. Not a verified nearest-100 ranking. Includes RRATs. |
| `pulsars_candidates` | 72 | 50 Fermi/eROSITA candidates published in 2024 and 22 FAST radio candidates listed in November 2026. Current status of the 2024 sample has not been cross-matched. Not ranked by distance. |
| `magnetars_confirmed` | 27 | 24 legacy catalog entries and three additional literature-classified sources. Two lack adopted distances. One very long modulation period is not treated as secure spin. |
| `magnetars_candidates` | 13 | Six historical candidates (including one disputed case) and seven proposed 2026 sources. Not necessarily distinct objects. |
| `magnetar_like_pulsars` | 2 | Confirmed rotation-powered pulsars with magnetar-like bursts; not additional confirmed magnetars. |
| `magnetar_flare_event_candidates` | 6 | Possible extragalactic giant flare events, not six separately identified stars. |

There are 40 confirmed/candidate magnetar source records, or 48 records including the two related pulsars and six events. **Do not report 48 unique magnetars.** The requested 30–31 confirmed and 100/100 pulsar targets could not be established. Full ATNF and electronic CDS exports were inaccessible in the research session; later secondary catalog pages could not be retrieved. No invented rows, distances, or measured spin parameters were added. The code to retrieve a full top-100 catalog is included but has not been executed against live ATNF. The secondary pulsar distances may be unreliable, especially small dispersion-based estimates; use the live catalog for production. The candidate sets are selected published samples, not complete surveys. No distance ranking is possible for candidates with unknown distances.

## Research design / depiction

- Use an Earth/Solar-System-centered equatorial or Galactic Cartesian frame in light-years. Show the Sun at the origin and axis orientation on the legend. Use the two frames consistently, not mixed. Approximate name-derived coordinates are only suitable for a preliminary overview.
- Use separate views or zoom ranges for nearby pulsars (hundreds to thousands of ly), Galactic magnetars (thousands to tens of thousands), and Magellanic Cloud magnetars (hundreds of thousands). A logarithmic radial view can aid legibility but must be identified as a distorted scale.
- Distinguish ordinary pulsars, millisecond pulsars, RRATs, high-field pulsars, magnetars, candidates and magnetar-like pulsars. Suggested colors: teal, blue, violet, amber, red/orange, gray hollow markers and an amber/red outline respectively. The category labels are not strict magnetic boundaries.
- Use source-level identifiers and aliases to prevent double counting. A magnetar may also be a radio pulsar; a flare is an event, not a new star. Candidate probabilities are survey-specific and not interchangeable.
- For an unknown distance, render only a sky-direction marker or ray; never place a candidate at the Solar System or an invented distance. Broad localization should appear as a region; no coordinates means no marker. Where distance is an assumed or uncertain estimate, label it and show the range if available. SGR 0501+4516's historical distance is particularly unreliable after its proposed association was rejected.
- On object selection, display period, period derivative, dipole proxy, spin-down power, characteristic age, dispersion measure, binary/companion properties, and source links where available. Do not present blank fields as zero. The live ATNF query requests timing errors and references, binary properties and proper motion.
- For local magnetosphere graphics, show a neutron star (illustrative radius 12 km unless measured), spin axis, magnetic axis, light cylinder and idealized dipole contours. Beams, wind and field geometry are schematic unless measured. The supplied `reference/user_magnetosphere.svg` is retained as a reference only; it is not a scaled model or a newly generated map.

## Usage

The CSV files are for spreadsheets/import; JSON records are ready for application ingestion. Each file has its own schema; missing keys and empty CSV cells mean missing information. `CALCULATIONS.md` defines units and equations. `SOURCES.md` explains provenance and known limitations.

Offline regeneration (standard library only):

```sh
python code/build_snapshot.py
```

Full live pulsar query (requires network or a local ATNF database):

```sh
python -m pip install -r code/requirements.txt
python code/fetch_catalogs.py --out live_catalogs --include-rrat --candidate-table
# or with a local ATNF database
python code/fetch_catalogs.py --db /path/to/psrcat.db --out live_catalogs --include-rrat
```

Omit `--include-rrat` for a more restrictive radio/gamma pulsar definition. The script conservatively filters out AXP and XINS catalog tags and provisional `_P` names, and ranks by ATNF's adopted distance. Catalog membership does not guarantee independent individual confirmation; cross-match names and classifications before using the result as a confirmed-only census. The optional CDS query exports the full counterpart tables for candidate selection, not an automatically validated set of 100 distinct candidates.
