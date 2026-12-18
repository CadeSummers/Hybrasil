# SPDX-FileCopyrightText: 2026 Cade Summers
# SPDX-License-Identifier: AGPL-3.0-or-later
"""Nearest Pulsars and Magnetars: the two tabs read (data/pulsars_loader.py) and drawn (viz/pulsars.py).

What the loader returns, what the figure holds and what the three.js scene carries; what the page
then draws is tests/test_browser.py's.  The arithmetic behind the tabs' inferred motion columns
(data/nearest_pulsars_and_magnetars/) is checked here too, from literal inputs: the catalogue
files it reads are not in the repository.
"""

import importlib.util
import json
import math
from pathlib import Path

import pytest

from hybrasil.data.pulsars_loader import MAGNETAR_TAB, PULSAR_TAB, load_neutron_stars, parse_neutron_stars
from hybrasil.views import FEATURED_VIEWS, LISTED_VIEWS, build_view, system_kind
from hybrasil.viz import pulsars as ps
from hybrasil.viz.three_viewer import figure_to_scene
from tests.corrections import corrected

# The view on its own: what the special objects add is pinned in test_special_objects_view.py.
pytestmark = pytest.mark.usefixtures("without_special_objects")

KEY = "nearest-pulsars"
RESEARCH = Path(__file__).resolve().parents[1] / "data" / "nearest_pulsars_and_magnetars"
PLAN = RESEARCH / "plan.json"
ASSUMED = {"AX J1818.8-1559", "SGR 0755-2933", "SGR 1801-23", "SGR 1808-20", "SGR 1833-0832", "SGR J1830-0645",
           "Swift J1555.2-5402"}


def _module(name):
    spec = importlib.util.spec_from_file_location(f"pulsar_research_{name}", RESEARCH / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


@pytest.fixture(scope="module")
def stars():
    return load_neutron_stars()


@pytest.fixture(scope="module")
def built():
    fig, info = build_view(KEY)
    return fig, info, figure_to_scene(fig)


def _body(scene, name):
    return next(b for b in scene["bodies"] if b["name"] == name)


def _all(stars):
    """The two tabs the view is made of; the Voyager Pulsar Map tab is tests/test_voyager_map.py's."""
    return [s for tab in ("pulsar", "magnetar") for s in stars[tab]]


def _pts(line):
    p = line["pts"]
    return [p[i:i + 3] for i in range(0, len(p), 3)] if isinstance(p[0], (int, float)) else p


# ── the tabs ────────────────────────────────────────────────────────────────

def test_the_two_tabs_load_ranked_nearest_first(stars):
    assert {k: len(v) for k, v in stars.items()} == {"pulsar": 100, "magnetar": 35, "map": 14}
    assert [s.rank for s in stars["pulsar"]] == list(range(1, 101))
    ranked = [s for s in stars["magnetar"] if s.rank is not None]
    assert [s.rank for s in ranked] == list(range(1, 29)) and stars["magnetar"][:28] == ranked
    for rows in (stars["pulsar"], ranked):
        d = [s.distance_ly for s in rows]
        assert d == sorted(d)
    names = [s.name for s in _all(stars)]
    assert len(set(names)) == len(names)
    assert all(s.links and s.checked for s in _all(stars))


def test_the_tabs_are_what_the_writer_wrote(stars):
    plans = {p["tab"]: p for p in json.loads(PLAN.read_text(encoding="utf-8"))}
    for key, tab, kind in (("pulsar", PULSAR_TAB, "Class"), ("magnetar", MAGNETAR_TAB, "Status")):
        plan = corrected(plans[tab])
        col = {h: i for i, h in enumerate(plan["headers"])}
        assert [s.name for s in stars[key]] == [r[0] for r in plan["rows"]]
        for s, r in zip(stars[key], plan["rows"]):
            assert s.distance_ly == pytest.approx(r[col["Distance (ly)"]]), s.name
            assert s.kind == r[col[kind]], s.name
            assert (s.transverse_kms or "") == (r[col["Transverse speed (km/s)"]]
                                                and pytest.approx(r[col["Transverse speed (km/s)"]])), s.name


def test_every_row_is_where_its_direction_and_distance_put_it(stars):
    for s in _all(stars):
        assert ps.has_position(s), s.name
        l, b = math.radians(s.l_deg), math.radians(s.b_deg)
        want = [s.distance_ly * math.cos(b) * math.cos(l), s.distance_ly * math.cos(b) * math.sin(l),
                s.distance_ly * math.sin(b)]
        assert [s.x_ly, s.y_ly, s.z_ly] == pytest.approx(want, rel=1e-4, abs=1e-3 * s.distance_ly), s.name


def test_three_quarters_of_the_pulsar_distances_are_a_models(stars):
    model = [s for s in stars["pulsar"] if s.model_distance]
    assert len(model) == 75 and {s.confidence for s in stars["pulsar"]} == {"measured", "model"}
    # The nearest thirteen are all model values: the first measured distance is rank 14.
    assert [s.rank for s in stars["pulsar"] if not s.model_distance][0] == 14
    assert all(not s.solid for s in model)
    # All but two are the YMW16 model's own figure; those two are held to an association's limits.
    assert [s.name for s in model if s.dm_ymw16_kpc != s.distance_kpc] == ["PSR J1741-2054", "PSR J1836+5925"]
    assert all(s.solid for s in stars["pulsar"] if not s.model_distance)
    assert {s.kind for s in stars["pulsar"]} == {ps.PULSAR, ps.MSP, ps.RRAT}


def test_an_assumed_distance_has_no_rank_and_says_what_it_rests_on(stars):
    assumed = [s for s in stars["magnetar"] if s.assumed]
    assert {s.name for s in assumed} == ASSUMED
    assert all(s.rank is None and not s.solid and s.basis.startswith("Assumed") and s.distance_source for s in assumed)
    assert {s.standing for s in stars["magnetar"]} == {"published", "assumed"}
    by = {s.name: s for s in assumed}
    assert by["SGR J1830-0645"].distance_kpc == 4 and "Younes et al. 2022" in by["SGR J1830-0645"].distance_source
    # Where no paper states one: the median of the Milky Way's confirmed magnetars on the tab.
    published = sorted(s.distance_kpc for s in stars["magnetar"]
                       if s.kind == "Confirmed" and not s.assumed and s.distance_kpc < 20)
    mid = (published[len(published) // 2 - 1] + published[len(published) // 2]) / 2
    assert len(published) == 22
    assert by["SGR 1801-23"].distance_kpc == by["SGR 1808-20"].distance_kpc == pytest.approx(mid)
    assert "median" in by["SGR 1801-23"].basis


def test_a_transverse_speed_is_the_proper_motion_at_the_rows_distance(stars):
    moving = [s for s in _all(stars) if s.velocity_kms is not None]
    assert len(moving) == 45 and sum(1 for s in moving if s.tab == "magnetar") == 7
    for s in moving:
        mu = math.hypot(s.pm_ra_mas_yr, s.pm_dec_mas_yr)
        assert s.transverse_kms == pytest.approx(4.740470 * mu * s.distance_kpc, rel=2e-3), s.name
        assert math.hypot(*s.velocity_kms) == pytest.approx(s.transverse_kms, rel=2e-3), s.name
        # Across the line of sight only: no part along the direction to the star.
        along = sum(v * c for v, c in zip(s.velocity_kms, (s.x_ly, s.y_ly, s.z_ly))) / s.distance_ly
        assert abs(along) < 2e-3 * s.transverse_kms + 1e-3, s.name


def test_a_workbook_without_the_tabs_has_no_neutron_stars():
    assert parse_neutron_stars({"tabs": {}, "title": "empty"}, "pulsar") == []


# ── the arithmetic behind the inferred motion columns ───────────────────────

def test_an_ecliptic_proper_motion_turns_into_the_equatorial_one():
    atnf = _module("atnf")
    # PSR J0437-4715 as ATNF 2.9.0 gives it both ways (two papers' fits, so they agree to 0.1 mas/yr).
    both = {"RAJ": ("04:37:16.0", None, "x"), "DECJ": ("-47:15:09.5", None, "x"),
            "PMRA": ("121.4429", 0.0005, "a"), "PMDEC": ("-71.4715", 0.0005, "a")}
    direct = atnf.proper_motion(both)
    assert (direct["pmra"], direct["pmdec"], direct["ecliptic"]) == (121.4429, -71.4715, False)
    ra, dec = (math.radians(v) for v in atnf.position(both)[:2])
    eps = math.radians(atnf.OBLIQUITY_ARCSEC / 3600)
    x, y, z = math.cos(dec) * math.cos(ra), math.cos(dec) * math.sin(ra), math.sin(dec)
    lam = math.degrees(math.atan2(y * math.cos(eps) + z * math.sin(eps), x)) % 360
    bet = math.degrees(math.asin(-y * math.sin(eps) + z * math.cos(eps)))
    turned = atnf.proper_motion({"ELONG": (str(lam), None, "b"), "ELAT": (str(bet), None, "b"),
                                 "PMELONG": ("85.96", 0.02, "b"), "PMELAT": ("-111.60", 0.02, "b")})
    assert turned["ecliptic"] and turned["refs"] == ["b"]
    assert (turned["pmra"], turned["pmdec"]) == pytest.approx((121.4429, -71.4715), abs=0.1)
    # A rotation: the total proper motion and the size of its error are kept.
    assert math.hypot(turned["pmra"], turned["pmdec"]) == pytest.approx(math.hypot(85.96, -111.60))
    assert turned["pmra_err"] == pytest.approx(0.02) and turned["pmdec_err"] == pytest.approx(0.02)
    assert atnf.proper_motion({"RAJ": ("0", None, None), "DECJ": ("0", None, None)}) is None


def test_the_transverse_velocity_is_across_the_line_of_sight_on_galactic_axes():
    calc = _module("calculations")
    t = calc.transverse(69.3167, -47.2526, 121.4429, -71.4715, 0.157)
    assert t["speed_km_s"] == pytest.approx(4.740470 * math.hypot(121.4429, -71.4715) * 0.157)
    v = (t["vx_km_s"], t["vy_km_s"], t["vz_km_s"])
    assert math.hypot(*v) == pytest.approx(t["speed_km_s"])
    g = calc.geometry(69.3167, -47.2526, 1.0)
    assert sum(a * b for a, b in zip(v, (g["gal_x_ly"], g["gal_y_ly"], g["gal_z_ly"]))) == pytest.approx(0, abs=1e-9)
    # At RA 0, Dec 0 a motion in +Dec is toward the celestial pole, whose galactic Z part is sin(27.13 deg).
    assert calc.transverse(0.0, 0.0, 0.0, 1.0, 1.0)["vz_km_s"] == pytest.approx(4.740470 * 0.4559837761750669)


# ── the view ────────────────────────────────────────────────────────────────

def test_it_is_a_listed_view_of_a_kind_of_its_own():
    assert KEY in LISTED_VIEWS and KEY not in FEATURED_VIEWS
    assert LISTED_VIEWS[KEY][0] == ps.VIEW_NAME == "Nearest Pulsars and Magnetars"
    assert system_kind(KEY) == "pulsars"


def test_the_web_app_lists_it_under_pulsars_and_serves_it():
    from tests.test_web_app import _library
    lib = _library()
    entry = next(e for e in lib.index() if e["id"] == KEY)
    assert entry["kind"] == "pulsars" and entry["view"] and not entry["featured"] and entry["n_bodies"] == 0
    assert "Geminga" in entry["aliases"] and "magnetars" in entry["aliases"]
    payload = lib.scene(KEY)
    assert payload["scene"]["units"] == "kly" and "PSR J0437-4715" in payload["body_info"]


def test_the_scene_is_in_kly_about_the_sun(built, stars):
    fig, _, scene = built
    far = max(s.distance_ly for s in stars["magnetar"] if not s.assumed)
    assert scene["units"] == "kly"
    assert scene["sky"]["optional"] and scene["sky"]["galactic_to_frame"] == [[1, 0, 0], [0, 1, 0], [0, 0, 1]]
    assert scene["half"] == pytest.approx(far * ps.KLY_PER_LY * ps.MARGIN)
    assert scene["half"] * 60 < 1e6                      # inside the camera's fixed depth range
    assert _body(scene, "Solar System")["pos"] == [0.0, 0.0, 0.0]
    # 100 pulsars, 35 magnetars, the Sun, and the 11 Voyager map pulsars beyond the nearest hundred.
    assert len(scene["bodies"]) == 136 + 11
    assert not scene.get("drift") and not scene.get("pulses") and not scene.get("motionFrames")
    title = fig.layout.title.text
    # An assumed distance never enters a count: 28 magnetars, not 35.
    assert "100 pulsars" in title and "28 magnetars" in title and "25 distances measured" in title
    assert "nearest known" in title


def test_hollow_means_a_model_distance_a_candidate_or_an_assumed_distance(built, stars):
    _, _, scene = built
    shape = {ps.PULSAR: None, ps.MSP: None, ps.RRAT: None, ps.MAGNETAR: "diamond", ps.MAGNETAR_LIKE: "square",
             ps.CANDIDATE: "diamond"}
    for s in _all(stars):
        body = _body(scene, s.name)
        hollow = s.model_distance or s.assumed or s.candidate
        assert (body["fill"] is None) == hollow == (not s.solid), s.name
        assert body.get("shape") == shape[ps.kind_of(s)], s.name
        assert body["pos"] == pytest.approx([c * ps.KLY_PER_LY for c in (s.x_ly, s.y_ly, s.z_ly)]), s.name
        assert body["groupTitle"] == ps.group_of(s)[0]
        if hollow:
            assert body["edge"] == ps.group_of(s)[1] and body["size"] >= ps.RING_SIZE and body["border"] > 0
        else:
            assert body["fill"] == ps.group_of(s)[1] and body["edge"] is None
    assert sum(1 for b in scene["bodies"] if b["fill"] is None) == 75 + 2 + 7 + 3     # and three map pulsars
    # A millisecond pulsar is the smaller disc.
    assert _body(scene, "PSR J0437-4715")["size"] < _body(scene, "PSR J0633+1746")["size"]


def test_the_legend_groups_say_which_markers_are_hollow(built):
    _, _, scene = built
    seen = list(dict.fromkeys(b["groupTitle"] for b in scene["bodies"] if b.get("groupTitle")))
    assert seen == ["Pulsars: measured distance", "Pulsars: model distance (hollow)",
                    "Millisecond pulsars: measured distance", "Millisecond pulsars: model distance (hollow)",
                    "Rotating radio transients: model distance (hollow)", "Magnetars", "Magnetar-like pulsars",
                    "Magnetar candidates (hollow)", "Magnetars at an assumed distance (hollow)",
                    "Voyager map pulsars: measured distance", "Voyager map pulsars: model distance (hollow)"]
    count = lambda title: sum(1 for b in scene["bodies"] if b.get("groupTitle") == title)
    assert [count(t) for t in seen] == [19, 52, 6, 16, 7, 24, 2, 2, 7, 8, 3]
    for b in scene["bodies"]:
        if b.get("groupTitle"):
            assert ("(hollow)" in b["groupTitle"]) == (b["fill"] is None), b["name"]


def test_the_assumed_magnetars_exist_only_in_their_set(built):
    _, _, scene = built
    hidden = {b["name"] for b in scene["bodies"] if b.get("optional") == ps.ASSUMED_SET}
    assert hidden == ASSUMED
    assert all(b.get("groupTitle") == ps.ASSUMED_TITLE for b in scene["bodies"] if b["name"] in ASSUMED)
    # Their lines are theirs, so they go with them.
    owned = [ln for ln in scene["lines"] if ln.get("owner") in ASSUMED]
    assert len(owned) == 7 and all(ln["optional"] == ps.LINES_SET and ln["dash"] == "dot" for ln in owned)


def test_every_switch_is_off_to_begin_with(built):
    _, _, scene = built
    sets = {o["key"]: o for o in scene["optionalSets"]}
    assert list(sets) == [ps.COMPRESS_SET, ps.LINES_SET, ps.RANGE_SET, ps.ASSUMED_SET, ps.SIZE_SET, ps.MAP_SET,
                          ps.OPENING_SET, ps.MOTION_SET]
    assert all(o["menu"] == "features" for o in sets.values())
    # Only the opening is on to begin with: a preference, kept across visits, that draws nothing itself.
    assert [k for k, o in sets.items() if o["default"]] == [ps.OPENING_SET] and sets[ps.OPENING_SET]["persist"]
    assert scene["compress"] == {"set": ps.COMPRESS_SET, "r0": ps.COMPRESS_R0_KLY}
    spheres = [ln for ln in scene["lines"] if ln["name"].endswith("light years from the Sun")]
    assert [ln["label"] for ln in spheres] == ["1,000 light years", "10,000 light years", "100,000 light years"]
    assert [bool(ln.get("compressOnly")) for ln in spheres] == [False, False, True]
    sight = [ln for ln in scene["lines"] if ln.get("optional") == ps.LINES_SET]
    assert len(sight) == 135 and all(ln["owner"] for ln in sight)


def test_a_model_range_runs_along_the_sightline_between_the_two_models(built, stars):
    _, _, scene = built
    lines = {ln["owner"]: ln for ln in scene["lines"] if ln.get("optional") == ps.RANGE_SET}
    model = [s for s in stars["pulsar"] if s.model_distance and s.dm_ne2001_kpc is not None]
    assert set(lines) == {s.name for s in model} and len(model) == 74
    for s in model:
        a, b = _pts(lines[s.name])
        marker = _body(scene, s.name)["pos"]
        # From the YMW16 distance (the marker, where that is the row's distance) to the NE2001 one, same direction.
        assert math.hypot(*a) == pytest.approx(s.dm_ymw16_kpc * ps.LY_PER_KPC * ps.KLY_PER_LY, rel=1e-3), s.name
        if s.dm_ymw16_kpc == s.distance_kpc:
            assert a == pytest.approx(marker, rel=2e-3, abs=1e-6), s.name
        assert math.hypot(*b) == pytest.approx(s.dm_ne2001_kpc * ps.LY_PER_KPC * ps.KLY_PER_LY, rel=1e-3), s.name
        cross = [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]
        assert math.hypot(*cross) < 1e-6 * math.hypot(*a) * math.hypot(*b) + 1e-12, s.name
    first = next(s for s in stars["pulsar"] if s.rank == 1)
    assert first.dm_ne2001_kpc / first.dm_ymw16_kpc > 10          # 0.092 against 1.153 kpc


def test_an_arrow_is_a_hundred_thousand_years_of_travel(built, stars):
    _, _, scene = built
    arrows = {ln["owner"]: ln for ln in scene["lines"] if ln.get("optional") == ps.MOTION_SET}
    moving = [s for s in _all(stars) if s.velocity_kms is not None]
    assert set(arrows) == {s.name for s in moving}
    assert ps.ARROW_YEARS == 100_000
    for s in moving:
        base, tip = _pts(arrows[s.name])[:2]
        assert base == pytest.approx(_body(scene, s.name)["pos"]), s.name
        length = math.dist(base, tip) / ps.KLY_PER_LY                 # light years
        assert length == pytest.approx(s.transverse_kms * 1e5 / 299792.458, rel=2e-3), s.name
    # 300 km/s for 100,000 years is about 100 light years.
    assert 300 * ps.KLY_PER_KMS / ps.KLY_PER_LY == pytest.approx(100.07, abs=0.01)


def test_size_by_field_grows_with_the_field_and_skips_a_row_without_one(built, stars):
    _, _, scene = built
    by = {s.name: s for s in _all(stars)}
    assert scene["altSize"] == {"set": ps.SIZE_SET}
    assert _body(scene, "SGR 1806-20")["altSize"] > _body(scene, "PSR J0633+1746")["altSize"] \
        > _body(scene, "PSR J0437-4715")["altSize"] > 0
    lo, hi = ps.SIZE_RANGE
    for b in scene["bodies"]:
        s = by.get(b["name"])
        if s is None:
            continue
        assert ("altSize" in b) == bool(s.field_gauss), s.name
        if "altSize" in b:
            assert lo <= b["altSize"] <= hi and (s.solid or b["altSize"] >= ps.RING_SIZE)


def test_the_panel_says_what_a_distance_is_worth(built):
    _, info, _ = built
    rows = {r[0]: r for r in info["PSR J0437-4715"]["rows"]}
    assert rows["Kind"][1] == "Millisecond pulsar" and rows["Kind"][2] == ""
    assert rows["Distance rank"][1] == "14 of 100" and rows["Distance"][1] == "511 light years"
    assert rows["Distance confidence"][1] == "measured" and "proxy" in rows["Magnetic field"][2]
    assert rows["Speed across the sky"][1] == "105 km/s" and "not" not in rows["Speed across the sky"][1]
    assert "relative to the Sun" in rows["Speed across the sky"][2]
    assert info["PSR J0437-4715"]["sources"] and all(s[1].startswith("http") for s in info["PSR J0437-4715"]["sources"])
    model = {r[0]: r for r in info["PSR J1015-5359"]["rows"]}
    assert "hollow" in model["Kind"][2] and model["Distance confidence"][1] == "model"
    assert model["The two models"][1].startswith("YMW16 0.092 kpc · NE2001 1.15 kpc")
    flare = {r[0]: r for r in info["SGR 1806-20"]["rows"]}
    assert flare["Kind"][1] == "Confirmed magnetar" and flare["Distance rank"][1] == "19 of 28"
    assert flare["Magnetic field"][1] == "1.96 × 10^15 gauss"
    guess = {r[0]: r for r in info["SGR 1801-23"]["rows"]}
    assert guess["Distance"][1].endswith("(assumed)") and "Distance rank" not in guess
    assert guess["Distance standing"][1] == "assumed" and "hollow" in guess["Kind"][2]
    sun = {r[0]: r for r in info["Solar System"]["rows"]}
    assert "model" in sun["Hollow markers"][2] and "assumed" in sun["Hollow markers"][2]
    assert info["Solar System"]["goto"]
