# SPDX-FileCopyrightText: 2026 Cade Summers
# SPDX-License-Identifier: AGPL-3.0-or-later
"""Where the nearby galaxies were and will be: orbits in the field of the massive ones.

A few galaxies are *hosts*: each a rigid mass distribution (a halo, with a disc and bulge where
given) that moves under the pull of the other hosts.  Every other galaxy is a *tracer*: massless,
moving in the hosts' summed field.  Leapfrog integration (kick-drift-kick), run forward and
backward from today.  Pure numpy, no I/O; the Nearest Galaxies view (`viz/galaxies.py`) is what
feeds it the workbook's positions, velocities and masses.

Units inside: kpc, km/s, solar masses, and Myr for time.

What the model leaves out, each of which matters more the further from today a path runs:
dynamical friction, tides and mass loss, the growth of haloes, every galaxy's own gravity but the
hosts', and the errors on the measured velocities.  A path is one orbit in one assumed field, not
a measurement.  See docs/architecture/galaxies.md.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Sequence

import numpy as np

# G in kpc (km/s)^2 per solar mass, and a km/s in kpc per Myr.
G_KPC = 4.300917270e-6
KPC_PER_MYR_PER_KMS = 1.0227121650e-3
# Critical density for H0 = 70 km/s/Mpc, solar masses per kpc^3: what turns a halo's M200 into the
# radius r200 holding it at 200 times this density.
RHO_CRIT = 135.99
# Where the Sun is from the Galactic centre and how it moves in the Milky Way's rest frame, on
# galactic axes: astropy's Galactocentric defaults, which the 100 Nearest Galaxies tab's velocities
# were computed with (data/nearest_galaxies/research.py, FRAME_NOTE; GRAVITY 2018, Drimmel &
# Poggio 2018, Reid & Brunthaler 2004).
SUN_R0_KPC = 8.122
SUN_GC_KMS = (12.9, 245.6, 7.78)


# The Milky Way as the model builds it.  Its halo's concentration is not looked up: it is the value
# at which the three parts together turn at the workbook's own rotation speed (229 km/s at the Sun,
# Eilers et al. 2019) given the workbook's halo and stellar masses, and a test holds it there.  The
# disc and bulge shapes are the usual ones (Bovy 2015's MWPotential2014 disc; a 0.5 kpc bulge); the
# bulge's share of the stars is Licquia & Newman 2015's 0.91 of 6.08e10.
MW_CONCENTRATION = 14.0
MW_DISC_A_KPC, MW_DISC_B_KPC = 3.0, 0.28
MW_BULGE_SCALE_KPC = 0.5
MW_BULGE_FRACTION = 0.91 / 6.08
# Any other host: a halo alone, at a typical concentration.
HOST_CONCENTRATION = 10.0


def r200_kpc(m200_sun: float) -> float:
    """The radius inside which a halo of mass M200 averages 200 times the critical density."""
    return (3.0 * m200_sun / (800.0 * math.pi * RHO_CRIT)) ** (1.0 / 3.0)


def _radius(d):
    return np.sqrt(np.sum(d * d, axis=-1, keepdims=True))


@dataclass(frozen=True)
class NFW:
    """A Navarro-Frenk-White halo out to r200, and a point of mass M200 beyond it.

    Left untruncated its mass grows without limit, which would overstate the pull of one host on
    another a thousand kpc away.
    """
    m200_sun: float
    concentration: float

    def acceleration(self, d: np.ndarray) -> np.ndarray:
        r = np.maximum(_radius(d), 1e-6)
        r200 = r200_kpc(self.m200_sun)
        rs = r200 / self.concentration

        def m(x):
            return np.log1p(x) - x / (1.0 + x)
        inside = self.m200_sun * m(np.minimum(r, r200) / rs) / m(self.concentration)
        return -G_KPC * inside * d / r ** 3


@dataclass(frozen=True)
class Hernquist:
    """A Hernquist sphere: a bulge, or a small galaxy's stars."""
    mass_sun: float
    scale_kpc: float

    def acceleration(self, d: np.ndarray) -> np.ndarray:
        r = np.maximum(_radius(d), 1e-6)
        return -G_KPC * self.mass_sun * d / (r * (r + self.scale_kpc) ** 2)


@dataclass(frozen=True)
class MiyamotoNagai:
    """A Miyamoto-Nagai disc lying in the x-y plane of the axes it is given positions on."""
    mass_sun: float
    a_kpc: float
    b_kpc: float

    def acceleration(self, d: np.ndarray) -> np.ndarray:
        zb = np.sqrt(d[..., 2:3] ** 2 + self.b_kpc ** 2)
        big_r2 = d[..., 0:1] ** 2 + d[..., 1:2] ** 2
        denom = (big_r2 + (self.a_kpc + zb) ** 2) ** 1.5
        out = np.empty_like(d)
        out[..., 0:2] = -G_KPC * self.mass_sun * d[..., 0:2] / denom
        out[..., 2:3] = -G_KPC * self.mass_sun * d[..., 2:3] * (self.a_kpc + zb) / (zb * denom)
        return out


@dataclass(frozen=True)
class Host:
    """A massive galaxy: where it is and how it moves today, and what it is made of."""
    name: str
    position_kpc: Sequence[float]
    velocity_kms: Sequence[float]
    components: tuple = field(default_factory=tuple)

    def acceleration(self, d: np.ndarray) -> np.ndarray:
        """The pull at offsets `d` (..., 3) from this host's centre, in (km/s)^2 per kpc."""
        total = np.zeros_like(d, dtype=float)
        for c in self.components:
            total = total + c.acceleration(d)
        return total

    def circular_speed_kms(self, radius_kpc: float) -> float:
        """The speed of a circular orbit in the x-y plane at `radius_kpc` from the centre."""
        d = np.array([[radius_kpc, 0.0, 0.0]])
        return float(math.sqrt(-self.acceleration(d)[0, 0] * radius_kpc))


def milky_way_parts(halo_mass_sun: float, stellar_mass_sun: float) -> tuple:
    """The Milky Way's halo, disc and bulge from its two masses; the disc is in the x-y plane."""
    bulge = MW_BULGE_FRACTION * stellar_mass_sun
    return (NFW(halo_mass_sun, MW_CONCENTRATION),
            MiyamotoNagai(stellar_mass_sun - bulge, MW_DISC_A_KPC, MW_DISC_B_KPC),
            Hernquist(bulge, MW_BULGE_SCALE_KPC))


def halo_parts(halo_mass_sun: float) -> tuple:
    """Another host: its halo alone."""
    return (NFW(halo_mass_sun, HOST_CONCENTRATION),)


@dataclass(frozen=True)
class Orbits:
    """Sampled paths: `times_myr` (T,), `hosts` (T, H, 3) and `tracers` (T, N, 3), in kpc.
    Today is the middle sample, `now`."""
    times_myr: np.ndarray
    hosts: np.ndarray
    tracers: np.ndarray

    @property
    def now(self) -> int:
        return len(self.times_myr) // 2


def _accelerations(hosts, hp, tp):
    """(host accelerations (H, 3), tracer accelerations (N, 3)) with the hosts at `hp`."""
    ha = np.zeros_like(hp)
    ta = np.zeros_like(tp)
    for j, h in enumerate(hosts):
        if len(tp):
            ta += h.acceleration(tp - hp[j])
        for i in range(len(hosts)):
            if i != j:
                ha[i] += h.acceleration((hp[i] - hp[j])[None, :])[0]
    return ha, ta


def _run(hosts, hp, hv, tp, tv, step_myr, steps, every):
    """Leapfrog `steps` steps of `step_myr` (negative runs time backward); a sample each `every`."""
    hp, hv, tp, tv = hp.copy(), hv.copy(), tp.copy(), tv.copy()
    k = KPC_PER_MYR_PER_KMS * step_myr          # a (km/s)^2/kpc acceleration over one step, in km/s
    out_h, out_t = [], []
    ha, ta = _accelerations(hosts, hp, tp)
    for n in range(1, steps + 1):
        hv += 0.5 * k * ha
        tv += 0.5 * k * ta
        hp += k * hv
        tp += k * tv
        ha, ta = _accelerations(hosts, hp, tp)
        hv += 0.5 * k * ha
        tv += 0.5 * k * ta
        if n % every == 0:
            out_h.append(hp.copy())
            out_t.append(tp.copy())
    return out_h, out_t


def integrate(hosts: Sequence[Host], tracer_positions_kpc, tracer_velocities_kms,
              span_myr: float = 500.0, step_myr: float = 0.5, sample_myr: float = 2.5) -> Orbits:
    """Every host and tracer from `span_myr` ago to `span_myr` ahead, sampled each `sample_myr`.

    Positions and velocities are on any one set of inertial axes; a Miyamoto-Nagai disc lies in
    their x-y plane.  The paths come back on the same axes: nothing is re-centred on a host.
    """
    every = round(sample_myr / step_myr)
    steps = round(span_myr / step_myr)
    assert every >= 1 and abs(every * step_myr - sample_myr) < 1e-9 and steps % every == 0
    hp = np.array([h.position_kpc for h in hosts], dtype=float).reshape(len(hosts), 3)
    hv = np.array([h.velocity_kms for h in hosts], dtype=float).reshape(len(hosts), 3)
    tp = np.array(tracer_positions_kpc, dtype=float).reshape(-1, 3)
    tv = np.array(tracer_velocities_kms, dtype=float).reshape(-1, 3)
    fh, ft = _run(hosts, hp, hv, tp, tv, step_myr, steps, every)
    bh, bt = _run(hosts, hp, hv, tp, tv, -step_myr, steps, every)
    n = steps // every
    times = np.arange(-n, n + 1) * sample_myr
    return Orbits(times, np.array(bh[::-1] + [hp] + fh), np.array(bt[::-1] + [tp] + ft))
