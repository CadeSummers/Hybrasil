# SPDX-FileCopyrightText: 2026 Cade Summers
# SPDX-License-Identifier: AGPL-3.0-or-later
"""The special objects as the viewer draws them (`viz/special_objects.py`).

They ride on the layout meta, so no Plotly trace is added and no trace index moves; every one is
a body of an optional set that is off by default, owning its lines.
"""
import math

import pytest

from hybrasil.data.builtin_systems import DEFAULT_CHOICE, get_builtin_system
from hybrasil.data.special_objects_loader import load_special_objects
from hybrasil.figures import build_figure
from hybrasil.viz import special_objects as so
from hybrasil.viz.three_viewer import figure_to_scene
from hybrasil.views import build_view

T0 = 2461381.5          # 6 Dec 2026


@pytest.fixture(scope="module")
def objects():
    return load_special_objects()


@pytest.fixture(scope="module")
def solar():
    fig = build_figure(get_builtin_system("solar", DEFAULT_CHOICE), T0, T0 + 365.25, frames=12)
    return fig, figure_to_scene(fig)


def special(scene):
    return [b for b in scene["bodies"] if str(b.get("optional", "")).startswith("special-")]


def test_the_loader_reads_both_tabs(objects):
    assert len(objects) == 45
    assert sum(1 for o in objects if o.track) == 25
    voyager = next(o for o in objects if o.name == "Voyager 1")
    assert voyager.views == ("Solar System", "Nearby Stellar Motion")
    assert [s[0] for s in voyager.track] == sorted(s[0] for s in voyager.track)
    assert next(o for o in objects if o.name == "Mariner 10").views == ()


def test_no_trace_is_added_and_every_set_is_off(solar):
    fig, scene = solar
    names = {t.name for t in fig.data}
    assert not names & {"Voyager 1", "Heliopause", "Sedna"}
    sets = {o["key"]: o for o in scene["optionalSets"] if o["key"].startswith("special-")}
    assert set(sets) == {"special-craft", "special-interstellar", "special-frontier", "special-signals",
                         "special-messengers"}
    assert all(o["default"] is False and o["menu"] == "features" for o in sets.values())
    assert sets["special-craft"]["count"] == 22 and sets["special-interstellar"]["count"] == 3


def test_every_special_body_has_a_frame_slot_info_and_its_lines(solar):
    _, scene = solar
    assert all(len(p) == 3 * len(scene["bodies"]) for p in scene["frames"]["positions"])
    names = {b["name"] for b in special(scene)}
    assert names <= set(scene["info"])
    owners = {line["owner"] for line in scene["lines"] if str(line.get("optional", "")).startswith("special-")}
    assert owners == names
    assert all(scene["info"][n]["rows"] and scene["info"][n]["sources"] for n in names)


def test_voyager_is_where_the_workbook_says(solar, objects):
    _, scene = solar
    body = next(b for b in special(scene) if b["name"] == "Voyager 1")
    row = next(o for o in objects if o.name == "Voyager 1")
    assert math.hypot(*body["pos"]) == pytest.approx(row.n("now_au"), rel=5e-3)
    assert len(body["track"]["jd"]) * 3 == len(body["track"]["pos"]) == 3 * len(row.track)
    # Solid to the figure's moment, dashed after: the two pieces meet at the marker.
    past, ahead = (next(line for line in scene["lines"] if line["name"] == n)
                   for n in ("Voyager 1 path", "Voyager 1 path ahead"))
    assert past["pts"][-3:] == ahead["pts"][:3] == body["pos"]
    assert ahead["dash"] == "dash" and past["dash"] == "solid"


def test_a_track_is_held_at_its_ends_and_linear_between():
    track = [(0.0, 0.0, 0.0, 0.0, ""), (10.0, 10.0, 0.0, 0.0, ""), (20.0, 10.0, 20.0, 0.0, "")]
    assert so.track_at(track, -5) == (0.0, 0.0, 0.0)
    assert so.track_at(track, 5) == (5.0, 0.0, 0.0)
    assert so.track_at(track, 15) == (10.0, 10.0, 0.0)
    assert so.track_at(track, 99) == (10.0, 20.0, 0.0)


def test_an_orbit_body_moves_by_keplers_equation_and_starts_on_its_orbit(solar, objects):
    _, scene = solar
    halley = next(o for o in objects if o.name == "1P/Halley")
    el = scene["kepler"]["bodies"]["1P/Halley"]["el"]
    assert el[5] == 0.0 and el[6] == halley.n("tp")
    at_perihelion = so.orbit_at(el, el[6])
    assert math.sqrt(sum(c * c for c in at_perihelion)) == pytest.approx(halley.n("q"), rel=1e-6)
    body = next(b for b in special(scene) if b["name"] == "1P/Halley")
    assert 30 < math.hypot(*body["pos"]) < 35.4          # near aphelion in 2026


def test_the_solar_system_gains_spans_that_start_in_the_past(solar):
    _, scene = solar
    spans = {s["key"]: s for s in scene["kepler"]["spans"]}
    assert spans["space-age"]["start"] < 2443392 < spans["space-age"]["start"] + spans["space-age"]["days"]
    assert "start" not in spans["default"]


def test_a_system_no_row_names_is_untouched():
    fig = build_figure(get_builtin_system("trappist-1", DEFAULT_CHOICE), T0, T0 + 30, frames=6)
    scene = figure_to_scene(fig)
    assert not special(scene) and scene["info"] is None
    assert "special_objects" not in fig.layout.meta
    assert not any("start" in s for s in scene["kepler"]["spans"])


def test_the_wow_signal_is_drawn_from_minimum_to_maximum_in_a_distance_view(objects):
    fig, info = build_view("nearest-pulsars")
    scene = figure_to_scene(fig)
    by_name = {b["name"]: b for b in special(scene)}
    for horn in ("positive", "negative"):
        row = next(o for o in objects if o.name == f"Wow! signal ({horn} horn)")
        near, far = (by_name[f"{row.name}, {end}"] for end in ("minimum", "maximum"))
        # kly scene: the owner's ruling, both ends labelled and hollow.
        assert math.sqrt(sum(c * c for c in near["pos"])) == pytest.approx(row.n("dmin_ly") / 1000)
        assert math.sqrt(sum(c * c for c in far["pos"])) == pytest.approx(row.n("dmax_ly") / 1000)
        assert near["fill"] is None and far["fill"] is None and near["label"] and far["label"]
        span = next(line for line in scene["lines"] if line["name"] == f"{row.name}, minimum distance range")
        assert span["pts"][:3] == near["pos"] and span["pts"][3:] == far["pos"]
        assert f"{row.name}, minimum" in info and f"{row.name}, maximum" in info


def test_blc1_points_from_proxima_toward_the_sun():
    system = get_builtin_system("proxima-centauri", DEFAULT_CHOICE)
    scene = figure_to_scene(build_figure(system, T0, T0 + 30, frames=6))
    blc1 = next(b for b in special(scene) if b["name"] == "BLC1")
    unit = [c / math.sqrt(sum(v * v for v in blc1["pos"])) for c in blc1["pos"]]
    assert unit == pytest.approx(list(system.solar_system_direction), abs=1e-9)
    assert blc1["fill"] is None                       # retracted: hollow
