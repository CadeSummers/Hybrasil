# Nearest Bursts

The view of three workbook tabs, **100 Nearest FRBs**, **100 Nearest GRBs** and **Magnetar
Giant Flares**: where fast radio bursts and gamma-ray bursts come from, seen from the Sun. It
is the only entry of the **Bursts** System Type, and the Nearest Galaxies view borrows its
nearest rows.

| Where | What |
|---|---|
| `data/bursts/` | the research, the one writer of the tabs, and `validation.md` |
| `hybrasil/data/bursts_loader.py`, `models/burst.py` | the tabs as `Burst` rows |
| `hybrasil/viz/bursts.py` | the figure, the info panels, the Galaxies overlay |
| `hybrasil/views.py` | `LISTED_VIEWS["nearest-bursts"]`, kind `"bursts"` |
| `tests/test_bursts_view.py`, `tests/test_browser.py` ("Nearest Bursts") | what is pinned |

Read `galaxies.md` first: this view is built the same way and this file says what differs.

## The data

- **The lists are the owner's sheet** (`data/Burst_distance_rankings.xlsx`, not committed),
  checked against the catalogues it names. `data/bursts/validation.md` says what passed,
  what changed (two FRB pairs merged, two FRBs added) and what is open.
- **They are the nearest with a known distance**, not the nearest there are. Most bursts have
  no distance, and both lists follow where telescopes look: the FRBs crowd toward declination
  +70. The view's title says so.
- **A `Burst` is always in Mly.** The FRB and GRB tabs are in Mly; the flares tab is in kly and
  the loader converts (`TABS`).
- **A distance from a redshift is comoving**: where the source is now. The light-travel time is
  beside it. Both use the sheet's cosmology (flat, H0 70, Omega_m 0.3), written once in
  `data/bursts/research.py`.
- **Magnetar giant flares are a kind of their own** (`kind == "flare"`), never GRBs.

## The scene

- **Units are Mly** (`meta.units = "Mly"`). The half-width is about 7,300, inside the camera's
  fixed depth range.
- **The Sun is the origin**, on galactic axes. No backdrop (`sky = None`), no Play, no arrows:
  a burst has no measured motion.
- **One marker per burst** (`marker()`):
  - shape by kind: a disc for an FRB source, a diamond for a GRB, a square for a giant flare;
  - colour and legend group by class (`CLASS_GROUPS`);
  - a ring where the row is not `confirmed` (a doubtful host, redshift or origin);
  - a white edge on a GRB seen with its supernova or kilonova.
- **Direction aids**: the three galactic axes, a ring in the plane of the Milky Way and a sphere,
  both at 5,000 Mly.
- **Even more features**: Compress distances (`r0` 0.01 Mly, so the map is a logarithm all the
  way in to the Milky Way's magnetars; shells at 0.1, 10, 100 and 1,000 Mly) and Lines from the
  Sun (one line per burst, owned by it, so a class switched off takes its lines).

## What the map leaves out, on purpose

- Velocity arrows, host galaxy outlines, jets, marker size by brightness.
- Per-burst measures of an FRB (width, fluence, scattering, rotation measure): they vary from
  burst to burst of one source.
- Distances inferred from dispersion measure alone.

## The Nearest Galaxies overlay

`overlay_traces(bursts, limit_kly)` returns the bursts within the Galaxies view's range
(`galaxies.RANGE_KLY`, 2,600 kly) as markers in kly, each in the optional set `OVERLAY_SET`
(`"bursts"`), with panels in kly. Five rows qualify: FRB 200428, the three giant flares of
known magnetars, and GRB 070201 (a candidate flare in M31). `views._nearest_galaxies` loads
the bursts and hands them to `build_galaxies_figure`.

## Viewer: what this view added

All data-driven; the JavaScript holds no view id.

- **A fifth System Type**: `KIND_OPTIONS` / `KIND_NAMES`.
- **Marker shape** (`body.shape`, from Plotly's `marker.symbol`): `markerTexture()` draws a
  diamond or a square; anything else is the disc every body has been. The legend's swatch
  follows.
- **No Bands button for a scene that is not in AU.**
- **A hover distance under one unit** is written to two significant figures, not as "0.0".
- **The list's caption says "view"** when every entry listed is one.

## Not done

See `TODO.md`, "Bursts": the GRB list's membership, the recalled classes to re-read, the
discovering telescopes, a sky-map projection.
