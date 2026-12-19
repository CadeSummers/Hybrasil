# SPDX-FileCopyrightText: 2026 Cade Summers
# SPDX-License-Identifier: AGPL-3.0-or-later
"""The built-in systems' bodies are where the sky has them.

The December 2026 check found Earth 105 degrees from its real place, the giant planets' moons drawn out of their
planets' equators, and phases that were typed in wrong. Each test here compares with something the table does not
hold: a JPL Horizons position, a planet's pole, or a transit time from a second paper.
"""
import math

import pytest

from hybrasil.data.builtin_systems import J2000, _m_at_j2000, get_builtin_system
from hybrasil.mechanics.kepler import elements_to_cartesian

DEC_2026 = 2461391.5


def _bodies(key):
    return {b.name: b for b in get_builtin_system(key).bodies}


def _unit(v):
    n = math.hypot(*v)
    return [c / n for c in v]


def _angle(a, b):
    return math.degrees(math.acos(max(-1.0, min(1.0, sum(x * y for x, y in zip(_unit(a), _unit(b)))))))


def _normal(el):
    i, node = math.radians(el.inclination), math.radians(el.longitude_of_ascending_node)
    return [math.sin(i) * math.sin(node), -math.sin(i) * math.cos(node), math.cos(i)]


# Ecliptic J2000 vectors from JPL Horizons, 17 Dec 2026, about the body's parent, AU: at J2000 and on 17 Dec 2026.
HORIZONS = {
    "Earth": (0.1, (-0.17714, 0.96724, -4.0853e-06), (0.091401, 0.97989, -6.3234e-05)),
    "Eris": (0.2, (88.393, 30.765, -26.094), (85.045, 39.762, -17.171)),
    "Moon": (8, (-0.0019493, -0.0018381, 0.00024246), (0.0025868, -0.00036865, 0.00011712)),
    "Io": (1, (0.0026719, 0.00086409, 7.1279e-05), (9.0008e-05, -0.0028091, -0.00010049)),
    "Europa": (1.5, (-0.0037517, -0.0023798, -0.00012002), (-0.0021229, 0.003909, 7.4499e-05)),
    "Ganymede": (1, (-0.0054904, -0.0045815, -0.000231), (0.0047975, -0.0052844, -0.00013175)),
    "Callisto": (1, (0.002173, 0.012382, 0.00043286), (0.0022818, 0.012335, 0.00041708)),
    "Titan": (2, (-0.006329, 0.0051262, -0.0020252), (0.00616, -0.0047024, 0.0018119)),
    "Triton": (4, (-0.001375, 0.0008293, 0.0017447), (0.0015539, -0.00047412, -0.0017278)),
}


@pytest.mark.parametrize("name", HORIZONS)
def test_a_body_is_where_horizons_has_it(name):
    tolerance, at_j2000, now = HORIZONS[name]
    el = _bodies("solar")[name].elements
    assert _angle(elements_to_cartesian(el, J2000), at_j2000) < 0.6
    assert _angle(elements_to_cartesian(el, DEC_2026), now) < tolerance


@pytest.mark.parametrize("moon,planet", [("Io", "Jupiter"), ("Europa", "Jupiter"), ("Ganymede", "Jupiter"),
                                         ("Callisto", "Jupiter"), ("Titan", "Saturn")])
def test_a_regular_moon_orbits_in_its_planets_equator(moon, planet):
    b = _bodies("solar")
    assert _angle(_normal(b[moon].elements), b[planet].pole) < 1.5


def test_triton_goes_round_neptune_backwards():
    b = _bodies("solar")
    assert _angle(_normal(b["Triton"].elements), b["Neptune"].pole) == pytest.approx(157, abs=2)


# Agol et al. 2021, Table 2: t0, BJD - 2450000.
TRAPPIST_1_T0 = {"b": 7257.55044, "c": 7258.58728, "d": 7257.06768, "e": 7257.82771, "f": 7257.07426,
                 "g": 7257.71462, "h": 7249.60676}


@pytest.mark.parametrize("planet,t0", TRAPPIST_1_T0.items())
def test_a_trappist_1_planet_is_in_front_of_its_star_at_its_transit(planet, t0):
    x, y, z = elements_to_cartesian(_bodies("trappist-1")["TRAPPIST-1" + planet].elements, 2450000 + t0)
    assert z > 0 and math.hypot(x, y) < 0.01 * z         # z is toward Earth; the star's disc is at least this wide


# Moutou et al. 2026 (NASA Exoplanet Archive), a later and independent fit than the one the table uses.
@pytest.mark.parametrize("planet,tc,within_deg", [("e", 2455500.2546, 5), ("b", 2455495.595, 1),
                                                  ("c", 2455491.23, 10), ("f", 2455236.4, 10)])
def test_55_cancris_phases_agree_with_a_second_paper(planet, tc, within_deg):
    pos = elements_to_cartesian(_bodies("55-cancri")["55 Cancri " + planet].elements, tc)
    assert _angle(pos, (0, 0, 1)) < 6.41 + within_deg    # the plane is tilted 6.41 deg from the line of sight


def test_the_conjunction_phase_of_a_circular_orbit_is_plain_arithmetic():
    assert _m_at_j2000(J2000, 10.0, 0.0, 90.0) == pytest.approx(0.0, abs=1e-9)
    assert _m_at_j2000(J2000 + 2.5, 10.0, 0.0, 90.0) == pytest.approx(270.0)


def test_the_two_drawings_of_proxima_hold_the_same_planets():
    a, p = _bodies("alpha-centauri"), _bodies("proxima-centauri")
    for n in "bcd":
        x, y = a["Proxima Centauri " + n], p["Proxima Centauri " + n]
        assert (x.elements, x.radius_km, x.mass_kg) == (y.elements, y.radius_km, y.mass_kg)
