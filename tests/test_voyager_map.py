# SPDX-FileCopyrightText: 2026 Cade Summers
# SPDX-License-Identifier: AGPL-3.0-or-later
"""The Voyager pulsar map: its tab, its set in Nearest Pulsars and Magnetars, and the view's opening.

The tab is the fourteen pulsars of the map on the Pioneer plaques and the Voyager Golden Record
cover (data/voyager_pulsar_map/).  The view draws them behind a switch and opens on NASA's
photograph of the cover, laid over the scene by two points (hybrasil/web/opening/golden-record/).
What the page then does is tests/test_browser.py's.
"""

import json
import math
from pathlib import Path

import pytest

from hybrasil.data.pulsars_loader import MAP_TAB, load_neutron_stars
from hybrasil.views import build_view
from hybrasil.viz import pulsars as ps
from hybrasil.viz.three_viewer import (OPENING_DIR, figure_to_scene, opening_files, openings_config)

pytestmark = pytest.mark.usefixtures("without_special_objects")

ROOT = Path(__file__).resolve().parents[1]
PLAN = ROOT / "data" / "voyager_pulsar_map" / "plan.json"
RECORD = OPENING_DIR / "golden-record"
HYDROGEN_HZ = 1420405751.768
ON_BOTH = {"PSR J0835-4510", "PSR J0953+0755", "PSR J1932+1059"}       # Vela, B0950+08, B1929+10


@pytest.fixture(scope="module")
def stars():
    return load_neutron_stars()


@pytest.fixture(scope="module")
def scene():
    fig, info = build_view("nearest-pulsars")
    return figure_to_scene(fig), info


def _turn(a, b):
    return (a - b + 180.0) % 360.0 - 180.0


# ── the tab ─────────────────────────────────────────────────────────────────

def test_the_tab_is_the_maps_fourteen_lines_in_order(stars):
    rows = stars["map"]
    assert [s.map_line for s in rows] == list(range(1, 15))
    assert all(s.tab == "map" and s.rank is None and s.links and s.checked for s in rows)
    assert {s.name for s in rows} & {s.name for s in stars["pulsar"]} == ON_BOTH
    # Chosen for timing and direction, not nearness: the farthest is ten times as far as the pulsar tab reaches.
    assert max(s.distance_ly for s in rows) > 9 * max(s.distance_ly for s in stars["pulsar"])
    assert sum(1 for s in rows if s.model_distance) == 3


def test_the_tab_is_what_the_writer_wrote(stars):
    plan = json.loads(PLAN.read_text(encoding="utf-8"))[0]
    assert plan["tab"] == MAP_TAB
    col = {h: i for i, h in enumerate(plan["headers"])}
    assert [s.name for s in stars["map"]] == [r[0] for r in plan["rows"]]
    for s, r in zip(stars["map"], plan["rows"]):
        assert s.distance_ly == pytest.approx(r[col["Distance (ly)"]]), s.name
        assert s.map_units == r[col["Map period (hydrogen units)"]], s.name
        assert s.map_name == r[col["Name on the map (Sagan et al. 1972)"]], s.name


def test_a_pulsar_on_both_tabs_is_the_same_on_both(stars):
    near = {s.name: s for s in stars["pulsar"]}
    for s in stars["map"]:
        if s.name in near:
            n = near[s.name]
            assert (s.distance_ly, s.x_ly, s.y_ly, s.z_ly, s.period_s, s.confidence) == \
                (n.distance_ly, n.x_ly, n.y_ly, n.z_ly, n.period_s, n.confidence), s.name


def test_each_line_is_its_pulsar_by_period_and_by_direction(stars):
    """What makes the identification more than a list: the period written along a line and the
    way the line points are both the catalogue's pulsar's."""
    for s in stars["map"]:
        period = s.map_units / HYDROGEN_HZ
        assert period == pytest.approx(s.map_period_s, rel=1e-9), s.name
        # Within a part in a hundred of today's period: the Crab has slowed by 0.8% since 1970.
        assert period == pytest.approx(s.period_s, rel=1e-2), s.name
        assert abs(_turn(s.map_longitude_deg, s.l_deg)) < 3.0, s.name
    # The two with nearly the same period (0.3880 and 0.3877 s) are told apart by direction alone.
    a, b = (next(s for s in stars["map"] if s.map_line == n) for n in (3, 14))
    assert a.map_period_s == pytest.approx(b.map_period_s, rel=1e-3)
    assert abs(_turn(a.l_deg, b.l_deg)) > 60


def test_the_photographs_lines_point_at_the_pulsars(stars):
    """The directions measured in NASA's photograph (make_opening.py) against galactic longitude:
    this pins the handedness too, since a mirrored map would agree for no line off the axis."""
    etched = json.loads((RECORD / "opening.json").read_text(encoding="utf-8"))["lines"]
    assert len(etched) == 13                    # fourteen lines; the Crab's and B0525+21's are 0.7 deg apart
    for s in stars["map"]:
        assert min(abs(_turn(a, s.l_deg)) for a in etched) < 2.0, s.name
    for a in etched:
        assert min(abs(_turn(a, s.l_deg)) for s in stars["map"]) < 2.0, a


# ── the set ─────────────────────────────────────────────────────────────────

def test_the_map_is_a_set_of_eleven_bodies_and_fifteen_lines(scene, stars):
    sc, _ = scene
    bodies = [b for b in sc["bodies"] if b.get("optional") == ps.MAP_SET]
    assert {b["name"] for b in bodies} == {s.name for s in stars["map"]} - ON_BOTH and len(bodies) == 11
    lines = [ln for ln in sc["lines"] if ln.get("optional") == ps.MAP_SET]
    centre = next(ln for ln in lines if ln["name"] == ps.MAP_CENTRE_LINE)
    owned = {ln["owner"]: ln for ln in lines if ln is not centre}
    assert set(owned) == {s.name for s in stars["map"]} and len(lines) == 15
    # Every line has an owner, the fifteenth the Sun: the viewer hides a line with its set only if it has one.
    assert centre["owner"] == "Solar System"
    for s in stars["map"]:
        body = next(b for b in sc["bodies"] if b["name"] == s.name)
        pts = owned[s.name]["pts"]
        assert list(pts[:3]) == [0.0, 0.0, 0.0] and list(pts[3:6]) == pytest.approx(body["pos"]), s.name
        assert (owned[s.name].get("dash") == "dot") == (body["fill"] is None), s.name
    assert list(centre["pts"][3:6]) == list(ps.GALACTIC_CENTRE_KLY)
    # No other set draws them: a map pulsar has no line of sight, range or arrow of its own.
    extra = {b["name"] for b in bodies}
    assert not [ln for ln in sc["lines"] if ln.get("owner") in extra and ln.get("optional") != ps.MAP_SET]


def test_a_map_pulsars_panel_says_which_line_it_is(scene):
    _, info = scene
    for name in ("PSR J0835-4510", "PSR J1645-0317"):          # one on both tabs, one on the map's alone
        rows = {r[0]: r for r in info[name]["rows"]}
        assert rows["Voyager pulsar map"][1].endswith("of 14") and "Period on the map" in rows
    assert "Distance rank" in {r[0] for r in info["PSR J0835-4510"]["rows"]}
    assert "Distance rank" not in {r[0] for r in info["PSR J1645-0317"]["rows"]}
    assert "Voyager pulsar map" not in {r[0] for r in info["PSR J0437-4715"]["rows"]}


# ── the opening ─────────────────────────────────────────────────────────────

def test_the_scene_declares_its_opening_and_nothing_names_the_view(scene):
    sc, _ = scene
    o = sc["opening"]
    assert o == {"set": ps.OPENING_SET, "image": "golden-record", "show": ps.MAP_SET, "anchor": [0.0, 0.0, 0.0],
                 "normal": [0.0, 0.0, 1.0], "ruler": list(ps.GALACTIC_CENTRE_KLY), "note": ps.OPENING_NOTE}
    # The note says what the record is, and that the etched lengths are 1971's: the words are the view's.
    text = " ".join(o["note"]["paragraphs"])
    assert o["note"]["title"] and "Golden Record" in text and "1971" in text and "distance" in text
    assert o["image"] in openings_config()
    # The ruler lies in the plane the camera looks down on.
    assert sum(a * b for a, b in zip(o["normal"], o["ruler"])) == 0
    js = (ROOT / "hybrasil" / "viz" / "three_viewer.js").read_text(encoding="utf-8")
    assert "golden-record" not in js and "nearest-pulsars" not in js and "voyager" not in js.lower()


def test_every_slide_marks_the_same_two_points_of_the_photograph():
    cfg = json.loads((RECORD / "opening.json").read_text(encoding="utf-8"))
    marks = json.loads((RECORD / "marks.json").read_text(encoding="utf-8"))
    assert [s["name"] for s in cfg["slides"]] == ["mobile", "standard", "ultrawide"]
    c, g, side = marks["centre"], marks["galactic_centre"], marks["photo"]["width"]
    for s in cfg["slides"]:
        assert (RECORD / s["image"]).stat().st_size > 50_000
        # The ruler in the slide's pixels is the photograph's, scaled: same length ratio, same tilt.
        dx = (s["ruler"]["x"] - s["mark"]["x"]) * s["width"]
        dy = (s["ruler"]["y"] - s["mark"]["y"]) * s["height"]
        assert math.degrees(math.atan2(dy, dx)) == pytest.approx(
            math.degrees(math.atan2(g[1] - c[1], g[0] - c[0])), abs=0.05), s["name"]
        # One picture, the whole photograph at its own size, for every slide: the opening starts on
        # all of it, smaller than the window.
        assert (s["image"], s["width"], s["height"]) == ("record.webp", side, side), s["name"]
        assert s["mark"] == {"x": round(c[0] / side, 5), "y": round(c[1] / side, 5)}, s["name"]
        assert 0.5 < s["full"] < 1, s["name"]
    # Then it zooms in to a box centred on the map's centre.  On the wide slides the whole long line
    # is in the box; on the upright one it runs off the right.
    assert [s["ruler"]["x"] - s["mark"]["x"] < s["box"]["w"] / 2 for s in cfg["slides"]] == [False, True, True]
    assert [s["box"]["w"] < s["box"]["h"] for s in cfg["slides"]] == [True, False, False]
    # The line to the Galaxy's centre runs to the right and is level to within a degree.
    assert abs(cfg["roll_deg"]) < 1.0
    assert opening_files() == ["golden-record/record.webp"]
