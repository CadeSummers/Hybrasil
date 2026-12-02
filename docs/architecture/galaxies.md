# Nearest Galaxies

The view of the workbook's **100 Nearest Galaxies** tab: every row as a galaxy in the Local
Group, where it is, how big it is and where it is going. It is the first thing the viewer draws
that is not a star or a star system, and the only entry of the **Galaxies** System Type.

| Where | What |
|---|---|
| `hybrasil/data/galaxies_loader.py`, `models/galaxy.py` | the tab as `Galaxy` rows (data layer; `catalog.md` rule 11) |
| `hybrasil/viz/galaxies.py` | the figure and the info panels |
| `hybrasil/views.py` | `LISTED_VIEWS["nearest-galaxies"]`, kind `"galaxies"` |
| `hybrasil/viz/three_viewer.py` / `.js` | what the scene carries and how the viewer draws it |
| `tests/test_galaxies_view.py`, `tests/test_browser.py` ("Nearest Galaxies") | what is pinned |

Read `star-motion.md` first: this view reuses that machinery (a listed view, grouped legend
rows, owned lines, motion frames, optional sets, compressed distances) and this file only says
what is different.

## The scene

- **Units are kly** (`layout.meta.units = "kly"`), thousands of light years, the tab's own unit.
  The camera's depth range is fixed at 1e-8..1e6 scene units for every scene
  (`three-renderer.md`, rule 1); the tab reaches 2.5 million ly, so a scene in plain light years
  would open with the camera beyond the far plane. In kly the half-width is 2,600 (`RANGE_KLY`, the owner's figure; M31, the farthest row, is at 2,532).
- **The Sun is the origin**, on galactic axes, exactly as the tab's X, Y, Z columns are. A small
  green Solar System marker sits there and opens the Solar System.
- **The Milky Way is drawn at its centre**, not at the Sun. The tab gives it distance 0 (the Sun
  is inside it); `position_kly()` puts its marker at `distance_gc_kly` along +x.
- **No Milky Way backdrop** (`meta.sky = None`): the panorama is the Milky Way seen from inside.
  The viewer hides its Sky button for a scene with no sky.
- **No Play.** An arrow is a straight line; a satellite's path over the same time is an orbit.
  The scene declares no `drift`, so the viewer shows no Play button or slider.

## One galaxy

- **Marker**: sized by absolute magnitude (`marker_size`), coloured by parent group. A row whose
  confidence is not `confirmed` (candidate or disputed) is a ring, never smaller than
  `RING_SIZE`: a smaller ring closes up into a dot.
- **Outline** (`outline_axes`, `outline_mesh`): a translucent mesh at the galaxy's true size,
  semi-major axis half the tab's Diameter. Too small to see until a double-click frames it
  (`zoom_half` is 2.5 radii).
  - a row with an inclination and a position angle is a **disc**: a circle tilted by the
    inclination about the position-angle axis. The tab holds no near side, so the edge a quarter
    turn anticlockwise on the sky from the position angle is drawn nearer. That is right for
    M31 (its north-west edge is the near one) and unchecked for the others; the panel says so.
  - the Milky Way is a disc in z = 0 about its centre;
  - any other row with an ellipticity and a position angle is an **ellipse** flat on the plane
    of the sky as seen from the Sun; a row missing either is a **circle**.
  - Position angles are from north through east; `sky_axes()` builds north and east at a
    direction from the north celestial pole's galactic coordinates (`NORTH_POLE_LB`).
- **Arrow**: 100 Myr of travel (`KLY_PER_KMS`), blue if the galaxy is approaching and red if
  receding in the frame shown.
  - With a proper motion: the whole galactocentric velocity (`velocity_gc_kms`), legend group
    "Space velocity". Dashed where the proper motion's uncertainty is over half its size
    (`weak_motion`).
  - With a radial velocity only: the line-of-sight part, thinner, legend group "Radial velocity
    only".
  - **Two frames** (the Velocity Frame button): the Milky Way's rest frame, which is what the
    tab's velocity columns are in, and the Sun's, which subtracts `SUN_GC_KMS`. That constant is
    the solar motion the tab's velocities were computed with (`data/nearest_galaxies/research.py`,
    `FRAME_NOTE`); a test checks that the solar-frame velocity gives back every row's measured
    radial velocity. Change one, change the other.

## Even more features

Five optional sets, all off to begin with.

- **Group by galaxy type** (`alt_group`): the legend and the colours switch from parent to
  type. See "Viewer" below.
- **Compress distances** (`compress`, `r0` 50 kly): as Brightest Stars, with shells at 100 and
  1,000 kly.
- **Milky Way satellite plane (VPOS)** and **M31 satellite plane**: rings and diameters in the
  published plane through the host (`PLANES`). The normals are Pawlowski, Kroupa & Jerjen 2013
  (the VPOS-3 fit, and the 19-galaxy Great Plane of Andromeda fit); the radii are the
  structures' reach. They are constants in the code with their citations, not workbook values.
- **Bursts and magnetar flares** (`bursts.OVERLAY_SET`): the fast radio burst sources and magnetar
  giant flares within `RANGE_KLY`, five of them, drawn as the Bursts view draws them
  (`viz/bursts.py`, `overlay_traces()`; `bursts.md`). Absent when the workbook has no burst tabs.

## Viewer: what this view added

All of it is data-driven; the JavaScript holds no view id.

- **A fourth System Type**: `KIND_OPTIONS` / `KIND_NAMES`. `views.system_kind()` returns a listed
  view's own `kind` field, else `"motion"`.
- **Any unit but AU reads "N <units> from the Sun"** in the hover tooltip.
- **Alternate grouping** (`scene.altGroup = {set, heading}`, bodies' `altGroup` / `altColor`):
  `bodyLook()` is the one place that says which group and colour a body has now; the legend,
  the markers (`recolour()`) and owned meshes all read it. Switching shows every body again,
  since the rows that hid them are gone.
- **A mesh with an owner** (`meta.owner` on a `Mesh3d` that is not a solvent band): hidden with
  its owner (`ownerShown`, `applyBand`), coloured with it, and mapped vertex by vertex through
  the distance compression from the points it was built with (`applyCompress`). All of them
  share one legend row, under the scene's `bandHeading`. **A solvent band never has an owner**:
  `figure_to_scene` drops the field for one, and every branch tests it, so the band rule in
  `CLAUDE.md` is untouched. `test_app_a_star_system_after_the_galaxies_still_draws_flat_bands`
  pins that.
- **Compression without Play**: `placeStill()` places the bodies of a scene that declares
  `compress` and no `drift`.
- **A line of an optional set** carries `meta.optional` through `figure_to_scene` (the planes).

## Not done

- Which edge of a tilted disc is nearer, and the line of nodes where it differs from the
  photometric position angle (the LMC), are not on the tab.
- M33 and the far M31 satellites are beyond the tab, so their satellites' parent is not drawn.
- Membership of the two planes is not marked on the galaxies; the tab's Association column
  names it and the panel shows it beside Parent.
