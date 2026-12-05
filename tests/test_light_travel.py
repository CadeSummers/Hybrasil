# SPDX-FileCopyrightText: 2026 Cade Summers
# SPDX-License-Identifier: AGPL-3.0-or-later
"""The Sun's past light cone (mechanics/light_travel.py): how far light that arrives today still had
to go, a time ago.  It is what Nearest Bursts' Play places each burst's light with."""

import importlib.util
from pathlib import Path

import pytest

from hybrasil.data.bursts_loader import load_bursts
from hybrasil.mechanics import light_travel as lt


def _research():
    path = Path(__file__).resolve().parents[1] / "data" / "bursts" / "research.py"
    spec = importlib.util.spec_from_file_location("bursts_research", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


@pytest.fixture(scope="module")
def table():
    return lt.cone_table()


def test_the_cosmology_is_the_burst_tabs_own():
    """It is written twice: here, and where the tabs' distances and times were computed."""
    r = _research()
    assert (lt.H0_KMS_PER_MPC, lt.OMEGA_M, lt.MLY_PER_MPC, lt.C_KMS) == (r.H0, r.OM, r.MLY_PER_MPC, r.C_KMS)
    for z in (0.001, 0.0337, 0.2, 0.55):
        assert lt.comoving_mly(z) == pytest.approx(r.comoving_mly(z), rel=1e-12)
        assert lt.lookback_years(z) == pytest.approx(r.lookback_myr(z) * 1e6, rel=1e-12)
        assert lt.redshift_at(lt.comoving_mly(z)) == pytest.approx(z, rel=1e-9)


def test_the_table_is_the_light_cone_and_reaches_past_every_burst(table):
    assert len(table) == lt.TABLE_POINTS
    assert all(a[0] < b[0] and a[1] < b[1] for a, b in zip(table, table[1:]))
    far = max(b.distance_mly for rows in load_bursts().values() for b in rows)
    assert table[-1][1] > 1.5 * far
    # Space was smaller when the light set out, so it has further to go than its travel time times c
    # (to the 1e-5 by which the tabs' two rounded constants, 977.8 and 3.26156, disagree).
    assert all(mly * lt.LY_PER_MLY >= years * (1 - 2e-5) for years, mly in table)
    assert table[-1][1] * lt.LY_PER_MLY > 1.5 * table[-1][0]


def test_nearby_light_covers_a_light_year_a_year(table):
    assert lt.remaining_mly(49.0, table) == pytest.approx(49.0e-6)
    assert lt.travel_years(0.0284, table) == pytest.approx(28_400.0, rel=1e-5)
    assert lt.remaining_mly(0.0, table) == 0.0 and lt.remaining_mly(-3.0, table) == 0.0
    # The table takes over where it starts, with no step.
    t0 = table[0][0]
    assert lt.remaining_mly(t0 * 1.0001, table) == pytest.approx(lt.remaining_mly(t0, table), rel=2e-4)


def test_the_two_lookups_undo_each_other_and_follow_the_integrals(table):
    for z in (1e-5, 0.003, 0.05, 0.3, 0.55, 1.0):
        years, mly = lt.lookback_years(z), lt.comoving_mly(z)
        assert lt.remaining_mly(years, table) == pytest.approx(mly, rel=3e-4)
        assert lt.travel_years(mly, table) == pytest.approx(years, rel=3e-4)
        assert lt.travel_years(lt.remaining_mly(years, table), table) == pytest.approx(years, rel=1e-9)


def test_every_bursts_tab_time_is_its_distances_travel_time(table):
    """Play sends light for the time the cone gives its distance; the tab's Light-travel time is that,
    to the tab's rounding of the two (a distance kept from the owner's sheet is within 0.2% of its
    redshift's, test_bursts_view)."""
    for rows in load_bursts().values():
        for b in rows:
            assert b.lookback_myr is not None, b.name
            assert lt.travel_years(b.distance_mly, table) / 1e6 == pytest.approx(b.lookback_myr, rel=6e-3), b.name
