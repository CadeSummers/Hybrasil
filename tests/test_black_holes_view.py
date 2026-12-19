# SPDX-FileCopyrightText: 2026 Cade Summers
# SPDX-License-Identifier: AGPL-3.0-or-later
"""Nearest Black Holes: the two tabs read (data/black_holes_loader.py) and drawn (viz/black_holes.py).

What the loader returns, what the figure holds and what the three.js scene carries; what the page
then draws is tests/test_browser.py's.
"""

import json
import math
from pathlib import Path

import pytest

from hybrasil.data.black_holes_loader import (CANDIDATE_TAB, CONFIRMED_TAB, NOT_DRAWN, black_hole_table,
                                              load_black_holes, parse_black_holes)
from hybrasil.data.snapshot import load_snapshot_workbook
from hybrasil.views import FEATURED_VIEWS, LISTED_VIEWS, build_view, system_kind
from hybrasil.viz import black_holes as bh
from hybrasil.viz.three_viewer import figure_to_scene
from tests.corrections import corrected

KEY = "nearest-black-holes"
M63 = "M63 (NGC 5055) nucleus"
PLAN = Path(__file__).resolve().parents[1] / "data" / "nearest_black_holes" / "plan.json"
LENS = PLAN.parents[1] / "microlensing_black_hole_2026_12"


@pytest.fixture(scope="module")
def holes():
    return load_black_holes()


@pytest.fixture(scope="module")
def built():
    fig, info = build_view(KEY)
    return fig, info, figure_to_scene(fig)


def _body(scene, name):
    return next(b for b in scene["bodies"] if b["name"] == name)


def _all(holes):
    return [h for rows in holes.values() for h in rows]


# ── the tabs ────────────────────────────────────────────────────────────────

def test_the_two_tabs_load_ranked_nearest_first(holes):
    assert {k: len(v) for k, v in holes.items()} == {"confirmed": 125, "candidate": 97}
    for tab, rows in holes.items():
        assert [h.rank for h in rows] == list(range(1, len(rows) + 1)), tab
        d = [h.distance_ly for h in rows]
        assert d == sorted(d) and all(h.tab == tab for h in rows), tab
    names = [h.name for h in _all(holes)]
    assert len(set(names)) == len(names)                 # Gaia BH1 is on the confirmed tab only


def test_the_tabs_are_what_the_writer_wrote(holes):
    plans = {p["tab"]: p for p in json.loads(PLAN.read_text(encoding="utf-8"))}
    for key, tab in (("confirmed", CONFIRMED_TAB), ("candidate", CANDIDATE_TAB)):
        plan = corrected(plans[tab])
        col = {h: i for i, h in enumerate(plan["headers"])}
        rows = [r for r in plan["rows"] if r[col["Status"]] not in NOT_DRAWN]
        if key == "candidate":                           # moved here from the confirmed tab, 17 Dec 2026
            assert holes[key][-1].name == M63
            assert holes[key][-1].distance_ly == next(r for r in plans[CONFIRMED_TAB]["rows"] if r[0] == M63)[
                plans[CONFIRMED_TAB]["headers"].index("Distance (ly)")]
        added = {**_dr4(), **_lens()}                    # on 18 Dec 2026, and on 19 Dec 2026
        drawn = [h for h in holes[key] if h.name != M63 and h.name not in added]
        assert [h.name for h in drawn] == [r[0] for r in rows]
        for h, r in zip(drawn, rows):
            assert h.status == r[col["Status"]] and h.mass_class == r[col["Mass class"]], h.name
            if h.name in EARLIER:                        # Gaia DR4's values since 19 Dec 2026: the test below
                continue
            assert h.distance_ly == pytest.approx(r[col["Distance (ly)"]]), h.name
            assert (h.mass_msun or "") == (r[col["Mass (Msun)"]] and pytest.approx(r[col["Mass (Msun)"]])), h.name


# Gaia BH1 to BH3 held their discovery papers' values until 19 Dec 2026 (data/gaia_bh1_bh3_and_proxima_2026_12/):
# name -> (mass in Suns, period in days, distance in parsecs) as each row held them, and still says it did.
EARLIER = {"Gaia BH1": (9.62, 185.59, 477), "Gaia BH2": (8.94, 1276.7, 1160), "Gaia BH3": (32.7, 4253.1, 590.6)}


def _dr4(first_three=False):
    """Name -> archive row, for the rows Gaia DR4 added (data/gaia_dr4_black_holes/): solid ones new, and uncertain.
    `first_three`: instead, the three that were on the tab already and took the archive's values on 19 Dec 2026."""
    import csv
    path = PLAN.parents[1] / "gaia_dr4_black_holes" / "gaiadr4_bh_two_body_orbit.csv"
    out = {}
    for r in csv.DictReader(open(path, encoding="utf-8")):
        n = int(r["gaia_black_hole_candidate_id"][-3:])
        if first_three:
            if r["confidence_level"] == "1" and n <= 3:
                out[f"Gaia BH{n}"] = r
        elif r["confidence_level"] == "1" and n > 3:
            out[f"Gaia BH{n}"] = r
        elif r["confidence_level"] == "2":
            out[r["gaia_black_hole_candidate_id"]] = r
    return out


def _lens():
    """Name -> the paper's Table 3 row, for the one microlensing black hole added (data/microlensing_black_hole_2026_12/):
    its "golden" sample. The silver and bronze candidates of the table were not."""
    import csv
    return {r["lens"]: r for r in csv.DictReader(open(LENS / "paper_table3.csv", encoding="utf-8")) if r["sample"] == "golden"}


def test_gaia_bh1_to_bh3_hold_gaia_dr4s_values_and_say_what_they_held_before(holes):
    first = _dr4(first_three=True)
    by_name = {h.name: h for h in holes["confirmed"]}
    assert set(first) == set(EARLIER)
    for name, r in first.items():
        h, (mass, period, pc) = by_name[name], EARLIER[name]
        corrected_parallax = float(r["parallax"]) - float(r["tentative_parallax_bias"])
        assert h.distance_pc == pytest.approx(1000 / corrected_parallax, rel=1e-4), name
        assert h.distance_ly == pytest.approx(h.distance_pc * 3.261563777, rel=1e-5), name
        assert h.period_days == pytest.approx(float(r["period"]), rel=1e-6), name
        assert h.mass_msun == pytest.approx(float(r["m2"]), rel=1e-3), name
        # Drawn where the new distance puts it, in the direction it always had.
        assert (h.x_ly ** 2 + h.y_ly ** 2 + h.z_ly ** 2) ** 0.5 == pytest.approx(h.distance_ly, rel=1e-4), name
        assert "2612.04279" in h.source and any("arxiv.org/abs/2612.04279" in link[1] for link in h.links), name
        # What the row held until then is still on it: the old mass beside the new, and all three in Checked.
        assert f"{mass} ±" in h.mass_detail and f"{pc} pc" in h.basis, name
        assert f"EARLIER VALUES, held until then: {mass} Msun, {period} d, {pc} pc" in h.checked, name
        assert h.status == "Confirmed" and h.confirmed
    # None changed place: Gaia BH1 is still the third nearest, Gaia BH3 the fifth, Gaia BH2 the fourteenth.
    assert {n: by_name[n].rank for n in EARLIER} == {"Gaia BH1": 3, "Gaia BH3": 5, "Gaia BH2": 14}


def test_gaia_dr4s_black_holes_are_on_the_tabs_as_its_archive_table_has_them(holes):
    dr4 = _dr4()
    by_name = {h.name: h for h in _all(holes)}
    assert len(dr4) == 23 + 29 and set(dr4) <= set(by_name)
    for name, r in dr4.items():
        h = by_name[name]
        solid = r["confidence_level"] == "1"
        assert h.tab == ("confirmed" if solid else "candidate") and h.status == ("Confirmed" if solid else "Gaia DR4 candidate")
        corrected_parallax = float(r["parallax"]) - float(r["tentative_parallax_bias"])
        assert h.distance_pc == pytest.approx(1000 / corrected_parallax, rel=1e-4), name
        assert h.period_days == pytest.approx(float(r["period"]), rel=1e-6), name
        assert (h.mass_msun is None) == (not r["m2"]) and (not r["m2"] or h.mass_msun == pytest.approx(float(r["m2"]), rel=1e-3))
        assert "2612.04279" in h.source and any("arxiv.org/abs/2612.04279" in link[1] for link in h.links), name
    assert holes["confirmed"][0].name == "Gaia BH21"       # the nearest known, the paper says
    assert bh.group_key(by_name["Gaia-BHOI-099"]) == "gaia dr4 candidate"


def test_a_refuted_candidate_and_a_mass_ceiling_stay_on_the_tab_undrawn(holes, built):
    table = black_hole_table(load_snapshot_workbook(), "candidate")
    kept = {table.text(r, "candidate"): r for r in table.rows if table.text(r, "status") in NOT_DRAWN}
    by_status = [sum(1 for r in kept.values() if table.text(r, "status") == s) for s in NOT_DRAWN]
    assert by_status == [44, 8]
    drawn = {b["name"] for b in built[2]["bodies"]}
    for name, r in kept.items():
        assert table.number(r, "distance rank") is None and table.text(r, "checked"), name
        assert name not in {h.name for h in _all(holes)} and name not in drawn, name


def test_every_row_is_where_its_direction_and_distance_put_it(holes):
    for h in _all(holes):
        assert bh.has_position(h), h.name
        l, b = math.radians(h.l_deg), math.radians(h.b_deg)
        want = [h.distance_ly * math.cos(b) * math.cos(l), h.distance_ly * math.cos(b) * math.sin(l),
                h.distance_ly * math.sin(b)]
        assert [h.x_ly, h.y_ly, h.z_ly] == pytest.approx(want, rel=1e-4, abs=1e-3 * h.distance_ly), h.name


def test_confirmed_means_the_confirmed_tab_and_nothing_on_the_candidates_tab(holes):
    assert all(h.confirmed for h in holes["confirmed"])
    assert not any(h.confirmed for h in holes["candidate"])
    assert {h.status for h in holes["candidate"]} == {"Survey candidate", "Likely spurious", "Targeted candidate", "Gaia DR4 candidate",
                                                      "Model-dependent candidate", "Disputed candidate"}
    assert {h.mass_class for h in holes["confirmed"]} == set(bh.SYMBOL)
    assert all(h.links and h.checked and h.source for h in _all(holes))


def test_a_workbook_without_the_tabs_has_no_black_holes():
    assert parse_black_holes({"tabs": {}, "title": "empty"}, "confirmed") == []


# ── the view ────────────────────────────────────────────────────────────────

def test_it_is_a_listed_view_of_a_kind_of_its_own():
    assert KEY in LISTED_VIEWS and KEY not in FEATURED_VIEWS
    assert LISTED_VIEWS[KEY][0] == bh.VIEW_NAME
    assert system_kind(KEY) == "black-holes"


def test_the_web_app_lists_it_under_black_holes_and_serves_it():
    from tests.test_web_app import _library
    lib = _library()
    entry = next(e for e in lib.index() if e["id"] == KEY)
    assert entry["kind"] == "black-holes" and entry["view"] and not entry["featured"] and entry["n_bodies"] == 0
    assert "Cygnus X-1" in entry["aliases"]
    payload = lib.scene(KEY)
    assert payload["scene"]["units"] == "Mly" and "Cygnus X-1" in payload["body_info"]


def test_the_scene_is_in_mly_about_the_sun(built, holes):
    _, _, scene = built
    far = max(h.distance_ly for h in _all(holes))
    assert scene["units"] == "Mly"
    # The Milky Way is behind it, for looks (themes.OPTIONAL_GALACTIC_SKY).
    assert scene["sky"]["optional"] and scene["sky"]["galactic_to_frame"] == [[1, 0, 0], [0, 1, 0], [0, 0, 1]]
    assert scene["half"] == pytest.approx(far * bh.MLY_PER_LY * bh.MARGIN)
    assert scene["half"] * 60 < 1e6                      # inside the camera's fixed depth range
    assert _body(scene, "Solar System")["pos"] == [0.0, 0.0, 0.0]
    assert len(scene["bodies"]) == 125 + 97 + 1
    # Nothing here moves: no Play.
    assert not scene.get("drift") and not scene.get("pulses") and not scene.get("motionFrames")


def test_a_candidate_is_hollow_and_a_confirmed_black_hole_is_filled(built, holes):
    _, _, scene = built
    shape = {bh.STELLAR: None, bh.INTERMEDIATE: "diamond", bh.SUPERMASSIVE: "square"}
    for h in _all(holes):
        body = _body(scene, h.name)
        assert (body["fill"] is None) == (h.tab == "candidate"), h.name
        assert body.get("shape") == shape[h.mass_class], h.name
        assert body["pos"] == pytest.approx([c * bh.MLY_PER_LY for c in (h.x_ly, h.y_ly, h.z_ly)]), h.name
        assert body["groupTitle"] == bh.group_of(h)[0]
        if h.tab == "candidate":
            # A ring, as a candidate planet is: an edge in the group's colour, never small enough to close up.
            assert body["edge"] == bh.group_of(h)[1] and body["size"] >= bh.RING_SIZE and body["border"] > 0
        else:
            assert body["fill"] == bh.group_of(h)[1] and body["edge"] is None
    assert sum(1 for b in scene["bodies"] if b["fill"] is None) == 97


def test_the_legend_groups_are_standing_then_mass_class(built, holes):
    _, _, scene = built
    seen = list(dict.fromkeys(b["groupTitle"] for b in scene["bodies"] if b.get("groupTitle")))
    assert seen == [t for t, _ in bh.GROUPS.values()]
    count = lambda title: sum(1 for b in scene["bodies"] if b.get("groupTitle") == title)
    assert [count(t) for t in seen] == [57, 7, 61, 29, 48, 2, 5, 13]
    assert bh.group_of(next(h for h in holes["candidate"] if h.name == "V Puppis tertiary"))[0] == \
        "Candidates: single studies"


def test_the_map_opens_at_true_distances_with_andromedas_distance_drawn(built):
    _, _, scene = built
    sets = {o["key"]: o for o in scene["optionalSets"]}
    assert list(sets) == [bh.COMPRESS_SET, bh.LINES_SET, bh.ANDROMEDA_SET, bh.SIZE_SET]
    assert all(o["menu"] == "features" for o in sets.values())
    assert [o["default"] for o in sets.values()] == [False, False, True, False]
    # Andromeda's distance: one sphere round the Sun, at the distance of the galaxy's own black hole.
    (ring,) = [ln for ln in scene["lines"] if ln.get("optional") == bh.ANDROMEDA_SET]
    m31 = next(b for b in scene["bodies"] if b["name"] == bh.ANDROMEDA_NUCLEUS)
    # A reference of its own: it belongs to the Sun, not to Andromeda's black hole.
    assert ring["owner"] == bh.SUN_NAME and "2.45 million light years" in ring["label"]
    pts = ring["pts"]
    pts = [pts[i:i + 3] for i in range(0, len(pts), 3)] if isinstance(pts[0], (int, float)) else pts
    assert all(math.hypot(*q) == pytest.approx(math.hypot(*m31["pos"]), rel=1e-4) for q in pts)
    assert scene["compress"] == {"set": bh.COMPRESS_SET, "r0": bh.COMPRESS_R0_MLY}
    shells = [ln for ln in scene["lines"] if ln.get("compressOnly")]
    assert len(shells) == len(bh.SHELLS)
    sight = [ln for ln in scene["lines"] if ln.get("optional") == bh.LINES_SET]
    assert len(sight) == 125 + 97 and all(ln["owner"] for ln in sight)


def test_size_by_mass_grows_with_the_mass_and_skips_a_row_without_one(built, holes):
    _, _, scene = built
    by = {h.name: h for h in _all(holes)}
    assert scene["altSize"] == {"set": bh.SIZE_SET}
    heavy = max(holes["confirmed"], key=lambda h: h.mass_msun or 0)
    assert _body(scene, heavy.name)["altSize"] > _body(scene, "Cygnus X-1")["altSize"] > 0
    lo, hi = bh.SIZE_RANGE
    for b in scene["bodies"]:
        h = by.get(b["name"])
        if h is None:
            continue
        assert ("altSize" in b) == bool(h.mass_msun), h.name
        if "altSize" in b:
            assert lo <= b["altSize"] <= hi and (h.confirmed or b["altSize"] >= bh.RING_SIZE)


def test_the_panel_says_what_a_black_hole_is(built):
    _, info, _ = built
    rows = {r[0]: r for r in info["Gaia BH1"]["rows"]}
    assert rows["Status"][1] == "Confirmed" and rows["Mass class"][1] == "Stellar mass"
    # Gaia DR4's distance and mass since 19 Dec 2026; what the row held before is in the panel too.
    assert rows["Distance rank"][1] == "3 of 125" and rows["Distance"][1] == "1,543 light years"
    assert rows["Mass"][1] == "8.69 Suns" and "Companion" in rows and "Orbital period" in rows
    assert "9.62 ± 0.18" in rows["Mass"][2] and "477 pc" in rows["Distance"][2]
    assert "EARLIER VALUES, held until then: 9.62 Msun, 185.59 d, 477 pc" in " ".join(rows["Checked"][1:])
    assert any(s[0].startswith("Discovery, earlier values: El-Badry et al. 2023") for s in info["Gaia BH1"]["sources"])
    assert info["Gaia BH1"]["sources"] and all(s[1].startswith("http") for s in info["Gaia BH1"]["sources"])
    hollow = {r[0]: r for r in info["Gaia DR3 4318384355378007424"]["rows"]}
    assert hollow["Status"][1] == "Likely spurious" and "hollow" in hollow["Status"][2]
    assert hollow["Distance rank"][1] == "1 of 97" and hollow["Mass"][1] == "Unmeasured"
    assert "likely spurious" in hollow["Checked"][2]
    far = {r[0]: r for r in info["NGC 4486B nucleus"]["rows"]}
    assert far["Distance"][1] == "53.8 million light years" and far["Mass"][1] == "398 million Suns"
    assert info["Solar System"]["goto"]


def test_izanamisia_is_the_paper_s_lens_at_the_archive_s_position(built, holes):
    """Added 19 Dec 2026 (data/microlensing_black_hole_2026_12/): the second isolated black hole, after
    OGLE-2011-BLG-0462. Mass and distance are Table 3 of arXiv:2612.06217; the position is the lensed star's."""
    import csv
    _, info, scene = built
    by = {h.name: h for h in holes["confirmed"]}
    ((name, paper),) = _lens().items()
    star = next(csv.DictReader(open(LENS / "gaia_dr4_source.csv", encoding="utf-8")))
    lens, first = by[name], by["OGLE-2011-BLG-0462"]
    assert name == "Izanamisia" and paper["sample"] == "golden" and paper["dr4_source_id"] == star["source_id"]
    assert lens.confirmed and lens.mass_class == bh.STELLAR and lens.system == first.system == "Isolated lens"
    assert lens.mass_msun == float(paper["mass_msun"]) and lens.distance_pc == 1000 * float(paper["d_l_kpc"])
    assert (lens.ra_deg, lens.dec_deg) == pytest.approx((float(star["ra"]), float(star["dec"])), abs=1e-8)
    assert (lens.l_deg, lens.b_deg) == pytest.approx((float(star["l"]), float(star["b"])), abs=1e-4)
    assert star["source_id"] in lens.notes and star["source_id"] in lens.position_source
    assert lens.rank + 1 == first.rank and not lens.companion and lens.period_days is None
    assert lens.sheet_rank is None and "PREPRINT" in lens.checked           # not on the owner's sheet; not refereed
    assert _body(scene, name)["fill"] and _body(scene, name)["groupTitle"] == "Confirmed: stellar mass"
    rows = {r[0]: r for r in info[name]["rows"]}
    assert rows["Distance rank"][1] == f"{lens.rank} of 125" and rows["Distance"][1] == "4,925 light years"
    assert rows["Mass"][1] == "5.44 Suns" and rows["Found by"][1] == "Astrometric microlensing"
    assert "Companion" not in rows and "Orbital period" not in rows
    found = [s for s in info[name]["sources"] if len(s) < 3]
    assert [s[1] for s in found[:2]] == ["https://arxiv.org/abs/2612.06217", "https://arxiv.org/abs/2612.04044"]
    assert found[-1][0] == "Hybrasil dataset: 100 Nearest Black Holes"


def test_a_disputed_claim_in_a_cluster_is_a_hollow_diamond_with_the_case_against_it(built, holes):
    _, info, scene = built
    disputed = [h for h in holes["candidate"] if h.status == "Disputed candidate" and h.name != M63]
    assert len(disputed) == 12 and all(h.mass_class == bh.INTERMEDIATE and not h.confirmed for h in disputed)
    assert all(h.sheet_rank is None and "DISPUTED" in h.checked and h.mass_msun for h in disputed)
    # No farther than the farthest black hole on either tab; G1 in Andromeda is the farthest of them.
    far = max(h.distance_ly for h in holes["confirmed"])
    assert max(disputed, key=lambda h: h.distance_ly).name.startswith("G1 ") and all(h.distance_ly <= far for h in disputed)
    for h in disputed:
        body = _body(scene, h.name)
        assert body["fill"] is None and body["shape"] == "diamond" and body["groupTitle"] == "Candidates: disputed"
    g1 = {r[0]: r for r in info["G1 (Mayall II, M31 cluster)"]["rows"]}
    assert g1["Status"][1] == "Disputed candidate" and "hollow" in g1["Status"][2]
    assert g1["Mass"][1] == "18,000 Suns" and g1["Distance"][1] == "2.54 million light years"
    assert "0.73 Mpc" in g1["Distance"][2] and "Baumgardt et al. 2003" in g1["Checked"][2]
    omega = {r[0]: r for r in info["Omega Centauri (NGC 5139) centre"]["rows"]}
    assert omega["Mass"][1] == "8,200 Suns" and "At least" in omega["Mass"][2]
