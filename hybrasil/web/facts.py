# SPDX-FileCopyrightText: 2026 Cade Summers
# SPDX-License-Identifier: AGPL-3.0-or-later
"""A system's facts, small enough to hand to a language model.

A scene file is what the viewer draws from: orbit samples, band meshes,
animation frames, 0.4 to 3.4 MB a system.  A facts file is what the same system
*is*: its stars, planets and moons with their published numbers, its solvent
bands as two radii each, the link that opens it and who to credit.  The MCP
server (functions/mcp.js) answers from these and never opens a scene.

    api/facts/<slug>.json          one system, whole; or one view's summary
    api/facts/<slug>/<n>.json      one object of a view (a galaxy, a burst, a star)

A view's objects are a file each because the hosted function has 10 ms of CPU
a request: it reads the summary's list of names and then the one object asked
for, never a megabyte of them.

Everything here is read from what the library has already built -- the
`StarSystem`, the info panel's entries -- so a facts file cannot disagree with
the picture.  docs/architecture/mcp.md.
"""

from __future__ import annotations

import math
from typing import Optional

from ..models.system import StarSystem
from . import discovery
from .links import system_url

FACTS_DIR = "facts"
# Bodies that are bookkeeping, not objects.
_SKIP_TYPES = {"barycentre"}


def credit(a: Optional[dict] = None) -> dict:
    """Who made this and how it may be reused.  It goes in every facts file and every tool result."""
    a = a or discovery.about()
    lic = a["licences"]["data"]
    return {
        "creator": a["author"]["name"],
        "orcid": f"https://orcid.org/{a['author']['orcid']}",
        "work": a["title"],
        "site": a["site"],
        "licence": lic["name"],
        "licence_url": lic["url"],
        "cite": discovery.citations(a)["dataset"],
        "notice": (f"Data from the {a['dataset_title']} by {a['author']['name']} ({a['site']}), "
                   f"{lic['name']}. Reuse requires this credit and a link; adaptations are "
                   "shared under the same licence."),
    }


def _num(x, digits: int = 6):
    """A float at `digits` significant figures; None for a missing or non-finite one."""
    if x is None or isinstance(x, bool):
        return None
    try:
        x = float(x)
    except (TypeError, ValueError):
        return None
    if not math.isfinite(x):
        return None
    if x == 0:
        return 0
    r = round(x, digits - 1 - int(math.floor(math.log10(abs(x)))))
    return int(r) if r == int(r) and abs(r) < 1e15 else r


def _drop_empty(d: dict) -> dict:
    return {k: v for k, v in d.items() if v not in (None, "", [], {})}


def _head(entry: dict, slug: str, site: str) -> dict:
    return _drop_empty({
        "id": entry["id"], "slug": slug, "name": entry["name"], "kind": entry.get("kind"),
        "url": system_url(site, slug),
        "aliases": entry.get("aliases"),
        "distance_ly": _num(entry.get("distance_ly")),
        "stellar_class": entry.get("stellar_class"),
    })


def _body(b, info: dict) -> dict:
    el = b.elements
    orbit = None
    if el is not None:
        orbit = _drop_empty({
            "semi_major_axis_au": _num(el.semi_major_axis),
            "eccentricity": _num(el.eccentricity),
            "inclination_deg": _num(el.inclination),
            "ascending_node_deg": _num(el.longitude_of_ascending_node),
            "argument_of_periapsis_deg": _num(el.argument_of_periapsis),
            "period_days": _num(el.period),
        })
        # A zero is a value here, not a gap: a circular, face-on orbit.
        for key, v in (("eccentricity", el.eccentricity), ("inclination_deg", el.inclination)):
            if v == 0:
                orbit[key] = 0
    name = b.display_name or b.name
    # A candidate is a suffix on the name the figure draws it under, and a status here.
    status = "candidate" if "(candidate" in name else (info.get("status") or b.status)
    return _drop_empty({
        "name": name,
        "type": info.get("type") or b.body_type,
        "status": status,
        "status_note": b.status_note,
        "orbits": b.parent,
        "aliases": list(b.aliases or []),
        "mass_kg": _num(b.mass_kg),
        "radius_km": _num(b.radius_km),
        "luminosity_sun": _num(b.luminosity_sun),
        "teff_k": _num(b.teff_k),
        "axial_tilt_deg": _num(b.axial_tilt_deg),
        "orbit_direction": b.orbit_direction,
        "orbit": orbit,
        "sources": [list(s) for s in (b.sources or [])],
    })


def system_facts(entry: dict, slug: str, system: StarSystem, body_info: dict,
                 site: Optional[str] = None) -> dict:
    """One star system's facts file.

    `entry` is its index entry, `body_info` the info panel's entries for it
    (they carry `type` and `status` as the panel shows them).
    """
    a = discovery.about()
    site = site or a["site"]
    by_name = body_info or {}
    bodies = []
    for b in system.bodies:
        info = by_name.get(b.display_name or b.name) or by_name.get(b.name) or {}
        if (info.get("type") or b.body_type) in _SKIP_TYPES:
            continue
        bodies.append(_body(b, info))
    bands, belts = [], []
    for z in system.belt_zones:
        ring = _drop_empty({"name": z.name, "star": z.centre_body or None, "solvent": z.solvent_key or None})
        if z.r_outer_au > 0:
            ring.update(inner_au=_num(z.r_inner_au), outer_au=_num(z.r_outer_au))
        else:
            # Carbon dioxide at 1 bar: it has no liquid phase there, so there is no band to give.
            ring.update(liquid=False, note="no liquid phase at this pressure")
        (bands if z.is_solvent_band else belts).append(ring)
    out = _head(entry, slug, site)
    out.update(_drop_empty({
        "description": system.description,
        "data_source": system.source,
        "units": {"distance": "AU", "period": "days", "angles": "degrees"},
        "bodies": bodies,
        "solvent_bands": bands,
        "solvent_bands_note": ("Where each solvent could be liquid at 1 bar round that star alone, as "
                               "orbital distances. Drawn hidden until the viewer's Bands button; where "
                               "a companion star adds its light the drawn outline bends.") if bands else None,
        "belts": belts,
    }))
    out["credit"] = credit(a)
    return out


def view_facts(entry: dict, slug: str, payload: dict, site: Optional[str] = None,
               slug_of: Optional[dict] = None) -> tuple[dict, list[dict]]:
    """A view's summary file and its objects, one dict each.

    `payload` is the view's scene payload.  An object is an info-panel entry:
    its `rows` are [label, value, note], as the panel draws them.  `slug_of`
    maps a system id to its slug, for an object that opens a system of its own.
    """
    a = discovery.about()
    site = site or a["site"]
    scene = payload.get("scene") or {}
    info = dict(scene.get("info") or {})
    info.update(payload.get("body_info") or {})
    cr = credit(a)
    objects, names = [], []
    for n, (name, e) in enumerate(info.items()):
        e = e or {}
        goto = (slug_of or {}).get(e.get("goto")) if e.get("goto") else None
        objects.append(_drop_empty({
            "view": slug, "name": name, "aliases": list(e.get("aka") or []),
            "rows": [list(r) for r in (e.get("rows") or [])],
            "sources": [list(s) for s in (e.get("sources") or [])],
            "note": e.get("goto_note"),
            "system": goto,
            "system_url": system_url(site, goto) if goto else None,
            "url": system_url(site, slug, name),
            "credit": cr,
        }))
        names.append(_drop_empty({"n": n, "name": name, "aliases": list(e.get("aka") or [])}))
    out = _head(entry, slug, site)
    out.update(_drop_empty({
        "description": scene.get("title"),
        "units": scene.get("units"),
        "n_objects": len(names),
        "objects": names,
        "object_url": f"{FACTS_DIR}/{slug}/{{n}}.json",
    }))
    out["credit"] = cr
    return out, objects
