# SPDX-FileCopyrightText: 2026 Cade Summers
# SPDX-License-Identifier: AGPL-3.0-or-later
"""Nearest Galaxies: the 100 Nearest Galaxies tab drawn as a view (viz/galaxies.py).

What the figure holds and what the three.js scene carries; what the page then draws is
tests/test_browser.py's.  The data itself is tests/test_nearest_galaxies.py's.
"""

import math

import pytest

from hybrasil.data.galaxies_loader import load_galaxies
from hybrasil.views import FEATURED_VIEWS, LISTED_VIEWS, build_view, system_kind
from hybrasil.viz import galaxies as gx
from hybrasil.viz.three_viewer import figure_to_scene

# The view on its own: what the special objects add is pinned in test_special_objects_view.py.
pytestmark = pytest.mark.usefixtures("without_special_objects")

KEY = "nearest-galaxies"
M31 = "Andromeda Galaxy (M31)"
DISPUTED = {"Draco II", "Tucana III", "Cetus II", "Balbinot 1", "Eridanus III"}


@pytest.fixture(scope="module")
def galaxies():
    return load_galaxies()


@pytest.fixture(scope="module")
def built():
    fig, info = build_view(KEY)
    return fig, info, figure_to_scene(fig)


def _body(scene, name):
    return next(b for b in scene["bodies"] if b["name"] == name)


def _xyz(flat):
    return [tuple(flat[i:i + 3]) for i in range(0, len(flat), 3)]


# ── registration ────────────────────────────────────────────────────────────

def test_it_is_a_listed_view_of_a_kind_of_its_own():
    assert KEY in LISTED_VIEWS and KEY not in FEATURED_VIEWS
    assert LISTED_VIEWS[KEY][0] == gx.VIEW_NAME == "Nearest Galaxies"
    assert system_kind(KEY) == "galaxies"
    assert system_kind("brightest-star-motion") == system_kind("nearby-star-motion") == "motion"


def test_the_web_app_lists_it_under_galaxies_and_serves_it():
    from tests.test_web_app import _library
    lib = _library()
    entry = next(e for e in lib.index() if e["id"] == KEY)
    assert entry["kind"] == "galaxies" and entry["view"] and not entry["featured"]
    assert "Local Group" in entry["aliases"]
    payload = lib.scene(KEY)
    assert payload["scene"]["units"] == "kly" and M31 in payload["body_info"]
    assert KEY not in [e["id"] for e in _library(use_catalog=False).index()]


# ── the scene ───────────────────────────────────────────────────────────────

def test_the_scene_is_in_kly_about_the_sun_with_no_sky_behind_it(built, galaxies):
    _, _, scene = built
    far = max(g.distance_kly for g in galaxies)
    assert scene["units"] == "kly"
    # The Milky Way is behind it, for looks (themes.OPTIONAL_GALACTIC_SKY).
    assert scene["sky"]["optional"] and scene["sky"]["galactic_to_frame"] == [[1, 0, 0], [0, 1, 0], [0, 0, 1]]
    # The owner's range (1 Dec 2026), which every galaxy on the tab is inside.
    assert scene["half"] == gx.RANGE_KLY == 2600.0 and far <= gx.RANGE_KLY
    # Inside the camera's fixed depth range, which a scene in plain light years would not be.
    assert scene["half"] * 60 < 1e6
    assert _body(scene, "Solar System")["pos"] == [0.0, 0.0, 0.0]
    assert f"{len(galaxies)} galaxies out to {far:,.0f} kly ({M31})" in scene["title"]


def test_every_galaxy_is_a_marker_where_the_tab_puts_it(built, galaxies):
    _, _, scene = built
    # The bursts of the optional overlay are bodies too (tests/test_bursts_view.py).
    assert len([b for b in scene["bodies"] if not b.get("optional")]) == len(galaxies) + 1
    for g in galaxies:
        if not gx.is_home(g):
            assert _body(scene, g.name)["pos"] == pytest.approx([g.x_kly, g.y_kly, g.z_kly])


def test_the_milky_way_is_drawn_at_its_centre_not_at_the_sun(built, galaxies):
    _, _, scene = built
    home = next(g for g in galaxies if gx.is_home(g))
    assert home.name == "Milky Way"
    assert _body(scene, "Milky Way")["pos"] == pytest.approx([home.distance_gc_kly, 0.0, 0.0])


def test_a_galaxy_not_settled_as_one_is_a_ring(built, galaxies):
    _, _, scene = built
    hollow = {b["name"] for b in scene["bodies"] if b["fill"] is None and not b.get("optional")}
    assert hollow == {g.name for g in galaxies if not g.confirmed} and DISPUTED <= hollow
    ring = _body(scene, "Draco II")
    assert ring["edge"] == gx.PARENT_GROUPS["mw"][1] and ring["border"] == 1.5 and ring["size"] == 7.0
    assert _body(scene, "Segue 1")["fill"] == gx.PARENT_GROUPS["mw"][1]


def test_a_brighter_galaxy_is_a_larger_marker(built):
    _, _, scene = built
    assert _body(scene, "Milky Way")["size"] > _body(scene, "Large Magellanic Cloud")["size"] \
        > _body(scene, "Segue 1")["size"] >= 3.5
    assert gx.marker_size(None) == 4.5


# ── grouping ────────────────────────────────────────────────────────────────

def test_galaxies_are_grouped_by_parent_and_carry_their_type_group(built, galaxies):
    _, _, scene = built
    assert scene["groupHeading"] == "Galaxies by parent"
    assert scene["altGroup"] == {"set": gx.TYPE_SET, "heading": "Galaxies by type"}
    groups = list(dict.fromkeys(b["groupTitle"] for b in scene["bodies"] if b.get("group") and not b.get("optional")))
    assert groups == [t for t, _ in gx.PARENT_GROUPS.values()]
    count = lambda key: sum(1 for b in scene["bodies"] if b.get("groupTitle") == gx.PARENT_GROUPS[key][0])
    assert (count("mw"), count("lmc"), count("m31"), count("isolated")) == (60, 9, 30, 7)
    assert _body(scene, "Large Magellanic Cloud")["groupTitle"] == gx.PARENT_GROUPS["mw"][0]
    assert _body(scene, M31)["altGroup"] == gx.TYPE_GROUPS["spiral"][0]
    assert _body(scene, "Segue 1")["altGroup"] == gx.TYPE_GROUPS["ultrafaint"][0]
    assert _body(scene, "Segue 1")["altColor"] == gx.TYPE_GROUPS["ultrafaint"][1]
    assert all(gx.type_group(g) != "other" for g in galaxies)
    assert "group" not in _body(scene, "Solar System")


# ── motion ──────────────────────────────────────────────────────────────────

def test_an_arrow_is_a_hundred_million_years_of_travel(built, galaxies):
    assert gx.KLY_PER_KMS == pytest.approx(0.33356, rel=1e-4)
    _, _, scene = built
    g = next(g for g in galaxies if g.name == "Segue 1")
    line = next(l for l in scene["lines"] if l.get("owner") == "Segue 1" and l["frame"] == gx.FRAME_MW)
    base, tip = _xyz(line["pts"])[:2]
    assert base == pytest.approx((g.x_kly, g.y_kly, g.z_kly))
    assert math.dist(base, tip) == pytest.approx(g.speed_gc_kms * gx.KLY_PER_KMS, rel=0.01)


def test_each_frame_has_a_space_arrow_or_a_radial_one_per_galaxy_with_a_velocity(built, galaxies):
    _, _, scene = built
    assert [o["key"] for o in scene["motionFrames"]["options"]] == [gx.FRAME_MW, gx.FRAME_SUN]
    assert scene["motionFrames"]["default"] == gx.FRAME_MW
    space = sum(1 for g in galaxies if g.velocity_gc_kms is not None)
    radial = sum(1 for g in galaxies if g.velocity_gc_kms is None and g.radial_velocity_kms is not None)
    assert space >= 70 and radial >= 20
    for frame, extra in ((gx.FRAME_MW, 0), (gx.FRAME_SUN, 1)):       # the Milky Way moves against the Sun only
        mine = [l for l in scene["lines"] if l.get("frame") == frame]
        assert sum(1 for l in mine if l["group"] == gx.MOTION_GROUP) == space + extra
        assert sum(1 for l in mine if l["group"] == gx.RADIAL_GROUP) == radial
    assert f"{space} with a measured space velocity, {radial} with a radial velocity only" in scene["title"]


# ── motion over time ────────────────────────────────────────────────────────

def test_play_runs_five_hundred_million_years_either_side_of_today(built):
    _, _, scene = built
    d = scene["drift"]
    assert d["years"] == 500_000_000 and d["steps"] == 200 and d["unit"] == "Myr" and d["paths"] is True
    assert [(r["key"], r["from"], r["to"]) for r in d["ranges"]] == [
        ("future", 0, 1), ("past", -1, 0), ("both", -1, 1)]
    assert d["default"] == "future" and d["ranges"][2]["label"] == "\u2212500 Myr \u2192 +500 Myr"
    assert "Play: modelled orbits over ±500 Myr" in scene["title"]


def test_every_galaxy_with_a_space_velocity_has_a_path_and_no_other_does(built, galaxies):
    _, info, scene = built
    moving = {g.name for g in galaxies if gx.has_orbit(g)}
    still = {g.name for g in galaxies} - moving
    # The Milky Way has no velocity on the tab and moves all the same: the other hosts pull on it.
    assert "Milky Way" in moving and len(moving) == 1 + sum(g.velocity_gc_kms is not None for g in galaxies)
    assert len(moving) >= 70 and len(still) >= 30
    carried = {g.name for g in galaxies if gx.rides_with(g)}
    assert carried <= still
    for g in galaxies:
        b = _body(scene, g.name)
        row = next(r for r in info[g.name]["rows"] if r[0] == "Motion over ±500 Myr")
        if g.name in moving:
            pts = _xyz(b["path"])
            assert len(pts) == 401 and pts[200] == pytest.approx(tuple(b["pos"]), abs=1e-9), g.name
            assert row[1].startswith("a modelled") and "not a measurement" in row[2], g.name
        elif g.name not in carried:
            assert "path" not in b and row[1] == "drawn still", g.name
    # A radial velocity alone gives no orbit, and the row says that is why.
    radial = next(g for g in galaxies if g.velocity_gc_kms is None and g.radial_velocity_kms is not None)
    assert "no proper motion" in next(r for r in info[radial.name]["rows"] if r[0].startswith("Motion over"))[2]
    sun = _body(scene, gx.SUN_NAME)
    assert len(sun["path"]) == 401 * 3 and sun["path"][600:603] == [0.0, 0.0, 0.0]
    assert any(r[0].startswith("Motion over") for r in info[gx.SUN_NAME]["rows"])


def test_the_orbit_line_is_the_path_its_galaxy_follows(built, galaxies):
    _, _, scene = built
    lines = {l["owner"]: l for l in scene["lines"] if l.get("group") == gx.ORBIT_GROUP}
    assert set(lines) == {g.name for g in galaxies if gx.has_orbit(g)}
    for name, line in lines.items():
        assert line["pts"] == pytest.approx(_body(scene, name)["path"], abs=1e-9), name
        assert "frame" not in line                       # the same line in both velocity frames
    by = {g.name: g for g in galaxies}
    weak = {n for n in lines if gx.weak_motion(by[n])}
    assert weak and {n for n, l in lines.items() if l["dash"] == "dash"} == weak


def test_andromedas_still_satellites_are_carried_with_it_and_say_it_is_assumed(built, galaxies):
    """A satellite with no proper motion is not left behind as Andromeda goes: it keeps today's place
    beside it.  That is an assumption, so the panel says so and there is no orbit line to read as one."""
    _, info, scene = built
    by = {g.name: g for g in galaxies}
    carried = {g.name for g in galaxies if gx.rides_with(g)}
    assert len(carried) == 22 and {"Messier 32", "Andromeda II", "Perseus I", "Lacerta I"} <= carried
    assert all(by[n].parent == M31 and not gx.has_orbit(by[n]) for n in carried)
    # Andromeda XVI has a velocity of its own and keeps its own orbit; the Milky Way's still ones stay.
    assert gx.rides_with(by["Andromeda XVI"]) is None and gx.rides_with(by["Cetus II"]) is None
    assert gx.rides_with(by[M31]) is None and "path" not in _body(scene, "Cetus II")
    host = _xyz(_body(scene, M31)["path"])
    assert math.dist(host[200], host[400]) > 80              # kly: what they would be left behind by
    lines = {l["owner"] for l in scene["lines"] if l.get("group") == gx.ORBIT_GROUP}
    for name in carried:
        b = _body(scene, name)
        pts = _xyz(b["path"])
        assert len(pts) == 401 and pts[200] == pytest.approx(tuple(b["pos"]), abs=1e-9), name
        offset = [a - c for a, c in zip(pts[200], host[200])]
        for i in (0, 57, 200, 311, 400):
            assert [a - c for a, c in zip(pts[i], host[i])] == pytest.approx(offset, abs=2e-3), (name, i)
        row = next(r for r in info[name]["rows"] if r[0] == "Motion over ±500 Myr")
        assert row[1] == f"carried with {M31}" and "ASSUMED" in row[2] and "not an orbit" in row[2], name
        assert "not a measurement" not in row[2] and name not in lines, name
    assert "no proper motion on file" in next(r for r in info["Messier 32"]["rows"] if r[0].startswith("Motion over"))[2]
    # The paths are the figure's own: `orbit_paths` holds measured motions only.
    assert not carried & set(gx.orbit_paths(galaxies))


def test_a_velocity_taken_whole_from_a_paper_is_weak_and_says_so(built, galaxies):
    """Andromeda XVI: a published vector whose proper motion is unpublished (motion_search.md)."""
    _, info, scene = built
    g = next(g for g in galaxies if g.name == "Andromeda XVI")
    assert g.velocity_gc_kms == (108.0, -36.0, 247.0) and g.speed_gc_kms == 272.0 and g.pm_ra_mas_yr is None
    assert "Patel et al. 2026, ApJ 999, 174" in g.sources["kinematics source"]
    assert gx.weak_motion(g) and gx.has_orbit(g)
    # No other row has a velocity and no proper motion: the rest were computed on the tab.
    assert [x.name for x in galaxies if x.velocity_gc_kms is not None and x.pm_ra_mas_yr is None] == [g.name]
    rows = {r[0]: r for r in info[g.name]["rows"]}
    assert "not yet published" in rows["Speed"][2] and "WEAK" in rows["Motion over ±500 Myr"][2]
    assert next(l for l in scene["lines"] if l.get("group") == gx.ORBIT_GROUP and l["owner"] == g.name)["dash"] == "dash"
    # Cetus II's radial velocity is one star's and was not adopted: it stays still.
    cetus = next(x for x in galaxies if x.name == "Cetus II")
    assert cetus.radial_velocity_kms is None and not gx.has_orbit(cetus)


def test_the_modelled_orbits_do_what_is_known_of_these_galaxies(galaxies):
    paths = gx.orbit_paths(galaxies)
    dist = lambda a, b, i: math.dist(paths[a][i], paths[b][i])
    # Andromeda and the Milky Way are closing, by roughly its radial velocity times the time.
    apart = [dist(M31, "Milky Way", i) for i in (0, 200, 400)]
    assert apart[0] > apart[1] > apart[2] and 100 < apart[1] - apart[2] < 250
    # The Large Magellanic Cloud is just past its closest approach, some 50 kpc out.
    lmc = [dist("Large Magellanic Cloud", "Milky Way", i) for i in range(401)]
    nearest = min(range(401), key=lmc.__getitem__)
    assert 160 <= nearest < 200 and 130 < lmc[nearest] < 180            # within 100 Myr ago; kly
    # The Sun stays near its circle round the galactic centre, and the Milky Way moves a little.
    sun = [dist(gx.SUN_NAME, "Milky Way", i) / gx.KLY_PER_KPC for i in range(401)]
    assert 7.5 < min(sun) and max(sun) < 10.5
    assert 5 < math.dist(paths["Milky Way"][0], paths["Milky Way"][200]) < 120


def test_without_the_milky_ways_masses_there_is_no_play(galaxies):
    import dataclasses
    rows = [dataclasses.replace(g, halo_mass_sun=None) if gx.is_home(g) else g for g in galaxies]
    assert gx.orbit_paths(rows) == {}
    fig, info = gx.build_galaxies_figure(rows)
    scene = figure_to_scene(fig)
    assert scene["drift"] is None and not any(l.get("group") == gx.ORBIT_GROUP for l in scene["lines"])
    assert not any(r[0].startswith("Motion over") for r in info[M31]["rows"])


def test_the_solar_frame_gives_back_the_radial_velocity_the_tab_measures(galaxies):
    checked = 0
    for g in galaxies:
        if g.velocity_gc_kms is None or g.radial_velocity_kms is None:
            continue
        v, kind = gx.velocity_kms(g, gx.FRAME_SUN)
        along = sum(a * b for a, b in zip(v, gx._unit(gx.position_kly(g))))
        assert kind == "space" and along == pytest.approx(g.radial_velocity_kms, abs=2.0), g.name
        checked += 1
    assert checked >= 70


def test_a_radial_only_arrow_lies_along_the_line_of_sight(galaxies):
    g = next(g for g in galaxies if g.velocity_gc_kms is None and g.radial_velocity_kms is not None)
    for frame, speed in ((gx.FRAME_MW, g.radial_velocity_gsr_kms), (gx.FRAME_SUN, g.radial_velocity_kms)):
        v, kind = gx.velocity_kms(g, frame)
        assert kind == "radial"
        assert v == pytest.approx(tuple(speed * c for c in gx._unit(gx.position_kly(g))))
    silent = next(g for g in galaxies if g.radial_velocity_kms is None and not gx.is_home(g))
    assert gx.velocity_kms(silent, gx.FRAME_MW) is None


def test_an_arrow_is_blue_approaching_and_red_receding(built, galaxies):
    _, _, scene = built
    m31 = next(g for g in galaxies if g.name == M31)
    assert m31.blueshifted and gx.approaching(m31, gx.FRAME_SUN) and gx.approaching(m31, gx.FRAME_MW)
    for frame in (gx.FRAME_MW, gx.FRAME_SUN):
        line = next(l for l in scene["lines"] if l.get("owner") == M31 and l["frame"] == frame)
        assert line["color"] == gx.APPROACHING
    for g in galaxies:
        if g.velocity_gc_kms is not None and g.radial_velocity_kms is not None and abs(g.radial_velocity_kms) > 5:
            assert gx.approaching(g, gx.FRAME_SUN) == g.blueshifted, g.name
    colours = {l["color"] for l in scene["lines"] if l.get("frame")}
    assert {gx.APPROACHING, gx.RECEDING} <= colours


def test_a_weak_proper_motion_is_a_dashed_arrow(built, galaxies):
    _, _, scene = built
    weak = {g.name for g in galaxies if gx.weak_motion(g) and g.velocity_gc_kms is not None}
    assert weak
    dashed = {l["owner"] for l in scene["lines"] if l.get("frame") and l["dash"] != "solid"}
    assert dashed == weak


# ── outlines ────────────────────────────────────────────────────────────────

def test_every_galaxy_has_an_outline_it_owns(built, galaxies):
    _, _, scene = built
    assert scene["bandHeading"] == "Outlines"
    assert {b["owner"] for b in scene["bands"]} == {g.name for g in galaxies}
    assert all(not b["solvent"] and b["meta"] is None and b["group"] == gx.OUTLINE_GROUP for b in scene["bands"])


def test_an_ellipse_lies_on_the_plane_of_the_sky_at_its_true_size(galaxies):
    g = next(g for g in galaxies if g.name == "Segue 1")
    shape, centre, major, minor = gx.outline_axes(g)
    assert shape == "ellipse"
    u = gx._unit(centre)
    assert gx._dot(major, u) == pytest.approx(0, abs=1e-9) and gx._dot(minor, u) == pytest.approx(0, abs=1e-9)
    assert gx._dot(major, minor) == pytest.approx(0, abs=1e-9)
    assert gx._norm(major) == pytest.approx(g.diameter_ly / 2000)
    assert gx._norm(minor) / gx._norm(major) == pytest.approx(1 - g.ellipticity)
    # Position angle is from north through east.
    _, north, east = gx.sky_axes(centre)
    pa = math.degrees(math.atan2(gx._dot(major, east), gx._dot(major, north)))
    assert pa == pytest.approx(g.position_angle_deg)


def test_north_on_the_sky_points_at_the_celestial_pole():
    from hybrasil.mechanics.orientation import galactic_unit
    pole = galactic_unit(*gx.NORTH_POLE_LB)
    u, north, east = gx.sky_axes(galactic_unit(30.0, 10.0))
    assert gx._dot(north, pole) > 0 and gx._dot(east, pole) == pytest.approx(0, abs=1e-12)
    assert gx._cross(east, north) == pytest.approx(u)          # east is to the left, looking out


def test_andromeda_is_a_tilted_disc_with_its_north_west_edge_nearer(galaxies):
    g = next(g for g in galaxies if g.name == M31)
    shape, centre, major, minor = gx.outline_axes(g)
    assert shape == "disc"
    assert gx._norm(major) == pytest.approx(gx._norm(minor)) == pytest.approx(g.diameter_ly / 2000)
    u, north, east = gx.sky_axes(centre)
    # Seen from the Sun the circle is foreshortened by cos(inclination).
    across = math.hypot(gx._dot(minor, north), gx._dot(minor, east))
    assert across / gx._norm(minor) == pytest.approx(math.cos(math.radians(g.inclination_deg)))
    assert gx._dot(minor, u) < 0 and gx._dot(minor, north) > 0 and gx._dot(minor, east) < 0


def test_the_milky_way_is_a_disc_in_its_own_plane_about_its_centre(built, galaxies):
    _, _, scene = built
    home = next(g for g in galaxies if gx.is_home(g))
    mesh = next(b for b in scene["bands"] if b["owner"] == "Milky Way")
    pts = _xyz(mesh["pos"])
    assert all(p[2] == 0 for p in pts)
    reach = max(math.dist(p, (home.distance_gc_kly, 0, 0)) for p in pts)
    assert reach == pytest.approx(home.diameter_ly / 2000)
    assert reach > home.distance_gc_kly                # the Sun is inside it


def test_an_outline_mesh_is_planar_and_closed(galaxies):
    g = next(g for g in galaxies if g.name == "Large Magellanic Cloud")
    _, centre, major, minor = gx.outline_axes(g)
    pts, tris = gx.outline_mesh(centre, major, minor, rings=3, steps=24)
    assert len(pts) == 1 + 3 * 24 and len(tris) == 24 + 2 * 2 * 24
    normal = gx._unit(gx._cross(major, minor))
    assert all(abs(gx._dot(gx._sub(p, centre), normal)) < 1e-9 for p in pts)
    assert all(0 <= i < len(pts) for t in tris for i in t)


def test_a_galaxy_with_no_position_angle_is_a_circle(galaxies):
    g = next(g for g in galaxies if g.position_angle_deg is None and not gx.is_home(g))
    shape, _, major, minor = gx.outline_axes(g)
    assert shape == "circle" and gx._norm(major) == pytest.approx(gx._norm(minor))


# ── switches ────────────────────────────────────────────────────────────────

def test_the_switches_are_rows_of_the_even_more_features_menu(built):
    _, _, scene = built
    sets = scene["optionalSets"]
    assert [o["key"] for o in sets] == [gx.TYPE_SET, gx.COMPRESS_SET, gx.VPOS_SET, gx.GPOA_SET, "bursts"]
    assert all(o["menu"] == "features" and o["default"] is False and o["title"] for o in sets)
    assert scene["compress"] == {"set": gx.COMPRESS_SET, "r0": 50.0}
    shells = [l for l in scene["lines"] if l.get("compressOnly")]
    assert [l["label"] for l in shells] == ["100 kly", "1,000 kly"]


def test_each_satellite_plane_is_rings_square_to_its_published_normal(built):
    from hybrasil.mechanics.orientation import galactic_unit
    _, _, scene = built
    for plane, centre in zip(gx.PLANES, ("Milky Way", M31)):
        lines = [l for l in scene["lines"] if l.get("optional") == plane["set"]]
        assert len(lines) == 6 and all(l["owner"] == centre and l["group"] == plane["set"] for l in lines)
        c = _body(scene, centre)["pos"]
        n = galactic_unit(*plane["normal_lb"])
        pts = [p for l in lines for p in _xyz(l["pts"])]
        assert all(abs(gx._dot(gx._sub(p, c), n)) < 1e-6 for p in pts)
        assert max(math.dist(p, c) for p in pts) == pytest.approx(plane["radius_kpc"] * gx.KLY_PER_KPC)
    assert [p["normal_lb"] for p in gx.PLANES] == [(169.5, -2.8), (205.8, 7.6)]


def test_the_milky_ways_plane_is_nearly_square_to_its_disc():
    from hybrasil.mechanics.orientation import galactic_unit
    assert abs(galactic_unit(*gx.PLANES[0]["normal_lb"])[2]) < 0.06


# ── the panel ───────────────────────────────────────────────────────────────

def test_a_panel_says_what_the_galaxy_is_and_how_it_is_drawn(built, galaxies):
    _, info, _ = built
    rows = {r[0]: r for r in info[M31]["rows"]}
    assert rows["Type"][1] == "spiral (SA)" and rows["Classification"][1] == "confirmed"
    assert rows["Distance rank"][1] == f"{len(galaxies)} of {len(galaxies)}"
    assert rows["Distance"][1].startswith("2,532 kly") and "kpc" in rows["Distance"][1]
    assert "blueshifted" in rows["Radial velocity"][1]
    assert rows["Travel in 100 Myr"][1].endswith(" kly")
    assert rows["Diameter"][1] == "137,000 ly"
    assert rows["Outline drawn"][1].startswith("a disc tilted 74°")
    assert "M31" in info[M31]["aka"]
    assert info[M31]["zoom_half"] == pytest.approx(2.5 * 68.5)
    assert info["Segue 1"]["sources"][0][1].startswith("https://simbad")


def test_a_bound_is_shown_as_a_bound_and_a_ring_says_why(built, galaxies):
    _, info, _ = built
    g = next(g for g in galaxies if "velocity_dispersion_kms" in g.upper_limits)
    rows = {r[0]: r for r in info[g.name]["rows"]}
    assert rows["Velocity dispersion"][1].startswith("< ")
    rows = {r[0]: r for r in info["Draco II"]["rows"]}
    assert rows["Classification"][1].startswith("disputed") and "ring" in rows["Classification"][2]


def test_the_milky_way_and_the_sun_have_panels_of_their_own(built):
    _, info, _ = built
    rows = {r[0]: r for r in info["Milky Way"]["rows"]}
    assert rows["Distance"][1] == "the Sun is inside it" and rows["Outline drawn"][1] == "a disc in the galactic plane"
    assert info["Solar System"]["goto"] == "solar"
    assert info["Solar System"]["rows"][0][:2] == ["Position", "the origin"]


# ── helpers other views share ───────────────────────────────────────────────

def test_the_shared_arrow_keeps_its_light_year_defaults():
    from hybrasil.viz import star_motion as sm
    pts = sm.arrow_points((0, 0, 0), (100.0, 0, 0))
    assert pts[1][0] == pytest.approx(100 * sm.LY_PER_KMS)
    assert pts[1][0] - pts[2][0] == pytest.approx(2.5)           # the head's cap, in light years
    wide = sm.arrow_points((0, 0, 0), (100.0, 0, 0), gx.KLY_PER_KMS, gx.ARROW_HEAD_KLY)
    assert wide[1][0] == pytest.approx(100 * gx.KLY_PER_KMS)
