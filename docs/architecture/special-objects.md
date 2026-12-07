# Special objects

Spacecraft, the three interstellar visitors, the Solar System's boundaries, the Wow! signal,
humanity's messages and a few single messengers. Each is a row of the workbook's **Special
Objects** tab; 25 of them have a sampled path on **Special Object Trajectories**
(`data/special_objects/`, where the research and the one writer live). They are not a model and
not a view: a view draws the rows whose `Views` cell names it, behind one switch per kind in
**Even more features**, all off by default. Three.js only.

| File | What it does |
|---|---|
| `data/special_objects_loader.py` | The two tabs as `models.SpecialObject` rows, live sheet else snapshot, read once a process |
| `viz/special_objects.py` | `attach()` puts a view's objects on `layout.meta`; `scene_parts()` hands them to `figure_to_scene` |
| `figures.build_figure`, `views.build_view` | The two callers: every star system, every view |
| `viz/three_viewer.js` | `trackAt()`, a span's `start`, and the legend listing an optional body only while its set is on |

## Rules

1. **Never a Plotly trace.** Like the photosynthesis rings they ride on `layout.meta`, so no
   trace index moves (CLAUDE.md's band rule is why). `figure_to_scene` appends their bodies
   *before* it reads the frames, so each has a slot in every frame.
2. **Every object is a body, and every line has that body as its owner.** A line with no owner
   is not switched by an optional set (`refreshOwnedLines`). The body is what is clicked, searched
   and listed in the legend; hiding it hides its lines.
3. **A name already drawn is not drawn twice.** `attach()` skips an object whose name a trace
   already has.
4. **Info travels with the scene.** `scene.info` holds the entries (`infoFor` reads it first); a
   view's own table is merged over it in `openSystem`, not put in its place.
5. **The set keys are shared across views** (`special-craft`, `special-signals`, ...), so a switch
   left on in one view is on in the next. That is meant.

## What a row becomes

| Scene | Row | Drawn as |
|---|---|---|
| Solar System (AU, ecliptic J2000, the trajectories' own frame) | has a trajectory | its path, solid to the figure's moment and dashed after; a marker with a `track` the viewer moves along it |
| | has elements (comets, Sedna) | its ellipse, and a marker added to `kepler.bodies` so Kepler's equation moves it |
| | has a radius | three circles, a hollow marker on the one in the ecliptic |
| | a direction | a stub 1.1 half-widths long: no distance fits an AU scene |
| Alpha Centauri, Proxima Centauri | BLC1 | a ray from Proxima along `solar_system_direction` |
| ly, kly, Mly views (galactic axes) | leaving craft, visitors | a ray along the departure asymptote, as long as `v_inf` goes by the nearest stellar encounter (else 100,000 yr); visitors get their arrival ray too, dashed |
| | a distance | a point, with its line of sight |
| | only bounds (the Wow! signal) | two hollow markers named `..., minimum` and `..., maximum` and the line between: the owner's ruling, 6 Dec 2026 |
| | no distance | a stub, hollow |

Hollow means what it means elsewhere: not established (a bound, a retracted signal, a region).

## Motion

A track is linear between samples, which is what the tab was thinned for (0.5% of heliocentric
distance), and is held at either end: a craft that has ended stays where it ended.
`special_objects.track_at` and `trackAt()` in the viewer are the same few lines.

Play's spans all start at the figure's moment, so the Solar System gains two that do not
(`SPANS`): **Space age, 1962 to 2035** and **Interstellar visitors, 2017 to 2032**. A span with a
`start` replaces `kepler.t0` for as long as it is chosen; the planets are placed by Kepler's
equation at the same moment, which is how Voyager 1 is seen to meet Saturn on 12 Nov 1980.

## Known limits

- A craft in orbit round a planet (Juno, Galileo, Cassini) has a heliocentric path that zigzags
  about the planet's orbit: the thinning tolerance is wider than the craft's orbit.
- With every set on, the labels near the Sun overlap. Switch a body off in the legend.
- Nothing moves in the distance views; the leaving craft are drawn where they will be.
- Flybys are in the info panel, not marked along the path.
