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

A body's `sources` are where its values were found.  How a value was worked out
instead (an orange-bordered cell of the workbook) is not a source and is not
listed as one: those are its `estimates` (docs/architecture/sources.md).
"""

from __future__ import annotations

import math
from typing import Optional

from ..data import object_sources
from ..mechanics.orientation import reversed_orbit
from ..mechanics.solvent_bands import DEFAULT_PRESSURE_BAR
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


# KeplerianElements field -> its name in a facts file.
_ORBIT_KEYS = {
    "semi_major_axis": "semi_major_axis_au", "eccentricity": "eccentricity", "inclination": "inclination_deg",
    "longitude_of_ascending_node": "ascending_node_deg", "argument_of_periapsis": "argument_of_periapsis_deg",
    "period": "period_days",
}


# Info-panel rows whose value is already a field of the body: the Sgr A* Cluster has 56 bodies,
# and one answer has to fit a conversation.
_ROWS_TOLD = {"Object type", "Semi-major axis", "Eccentricity", "Orbital period"}


ESTIMATES_NOTE = ("`estimates` are values worked out from published ones rather than measured or looked up: "
                  "which values, the method, and a link to what it rests on. They are not sources: never cite "
                  "one as where a value was found.")


def _sources(sources) -> dict:
    """An info panel's sources as a facts file gives them: where values were found and, apart from
    those, how others were worked out.

    The panel draws the second kind as a footnote under its list.  A reader of JSON has no footnote,
    so they are a field of their own (`object_sources.ESTIMATE`, docs/architecture/sources.md).
    """
    notes = object_sources.estimated(sources)
    out = {"sources": [list(s[:2]) for s in sources or [] if s not in notes], "estimates": []}
    for label, url, *_ in notes:
        values, said, method = label.partition(": ")          # "Mass, Radius: how", as the panel splits it
        out["estimates"].append(_drop_empty({"values": values if said else None,
                                             "method": method if said else label, "url": url}))
    return out


def _orbit(el) -> Optional[dict]:
    """An orbit's elements, without those the drawing had to assume; `not_measured` names them."""
    if el is None:
        return None
    out = {key: _num(getattr(el, f)) for f, key in _ORBIT_KEYS.items() if f not in el.assumed}
    if el.projected and "semi_major_axis_au" in out:
        out["projected_separation_au"] = out.pop("semi_major_axis_au")
    out["not_measured"] = [key for f, key in _ORBIT_KEYS.items() if f in el.assumed]
    return _drop_empty(out)


def _body(b, info: dict, label) -> dict:
    name = b.label()
    orbit = _orbit(b.elements)
    if orbit and reversed_orbit(b) and b.elements.inclination != 180.0:
        # The angle to the orbit its `orbit_direction` names (180 is "unmeasured"), not to the sky.
        orbit["mutual_inclination_deg"] = _num(b.elements.inclination)
    # A candidate is a suffix on the name the figure draws it under, and a status here.
    status = "candidate" if "(candidate" in name else (info.get("status") or b.status)
    # A body whose facts are not a star's or a planet's brings the info panel's own rows, its type first.
    panel = [list(r) for r in (b.info_rows or [])]
    kind = next((str(r[1]).lower() for r in panel if r[0] == "Object type" and r[1]), None)
    rows = [r for r in panel if r[1] not in ("", "Unknown") and r[0] not in _ROWS_TOLD
            and r[:2] != ["Status", "Confirmed"]]
    return _drop_empty({
        "name": name,
        "type": kind or info.get("type") or b.body_type,
        "status": status,
        "status_note": b.status_note,
        "orbits": label(b.parent),
        "aliases": list(b.aliases or []),
        "mass_kg": _num(b.mass_kg),
        # "minimum mass (sin i); true mass unknown": what the info panel says beside each number.
        "mass_note": info.get("mass_note"),
        "period_note": info.get("period_note"),
        "tilt_note": info.get("tilt_note"),
        "radius_km": _num(b.radius_km),
        "luminosity_sun": _num(b.luminosity_sun),
        "teff_k": _num(b.teff_k),
        "axial_tilt_deg": _num(b.axial_tilt_deg),
        "orbit_direction": b.orbit_direction,
        "orbit": orbit,
        "rows": rows,
        **_sources(b.sources),
    })


def system_facts(entry: dict, slug: str, system: StarSystem, body_info: dict,
                 site: Optional[str] = None, pressure_bar: float = DEFAULT_PRESSURE_BAR) -> dict:
    """One star system's facts file.

    `entry` is its index entry, `body_info` the info panel's entries for it
    (they carry `type` and `status` as the panel shows them), `pressure_bar` the
    pressure its solvent bands were built at.
    """
    a = discovery.about()
    site = site or a["site"]
    by_name = body_info or {}
    labels = {b.name: b.label() for b in system.bodies}

    def label(name):
        """A body by the name this file lists it under."""
        return labels.get(name, name) or None
    bodies, barycentres = [], []
    for b in system.bodies:
        info = by_name.get(b.label()) or by_name.get(b.name) or {}
        if (info.get("type") or b.body_type) in _SKIP_TYPES:
            # Not an object, but other bodies' `orbits` name it.
            barycentres.append(_drop_empty({"name": b.label(), "orbits": label(b.parent), "orbit": _orbit(b.elements)}))
            continue
        bodies.append(_body(b, info, label))
    bands, belts = [], []
    for z in system.belt_zones:
        ring = _drop_empty({"name": z.name, "star": label(z.centre_body), "solvent": z.solvent_key or None})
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
        "orbits_note": ("An orbit's `not_measured` names the elements no source gives: the map draws them at an "
                        "assumed value, which is not a fact about the body."
                        if any("not_measured" in (b.get("orbit") or {}) for b in bodies + barycentres) else None),
        "estimates_note": ESTIMATES_NOTE if any("estimates" in b for b in bodies) else None,
        "barycentres": barycentres,
        "barycentres_note": ("Centres of mass, not objects: each is the point a pair's outer orbit is drawn from."
                             if barycentres else None),
        "solvent_bands": bands,
        "solvent_bands_note": (f"Where each solvent could be liquid at {pressure_bar:g} bar round that star alone, as "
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
            **_sources(e.get("sources")),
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
        "estimates_note": ESTIMATES_NOTE if any("estimates" in o for o in objects) else None,
        "object_url": f"{FACTS_DIR}/{slug}/{{n}}.json",
    }))
    out["credit"] = cr
    return out, objects
