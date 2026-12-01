# SPDX-FileCopyrightText: 2026 Cade Summers
# SPDX-License-Identifier: AGPL-3.0-or-later
"""The 100 Nearest Galaxies tab: galaxies ranked by distance out to M31, read by its own loader only.

These read the snapshot in `data/` (27 Nov 2026, revised 30 Nov; `data/nearest_galaxies/`).
"""
import math

import pytest

from hybrasil.data import snapshot
from hybrasil.data.catalog_loader import build_tables, classify_tables, parse_workbook
from hybrasil.data.galaxies_loader import TAB, galaxies_table, parse_galaxies
from hybrasil.mechanics.orientation import galactic_unit

from tests.test_catalog_loader import make_workbook

TYPES = {"SB", "SA", "Irr", "dIrr", "dSph", "UFD", "dE", "cE", "dTrans"}


@pytest.fixture(scope="module")
def workbook():
    return snapshot.load_snapshot_workbook()


@pytest.fixture(scope="module")
def galaxies(workbook):
    return parse_galaxies(workbook)


@pytest.fixture(scope="module")
def ranked(galaxies):
    return [g for g in galaxies if g.rank is not None]


def test_every_galaxy_is_ranked_nearest_first(galaxies, ranked):
    assert ranked == galaxies and len(ranked) >= 100
    assert [g.rank for g in ranked] == list(range(1, len(ranked) + 1))
    distances = [g.distance_kly for g in ranked]
    assert distances == sorted(distances)
    assert ranked[0].name == "Milky Way" and ranked[0].distance_kly == 0
    assert 2000 < ranked[-1].distance_kly < 3000


def test_the_ranking_runs_past_the_hundredth_to_the_parent_of_rows_on_the_tab(ranked):
    # M31 is not among the nearest hundred, and galaxies that are orbit it: the tab ends on it,
    # with every galaxy between ranked too.
    last = ranked[-1]
    assert last.name == "Andromeda Galaxy (M31)" and last.rank > 100
    assert last.name in {g.parent for g in ranked[:100]}
    assert all("Beyond the nearest 100" in g.notes for g in ranked[100:])
    assert not any("Beyond the nearest 100" in g.notes for g in ranked[:100])


def test_a_compact_system_with_a_case_for_a_galaxy_is_listed_as_disputed(galaxies):
    # The owner's decision of 30 Nov 2026: Balbinot 1 and Eridanus III stand as Draco II does.
    by_name = {g.name: g for g in galaxies}
    for name in ("Draco II", "Tucana III", "Cetus II", "Balbinot 1", "Eridanus III"):
        assert by_name[name].confidence.startswith("disputed"), name
        assert by_name[name].parent == "Milky Way", name


def test_ngc_6822_is_not_at_the_top_of_its_published_range(galaxies):
    # The database's 1,860 kly (Higgs et al. 2021) was replaced on 30 Nov 2026.
    g = next(g for g in galaxies if g.name.startswith("NGC 6822"))
    assert 1550 < g.distance_kly < 1720
    assert "Parada" in g.sources["distance source"]
    want = [g.distance_kly * c for c in galactic_unit(g.l_deg, g.b_deg)]
    assert math.dist(want, (g.x_kly, g.y_kly, g.z_kly)) < 2e-3 * g.distance_kly


def test_every_galaxy_can_be_placed(galaxies):
    for g in galaxies:
        assert g.has_position, g.name
        if g.name == "Milky Way":
            continue
        want = [g.distance_kly * c for c in galactic_unit(g.l_deg, g.b_deg)]
        assert math.dist(want, (g.x_kly, g.y_kly, g.z_kly)) < 2e-3 * g.distance_kly, g.name
        errors = (g.distance_err_minus_kly, g.distance_err_plus_kly)
        assert all(e is None or e > 0 for e in errors), g.name


def test_every_galaxy_says_what_it_is(galaxies):
    for g in galaxies:
        assert g.type in TYPES, (g.name, g.type)
        assert g.confidence.split(":")[0] in {"confirmed", "candidate", "disputed"}, (g.name, g.confidence)
        assert g.parent, g.name
    assert sum(g.confirmed for g in galaxies) >= 80
    assert not all(g.confirmed for g in galaxies)            # the faintest are candidates still


def test_a_satellite_names_a_parent_that_is_on_the_tab(galaxies):
    names = {g.name for g in galaxies}
    for g in galaxies:
        if g.parent.startswith("none") or g.parent == "Triangulum Galaxy (M33)":    # M33 lies beyond the hundred
            continue
        assert g.parent in names, (g.name, g.parent)
        assert g.distance_parent_kly is not None and g.distance_parent_kly > 0, g.name


def test_motion_is_there_where_it_was_measured(galaxies):
    moving = [g for g in galaxies if g.radial_velocity_kms is not None]
    assert len(moving) >= 80
    for g in moving:
        assert g.redshift == pytest.approx(g.radial_velocity_kms / 299792.458, rel=1e-3, abs=1e-7)
        assert g.blueshifted == (g.radial_velocity_kms < 0)
    # M31 approaches the Sun; most of that is the Sun's own orbit, and the rest-frame value is smaller.
    m31 = next(g for g in galaxies if g.name == "Andromeda Galaxy (M31)")
    assert m31.blueshifted and abs(m31.radial_velocity_gsr_kms) < abs(m31.radial_velocity_kms)
    for g in galaxies:
        if g.has_velocity:
            assert math.hypot(*g.velocity_gc_kms) == pytest.approx(g.speed_gc_kms, abs=0.2), g.name
    assert sum(g.has_velocity for g in galaxies) >= 50


def test_an_upper_limit_is_a_limit_not_a_value():
    wb = make_workbook()
    wb["tabs"][TAB] = [["Galaxy", "Distance rank", "Distance (kly)", "Velocity dispersion (km/s)", "Age (Gyr)"],
                       ["Faint One", 1, 70.4, "< 2.6", "> 12"]]
    (g,) = parse_galaxies(wb)
    assert g.velocity_dispersion_kms is None and g.upper_limits == {"velocity_dispersion_kms": 2.6}
    assert g.age_gyr is None and g.lower_limits == {"age_gyr": 12.0}


def test_the_tab_is_not_a_systems_tab(workbook, galaxies):
    table = galaxies_table(workbook)
    assert table is not None and table.title == TAB
    roles = classify_tables(build_tables(workbook))
    assert TAB not in {t.title for group in roles.values() for t in group}
    catalog = parse_workbook(workbook)
    assert not {g.name for g in galaxies} & set(catalog.system_rows)


def test_a_workbook_without_the_tab_has_no_galaxies():
    assert parse_galaxies(make_workbook()) == []
