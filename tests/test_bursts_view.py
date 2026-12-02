# SPDX-FileCopyrightText: 2026 Cade Summers
# SPDX-License-Identifier: AGPL-3.0-or-later
"""Nearest Bursts: the three burst tabs read (data/bursts_loader.py) and drawn (viz/bursts.py).

What the loader returns, what the figure holds and what the three.js scene carries, and the
bursts the Nearest Galaxies view takes; what the page then draws is tests/test_browser.py's.
"""

import importlib.util
import math
from pathlib import Path

import pytest

from hybrasil.data.bursts_loader import load_bursts
from hybrasil.views import FEATURED_VIEWS, LISTED_VIEWS, build_view, system_kind
from hybrasil.viz import bursts as bx
from hybrasil.viz import galaxies as gx
from hybrasil.viz.three_viewer import figure_to_scene

KEY = "nearest-bursts"
NEAR = {"FRB 200428", "27 December 2004 giant flare", "27 August 1998 giant flare", "5 March 1979 event",
        "GRB 070201"}


def _research():
    path = Path(__file__).resolve().parents[1] / "data" / "bursts" / "research.py"
    spec = importlib.util.spec_from_file_location("bursts_research", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


@pytest.fixture(scope="module")
def bursts():
    return load_bursts()


@pytest.fixture(scope="module")
def built():
    fig, info = build_view(KEY)
    return fig, info, figure_to_scene(fig)


def _body(scene, name):
    return next(b for b in scene["bodies"] if b["name"] == name)


# ── the tabs ────────────────────────────────────────────────────────────────

def test_the_three_tabs_load_ranked_nearest_first(bursts):
    assert {k: len(v) for k, v in bursts.items()} == {"frb": 100, "grb": 100, "flare": 7}
    for kind, rows in bursts.items():
        assert [b.rank for b in rows] == list(range(1, len(rows) + 1)), kind
        d = [b.distance_mly for b in rows]
        assert d == sorted(d) and all(b.kind == kind for b in rows), kind
        assert len({b.name for b in rows}) == len(rows), kind


def test_every_burst_is_in_mly_where_its_direction_and_distance_put_it(bursts):
    for b in (b for rows in bursts.values() for b in rows):
        lo, la = math.radians(b.l_deg), math.radians(b.b_deg)
        want = (b.distance_mly * math.cos(la) * math.cos(lo), b.distance_mly * math.cos(la) * math.sin(lo),
                b.distance_mly * math.sin(la))
        for got, w in zip((b.x_mly, b.y_mly, b.z_mly), want):
            assert got == pytest.approx(w, rel=2e-4, abs=1e-4 * b.distance_mly), b.name
    # The flares tab is in kly; a Burst never is.
    lmc = next(b for b in bursts["flare"] if b.name == "5 March 1979 event")
    assert lmc.distance_mly == pytest.approx(0.1748, rel=1e-3)


def test_a_distance_from_a_redshift_is_the_comoving_distance(bursts):
    res = _research()
    with_z = [b for kind in ("frb", "grb") for b in bursts[kind] if b.redshift is not None]
    assert len(with_z) > 140
    for b in with_z:
        assert b.distance_mly == pytest.approx(res.comoving_mly(b.redshift), rel=2e-3, abs=1.0), b.name
        # The light left less long ago than the distance in light years: space has stretched since.
        assert 0 < b.lookback_myr < b.distance_mly, b.name


def test_the_two_sources_the_sheet_listed_twice_are_listed_once(bursts):
    names = {b.name for b in bursts["frb"]}
    assert {"FRB 20190303A", "FRB 20191106C"} <= names
    assert not {"FRB 20231204A", "FRB 20231128A"} & names


def test_classes_and_confidence(bursts):
    assert {b.cls for b in bursts["frb"]} == {"repeater", "one-off so far"}
    assert {b.cls for b in bursts["grb"]} == {"long", "short", "long-duration merger", "X-ray flash"}
    by = {b.name: b for rows in bursts.values() for b in rows}
    assert by["FRB 20200120E"].cls == by["FRB 200428"].cls == by["FRB 20121102A"].cls == "repeater"
    assert by["GRB 170817A"].cls == "short" and by["GRB 221009A"].cls == "long"
    assert by["GRB 211211A"].cls == "long-duration merger"
    assert "SN 1998bw" in by["GRB 980425"].measures["supernova / kilonova"]
    assert sum(not b.firm for b in bursts["frb"]) == 5 and sum(not b.firm for b in bursts["grb"]) == 14
    assert [b.name for b in bursts["flare"] if b.firm] == [
        "27 December 2004 giant flare", "27 August 1998 giant flare", "5 March 1979 event"]


# ── the view ────────────────────────────────────────────────────────────────

def test_it_is_a_listed_view_of_a_kind_of_its_own():
    assert KEY in LISTED_VIEWS and KEY not in FEATURED_VIEWS
    assert LISTED_VIEWS[KEY][0] == bx.VIEW_NAME
    assert system_kind(KEY) == "bursts"


def test_the_web_app_lists_it_under_bursts_and_serves_it():
    from tests.test_web_app import _library
    lib = _library()
    entry = next(e for e in lib.index() if e["id"] == KEY)
    assert entry["kind"] == "bursts" and entry["view"] and not entry["featured"] and entry["n_bodies"] == 0
    assert "FRB" in entry["aliases"] and "GRB" in entry["aliases"]
    payload = lib.scene(KEY)
    assert payload["scene"]["units"] == "Mly" and "GRB 980425" in payload["body_info"]


def test_the_scene_is_in_mly_about_the_sun(built, bursts):
    _, _, scene = built
    far = max(b.distance_mly for rows in bursts.values() for b in rows)
    assert scene["units"] == "Mly" and scene["sky"] is None
    assert scene["half"] == pytest.approx(far * bx.MARGIN)
    assert scene["half"] * 60 < 1e6                      # inside the camera's fixed depth range
    assert _body(scene, "Solar System")["pos"] == [0.0, 0.0, 0.0]
    assert len(scene["bodies"]) == 208
    assert not scene.get("drift") and not scene.get("motionFrames")


def test_shape_says_the_kind_and_a_ring_says_doubt(built, bursts):
    _, _, scene = built
    shape = {"frb": None, "grb": "diamond", "flare": "square"}
    for kind, rows in bursts.items():
        for b in rows:
            body = _body(scene, b.name)
            assert body.get("shape") == shape[kind], b.name
            assert body["pos"] == pytest.approx([b.x_mly, b.y_mly, b.z_mly]), b.name
            assert (body["fill"] is None) == (not b.firm), b.name
            assert body["groupTitle"] == bx.group_of(b)[0]
            if not b.firm:
                assert body["size"] >= bx.RING_SIZE and body["edge"]
    # A gamma-ray burst seen with its supernova carries a white edge; one without has none.
    assert _body(scene, "GRB 980425")["edge"] == bx.SEEN_EDGE
    assert _body(scene, "GRB 100621A")["edge"] is None


def test_the_optional_sets(built):
    _, _, scene = built
    sets = {o["key"]: o for o in scene["optionalSets"]}
    assert list(sets) == [bx.COMPRESS_SET, bx.LINES_SET]
    assert all(o["menu"] == "features" and o["default"] is False for o in sets.values())
    assert scene["compress"] == {"set": bx.COMPRESS_SET, "r0": bx.COMPRESS_R0_MLY}
    sight = [ln for ln in scene["lines"] if ln.get("optional") == bx.LINES_SET]
    assert len(sight) == 207 and all(ln["owner"] for ln in sight)
    assert sum(1 for ln in scene["lines"] if ln.get("compressOnly")) == len(bx.SHELLS_MLY)


def test_the_panel_says_what_a_burst_is(built):
    _, info, _ = built
    rows = {r[0]: r for r in info["GRB 170817A"]["rows"]}
    assert rows["Kind"][1] == "gamma-ray burst" and rows["Class"][1] == "short"
    assert "GW170817" in rows["Seen with it"][1]
    assert rows["Distance"][1] == "130 Mly" and "Duration (T90)" in rows
    frb = {r[0]: r for r in info["FRB 20121102A"]["rows"]}
    assert frb["Class"][1] == "repeater" and "pc/cm" in frb["Dispersion measure"][1]
    assert "where it is now" in frb["Distance"][2] and "Light-travel time" in frb
    hollow = {r[0]: r for r in info["GRB 070201"]["rows"]}
    assert hollow["Confidence"][1] == "candidate" and "hollow" in hollow["Confidence"][2]


# ── the Nearest Galaxies overlay ────────────────────────────────────────────

def test_the_galaxies_view_takes_the_bursts_inside_its_range():
    fig, info = build_view("nearest-galaxies")
    scene = figure_to_scene(fig)
    over = [b for b in scene["bodies"] if b.get("optional") == bx.OVERLAY_SET]
    assert {b["name"] for b in over} == NEAR
    sets = {o["key"]: o for o in scene["optionalSets"]}
    assert sets[bx.OVERLAY_SET]["default"] is False and sets[bx.OVERLAY_SET]["menu"] == "features"
    # In the view's own unit, kly, and inside its range.
    magnetar = next(b for b in over if b["name"] == "FRB 200428")
    assert math.dist(magnetar["pos"], (0, 0, 0)) == pytest.approx(30.0, rel=1e-3)
    assert all(math.dist(b["pos"], (0, 0, 0)) <= gx.RANGE_KLY for b in over)
    rows = {r[0]: r for r in info["FRB 200428"]["rows"]}
    assert rows["Distance"][1].startswith("30 kly")
    assert next(b for b in over if b["name"] == "GRB 070201")["fill"] is None
