# SPDX-FileCopyrightText: 2026 Cade Summers
# SPDX-License-Identifier: AGPL-3.0-or-later
"""The orbit integrator behind the Nearest Galaxies view's Play (mechanics/galactic_orbits.py).

The maths on its own, then the model checked against the workbook: the Milky Way it builds turns
at the tab's rotation speed, and the near satellites come as close to it as their papers say.
What the view does with the paths is tests/test_galaxies_view.py's.
"""

import math

import numpy as np
import pytest

from hybrasil.data.galaxies_loader import load_galaxies
from hybrasil.mechanics import galactic_orbits as go
from hybrasil.viz import galaxies as gx

MW_HALO, MW_STARS = 1.08e12, 6.08e10


def _milky_way():
    return go.Host("Milky Way", (0, 0, 0), (0, 0, 0), go.milky_way_parts(MW_HALO, MW_STARS))


# ── the parts ───────────────────────────────────────────────────────────────

def test_a_halo_holds_its_mass_inside_r200_and_pulls_as_a_point_beyond_it():
    halo = go.NFW(MW_HALO, 10.0)
    r200 = go.r200_kpc(MW_HALO)
    assert r200 == pytest.approx(211.6, abs=0.5)
    for r in (r200, 2 * r200, 10 * r200):
        a = halo.acceleration(np.array([[r, 0.0, 0.0]]))[0]
        assert a[0] == pytest.approx(-go.G_KPC * MW_HALO / r ** 2, rel=1e-9) and a[1] == a[2] == 0
    # Inside, less than the whole mass pulls; a more concentrated halo holds more of it near the centre.
    inner = lambda c: -go.NFW(MW_HALO, c).acceleration(np.array([[20.0, 0.0, 0.0]]))[0, 0]
    assert inner(10.0) < go.G_KPC * MW_HALO / 400 and inner(14.0) > inner(10.0)


def test_each_part_pulls_toward_its_centre_and_falls_off_as_a_point_mass_far_away():
    far = np.array([[3000.0, 4000.0, 0.0]])
    for part in (go.Hernquist(1e10, 0.5), go.MiyamotoNagai(5e10, 3.0, 0.28)):
        a = part.acceleration(far)[0]
        assert np.linalg.norm(a) == pytest.approx(go.G_KPC * part.mass_sun / 5000.0 ** 2, rel=2e-3)
        assert a @ far[0] < 0
    # A disc pulls harder toward its plane than a sphere of the same mass would.
    above = np.array([[0.0, 0.0, 2.0]])
    disc, ball = go.MiyamotoNagai(5e10, 3.0, 0.28), go.Hernquist(5e10, 3.28)
    assert disc.acceleration(above)[0, 2] < 0 and disc.acceleration(above)[0, 0] == 0
    assert abs(disc.acceleration(np.array([[8.0, 0.0, 1.0]]))[0, 2]) > abs(ball.acceleration(np.array([[8.0, 0.0, 1.0]]))[0, 2])


# ── the integrator ──────────────────────────────────────────────────────────

def test_a_circular_orbit_stays_circular():
    mw = _milky_way()
    v = mw.circular_speed_kms(8.0)
    o = go.integrate([mw], [(8.0, 0.0, 0.0)], [(0.0, v, 0.0)])
    r = np.linalg.norm(o.tracers[:, 0], axis=1)
    assert r.min() == pytest.approx(8.0, rel=1e-4) and r.max() == pytest.approx(8.0, rel=1e-4)
    assert np.abs(o.tracers[:, 0, 2]).max() < 1e-9
    # 500 Myr at that speed is a little over two laps.
    laps = v * go.KPC_PER_MYR_PER_KMS * 500 / (2 * math.pi * 8.0)
    assert 2.0 < laps < 2.6


def test_the_samples_run_from_the_past_through_today_to_the_future():
    mw = _milky_way()
    start, vel = (30.0, 5.0, -12.0), (40.0, 150.0, 90.0)
    o = go.integrate([mw], [start], [vel], span_myr=500, sample_myr=2.5)
    assert len(o.times_myr) == 401 and o.now == 200 and o.times_myr[o.now] == 0
    assert o.times_myr[0] == -500 and o.times_myr[-1] == 500
    assert o.tracers[o.now, 0] == pytest.approx(start) and o.hosts[o.now, 0] == pytest.approx((0, 0, 0))
    # One sample on, it has gone where its velocity points.
    step = (o.tracers[o.now + 1, 0] - o.tracers[o.now, 0]) / (2.5 * go.KPC_PER_MYR_PER_KMS)
    assert step == pytest.approx(vel, rel=0.05)


def test_run_backward_it_is_the_same_orbit_with_the_velocity_turned_round():
    mw = _milky_way()
    start, vel = (30.0, 5.0, -12.0), (40.0, 150.0, 90.0)
    o = go.integrate([mw], [start], [vel])
    back = go.integrate([mw], [start], [tuple(-c for c in vel)])
    assert back.tracers[::-1] == pytest.approx(o.tracers, abs=1e-9)


def test_about_the_discs_axis_the_angular_momentum_is_kept():
    mw = _milky_way()
    start, vel = np.array((30.0, 5.0, -12.0)), np.array((40.0, 150.0, 90.0))
    fine = go.integrate([mw], [start], [vel], step_myr=0.5, sample_myr=0.5)
    p = fine.tracers[:, 0]
    v = (p[2:] - p[:-2]) / (2 * 0.5 * go.KPC_PER_MYR_PER_KMS)        # central differences
    lz = p[1:-1, 0] * v[:, 1] - p[1:-1, 1] * v[:, 0]
    assert lz == pytest.approx(start[0] * vel[1] - start[1] * vel[0], rel=2e-3)


def test_a_finer_step_gives_the_same_path():
    mw = _milky_way()
    args = ([mw], [(30.0, 5.0, -12.0)], [(40.0, 150.0, 90.0)])
    a = go.integrate(*args, step_myr=0.5)
    b = go.integrate(*args, step_myr=0.125)
    assert a.tracers == pytest.approx(b.tracers, abs=0.05)             # kpc, over 500 Myr


def test_two_hosts_fall_toward_each_other():
    a = go.Host("A", (0, 0, 0), (0, 0, 0), go.halo_parts(1e12))
    b = go.Host("B", (700.0, 0, 0), (0, 0, 0), go.halo_parts(3e12))
    o = go.integrate([a, b], [], [])
    gap = o.hosts[:, 1, 0] - o.hosts[:, 0, 0]
    assert gap[o.now] == 700 and gap[-1] < 700 and gap[0] == pytest.approx(gap[-1])
    # The lighter one moves three times as far.
    assert o.hosts[-1, 0, 0] == pytest.approx(-3 * (o.hosts[-1, 1, 0] - 700.0), rel=1e-6)
    assert o.tracers.shape == (401, 0, 3)


# ── the model against the workbook ──────────────────────────────────────────

@pytest.fixture(scope="module")
def galaxies():
    return load_galaxies()


def test_the_model_milky_way_turns_at_the_tabs_rotation_speed(galaxies):
    """MW_CONCENTRATION is not a looked-up value: it is what makes this true."""
    home = next(g for g in galaxies if gx.is_home(g))
    mw = go.Host(home.name, (0, 0, 0), (0, 0, 0), go.milky_way_parts(home.halo_mass_sun, home.stellar_mass_sun))
    assert home.rotation_kms == 229.0
    assert mw.circular_speed_kms(go.SUN_R0_KPC) == pytest.approx(home.rotation_kms, abs=2.0)
    # And the tab's distance to the galactic centre is the R0 its velocities were computed with.
    assert home.distance_gc_kly == pytest.approx(go.SUN_R0_KPC * gx.KLY_PER_KPC, abs=0.01)


def test_the_near_satellites_come_as_close_as_their_papers_say(galaxies):
    """Each paper used a potential of its own, so this is agreement to a quarter, for the satellites
    whose orbit is short enough to pass its nearest point inside the modelled billion years."""
    paths = gx.orbit_paths(galaxies)
    home = np.array(paths["Milky Way"])
    by = {g.name: g for g in galaxies}
    for name in ("Draco II", "Segue 1", "Triangulum II", "Segue 2", "Willman 1", "Pegasus IV"):
        d = np.linalg.norm(np.array(paths[name]) - home, axis=1)
        assert d.min() == pytest.approx(by[name].pericentre_kly, rel=0.25), name
        assert d.min() < 0.9 * d[len(d) // 2], name                # the closest point is in the window, not at its edge
