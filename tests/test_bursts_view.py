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
    assert sum(not b.firm for b in bursts["frb"]) == 5 and sum(not b.firm for b in bursts["grb"]) == 19
    assert [b.name for b in bursts["flare"] if b.firm] == [
        "27 December 2004 giant flare", "27 August 1998 giant flare", "5 March 1979 event"]


def test_the_grb_rulings_are_all_recorded_and_only_the_ruled_in_are_on_the_tab(bursts):
    import json
    path = Path(__file__).resolve().parents[1] / "data" / "bursts" / "research" / "grb_rulings.json"
    rulings = json.loads(path.read_text(encoding="utf-8"))["rulings"]
    assert len(rulings) == 33 and {r["verdict"] for r in rulings} == {"reject", "tentative"}
    by = {b.name: b for b in bursts["grb"]}
    for r in rulings:
        name = "GRB 070729" if r["name"] == "GRB 070729A" else r["name"]
        assert (name in by) == (r["verdict"] == "tentative"), name
        if name in by:
            # Ruled in, never confirmed: a candidate host or a photometric redshift.
            assert not by[name].firm and by[name].redshift == r["z"], name
    assert sum(r["verdict"] == "tentative" for r in rulings) == 6


def test_an_frb_source_carries_its_discovery_burst(bursts):
    found = [b for b in bursts["frb"] if b.measures.get("found by")]
    assert len(found) == 100
    assert {"CHIME/FRB", "DSA-110", "ASKAP"} <= {b.measures["found by"].split(" (")[0] for b in found}
    fluence = [b for b in bursts["frb"] if b.measures.get(bx.FLUENCE["frb"]) is not None]
    assert len(fluence) > 75 and all(b.sources.get("discovery burst source") for b in fluence)
    r1 = next(b for b in bursts["frb"] if b.name == "FRB 20180916B")
    assert "lower limit" in r1.measures["fluence note"] and r1.measures["observing frequency (mhz)"] == 600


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
    assert _body(scene, "GRB 251129A")["edge"] is None


def test_the_optional_sets(built):
    _, _, scene = built
    sets = {o["key"]: o for o in scene["optionalSets"]}
    assert list(sets) == [bx.COMPRESS_SET, bx.LINES_SET, bx.EXPANSION_SET, bx.JETS_SET, bx.HOSTS_SET, bx.ANDROMEDA_SET,
                         bx.SIZE_SET]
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


# ── what is drawn behind a switch ───────────────────────────────────────────

def _placed(bursts):
    return [b for rows in bursts.values() for b in rows]


def test_an_expansion_arrow_points_straight_away_and_is_a_fixed_share_of_the_distance(built, bursts):
    _, info, scene = built
    arrows = {ln["owner"]: ln for ln in scene["lines"] if ln.get("optional") == bx.EXPANSION_SET}
    far = [b for b in _placed(bursts) if b.distance_mly >= bx.FLOW_MIN_MLY]
    assert set(arrows) == {b.name for b in far} and len(far) == 198
    # H0 x distance for a billion years: 7.2% of the distance, whatever the distance.
    share = bx.H0_KMS_PER_MPC / bx.MLY_PER_MPC * bx.MLY_PER_KMS
    assert share == pytest.approx(0.0716, rel=1e-2)
    for b in far:
        base, tip = arrows[b.name]["pts"][:3], arrows[b.name]["pts"][3:6]
        assert base == pytest.approx([b.x_mly, b.y_mly, b.z_mly])
        assert tip == pytest.approx([c * (1 + share) for c in base], rel=1e-4, abs=1e-9), b.name
    # Nothing in the Local Group or M81: a galaxy's own motion is as large as the expansion there.
    assert not {"FRB 200428", "FRB 20200120E", "GRB 070201"} & set(arrows)
    rows = {r[0]: r for r in info["GRB 980425"]["rows"]}
    assert "km/s" in rows["Receding at"][1] and "not measured" in rows["Receding at"][2]
    assert "Receding at" not in {r[0] for r in info["FRB 200428"]["rows"]}


def test_jets_are_the_gamma_ray_bursts_alone_and_lie_on_the_line_of_sight(built, bursts):
    _, _, scene = built
    jets = {m["owner"]: m for m in scene["bands"] if m.get("optional") == bx.JETS_SET}
    assert set(jets) == {b.name for b in bursts["grb"]}
    for b in bursts["grb"]:
        pos = jets[b.name]["pos"]
        pts = [pos[i:i + 3] for i in range(0, len(pos), 3)]
        c = (b.x_mly, b.y_mly, b.z_mly)
        assert pts[0] == pytest.approx(c)                       # both cones meet at the burst
        u = [k / b.distance_mly for k in c]
        along = [sum((p[k] - c[k]) * u[k] for k in range(3)) for p in pts[1:]]
        length = bx.JET_FRACTION * b.distance_mly
        # One cone toward the Sun, one away, each the same length along the line of sight.
        assert sorted({round(a / length, 3) for a in along}) == [-1.0, 1.0], b.name
    assert all(not m["solvent"] and m["legend"] is False for m in jets.values())


def test_a_host_is_a_stand_in_disc_and_the_milky_way_is_its_own_plane(built, bursts):
    _, _, scene = built
    hosts = {m["owner"]: m for m in scene["bands"] if m.get("optional") == bx.HOSTS_SET}
    home = [b for b in _placed(bursts) if bx.in_milky_way(b)]
    assert len(home) == 3 and len(hosts) == 207 - 2             # the Milky Way is drawn once
    mw = next(hosts[b.name] for b in home if b.name in hosts)
    pts = [mw["pos"][i:i + 3] for i in range(0, len(mw["pos"]), 3)]
    assert pts[0] == pytest.approx(list(bx.GALACTIC_CENTRE_MLY)) and all(abs(p[2]) < 1e-12 for p in pts)
    assert max(math.dist(p, pts[0]) for p in pts) == pytest.approx(0.0437)
    grb = next(b for b in bursts["grb"] if b.name == "GRB 980425")
    pts = [hosts[grb.name]["pos"][i:i + 3] for i in range(0, len(hosts[grb.name]["pos"]), 3)]
    c = (grb.x_mly, grb.y_mly, grb.z_mly)
    # Facing the Sun: every point of the disc is at right angles to the line of sight.
    assert all(abs(sum((p[k] - c[k]) * c[k] for k in range(3))) < 1e-6 * grb.distance_mly for p in pts)
    lmc = next(b for b in bursts["flare"] if b.name == "5 March 1979 event")
    assert bx.host_radius_mly(lmc) == pytest.approx(0.009075) and bx.host_radius_mly(grb) == bx.HOST_RADIUS_MLY


def test_andromedas_distance_is_a_sphere_round_the_sun_behind_a_switch(built):
    _, _, scene = built
    ring = [ln for ln in scene["lines"] if ln.get("optional") == bx.ANDROMEDA_SET]
    assert len(ring) == 1 and ring[0]["owner"] == "Solar System" and "2.532 Mly" in ring[0]["label"]
    pts = [ring[0]["pts"][i:i + 3] for i in range(0, len(ring[0]["pts"]), 3)]
    assert all(math.hypot(*p) == pytest.approx(bx.ANDROMEDA_MLY) for p in pts)
    # The tab's own figure for Andromeda, in the Galaxies view's kly.
    from hybrasil.data.galaxies_loader import load_galaxies_sourced
    m31 = next(g for g in load_galaxies_sourced()[0] if g.name == gx.M31_NAME)
    assert m31.distance_kly == pytest.approx(bx.ANDROMEDA_MLY * 1000)


def test_size_by_brightness_grows_with_the_fluence_received(built, bursts):
    _, info, scene = built
    assert scene["altSize"] == {"set": bx.SIZE_SET}
    grbs = sorted((b for b in bursts["grb"] if b.firm and bx.brightness_size(b) is not None),
                  key=lambda b: b.measures[bx.FLUENCE["grb"]])
    sizes = [_body(scene, b.name)["altSize"] for b in grbs]
    assert sizes == sorted(sizes) and sizes[0] < bx.SIZE["grb"] < sizes[-1]
    assert grbs[-1].name == "GRB 221009A"                        # the brightest burst recorded
    # No fluence on the tab: the marker keeps its size.
    none = next(b for b in bursts["grb"] if b.measures.get(bx.FLUENCE["grb"]) is None)
    assert "altSize" not in _body(scene, none.name)
    assert all("altSize" not in _body(scene, b.name) for b in bursts["flare"])
    for b in _placed(bursts):
        size = bx.brightness_size(b)
        assert size is None or (bx.SIZE_RANGE[0] <= size <= bx.SIZE_RANGE[1] and (b.firm or size >= bx.RING_SIZE))
    rows = {r[0]: r for r in info["FRB 20180916B"]["rows"]}
    assert rows["Found by"][1] == "CHIME/FRB" and "Jy ms" in rows["Discovery burst: fluence"][1]
    assert "lower limit" in rows["Discovery burst: fluence"][2] and "ms" in rows["Discovery burst: width"][1]
    energy = {r[0]: r for r in info["GRB 221009A"]["rows"]}["Energy, if sent equally all ways"]
    assert energy[1].endswith("e+54 erg")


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
