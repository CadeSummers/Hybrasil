# SPDX-FileCopyrightText: 2026 Cade Summers
# SPDX-License-Identifier: AGPL-3.0-or-later
"""The Nearby Stellar Motion featured view: every Systems-tab star around the Sun.

Drawn in galactic Cartesian light years (docs/architecture/star-motion.md).
The data tests run on literal rows; the geometry tests run on the committed
snapshot in data/, which tests/conftest.py makes the view's source.
"""

import math

import pytest

from hybrasil.data.builtin_systems import BUILTIN_NAMES
from hybrasil.data.catalog_loader import parse_workbook
from hybrasil.data.nearby_loader import load_nearby, nearby_stars
from hybrasil.mechanics.orientation import (EQUATORIAL_TO_GALACTIC, equatorial_unit,
                                                 galactic_unit)
from hybrasil.models.nearby import NearbyStar
from hybrasil.views import FEATURED_VIEWS, build_view
from hybrasil.viz import star_motion as sm
from hybrasil.viz.three_viewer import figure_to_scene

# The view on its own: what the special objects add is pinned in test_special_objects_view.py.
pytestmark = pytest.mark.usefixtures("without_special_objects")

pytest.importorskip("openpyxl")


def _angle_deg(a, b):
    dot = sum(x * y for x, y in zip(a, b))
    return math.degrees(math.acos(max(-1.0, min(1.0, dot))))


@pytest.fixture(scope="module")
def snapshot_catalog():
    from hybrasil.data.snapshot import load_snapshot_workbook
    return parse_workbook(load_snapshot_workbook())


@pytest.fixture(scope="module")
def stars(snapshot_catalog):
    return nearby_stars(snapshot_catalog)


@pytest.fixture(scope="module")
def all_stars(stars):
    """The Systems-tab stars and the planetless systems: every star the view draws an arrow for."""
    from hybrasil.data.nearby_loader import load_planetless_nearby
    return stars + load_planetless_nearby()


@pytest.fixture(scope="module")
def view():
    fig, info = build_view("nearby-star-motion")
    return fig, info, figure_to_scene(fig)


# ── colours and sizes ────────────────────────────────────────────────────────

@pytest.mark.parametrize("cls,lum,kind", [
    ("O9V", "", "O"), ("B3", "", "B"), ("A1V", "", "A"), ("F8", "", "F"),
    ("G2V", "", "G"), ("K5.5V", "", "K"), ("M4.5 V", "", "M"),
    ("~M5", "", "M"),                      # estimated subtype
    ("G5V+K1V", "", "G"),                  # a composite takes the primary
    ("DAZ8+M4", "", "WD"), ("DC", "", "WD"), ("M3", "White dwarf", "WD"),
    ("L5", "", "BD"), ("T8", "", "BD"), ("M9", "Binary Brown Dwarfs", "BD"),
    ("sdK7", "", "K"), ("", "", "?"),
])
def test_spectral_kind(cls, lum, kind):
    assert sm.spectral_kind(cls, lum) == kind


def test_the_colour_scheme_asked_for():
    colour = lambda cls: sm.spectral_colour(NearbyStar(name="x", stellar_class=cls))
    assert colour("M2V") == "#FF4A3A"                    # red
    assert colour("K2V") == "#FFA040"                    # orange
    assert colour("G8V") == "#FFE24A"                    # yellow
    assert colour("F5V") == "#FAF3C0"                    # pale yellow
    for hot in ("O5", "B2", "A0"):                       # whiter and bluer
        r, g, b = (int(colour(hot)[i:i + 2], 16) for i in (1, 3, 5))
        assert b == 255 and r > 150 and g > 150
    assert colour("DA") == "#9A9A9A"                     # grey
    assert sm.spectral_colour(NearbyStar(name="Sun", stellar_class="G2V", is_sun=True)) == "#33DD55"


def test_sizes_grow_with_luminosity_and_are_clamped():
    sizes = [sm.marker_size(l) for l in (1e-5, 0.01, 0.1, 1.0, 10.0, 500.0, 1e6)]
    assert sizes == sorted(sizes)
    assert sizes[0] == 3.0 and sizes[-1] == 14.0 and sm.marker_size(1.0) == 7.0
    assert sm.marker_size(None) == 5.0


# ── geometry ────────────────────────────────────────────────────────────────

def test_positions_agree_with_ra_and_dec(stars, snapshot_catalog):
    # The sheet's galactic columns are computed from RA/Dec; the repo's own
    # rotation must land in the same place, to the sheet's 2-decimal rounding.
    worst, n = 0.0, 0
    for s in stars:
        row = snapshot_catalog.system_rows[s.name]
        if s.is_sun or row.get("ra_deg") is None or s.l_deg is None:
            continue
        e = equatorial_unit(row["ra_deg"], row["dec_deg"])
        g = tuple(sum(EQUATORIAL_TO_GALACTIC[i][k] * e[k] for k in range(3)) for i in range(3))
        worst = max(worst, _angle_deg(g, galactic_unit(s.l_deg, s.b_deg)))
        n += 1
    assert n >= 360 and worst < 0.01


def test_the_sun_is_the_origin(stars):
    sun = [s for s in stars if s.is_sun]
    assert len(sun) == 1 and sm.position_ly(sun[0]) == (0.0, 0.0, 0.0)


def test_a_star_sits_at_its_distance(stars):
    for s in stars:
        if s.has_position and not s.is_sun:
            assert math.dist((0, 0, 0), sm.position_ly(s)) == pytest.approx(s.distance_ly)


def test_arrow_length_is_speed_times_fifty_thousand_years():
    s = NearbyStar(name="x", distance_ly=10, l_deg=0, b_deg=0,
                   speed_kms=40.0, motion_l_deg=90, motion_b_deg=0)
    pts = sm.arrow_points(sm.position_ly(s), sm.velocity_kms(s))
    base, tip = pts[0], pts[1]
    assert math.dist(base, tip) == pytest.approx(40.0 * 50_000 / 299_792.458)
    assert sm.LY_PER_KMS == pytest.approx(0.166782, rel=1e-5)
    # ...pointing along the motion, (l, b) = (90, 0) -> +y
    d = tuple((t - b) / math.dist(base, tip) for t, b in zip(tip, base))
    assert d == pytest.approx((0.0, 1.0, 0.0), abs=1e-12)
    # the head is drawn back through the tip, as one polyline
    assert pts[3] == tip and len(pts) == 5


def _arrows(fig, frame):
    return [t for t in fig.data if isinstance(t.meta, dict) and t.meta.get("owner")
            and t.meta.get("frame") == frame]


def _vector(t):
    base, tip = (t.x[0], t.y[0], t.z[0]), (t.x[1], t.y[1], t.z[1])
    return tuple((b - a) / sm.LY_PER_KMS for a, b in zip(base, tip))


def test_every_arrow_in_the_figure_is_proportional_to_speed(view, all_stars):
    fig = view[0]
    by_name = {s.name: s for s in all_stars}
    arrows = _arrows(fig, sm.FRAME_SUN)
    assert len(arrows) == sum(1 for s in all_stars if s.has_motion and not s.is_sun)
    for t in arrows:
        s = by_name[t.meta["owner"]]
        length = math.dist((t.x[0], t.y[0], t.z[0]), (t.x[1], t.y[1], t.z[1]))
        assert length == pytest.approx(s.speed_kms * sm.LY_PER_KMS)
        d = tuple((b - a) / length for a, b in zip((t.x[0], t.y[0], t.z[0]), (t.x[1], t.y[1], t.z[1])))
        assert d == pytest.approx(galactic_unit(s.motion_l_deg, s.motion_b_deg), abs=1e-9)


def test_every_arrow_is_drawn_in_exactly_the_two_frames(view):
    frames = {t.meta["frame"] for t in view[0].data if isinstance(t.meta, dict) and t.meta.get("owner")}
    assert frames == {k for k, _ in sm.MOTION_FRAMES} == {sm.FRAME_SUN, sm.FRAME_LSR}


def test_an_lsr_arrow_is_the_heliocentric_one_plus_the_suns_motion(view, all_stars):
    # The LSR frame adds one published constant and nothing else.
    by_name = {s.name: s for s in all_stars}
    lsr = _arrows(view[0], sm.FRAME_LSR)
    helio = {t.meta["owner"]: _vector(t) for t in _arrows(view[0], sm.FRAME_SUN)}
    assert len(lsr) == len(helio) + 1                       # ...and the Sun's own
    for t in lsr:
        if t.meta["owner"] == sm.SUN_NAME:
            continue
        want = tuple(h + s for h, s in zip(helio[t.meta["owner"]], sm.SUN_PECULIAR_KMS))
        assert _vector(t) == pytest.approx(want, abs=1e-9)
        assert (t.x[0], t.y[0], t.z[0]) == pytest.approx(sm.position_ly(by_name[t.meta["owner"]]))


def test_the_solar_system_has_a_green_arrow_only_in_the_lsr_frame(view):
    sun = [t for t in view[0].data if isinstance(t.meta, dict) and t.meta.get("owner") == sm.SUN_NAME]
    assert len(sun) == 1 and sun[0].meta["frame"] == sm.FRAME_LSR
    assert sun[0].line.color == sm.SUN_COLOUR
    assert (sun[0].x[0], sun[0].y[0], sun[0].z[0]) == (0.0, 0.0, 0.0)
    assert _vector(sun[0]) == pytest.approx(sm.SUN_PECULIAR_KMS)
    # Schoenrich et al. 2010: about 18 km/s toward the solar apex, l ~ 48, b ~ 24.
    speed, l, b = sm.speed_and_direction(sm.SUN_PECULIAR_KMS)
    assert speed == pytest.approx(18.04, abs=0.01)
    assert (l, b) == pytest.approx((47.8, 23.7), abs=0.1)


def test_a_star_without_motion_has_no_arrow(view, stars):
    fig = view[0]
    owners = {t.meta["owner"] for t in fig.data if isinstance(t.meta, dict) and t.meta.get("owner")}
    still = [s.name for s in stars if s.has_position and not s.has_motion and not s.is_sun]
    assert still and not owners & set(still)


# ── data ────────────────────────────────────────────────────────────────────

SYSTEM_HEADERS = [
    "System / Host", "Nickname (IAU)", "Distance (ly)", "Host mass (M-sun)", "Stellar Class",
    "Luminosity class", "Age (Gyr)", "Metallicity [Fe/H]", "Host luminosity (L-sun)",
    "Confirmed planets", "Radial velocity (km/s)", "Total proper motion, μ (arcsec/yr)",
    "Space velocity (km/s)", "Galactic longitude l (deg)", "Galactic latitude b (deg)",
    "Motion toward l (deg, heliocentric)", "Motion toward b (deg, heliocentric)", "Kinematics source",
]
STAR_HEADERS = ["System / Host", "Star (component)", "Role in system", "Mass (M-sun)",
                "Stellar Class", "Luminosity (L-sun)"]
PLANET_HEADERS = ["Planet", "Host system (primary star)", "Planet-host star",
                  "Orbital period (d)", "Confidence tier"]


def _workbook():
    return {"title": "test", "tabs": {
        "Systems": [SYSTEM_HEADERS,
                    ["Sun", "", 0, 1.0, "G2V", "Main sequence", 4.6, 0.0, 1.0, 8,
                     "", "", "", "", "", "", "", ""],
                    ["Bin A", "Nick", 12.5, 1.1, "K1V", "Main sequence", 3.0, -0.2, 0.003, 1,
                     -20.0, 0.5, 30.0, 45.0, -10.0, 200.0, 5.0, "RV: Gaia DR3; PM: Gaia DR3"],
                    ["Lone", "", 40.0, 0.3, "M3V", "", "", "", 0.01, 1,
                     "", 0.2, "", 120.0, 30.0, "", "", "PM: Gaia DR3"]],
        "Stars": [STAR_HEADERS,
                  ["Bin A", "Bin A", "host", 1.1, "K1V", 0.45],
                  ["Bin A", "Bin B", "secondary, planet host", 0.2, "M4V", 0.003]],
        "Planets": [PLANET_HEADERS,
                    ["Bin B b", "Bin A", "Bin B", 10.0, "confirmed"],
                    ["Bin A c", "Bin A", "Bin A", 50.0, "strong"],
                    ["Earth", "Sun", "Sun", 365.25, "Solar System reference"]],
    }}


def test_the_loader_reads_every_field_by_header():
    by = {s.name: s for s in nearby_stars(parse_workbook(_workbook()))}
    a = by["Bin A"]
    assert (a.distance_ly, a.l_deg, a.b_deg) == (12.5, 45.0, -10.0)
    assert (a.speed_kms, a.motion_l_deg, a.motion_b_deg) == (30.0, 200.0, 5.0)
    assert (a.radial_velocity_kms, a.total_pm_arcsec_yr) == (-20.0, 0.5)
    assert (a.age_gyr, a.metallicity, a.nickname) == (3.0, -0.2, "Nick")
    assert a.partners == ["Bin B"]
    assert a.planets == ["Bin A c (strong candidate)", "Bin B b"] or \
        sorted(a.planets) == sorted(["Bin A c (strong candidate)", "Bin B b"])
    assert by["Sun"].is_sun and by["Sun"].planets == ["Earth"]
    assert not by["Lone"].has_motion and by["Lone"].has_position


def test_the_primarys_own_luminosity_not_the_planet_hosts():
    # The Systems row's 'Host luminosity' is the planet host's (Bin B, 0.003);
    # the view shows Bin A's own, from the stars tab (alf Cen A carried
    # Proxima's 0.0015 this way).
    a = next(s for s in nearby_stars(parse_workbook(_workbook())) if s.name == "Bin A")
    assert a.luminosity_sun == 0.45 and a.mass_sun == 1.1


def test_a_live_sheet_that_fails_falls_back_to_the_snapshot(monkeypatch):
    from hybrasil.data import catalog_loader
    monkeypatch.delenv("HYBRASIL_DATA_SOURCE", raising=False)
    monkeypatch.delenv("HYBRASIL_NEARBY_SOURCE", raising=False)

    def broken(*a, **k):
        raise RuntimeError("no credential")
    monkeypatch.setattr(catalog_loader, "get_catalog", broken)
    stars, source = load_nearby()
    assert source.startswith("snapshot hybrasil-") and len(stars) >= 360


def test_a_given_catalog_is_used_as_is():
    stars, source = load_nearby(parse_workbook(_workbook()))
    assert source == "sheet test" and len(stars) == 3


# ── the info panel ──────────────────────────────────────────────────────────

def test_the_info_panel_has_every_field_asked_for(view):
    info = view[1]
    rows = {r[0]: r[1] for r in info["TRAPPIST-1"]["rows"]}
    for label in ("Spectral type", "Age", "Mass", "Metallicity [Fe/H]", "Stellar partners",
                  "Planets", "Luminosity", "Speed", "Direction of motion", "U, V, W"):
        assert label in rows, label
    assert rows["Speed"].endswith("km/s") and rows["Direction of motion"].startswith("toward l ")
    assert "TRAPPIST-1 e" in rows["Planets"]


def test_a_star_without_motion_says_why(view):
    # TOI-1256 has a proper motion but no radial velocity anywhere in SIMBAD.
    rows = {r[0]: r for r in view[1]["TOI-1256"]["rows"]}
    assert rows["Speed"][1] == "no data" and "on file" in rows["Speed"][2]


def test_a_star_in_a_multiple_system_names_its_partners(view):
    rows = {r[0]: r for r in view[1]["alf Cen A"]["rows"]}
    assert "Proxima Cen" in rows["Stellar partners"][1]
    assert rows["Luminosity"][1].startswith("1.5")      # A's own, not Proxima's


def test_the_sun_is_named_solar_system_and_is_the_origin(view):
    rows = {r[0]: r[1] for r in view[1][sm.SUN_NAME]["rows"]}
    assert rows["Position"] == "the origin"


# ── the scene ───────────────────────────────────────────────────────────────

def test_each_star_names_its_own_system_for_go_to_system(view):
    info = view[1]
    assert info[sm.SUN_NAME]["goto"] == "solar"
    assert info["alf Cen A"]["goto"] == "alpha-centauri"
    assert info["TRAPPIST-1"]["goto"] == "trappist-1"
    assert info["tau Cet"]["goto"] == "catalog:tau Cet"


def test_every_catalog_system_is_reachable_from_its_star(snapshot_catalog):
    # The ids are the web app's own: every system its index lists that has a
    # star in the view is one "Go to system" can open.
    from tests.test_web_app import _library
    lib = _library(catalog_loader=lambda: snapshot_catalog)
    ids = {e["id"] for e in lib.index()}
    _, info = build_view("nearby-star-motion", snapshot_catalog)
    targets = {e["goto"] for e in info.values() if "goto" in e}
    reachable = targets & ids
    # Proxima is reached as Alpha Centauri; Castor's stars are on the
    # Planetless 4+ Stars tab rather than the Systems tab the view plots.
    assert set(BUILTIN_NAMES) - {"proxima-centauri", "castor"} <= reachable
    assert len(reachable) > 380
    # A star whose planets were all rejected has no system to open, and its panel says so.
    assert "goto" not in info["Kapteyn"] and info["Kapteyn"]["goto_note"] == sm.REFUTED_NOTE
    assert "catalog:Kapteyn" not in ids
    # A star whose "planet" was a companion star opens as its stars (Catalog.star_systems()), and its panel
    # still names the candidate it lost.
    assert info["GJ 680"]["goto"] == "catalog:GJ 680" in ids and "goto_note" not in info["GJ 680"]
    assert any(r[0] == "Rejected candidates" and "GJ 680 b" in r[1] for r in info["GJ 680"]["rows"])


# ── refuted systems: every planet on file was rejected ───────────────────────

def test_a_refuted_system_is_one_with_rejected_candidates_and_nothing_else(stars, snapshot_catalog):
    by = {s.name: s for s in stars}
    refuted = {s.name for s in stars if s.refuted}
    # Derived from the tabs, never a list of names: nothing on a planet tab, something on Rejected candidates,
    # and no stars to open in a planet's place.
    opens = set(snapshot_catalog.hosts()) | set(snapshot_catalog.star_systems())
    assert refuted == {s.name for s in stars
                       if s.rejected and not s.unlikely and s.name not in opens and not s.is_sun}
    # 14: Gliese 48 joined on 13 Dec 2026, GJ 518 on 17 Dec (its Gaia DR4 candidate went to Rejected). A candidate tiered unlikely refutes nothing (below).
    assert len(refuted) == 14 and {"Kapteyn", "GJ 682"} <= refuted
    # HIP 55507, GJ 680 and GJ 773 B left it when star pairs got pages: each "planet" was a companion star.
    # GJ 4113 and APM 89 followed once their pairs were on Multi-stars (data/refuted_pairs/).
    assert not refuted & {"HIP 55507", "GJ 680", "Gaia DR3 4188996885011268608",
                          "Gaia DR3 2052469973468984192", "Gaia DR3 5486916932205092352"}
    assert by["GJ 680"].rejected and not by["GJ 680"].refuted
    # GJ 229 left the list on 25 Nov 2026: its brown dwarf, a planet here, is on file (data/gj229/). It still
    # remembers the two candidates it lost.
    gj229 = by["GJ 229"]
    assert not gj229.refuted and gj229.planets == ["GJ 229 Ba"]
    assert [n for n, _ in gj229.rejected] == ["GJ 229 b", "GJ 229 A c"]
    assert [n for n, _ in by["Kapteyn"].rejected] == ["Kapteyn b", "Kapteyn c"]
    # A system that lost one candidate and kept its planets is not refuted, but remembers the one it lost.
    kept = [s for s in stars if s.rejected and not s.refuted]
    assert kept and all(s.planets or s.unlikely or s.name in opens for s in kept)
    assert not by["tau Cet"].refuted and not by["Sun"].refuted


def test_a_candidate_tiered_unlikely_is_kept_and_refutes_nothing(view, stars, snapshot_catalog):
    # The owner, 15 Dec 2026: refuted is for a system whose every candidate is on the Rejected candidates
    # tab. A row tiered `unlikely` on a planet tab is still a candidate: never drawn, and not a refutation.
    by = {s.name: s for s in stars}
    undrawn = {s.name for s in stars if s.undrawn}
    opens = set(snapshot_catalog.hosts()) | set(snapshot_catalog.star_systems())
    assert undrawn == {s.name for s in stars if s.unlikely and not s.planets and s.name not in opens}
    # The Gaia DR4 hosts of the December 2026 pass: 17, less GJ 518 since 17 Dec 2026.
    assert len(undrawn) == 16 and {"GJ 1128", "AP Col", "Van Maanen 2"} <= undrawn
    assert not any(by[n].refuted for n in undrawn)
    assert all(not r.startswith("tiered unlikely") for s in stars for _, r in s.rejected)
    # Van Maanen 2 lost one candidate to the Rejected tab and keeps an unlikely one: not refuted.
    vm = by["Van Maanen 2"]
    assert [n for n, _ in vm.rejected] == ["Van Maanen 2 b"] and vm.unlikely == ["Van Maanen 2 (Gaia DR4 candidate)"]
    # Each is an ordinary star in the view: no ring, no tick box to wait for, and no system to open.
    info, scene = view[1], view[2]
    drawn = {b["name"]: b for b in scene["bodies"] if b["name"] in undrawn}
    assert set(drawn) == undrawn and not any(b.get("optional") for b in drawn.values())
    assert not {b.get("edge") for b in drawn.values()} & {sm.REFUTED_RING, sm.PLANETLESS_RING}
    assert not any(f"catalog:{n}" in {e.get("goto") for e in info.values()} for n in undrawn)
    for n in undrawn:
        assert info[n]["goto_note"] == sm.UNDRAWN_NOTE and "goto" not in info[n]
    rows = {r[0]: r for r in info["Van Maanen 2"]["rows"]}
    assert rows["Unlikely candidates"][1] == "Van Maanen 2 (Gaia DR4 candidate)"
    assert "not refuted" in rows["Unlikely candidates"][2] and "Van Maanen 2 b" in rows["Rejected candidates"][1]
    assert "Unlikely candidates" not in {r[0] for r in info["Kapteyn"]["rows"]}


def test_a_refuted_system_is_ringed_red_and_waits_for_its_tick_box(view, stars):
    scene = view[2]
    refuted = {s.name for s in stars if s.refuted}
    drawn = [b for b in scene["bodies"] if b.get("optional") == sm.REFUTED_SET]
    assert {b["name"] for b in drawn} == refuted
    assert not any(b.get("mode") for b in drawn) and {b["group"] for b in drawn} == {sm.REFUTED_GROUP}
    # Its class colour inside a red ring: Kapteyn is still an M dwarf's red.
    assert {b["edge"] for b in drawn} == {sm.REFUTED_RING}
    assert next(b for b in drawn if b["name"] == "Kapteyn")["fill"] == sm.CLASS_COLOURS["M"][1]
    # Each keeps its arrows, owned by it, so they show and hide with it.
    assert {ln["owner"] for ln in scene["lines"] if ln.get("owner") in refuted} == {b["name"] for b in drawn
                                                                                  if b.get("drift")}
    # A tick box of its own in the Systems Modeled dropdown, off to begin with.
    box = next(o for o in scene["optionalSets"] if o["key"] == sm.REFUTED_SET)
    assert (box["label"], box["default"], box["count"], box["menu"]) == ("Refuted Systems", False, 14, "systems")
    assert "refuted" in box["title"] and "modes" not in box
    # The title counts them apart, and the five star pairs with no planet with the high star count systems.
    assert "506 systems within 100 ly" in scene["title"] and "(+14 refuted systems on request)" in scene["title"]


def test_the_systems_modeled_dropdown_holds_four_tick_boxes_all_off(view):
    scene = view[2]
    assert scene["optionalMenus"] == {"systems": {"label": "Systems Modeled", "all": "All",
                                                  "base": "Systems with exoplanets or candidates"}}
    assert [(o["key"], o["label"]) for o in scene["optionalSets"]] == [
        (sm.PLANETLESS_SET, "High Star Count Systems"),
        (sm.KNOWN_SET, "All Known Systems within 100 ly"),
        (sm.UNCONFIRMED_KEY, "Unconfirmed Systems (Gaia DR3 only)"),
        (sm.REFUTED_SET, "Refuted Systems")]
    assert all(o["menu"] == "systems" and o["default"] is False and "modes" not in o for o in scene["optionalSets"])
    # Each cloud is its own set, so each has its own box.
    assert [c["optional"] for c in scene["clouds"]] == [sm.KNOWN_SET, sm.UNCONFIRMED_KEY]


def test_only_systems_with_a_planet_or_a_candidate_are_drawn_by_default(view, stars):
    scene = view[2]
    by = {s.name: s for s in stars}
    default = [b["name"] for b in scene["bodies"] if not b.get("optional") and b["name"] != sm.SUN_NAME]
    assert len(default) == 506 and all(by[n].planets or by[n].unlikely for n in default)
    # The Systems tab's star pairs with no planet wait with the high star count systems, ringed like them.
    pairs = {s.name for s in stars if s.has_position and not s.is_sun and not s.planets and not s.refuted
             and not s.undrawn}
    assert len(pairs) == 6 and {"HIP 55507", "GJ 680"} <= pairs
    drawn = {b["name"]: b for b in scene["bodies"] if b["name"] in pairs}
    assert {b["optional"] for b in drawn.values()} == {sm.PLANETLESS_SET}
    assert {b["group"] for b in drawn.values()} == {sm.PLANETLESS_GROUP}
    assert {b["edge"] for b in drawn.values()} == {sm.PLANETLESS_RING}
    # Each keeps its arrows and its page of stars. EO Psc (13 Dec 2026) has no radial velocity, so no motion.
    assert {p for p in pairs if not by[p].has_motion} == {"EO Psc"}
    assert {p for p in pairs if by[p].has_motion} <= {ln["owner"] for ln in scene["lines"] if ln.get("owner")}
    assert view[1]["GJ 680"]["goto"] == "catalog:GJ 680"


def test_a_refuted_systems_panel_says_so_and_names_what_was_rejected(view):
    info = view[1]
    kapteyn = info["Kapteyn"]
    assert kapteyn["goto_note"] == "Exoplanet system recently refuted" and "goto" not in kapteyn
    rows = {r[0]: r for r in kapteyn["rows"]}
    assert rows["Planets"][1] == "none on file"
    assert rows["Rejected candidates"][1].startswith("Kapteyn b (") and "; Kapteyn c (ROTATION)" in rows[
        "Rejected candidates"][1]
    assert "not drawn" in rows["Rejected candidates"][2]
    # A system with planets left keeps its button, and names the candidate it lost.
    kept = next(e for e in info.values() if "goto" in e and any(r[0] == "Rejected candidates" for r in e["rows"]))
    assert "goto_note" not in kept
    # One with nothing rejected has no such row: most of them.
    plain = [e for e in info.values() if not any(r[0] == "Rejected candidates" for r in e["rows"])]
    assert len(plain) > 400 and "Rejected candidates" not in {r[0] for r in info["TRAPPIST-1"]["rows"]}


def test_a_rejected_reason_is_cut_to_its_first_sentence():
    assert sm._rejected_text("X b", "REFUTED. A longer account follows. And more.") == "X b (REFUTED)"
    assert sm._rejected_text("X b", "") == "X b"
    assert sm._rejected_text("X b", "Robertson et al. 2015 call it rotation. More.") == (
        "X b (Robertson et al. 2015 call it rotation)")
    assert len(sm._rejected_text("X b", "word " * 80)) < 175


def test_the_scene_is_in_light_years_in_the_galactic_frame(view):
    scene = view[2]
    assert scene["units"] == "ly"
    assert scene["sky"]["galactic_to_frame"] == [[1, 0, 0], [0, 1, 0], [0, 0, 1]]
    assert scene["groupHeading"] == "Stars by spectral class"


def test_stars_are_grouped_by_class_and_only_the_sun_is_labelled(view):
    scene = view[2]
    sun = [b for b in scene["bodies"] if b["name"] == sm.SUN_NAME]
    assert len(sun) == 1 and sun[0]["label"] and sun[0]["color"] == sm.SUN_COLOUR
    others = [b for b in scene["bodies"] if b["name"] != sm.SUN_NAME and not b.get("optional")]
    assert all(b["group"] and not b["label"] and not b["legend"] for b in others)
    assert {b["group"] for b in others} <= {g for g, _ in sm.CLASS_COLOURS.values()}


def test_arrows_are_owned_and_grouped(view):
    arrows = [l for l in view[2]["lines"] if l.get("owner")]
    assert arrows and all(l["group"] == sm.MOTION_GROUP for l in arrows)
    assert {l["frame"] for l in arrows} == {sm.FRAME_SUN, sm.FRAME_LSR}
    assert {l["name"] for l in view[2]["lines"] if l["legend"]} == {r[0] for r in sm.REFERENCE}


def test_the_scene_offers_the_galaxy_motion_type_button(view):
    mf = view[2]["motionFrames"]
    assert mf["title"] == "Galaxy Motion Type" and mf["default"] == sm.FRAME_SUN
    assert [(o["key"], o["label"]) for o in mf["options"]] == [
        ("sun", "Solar Reference"), ("lsr", "Local Standard of Rest (LSR)")]


# ── Play: the stars slide along their arrows ─────────────────────────────────

def test_play_carries_every_star_to_its_arrows_tip_in_each_frame(view):
    scene = view[2]
    assert scene["drift"]["years"] == sm.ARROW_YEARS and scene["drift"]["steps"] == sm.DRIFT_STEPS
    bodies = {b["name"]: b for b in scene["bodies"]}
    arrows = {(l["owner"], l["frame"]): l["pts"] for l in scene["lines"] if l.get("owner") and l.get("frame")}
    assert arrows
    for (owner, frame), pts in arrows.items():
        b = bodies[owner]
        tip = [b["pos"][k] + b["drift"][frame][k] for k in range(3)]
        assert tip == pytest.approx(pts[3:6], abs=0.02), (owner, frame)     # the arrow's second point is its tip
    # No arrow, no drift: a star with no measured motion, and the Sun relative to itself, stay put.
    for name, b in bodies.items():
        assert set(b.get("drift", {})) == {f for (o, f) in arrows if o == name}, name


def test_play_offers_the_future_the_past_and_both(view):
    # The arrow beside Play: now to 50,000 years ahead (the default), as far back to now, or both.  `from` and
    # `to` are in units of the arrow's span, so the past is the same drift run backwards and needs no new data.
    drift = view[2]["drift"]
    assert drift["default"] == sm.DRIFT_FUTURE
    assert [(r["key"], r["from"], r["to"]) for r in drift["ranges"]] == [
        (sm.DRIFT_FUTURE, 0, 1), (sm.DRIFT_PAST, -1, 0), (sm.DRIFT_BOTH, -1, 1)]
    assert [r["label"] for r in drift["ranges"]] == [
        "Now \u2192 +50,000 yr", "\u221250,000 yr \u2192 Now", "\u221250,000 yr \u2192 +50,000 yr"]


def test_a_cloud_point_drifts_to_its_arrows_tip_or_not_at_all():
    from hybrasil.data.nearby_loader import known_nearby
    cat = parse_workbook(_sourced_workbook())
    clouds = sm.known_clouds(known_nearby(cat))
    for c in clouds:
        for frame, _ in sm.MOTION_FRAMES:
            assert len(c["drift"][frame]) == len(c["pos"])
    sure = clouds[0]
    seg = sure["arrows"][sm.FRAME_SUN]
    tip = [sure["pos"][k] + sure["drift"][sm.FRAME_SUN][k] for k in range(3)]
    assert tip == pytest.approx(seg[3:6], abs=0.02)


def test_the_panels_give_the_lsr_motion(view):
    sun = {r[0]: r for r in view[1][sm.SUN_NAME]["rows"]}
    assert sun["Speed (LSR)"][1] == "18.04 km/s" and "solar apex" in sun["Direction (LSR)"][2]
    star = {r[0]: r for r in view[1]["TRAPPIST-1"]["rows"]}
    assert star["Speed (LSR)"][1].endswith("km/s") and star["Direction (LSR)"][1].startswith("toward l ")


# ── the planetless systems, behind their button ─────────────────────────────

def test_every_planetless_system_is_offered_with_a_position_and_a_motion(view):
    from hybrasil.data.nearby_loader import load_planetless_nearby
    extra = load_planetless_nearby()
    assert len(extra) == 80 and all(s.planetless and s.has_position and s.has_motion for s in extra)
    opt = [b for b in view[2]["bodies"] if b.get("optional") == sm.PLANETLESS_SET]
    # ...and the Systems tab's six star pairs with no planet beside them.
    assert {s.name for s in extra} <= {b["name"] for b in opt} and len(opt) == len(extra) + 6


def test_the_planetless_set_is_one_ringed_group_off_by_default(view):
    sets = [o for o in view[2]["optionalSets"] if o["key"] == sm.PLANETLESS_SET]
    assert sets == [{"key": sm.PLANETLESS_SET, "label": "High Star Count Systems", "default": False, "count": 86,
                     "menu": "systems", "title": sets[0]["title"]}]
    opt = [b for b in view[2]["bodies"] if b.get("optional") == sm.PLANETLESS_SET]
    assert {b["group"] for b in opt} == {sm.PLANETLESS_GROUP}
    assert {b["edge"] for b in opt} == {sm.PLANETLESS_RING} and all(b["fill"] for b in opt)
    assert "+86 high star count systems on request" in view[2]["title"]
    # The Systems-tab count in the title is its systems with a planet (426 rows; 12 refuted and 5 star pairs apart).
    assert "506 systems within 100 ly" in view[2]["title"]


def test_a_planetless_systems_arrows_are_owned_by_it(view):
    names = {b["name"] for b in view[2]["bodies"] if b.get("optional") == sm.PLANETLESS_SET}
    arrows = [l for l in view[2]["lines"] if l.get("owner") in names]
    # One per frame, for every system with a motion: EO Psc (an SB2, added 13 Dec 2026) has no radial velocity on file.
    assert len(arrows) == 2 * (len(names) - 1) and "EO Psc" not in {l["owner"] for l in arrows}
    assert all(l["group"] == sm.MOTION_GROUP for l in arrows)


def test_a_planetless_systems_panel_and_go_to_system(view):
    info = view[1]
    castor = {r[0]: r for r in info["alf Gem"]["rows"]}
    # Cc, a brown dwarf, is a planet since 7 Oct 2026 (docs/hybrasil-instructions.md section 6).
    assert castor["Also known as"][1].split("; ")[0] == "Castor" and castor["System"][1] == "6 stars, 1 planet (brown dwarf)"
    assert castor["Speed"][1].endswith("km/s") and castor["Planets"][1] == "0 confirmed, 1 candidate: alf Gem Cc (ambiguous candidate)"
    assert {r[0]: r for r in info["1 Hya"]["rows"]}["System"][1] == "6 stars, no known planet"
    # Castor opens as the featured Castor; every other system as itself.
    assert info["alf Gem"]["goto"] == "castor"
    assert info["GJ 570"]["goto"] == "planetless:GJ 570"


def test_planetless_kinematics_are_the_tabs_own_columns():
    from hybrasil.data.planetless_loader import parse_planetless
    head = ["System / Host", "Star (component)", "Role in system", "Node type", "Mass (M-sun)", "Distance (ly)",
            "Stellar Class", "Galactic longitude l (deg)", "Galactic latitude b (deg)", "Space velocity (km/s)",
            "Motion toward l (deg, heliocentric)", "Motion toward b (deg, heliocentric)",
            "Radial velocity (km/s)", "Kinematics source"]
    rows = [["X", "X A", "host (most massive star)", "star", 1.0, 20.0, "G2V", 10.0, -5.0, 30.0, 200.0, 4.0,
             -12.0, "RV: MSC; PM: MSC"],
            ["X", "X B", "star", "star", 0.5, 20.0, "M1V", "", "", "", "", "", "", ""]]
    from hybrasil.data.nearby_loader import planetless_nearby
    (s,) = planetless_nearby(parse_planetless({"tabs": {"Planetless 4+ Stars": [head] + rows}}))
    assert (s.name, s.distance_ly, s.l_deg, s.b_deg, s.speed_kms, s.motion_l_deg, s.motion_b_deg) == \
        ("X", 20.0, 10.0, -5.0, 30.0, 200.0, 4.0)
    assert s.radial_velocity_kms == -12.0 and s.partners == ["X B"] and s.system_id == "planetless:X"
    assert s.mass_sun == 1.0 and s.kinematics_source == "RV: MSC; PM: MSC"


# ── the unclassified objects of the Known within 100ly tab ─────────────────

KNOWN_HEADERS = ["System / Host", "Nickname (IAU)", "Plotted", "Last Updated", "Distance (ly)",
                 "Radial velocity (km/s)", "Total proper motion, μ (arcsec/yr)", "Space velocity (km/s)",
                 "Galactic longitude l (deg)", "Galactic latitude b (deg)", "Motion toward l (deg, heliocentric)",
                 "Motion toward b (deg, heliocentric)", "Kinematics source"]


def _known_workbook():
    wb = _workbook()
    wb["tabs"]["Known within 100ly"] = [
        KNOWN_HEADERS,
        ["Bin A", "", True, "2026-09-28", 12.5, -20.0, 0.5, 30.0, 45.0, -10.0, 200.0, 5.0, "RV: Gaia DR3"],
        ["Faint 1", "", False, "2026-10-08", 20.0, 15.0, 0.3, 40.0, 100.0, 20.0, 10.0, -5.0,
         "RV: Gaia DR3; PM: Gaia DR3"],
        ["Faint 2", "", False, "2026-10-08", 30.0, "", 1.2, "", 200.0, -30.0, "", "", "RV: none found; PM: Gaia DR3"],
        ["Bin B", "", False, "2026-09-28", 12.5, "", "", "", 45.0, -10.0, "", "", ""],     # drawn as Bin A's star
        ["No position", "", False, "2026-09-28", 50.0, "", "", "", "", "", "", "", ""],
    ]
    return wb


def test_the_known_tabs_unplotted_rows_are_read_and_nothing_drawn_twice():
    from hybrasil.data.nearby_loader import known_nearby
    cat = parse_workbook(_known_workbook())
    known = {s.name: s for s in known_nearby(cat)}
    # Plotted rows and an unplotted row any other tab draws (Bin B, a Stars-tab component) are left out.
    assert set(known) == {"Faint 1", "Faint 2", "No position"}
    f1, f2 = known["Faint 1"], known["Faint 2"]
    assert f1.known and (f1.distance_ly, f1.l_deg, f1.b_deg, f1.speed_kms) == (20.0, 100.0, 20.0, 40.0)
    assert (f1.motion_l_deg, f1.motion_b_deg, f1.radial_velocity_kms) == (10.0, -5.0, 15.0)
    assert f2.has_position and not f2.has_motion and f2.total_pm_arcsec_yr == 1.2
    assert not known["No position"].has_position
    # It is still never a source of systems.
    assert "Faint 1" not in cat.system_rows and "faint1" not in cat.stars_by_component


def test_the_known_objects_are_one_purple_cloud_behind_their_own_button():
    from hybrasil.data.nearby_loader import known_nearby
    cat = parse_workbook(_known_workbook())
    fig = sm.build_star_motion_figure(nearby_stars(cat), "sheet test", (), known_nearby(cat))
    scene = figure_to_scene(fig)
    (c,) = scene["clouds"]
    assert c["key"] == c["optional"] == sm.KNOWN_SET and c["color"] == sm.UNCLASSIFIED_COLOUR
    assert [r[0] for r in c["info"]] == ["Faint 1", "Faint 2"]           # only objects with a position
    assert len(c["pos"]) == 6 and c["moving"] == 1
    # Positions as every star's: distance along (l, b).
    assert c["pos"][:3] == [round(x, 3) for x in sm.position_ly(known_nearby(cat)[0])]
    # One arrow (three segments, six points) per frame, for the one object with a velocity, the LSR one
    # being its heliocentric velocity plus the Sun's.
    assert {k: len(v) for k, v in c["arrows"].items()} == {sm.FRAME_SUN: 18, sm.FRAME_LSR: 18}
    f1 = known_nearby(cat)[0]
    for frame, v in ((sm.FRAME_SUN, sm.velocity_kms(f1)), (sm.FRAME_LSR, sm.velocity_lsr_kms(f1))):
        base, tip = c["arrows"][frame][0:3], c["arrows"][frame][3:6]
        length = math.dist(base, tip)
        assert length == pytest.approx(math.sqrt(sum(x * x for x in v)) * sm.LY_PER_KMS, abs=0.02)
    # Its tick box is off by default and counts the cloud.
    opt = next(o for o in scene["optionalSets"] if o["key"] == sm.KNOWN_SET)
    assert (opt["label"], opt["default"], opt["count"], opt["menu"]) == ("All Known Systems within 100 ly",
                                                                         False, 2, "systems")
    assert "+2 unclassified objects on request" in scene["title"]
    # Nothing unconfirmed, so no box for it.
    assert sm.UNCONFIRMED_KEY not in [o["key"] for o in scene["optionalSets"]]
    assert {b["name"] for b in scene["bodies"]} == {sm.SUN_NAME, "Bin A", "Lone"}
    # The info row the viewer builds the panel from, and the sources it indexes into.
    f2 = c["info"][1]
    assert f2[:4] == ["Faint 2", 30.0, 200.0, -30.0] and f2[4] is None and f2[8] == 1200.0
    assert c["sources"][f2[9]] == "RV: none found; PM: Gaia DR3"


def test_no_known_objects_means_no_cloud():
    from hybrasil.data.nearby_loader import load_nearby
    stars, source = load_nearby()
    scene = figure_to_scene(sm.build_star_motion_figure(stars, source))
    assert scene["clouds"] == []


def test_no_planetless_systems_means_no_button():
    from hybrasil.data.nearby_loader import load_nearby
    stars, source = load_nearby()
    scene = figure_to_scene(sm.build_star_motion_figure(stars, source))
    # With no tab systems the set holds the Systems tab's own star pairs alone; no cloud, no box for one.
    assert [(o["key"], o["count"]) for o in scene["optionalSets"]] == [(sm.PLANETLESS_SET, 6), (sm.REFUTED_SET, 14)]
    assert {b.get("optional") for b in scene["bodies"]} == {None, sm.PLANETLESS_SET, sm.REFUTED_SET}
    assert not scene["clouds"]


def test_a_star_system_scene_is_unchanged():
    from hybrasil.data.builtin_systems import get_builtin_system
    from hybrasil.figures import build_figure
    from hybrasil.mechanics.units import J2000
    scene = figure_to_scene(build_figure(get_builtin_system("trappist-1"), J2000, J2000 + 5, frames=3))
    assert scene["units"] == "AU" and scene["groupHeading"] is None
    assert scene["motionFrames"] is None
    # Its optional sets are the photosynthesis rings and the reference orbits, menu features of lines,
    # and the 3D heatmap switch, which redraws the bands and adds nothing.
    assert [o["key"] for o in scene["optionalSets"]] == ["photosynthesis", "reference-neptune", "reference-earth",
                                                         "reference-mercury", "heatmap3d"]
    assert {o["menu"] for o in scene["optionalSets"]} == {"features"}
    assert not any("group" in b or "optional" in b for b in scene["bodies"])
    assert not any("owner" in l or "group" in l or "frame" in l
                   for l in scene["lines"] if not l.get("optional"))


# ── registration ────────────────────────────────────────────────────────────

def test_it_is_registered_as_a_featured_view():
    assert list(FEATURED_VIEWS) == ["nearby-star-motion"]
    assert FEATURED_VIEWS["nearby-star-motion"][0] == "Nearby Stellar Motion"


def test_the_web_app_lists_and_serves_it():
    from tests.test_web_app import _library
    lib = _library(use_catalog=False)
    entry = next(e for e in lib.index() if e["id"] == "nearby-star-motion")
    assert entry["featured"] and entry["name"] == "Nearby Stellar Motion"
    p = lib.scene("nearby-star-motion")
    assert p["scene"]["units"] == "ly" and "TRAPPIST-1" in p["body_info"]
    assert "snapshot" in p["scene"]["title"]


# ── sources: where each star is on record ───────────────────────────────────

def test_every_star_and_planetless_system_links_a_catalog_that_lists_it(view):
    # The Sun aside, every panel's Sources opens with at least one 'Exists:' link (data/existence/ wrote the
    # identifier columns, 9 Oct 2026): SIMBAD, Gaia DR3, CNS5, the MSC or the NASA Exoplanet Archive.
    info = view[1]
    missing = [n for n, e in info.items() if n != sm.SUN_NAME
               and not any(lbl.startswith("Exists: ") for lbl, _ in e.get("sources", []))]
    assert not missing, missing[:10]
    assert len(info) > 500                                           # Systems stars and planetless systems both
    tau = dict(s[:2] for s in info["tau Cet"]["sources"])
    assert any(lbl.startswith("Exists: SIMBAD") for lbl in tau)
    assert any(lbl.startswith("Exists: NASA Exoplanet Archive") for lbl in tau)
    assert any(lbl.startswith(("Radial velocity", "Proper motion")) for lbl in tau)
    assert info[sm.SUN_NAME]["sources"][0][0].startswith("Motion: Schönrich")


def test_a_planetless_system_is_on_record_in_the_multiple_star_catalog(view):
    planetless = [e for e in view[1].values() if any("Planetless 4+ Stars tab" in r[2] for r in e["rows"])]
    assert len(planetless) >= 70
    for e in planetless:
        assert any(lbl.startswith("Exists: Multiple Star Catalog") for lbl, _ in e["sources"])


SOURCE_HEADERS = ["Gaia DR3 source_id", "SIMBAD main_id", "CNS5 id", "Existence", "Kinematics refs"]


def _sourced_workbook():
    wb = _known_workbook()
    tab = wb["tabs"]["Known within 100ly"]
    ids = {"Faint 1": ["111", "* fnt 1", "CNS5 7", "confirmed: SIMBAD, CNS5, Gaia DR3",
                       "RV: Gaia DR3; PM: 2007A&A...474..653V"],
           "Faint 2": ["222", "", "", "unconfirmed: only cited in Gaia DR3 (fidelity_v2 0.03)", "PM: Gaia DR3"]}
    tab[0] = tab[0] + SOURCE_HEADERS
    for r in tab[1:]:
        r += ids.get(r[0], [""] * 5)
    return wb


def test_the_known_tabs_source_columns_are_read_by_header():
    from hybrasil.data.nearby_loader import known_nearby
    known = {s.name: s for s in known_nearby(parse_workbook(_sourced_workbook()))}
    f1, f2 = known["Faint 1"], known["Faint 2"]
    assert (f1.gaia_id, f1.simbad_id, f1.cns5_id) == ("111", "* fnt 1", "CNS5 7")
    assert f1.kinematics_refs == "RV: Gaia DR3; PM: 2007A&A...474..653V"
    assert not f1.existence_unconfirmed and f2.existence_unconfirmed


def test_objects_only_gaia_lists_are_an_aquamarine_cloud_behind_the_same_button():
    from hybrasil.data.nearby_loader import known_nearby
    cat = parse_workbook(_sourced_workbook())
    scene = figure_to_scene(sm.build_star_motion_figure(nearby_stars(cat), "sheet test", (), known_nearby(cat)))
    sure, doubt = scene["clouds"]
    assert (sure["color"], doubt["color"]) == (sm.UNCLASSIFIED_COLOUR, "#7FFFD4")
    assert (sure["optional"], doubt["optional"]) == (sm.KNOWN_SET, sm.UNCONFIRMED_KEY)
    assert [r[0] for r in sure["info"]] == ["Faint 1"] and [r[0] for r in doubt["info"]] == ["Faint 2"]
    assert doubt["name"] == "Existence unconfirmed (Gaia DR3 only)"
    assert doubt["slug"] == ["Existence unconfirmed", "Rests on Gaia DR3 alone"] and "slug" not in sure
    # A tick box each: what a curated catalog lists, and what only Gaia DR3 does.
    boxes = {o["key"]: o for o in scene["optionalSets"]}
    assert boxes[sm.KNOWN_SET]["count"] == boxes[sm.UNCONFIRMED_KEY]["count"] == 1
    assert "aquamarine" in boxes[sm.UNCONFIRMED_KEY]["title"] and "purple" in boxes[sm.KNOWN_SET]["title"]
    # A point's links are its template with its ids swapped in, as the viewer does it.
    row = sure["info"][0]
    assert row[11:14] == ["111", "* fnt 1", "7"]
    tmpl = sure["linkTemplates"][row[10]]
    from hybrasil.data import star_sources as ss
    filled = [[lbl.replace("@GAIA@", "111").replace("@SIMBAD@", "* fnt 1").replace("@CID@", "7"),
               url.replace("%40GAIA%40", "111").replace("%40SIMBAD%40", "%2A%20fnt%201").replace("%40CID%40", "7")]
              for lbl, url in tmpl]
    assert filled == ss.existence_sources(simbad_id="* fnt 1", gaia_id="111", cns5_id="7") + \
        ss.kinematics_sources("RV: Gaia DR3; PM: 2007A&A...474..653V", gaia_id="111")
    assert doubt["existence"][doubt["info"][0][14]].endswith("(fidelity_v2 0.03)")


def test_the_snapshots_unconfirmed_objects_are_all_doubtful_gaia_sources(view):
    clouds = {c["key"]: c for c in view[2]["clouds"]}
    doubt, sure = clouds[sm.UNCONFIRMED_KEY], clouds[sm.KNOWN_SET]
    assert len(doubt["info"]) == 756
    import re
    fid = [float(re.search(r"fidelity_v2 ([\d.]+)", doubt["existence"][r[14]]).group(1)) for r in doubt["info"]]
    assert max(fid) < 0.5
    # Every one has a Gaia DR3 row and nothing independent of it: for 67, SIMBAD holds an entry, under the
    # Gaia name but for 4 real stars of other surveys that only Gaia puts this near, and CNS5, compiled from Gaia,
    # holds 5 of them too. Every purple point has a curated catalog.
    assert all(r[11] for r in doubt["info"])
    named = [r for r in doubt["info"] if r[12]]
    other = [r for r in named if r[12] != f"Gaia DR3 {r[11]}"]
    assert (len(named), len(other)) == (67, 4)
    assert all(f"a real star ({r[12]}), but only Gaia DR3" in doubt["existence"][r[14]] for r in other)
    in_cns5 = [r for r in doubt["info"] if r[13]]
    assert len(in_cns5) == 5 and all("compiled from Gaia" in doubt["existence"][r[14]] for r in in_cns5)
    assert all(sure["existence"][r[14]].startswith("confirmed:") for r in sure["info"])
    assert all(any(l.startswith("Exists: ") for l, _ in sure["linkTemplates"][r[10]]) for r in sure["info"])
