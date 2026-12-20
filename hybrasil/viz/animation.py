# SPDX-FileCopyrightText: 2026 Cade Summers
# SPDX-License-Identifier: AGPL-3.0-or-later
"""Build an animated 3D Plotly figure for a star system."""

import math

import numpy as np
import plotly.graph_objects as go
from ..models.system import StarSystem
from ..mechanics.units import jd_to_date
from ..mechanics.time_series import compute_scene_extent
from . import themes
from .static_plot import (belt_scene_extent, system_view_normal,
                          _orbit_trace, _coil_trace, _body_trace, _axis_trace, axis_points, _belt_trace,
                          _galactic_center_traces, _solar_system_traces, sky_meta,
                          centre_body_label, parent_of, band_sources, zone_outline)


def kepler_meta(system: StarSystem, times_jd: np.ndarray) -> dict:
    """What the three.js viewer needs to place a body at any moment, not only at a frame.

    Between two frames the viewer used to slide each marker along the straight
    line joining them.  A planet that goes round several times in one frame step
    (Proxima d, 5.2 d, in Proxima's 19-day steps) then cut across the inside of
    its orbit.  With each body's elements the viewer solves Kepler's equation at
    the moment shown instead, so a marker never leaves its drawn orbit.

    Keyed by `body.label()`, the marker trace's name, which is how the viewer
    knows its bodies ('Proxima Centauri c (candidate)').  A parent is listed
    exactly when `system_time_series` adds its position: it is an earlier body
    with elements (a star at the origin adds nothing).
    """
    bodies: dict[str, dict] = {}
    label = {}
    for b in system.bodies:
        if b.elements is None:
            continue
        el = b.elements
        label[b.name] = b.label()
        bodies[b.label()] = {
            "el": [el.semi_major_axis, el.eccentricity, el.inclination,
                   el.longitude_of_ascending_node, el.argument_of_periapsis,
                   el.mean_anomaly_at_epoch, el.epoch, el.period],
            "parent": label.get(b.parent),
        }
    out = {"t0": float(times_jd[0]), "t1": float(times_jd[-1]), "n": int(len(times_jd)),
           "bodies": bodies}
    spans = time_spans(system, float(times_jd[-1] - times_jd[0]))
    if spans:
        out["spans"] = spans
        out["spansHeading"] = SPANS_HEADING
        auto = autoplay_span(system, spans)
        if auto:
            out["autoplay"] = auto
    return out


# The Play menu of the three.js viewer: how long one run of the animation
# covers.  The figure's own window stays the default; the others are one cycle
# of an orbit round a star (never a moon's round its planet), or a year.
SPAN_DEFAULT = "default"
YEAR_DAYS = 365.0
SPANS_HEADING = "Run time, by orbits around a star"


# How long one run of a span plays, in seconds.  The figure's own window and a
# span no longer than the shortest orbit play in PLAY_BASE_S, as every span did
# until 12 Dec 2026.  A longer one plays for longer, by the square root of how
# many of the shortest orbit it covers, so the inner bodies are not flung round
# a hundred times a second (Mercury, over Neptune's 165 years); never more than
# PLAY_MAX_S, since nobody watches for ten minutes.
PLAY_BASE_S = 6.0
PLAY_MAX_S = 90.0


# The span a star system opens on, playing by itself, in the three.js viewer
# (19 Dec 2026): one cycle of the quickest orbit round a star.  That is its
# shortest planet orbit, or its shortest star orbit where there is no planet or
# where a pair of stars is closer still (Castor: its one planet takes 54 years,
# its closest pair 0.8 days).  The first of these keys a system's spans hold.
AUTOPLAY_SPANS = ("shortest-star", "shortest")


def autoplay_span(system: StarSystem, spans: list[dict]) -> str | None:
    """The key of the span a system opens playing on, or None where it opens paused.

    A star system opens playing: one star or several, with planets or with none.
    The span is the one that plays in PLAY_BASE_S with every other orbit round a
    star slower than it, so nothing drawn round a star is flung round too fast
    to follow (a moon may still be: a moon never sets a span).

    The stars round Sgr A* (`at_galactic_center`) are listed under Stellar Motion
    and open paused, as every view does -- a view has no kepler meta to carry this.
    The viewer only reads the key (`kepler.autoplay`); which span it is, and
    which systems have one, is decided here.
    """
    if system.at_galactic_center:
        return None
    keys = {s["key"] for s in spans}
    return next((k for k in AUTOPLAY_SPANS if k in keys), None)


def play_seconds(days: float, shortest_days: float) -> float:
    """The seconds one run over `days` plays for, where the quickest orbit drawn takes `shortest_days`."""
    if shortest_days <= 0 or days <= shortest_days:
        return PLAY_BASE_S
    return min(PLAY_MAX_S, PLAY_BASE_S * math.sqrt(days / shortest_days))


def play_text(seconds: float) -> str:
    """A run time as the menu words it: "plays in 21 s", "plays in 1 min 30 s"."""
    s = int(round(seconds))
    if s < 60:
        return f"plays in {s} s"
    return f"plays in {s // 60} min {s % 60} s" if s % 60 else f"plays in {s // 60} min"


def span_text(days: float) -> str:
    """A duration as the menu words it: days below two years, years above."""
    if days < 2 * 365.25:
        return f"{days:.2f} d" if days < 10 else f"{days:.1f} d" if days < 100 else f"{days:,.0f} d"
    years = days / 365.25
    return f"{years:.1f} yr" if years < 100 else f"{years:,.0f} yr"


def time_spans(system: StarSystem, default_days: float) -> list[dict]:
    """The time spans Play can run over, as [{key, label, days, body?}]; none where nothing orbits.

    Each plays in the same wall-clock time, so a longer span is a faster system.
    A planet here is anything in orbit round a star or a barycentre that is not
    itself one (a brown dwarf is a planet); a moon never counts.  The longest
    star orbit is offered beside the longest planet's when it is the longer,
    and the shortest star orbit beside the shortest planet's when it is the
    shorter (Castor's close pairs).  A system with no planet is set by its
    stars alone.  A hypothetical body sets a span only where no confirmed one
    can: Planet Nine does not make the Solar System's longest orbit.
    """
    by_name = {b.name: b for b in system.bodies}
    starlike = ("star", "barycentre")
    planets, stars = [], []
    for b in system.bodies:
        if b.elements is None or not b.elements.period or b.elements.period <= 0 or not b.draw_orbit:
            continue
        parent = by_name.get(b.parent)
        if b.body_type in starlike:
            stars.append(b)
        elif b.body_type != "moon" and (parent is None or parent.body_type in starlike):
            planets.append(b)
    if not planets and not stars:
        return []
    confirmed = lambda bodies: [b for b in bodies if b.status == "confirmed"] or bodies   # noqa: E731
    planets, stars = confirmed(planets), confirmed(stars)

    def row(key, word, body):
        return {"key": key, "days": float(body.elements.period), "body": body.label(),
                "label": f"{word}: {body.label()} ({span_text(body.elements.period)})"}

    period = lambda b: b.elements.period                                     # noqa: E731
    kind = "planet" if planets else "star"
    pool = planets or stars
    first, last = min(pool, key=period), max(pool, key=period)
    spans = [{"key": SPAN_DEFAULT, "days": float(default_days),
              "label": f"Default: {span_text(default_days)} (as drawn)"}]
    if planets and stars:
        near = min(stars, key=period)
        if period(near) < period(first):
            spans.append(row("shortest-star", "Shortest star orbit", near))
    if first is last:
        spans.append(row("shortest", f"The {kind}'s orbit", first))
    else:
        spans.append(row("shortest", f"Shortest {kind} orbit", first))
    spans.append({"key": "year", "days": YEAR_DAYS, "label": f"One Earth year ({YEAR_DAYS:.0f} d)"})
    if first is not last:
        spans.append(row("longest", f"Longest {kind} orbit", last))
    if planets and stars:
        far = max(stars, key=period)
        if period(far) > period(last):
            spans.append(row("longest-star", "Longest star orbit", far))
    # A moon sets no span and slows none down either: the quickest orbit round a star does.
    quickest = min(period(b) for b in planets + stars)
    for s in spans[1:]:
        s["seconds"] = round(play_seconds(s["days"], quickest), 1)
        s["plays"] = play_text(s["seconds"])
    return spans


def _date_label(jd: float) -> str:
    try:
        y, m, d = jd_to_date(jd)
        return f"{y:04d}-{m:02d}-{d:02d}"
    except Exception:
        return f"JD {jd:.1f}"


def build_animated_figure(
    system: StarSystem,
    time_series: dict[str, tuple[np.ndarray, np.ndarray, np.ndarray]],
    orbit_paths: dict[str, tuple[np.ndarray, np.ndarray, np.ndarray]],
    times_jd: np.ndarray,
    title: str | None = None,
    frame_duration_ms: int = 50,
    coil_paths: dict[str, tuple[np.ndarray, np.ndarray, np.ndarray]] | None = None,
) -> go.Figure:
    """Build an animated Plotly 3D figure.

    Architecture:
      - Traces 0..N_orbit-1                          : static orbit lines (never updated)
      - Traces N_orbit..N_orbit+N_bodies-1            : body markers     (updated each frame)
      - Traces N_orbit+N_bodies..+N_bodies+N_axes-1   : rotation axes    (updated each frame)
      - Everything after                              : static coils, belts, reference vectors

    Frames only touch marker + axis traces by index; orbit lines never flicker.
    Coil traces are appended after the dynamic block so adding one cannot shift
    a marker index.
    """
    coil_paths = coil_paths or {}
    # Separate bodies with orbits from stars
    bodies_with_orbits = [b for b in system.bodies if b.elements is not None
                          and b.name in orbit_paths]
    bodies_with_poles  = [b for b in system.bodies if b.pole is not None]
    all_bodies = system.bodies
    n_orbit_traces = len(bodies_with_orbits)

    # --- Build initial traces ---
    traces: list = []

    # 1. Static orbit lines
    for body in bodies_with_orbits:
        if body.name in orbit_paths:
            xs, ys, zs = orbit_paths[body.name]
            traces.append(_orbit_trace(body, xs, ys, zs, parent_of(system, body)))

    # 2. Initial body positions (frame 0)
    marker_trace_indices = list(range(n_orbit_traces, n_orbit_traces + len(all_bodies)))
    for body in all_bodies:
        xs, ys, zs = time_series[body.name]
        traces.append(_body_trace(body, float(xs[0]), float(ys[0]), float(zs[0])))

    # 3. Initial rotation-axis lines (frame 0)
    axis_start = n_orbit_traces + len(all_bodies)
    axis_trace_indices = list(range(axis_start, axis_start + len(bodies_with_poles)))
    for body in bodies_with_poles:
        xs, ys, zs = time_series[body.name]
        traces.append(_axis_trace(body, float(xs[0]), float(ys[0]), float(zs[0])))

    dynamic_indices = marker_trace_indices + axis_trace_indices

    # 4. Coil trajectories — static, never updated by frames
    coil_span_days = float(times_jd[-1] - times_jd[0]) if len(times_jd) > 1 else 0.0
    for body in system.bodies:
        if body.name in coil_paths:
            xs, ys, zs = coil_paths[body.name]
            traces.append(_coil_trace(body, xs, ys, zs, coil_span_days))

    # Positions at t=0, for anything static that has to sit on a body.
    positions_t0 = {
        name: (float(xs[0]), float(ys[0]), float(zs[0]))
        for name, (xs, ys, zs) in time_series.items()
    }

    # 5. Belt zones — static, never updated by frames.
    # A band rings its own star, and a star that is itself in orbit moves; the
    # band is built where that star is at t_start, the way a moon's ellipse is.
    # Where a companion's light reaches, the ring is the combined-flux outline
    # at t_start; the three.js viewer re-solves it as the stars move.
    sources, source_index = band_sources(system, positions_t0)
    for zone in system.belt_zones:
        traces.append(_belt_trace(
            zone, centre=positions_t0.get(zone.centre_body, (0.0, 0.0, 0.0)),
            body=centre_body_label(system, zone),
            outline=zone_outline(zone, sources, source_index)))

    # 6. Galactic-center reference vector — static, never updated by frames.
    # Use t=0 star positions for the barycenter (stars are fixed or nearly so).
    x_half, y_half, z_half = compute_scene_extent(
        {**orbit_paths, **coil_paths}, min_extent_au=belt_scene_extent(system))
    traces.extend(_galactic_center_traces(system, positions_t0, x_half))
    traces.extend(_solar_system_traces(system, positions_t0, x_half))

    # --- Build animation frames ---
    n_frames = len(times_jd)
    frames = []
    for fi in range(n_frames):
        frame_data = []

        # Marker updates
        for body in all_bodies:
            xs, ys, zs = time_series[body.name]
            marker = themes.body_marker_style(body.body_type, body.color, body.status)
            frame_data.append(go.Scatter3d(
                x=[float(xs[fi])],
                y=[float(ys[fi])],
                z=[float(zs[fi])],
                marker=marker,
            ))

        # Axis line updates — move endpoints with the body each frame
        for body in bodies_with_poles:
            xs, ys, zs = time_series[body.name]
            bx, by, bz = float(xs[fi]), float(ys[fi]), float(zs[fi])
            axs, ays, azs = axis_points(body, bx, by, bz)
            frame_data.append(go.Scatter3d(x=axs, y=ays, z=azs))

        frames.append(go.Frame(
            data=frame_data,
            traces=dynamic_indices,
            name=str(fi),
            layout=go.Layout(
                title_text=f"{system.name} — {_date_label(times_jd[fi])}"
            ),
        ))

    # --- Slider steps ---
    slider_steps = []
    # Show ~20 labels max to keep slider readable
    label_every = max(1, n_frames // 20)
    for fi in range(n_frames):
        label = _date_label(times_jd[fi]) if fi % label_every == 0 else ""
        slider_steps.append(dict(
            args=[[str(fi)], dict(
                frame=dict(duration=frame_duration_ms, redraw=True),
                mode="immediate",
                transition=dict(duration=0),
            )],
            label=label,
            method="animate",
        ))

    sliders = [dict(
        active=0,
        steps=slider_steps,
        x=0.0,
        xanchor="left",
        y=0.0,
        yanchor="top",
        pad=dict(b=10, t=10),
        len=1.0,
        currentvalue=dict(
            prefix="Date: ",
            visible=True,
            xanchor="center",
            font=dict(color=themes.FONT_COLOR, size=12),
        ),
        tickcolor=themes.FONT_COLOR,
        font=dict(color=themes.FONT_COLOR, size=9),
        bgcolor="#111130",
        bordercolor="#333366",
    )]

    # --- Play / Pause buttons ---
    updatemenus = [dict(
        type="buttons",
        showactive=False,
        y=0,
        x=0,
        xanchor="right",
        yanchor="top",
        pad=dict(t=10, r=10),
        buttons=[
            dict(
                label="▶ Play",
                method="animate",
                args=[None, dict(
                    frame=dict(duration=frame_duration_ms, redraw=True),
                    fromcurrent=True,
                    transition=dict(duration=0),
                )],
            ),
            dict(
                label="⏸ Pause",
                method="animate",
                args=[[None], dict(
                    frame=dict(duration=0, redraw=False),
                    mode="immediate",
                    transition=dict(duration=0),
                )],
            ),
        ],
        bgcolor="#111130",
        bordercolor="#333366",
        font=dict(color=themes.FONT_COLOR),
    )]

    # The figure opens paused on frame 0, so the initial title carries that
    # frame's date — same shape the frames use, rather than a bare system name
    # that only grows a date once the user presses Play.
    layout_title = title or system.name
    if len(times_jd):
        layout_title = f"{layout_title} — {_date_label(times_jd[0])}"
    fig = go.Figure(
        data=traces,
        layout=go.Layout(
            title=dict(text=layout_title, font=dict(color=themes.FONT_COLOR, size=16)),
            scene=themes.make_scene_style(x_half, y_half, z_half,
                                          system_view_normal(system)),
            updatemenus=updatemenus,
            sliders=sliders,
            meta={**sky_meta(system),
                  **({"kepler": kepler_meta(system, times_jd)} if len(times_jd) else {})},
            **themes.LAYOUT_DEFAULTS,
        ),
        frames=frames,
    )
    return fig
