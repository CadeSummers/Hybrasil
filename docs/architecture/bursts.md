# Nearest Bursts

The view of three workbook tabs, **100 Nearest FRBs**, **100 Nearest GRBs** and **Magnetar
Giant Flares**: where fast radio bursts and gamma-ray bursts come from, seen from the Sun. It
is the only entry of the **Bursts** System Type, and the Nearest Galaxies view borrows its
nearest rows.

| Where | What |
|---|---|
| `data/bursts/` | the research, `build.py` (made the tabs), `revise.py` (rewrites them), `validation.md` |
| `hybrasil/data/bursts_loader.py`, `models/burst.py` | the tabs as `Burst` rows |
| `hybrasil/viz/bursts.py` | the figure, the info panels, the Galaxies overlay |
| `hybrasil/views.py` | `LISTED_VIEWS["nearest-bursts"]`, kind `"bursts"` |
| `tests/test_bursts_view.py`, `tests/test_browser.py` ("Nearest Bursts") | what is pinned |

Read `galaxies.md` first: this view is built the same way and this file says what differs.

## The data

- **The lists are the owner's sheet** (`data/Burst_distance_rankings.xlsx`, not committed),
  checked against the catalogues it names. `data/bursts/validation.md` says what passed,
  what changed (two FRB pairs merged, two FRBs added, six GRBs ruled in and six dropped) and
  what is open.
- **A GRB the sheet lacks enters by a ruling** (`research/grb_rulings.json`): an arcsecond
  afterglow position and a redshift of the galaxy or cluster there, and then only as tentative.
- **An FRB source carries its discovery burst** (`research/frb_measures.json`): the telescope,
  fluence, width and frequency of the first burst found. Other bursts of a repeater differ.
- **They are the nearest with a known distance**, not the nearest there are. Most bursts have
  no distance, and both lists follow where telescopes look: the FRBs crowd toward declination
  +70. The view's title says so.
- **A `Burst` is always in Mly.** The FRB and GRB tabs are in Mly; the flares tab is in kly and
  the loader converts (`TABS`).
- **Every distance names what it rests on.** A GRB's `Redshift source` is the circular or paper
  that measured the redshift (`research/grb_redshift_sources.json` for the fifty the owner's sheet
  gave without one) and says "Not secure" where the galaxy's link to the burst is in doubt. An
  FRB's `Distance source` is the paper its redshift is from, or the paper that gives its host's
  distance (`research/frb_distance_sources.json`). GRB 170817A alone among the GRBs has a measured
  distance and no `Redshift z`.
- **Every row has a `Links` cell**: one `label: address` per line, read by
  `bursts_loader.parse_links()` into `Burst.links` and drawn as the info panel's Sources list.
  Only an `http(s)` address is taken, since the viewer makes it a link. `data/bursts/links.py`
  builds them from the row's own source cells and never guesses one: a circular and an arXiv paper
  are addressed by their number, and a journal paper's DOI is taken from Crossref only on an exact
  journal, volume and page match. It fetches every address; one that does not answer is left off.
  Rebuild order: `research.py`, `links.py`, `research.py`, then `revise.py write`.
- **A distance from a redshift is comoving**: where the source is now. The light-travel time is
  beside it. Both use the sheet's cosmology (flat, H0 70, Omega_m 0.3), written once in
  `data/bursts/research.py`.
- **Magnetar giant flares are a kind of their own** (`kind == "flare"`), never GRBs.

## The scene

- **Units are Mly** (`meta.units = "Mly"`). The half-width is about 7,300, inside the camera's
  fixed depth range.
- **The Sun is the origin**, on galactic axes. No backdrop (`sky = None`) and no Play: a burst
  has no measured motion.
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

## A yardstick

**Andromeda's distance** (`ANDROMEDA_SET`): a sphere round the Sun at 2.532 Mly, the 100 Nearest
Galaxies tab's distance for M31, owned by the Sun's marker and off by default. It is to this view
what the reference orbits are to a star system. The farthest burst is some 2,500 times as far, so
it shows once the distances are compressed or the camera is at the Sun.

## Four switches that draw more than a burst is

A burst is a direction and a distance. Each of these draws something else, is off by default, and
says in its tooltip what it is not. Each trace is owned by its burst (`meta.owner`) and belongs to
its set (`meta.optional`), so a class switched off takes them with it.

- **Expansion arrows** (`EXPANSION_SET`, lines): how far the expansion of space carries the source
  in a billion years at today's rate, `H0 x D`, straight away from the Sun. Every arrow is 7.2%
  of its burst's distance. **It is not a measured motion**: no burst has one. No arrow nearer
  than `FLOW_MIN_MLY` (30 Mly), where a galaxy's own motion is as large as the expansion.
- **Gamma-ray burst jets** (`JETS_SET`, meshes): two cones meeting at the burst, along the line
  of sight, since a burst is seen because one jet points here. **Direction only**: the length
  (`JET_FRACTION` of the distance) and the width are the drawing's.
- **Host galaxies** (`HOSTS_SET`, meshes): a disc where the host is. **A stand-in**: the Milky
  Way's diameter, facing the Sun, because no host's size or tilt is on the tabs. The Milky Way,
  the Large Magellanic Cloud and Andromeda take their diameter from the 100 Nearest Galaxies tab
  (`HOST_DIAMETER_KLY`), and the Milky Way's disc is its own plane about its centre, drawn once.
- **Size by brightness** (`SIZE_SET`, the viewer's `altSize`): the fluence received here, on a
  logarithmic scale per kind (`brightness_size()`): gamma rays for a GRB, the discovery burst's
  radio fluence for an FRB source. **It measures the telescope and the distance as much as the
  burst.** A row with no fluence keeps its size; no flare has one on its tab.

The panel adds two computed rows: Receding at (`recession_kms()`) and a GRB's Energy if isotropic, as if sent
equally all ways (`energy_erg()`: `4 pi D_L^2 S / (1 + z)`, in the detector's band).

## What the map still leaves out

- A measured motion, a host's real outline, a jet's real size.
- Scattering and rotation measure of an FRB, and every burst of a repeater but its first.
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
- **A body's own mesh may belong to an optional set** (`band.optional`): `ownerShown()` draws it
  only while its owner is shown and its set is on. It has no legend row.
- **The list's caption says "view"** when every entry listed is one.

## Not done

See `TODO.md`, "Bursts": the recalled classes to re-read, the short-burst host papers, one scale
for the FRB fluences, real hosts, a sky-map projection.
