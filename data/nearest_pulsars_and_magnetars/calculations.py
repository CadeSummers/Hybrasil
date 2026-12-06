# SPDX-FileCopyrightText: 2026 Cade Summers
# SPDX-License-Identifier: AGPL-3.0-or-later
"""The functions CALCULATIONS.md describes, rewritten from that description (5 Dec 2026).

The owner's own `code/calculations.py` did not arrive with the research files (see
validation.md, "The files as they arrived"). This is the same arithmetic, checked two ways:
`test_calculations.py` (the owner's test, which did arrive) and `research.py`, which
recomputes every derived column of the owner's files with it.
"""
from __future__ import annotations

import math

LY_PER_KPC = 3261.563777
C_KM_S = 299792.458
SECONDS_PER_YEAR = 365.25 * 86400
MOMENT_OF_INERTIA = 1e45            # g cm^2

# ICRS to galactic, the standard rotation (Hipparcos, ESA 1997, vol. 1, eq. 1.5.11)
_TO_GALACTIC = (
    (-0.0548755604162154, -0.8734370902348850, -0.4838350155487132),
    (+0.4941094278755837, -0.4448296299600112, +0.7469822444972189),
    (-0.8676661490190047, -0.1980763734312015, +0.4559837761750669),
)


def geometry(ra_deg: float, dec_deg: float, distance_ly: float | None = None) -> dict:
    """Unit direction, galactic l and b, and the scaled positions where a distance is given."""
    a, d = math.radians(ra_deg), math.radians(dec_deg)
    u = (math.cos(d) * math.cos(a), math.cos(d) * math.sin(a), math.sin(d))
    g = tuple(sum(row[i] * u[i] for i in range(3)) for row in _TO_GALACTIC)
    out = {
        "galactic_l_deg": math.degrees(math.atan2(g[1], g[0])) % 360.0,
        "galactic_b_deg": math.degrees(math.asin(max(-1.0, min(1.0, g[2])))),
        "ux": u[0], "uy": u[1], "uz": u[2],
    }
    if distance_ly is not None:
        for k, v in zip(("x_ly", "y_ly", "z_ly"), u):
            out[k] = distance_ly * v
        for k, v in zip(("gal_x_ly", "gal_y_ly", "gal_z_ly"), g):
            out[k] = distance_ly * v
    return out


KM_S_PER_MAS_YR_KPC = 4.740470      # 1 au/yr in km/s: a proper motion of 1 mas/yr at 1 kpc


def transverse(ra_deg: float, dec_deg: float, pmra: float, pmdec: float, kpc: float) -> dict:
    """Speed across the line of sight, and that velocity on galactic axes, km/s.

    `pmra` is in the RA direction (mu_alpha x cos Dec), both in mas/yr. Relative to the Sun:
    neither the Sun's own motion nor Galactic rotation is taken out, and there is no radial part.
    """
    a, d = math.radians(ra_deg), math.radians(dec_deg)
    e_ra = (-math.sin(a), math.cos(a), 0.0)
    e_dec = (-math.sin(d) * math.cos(a), -math.sin(d) * math.sin(a), math.cos(d))
    k = KM_S_PER_MAS_YR_KPC * kpc
    v = tuple(k * (pmra * e_ra[i] + pmdec * e_dec[i]) for i in range(3))
    g = tuple(sum(row[i] * v[i] for i in range(3)) for row in _TO_GALACTIC)
    return {"speed_km_s": k * math.hypot(pmra, pmdec), "vx_km_s": g[0], "vy_km_s": g[1], "vz_km_s": g[2]}


def spin(period_s: float, pdot: float | None = None, upper_limit: bool = False) -> dict:
    """Rotation rate and light cylinder, and the dipole proxies where Pdot is positive."""
    out = {"rotation_hz": 1.0 / period_s, "light_cylinder_km": C_KM_S * period_s / (2 * math.pi)}
    if pdot is not None and pdot > 0:
        out["b_dipole_g"] = 3.2e19 * math.sqrt(period_s * pdot)
        out["characteristic_age_yr"] = period_s / (2 * pdot) / SECONDS_PER_YEAR
        out["spin_down_erg_s"] = 4 * math.pi**2 * MOMENT_OF_INERTIA * pdot / period_s**3
        out["spin_proxy_limit"] = ("B and spin-down power are upper limits, age a lower limit"
                                   if upper_limit else "nominal")
    return out


def dipole_equatorial_g(b_surface_g: float, r_surface: float, r: float) -> float:
    """An ideal dipole's equatorial field at radius r, outside the surface."""
    return b_surface_g * (r_surface / r) ** 3
