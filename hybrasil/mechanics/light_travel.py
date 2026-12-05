# SPDX-FileCopyrightText: 2026 Cade Summers
# SPDX-License-Identifier: AGPL-3.0-or-later
"""How far light still has to go: the Sun's past light cone in an expanding universe.

The Nearest Bursts view draws each source where it is now, at its comoving distance, and Play
sends its light from there to the Sun.  Light that arrives today was, a time t ago, at the
comoving distance

    chi(t) = c * integral over the last t of dt' / a(t')

from here, whatever sent it: every burst seen in our era rides one shrinking sphere, and a
source "fires" when the sphere reaches it.  For a short t, chi is just c * t.

The cosmology is the burst tabs' (data/bursts/research.py): flat, H0 70 km/s/Mpc, Omega_m 0.3.
`tests/test_light_travel.py` holds the two copies together.

Python integrates and ships `cone_table()`; the viewer only interpolates it (`remaining_mly()`
and `travel_years()` are what its two lookups do).  See docs/architecture/bursts.md, "Play".
"""
from __future__ import annotations

import math

H0_KMS_PER_MPC = 70.0
OMEGA_M = 0.3
C_KMS = 299792.458
MLY_PER_MPC = 3.26156
# 1 / H0 in years for H0 = 1 km/s/Mpc: 977.8 Gyr, the figure the burst tabs were built with.
HUBBLE_YEARS = 977.8e9
LY_PER_MLY = 1.0e6

# The table's reach.  Nearer than Z_MIN (about 14,000 light years) chi is c * t to a part in a
# million; Z_MAX is past the farthest burst on the tabs (z about 0.55).
Z_MIN, Z_MAX, TABLE_POINTS = 1.0e-6, 1.5, 160


def _e(z: float) -> float:
    return math.sqrt(OMEGA_M * (1.0 + z) ** 3 + 1.0 - OMEGA_M)


def _simpson(f, z: float, n: int = 2000) -> float:
    h = z / n
    return sum((1 if i in (0, n) else (4 if i % 2 else 2)) * f(i * h) for i in range(n + 1)) * h / 3.0


def comoving_mly(z: float) -> float:
    """Comoving distance to redshift z, in million light years: where the source is now."""
    return _simpson(lambda x: 1.0 / _e(x), z) * C_KMS / H0_KMS_PER_MPC * MLY_PER_MPC


def lookback_years(z: float) -> float:
    """How long light from redshift z has travelled, in years."""
    return _simpson(lambda x: 1.0 / ((1.0 + x) * _e(x)), z) * HUBBLE_YEARS / H0_KMS_PER_MPC


def redshift_at(mly: float) -> float:
    """The redshift whose comoving distance is `mly`."""
    lo, hi = 0.0, 10.0
    for _ in range(80):
        mid = (lo + hi) / 2.0
        lo, hi = (mid, hi) if comoving_mly(mid) < mly else (lo, mid)
    return lo


def cone_table() -> list[tuple[float, float]]:
    """(years ago, comoving Mly still to go) along the past light cone, evenly spaced in log z."""
    step = math.log(Z_MAX / Z_MIN) / (TABLE_POINTS - 1)
    zs = [Z_MIN * math.exp(i * step) for i in range(TABLE_POINTS)]
    return [(lookback_years(z), comoving_mly(z)) for z in zs]


def _lookup(table, x: float, col: int) -> float:
    """Interpolate the other column at `x` in column `col`, straight in log-log; c * t below the table."""
    other = 1 - col
    if x <= table[0][col]:
        return x / LY_PER_MLY if col == 0 else x * LY_PER_MLY
    lo, hi = 0, len(table) - 1
    if x >= table[hi][col]:
        lo = hi - 1
    else:
        while hi - lo > 1:
            mid = (lo + hi) // 2
            lo, hi = (mid, hi) if table[mid][col] <= x else (lo, mid)
    a, b = table[lo], table[lo + 1]
    f = (math.log(x) - math.log(a[col])) / (math.log(b[col]) - math.log(a[col]))
    return math.exp(math.log(a[other]) + f * (math.log(b[other]) - math.log(a[other])))


def remaining_mly(years: float, table) -> float:
    """How far, in comoving Mly, light that arrives in `years` still has to go.  0 once it is here."""
    return 0.0 if years <= 0 else _lookup(table, years, 0)


def travel_years(mly: float, table) -> float:
    """How long light takes from a source now `mly` away: the inverse of `remaining_mly`."""
    return 0.0 if mly <= 0 else _lookup(table, mly, 1)
