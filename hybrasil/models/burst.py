# SPDX-FileCopyrightText: 2026 Cade Summers
# SPDX-License-Identifier: AGPL-3.0-or-later
from __future__ import annotations
from dataclasses import dataclass, field
from typing import Optional


@dataclass
class Burst:
    """One row of a burst tab: a fast radio burst source, a gamma-ray burst or a magnetar giant flare.

    `kind` says which tab: "frb", "grb" or "flare". Distance is from the Sun in million light
    years (Mly), whatever unit the tab holds, and is a comoving distance where it came from a
    redshift: where the source is now, not how long its light travelled. (x, y, z) is the
    heliocentric position on galactic axes, as a galaxy's is.

    `confidence` is "confirmed", or "tentative" / "candidate" where the host galaxy, the
    redshift or the nature of the event is in doubt. `measures` holds what only one kind has
    (dispersion measure, duration, the supernova seen with it), keyed by the tab's own header.
    `sources` is the tab's source cells as text; `links` is its Links cell, (label, address)
    pairs a reader can open, drawn under the info panel.
    """
    name: str
    kind: str
    rank: Optional[int] = None
    cls: str = ""                                # repeater / one-off so far; long / short / ...; giant flare
    confidence: str = ""
    distance_mly: Optional[float] = None
    distance_low_mly: Optional[float] = None
    distance_high_mly: Optional[float] = None
    redshift: Optional[float] = None
    lookback_myr: Optional[float] = None
    l_deg: Optional[float] = None
    b_deg: Optional[float] = None
    ra_deg: Optional[float] = None
    dec_deg: Optional[float] = None
    x_mly: Optional[float] = None
    y_mly: Optional[float] = None
    z_mly: Optional[float] = None
    basis: str = ""
    host: str = ""
    date: str = ""
    notes: str = ""
    measures: dict[str, object] = field(default_factory=dict)
    sources: dict[str, str] = field(default_factory=dict)
    links: list[tuple[str, str]] = field(default_factory=list)

    @property
    def firm(self) -> bool:
        return self.confidence.strip().lower().startswith("confirmed")
