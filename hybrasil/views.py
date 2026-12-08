# SPDX-FileCopyrightText: 2026 Cade Summers
# SPDX-License-Identifier: AGPL-3.0-or-later
"""Featured views: featured buttons that show something other than one star system.

A built-in system (`builtin_systems.BUILTIN_NAMES`) is a StarSystem with orbits,
bands and a Plotly twin, and a great deal of code and testing assumes exactly
that.  A view is a figure built directly -- Nearby Stellar Motion draws several
hundred stars at light-year scale with no orbits at all -- so it is registered
here instead, after the built-ins, and only the three.js viewer shows it.

`build(catalog=None, planetless=None)` returns ``(figure, body_info)``.
`catalog` is a parsed Catalog and `planetless` the Planetless 4+ Stars systems
(`planetless_loader.load_planetless()`), when the caller already holds them
(the web app does); without them the view reads the live sheet, or the
committed snapshot when the sheet cannot be reached.
"""

from __future__ import annotations

from typing import Callable, Optional


def _nearby_star_motion(catalog=None, planetless=None):
    from .data.nearby_loader import known_nearby, load_planetless_nearby, nearby_catalog, nearby_stars
    from .viz.star_motion import build_star_motion_figure, star_motion_info
    catalog, source = nearby_catalog(catalog)
    stars = nearby_stars(catalog)
    extra = load_planetless_nearby(planetless)
    # The unclassified objects carry their own compact info in the figure, not 10,000 entries here.
    return (build_star_motion_figure(stars, source, extra, known_nearby(catalog)),
            star_motion_info(stars + extra))


def _brightest_star_motion(catalog=None, planetless=None):
    from .data.brightest_loader import load_brightest_sourced
    from .viz.brightest_stars import build_brightest_figure
    stars, source = load_brightest_sourced()
    if not stars:
        raise LookupError("the workbook has no 100 Brightest Stars tab")
    return build_brightest_figure(stars, source)


def _nearest_galaxies(catalog=None, planetless=None):
    from .data.galaxies_loader import load_galaxies_sourced
    from .viz.galaxies import build_galaxies_figure
    from .data.bursts_loader import load_bursts_sourced
    galaxies, source = load_galaxies_sourced()
    if not galaxies:
        raise LookupError("the workbook has no 100 Nearest Galaxies tab")
    # The bursts inside the view's range, behind a switch; a workbook without the tabs has none.
    return build_galaxies_figure(galaxies, source, bursts=load_bursts_sourced()[0])


def _nearest_bursts(catalog=None, planetless=None):
    from .data.bursts_loader import load_bursts_sourced
    from .viz.bursts import build_bursts_figure
    bursts, source = load_bursts_sourced()
    if not any(bursts.values()):
        raise LookupError("the workbook has no burst tabs")
    return build_bursts_figure(bursts, source)


def _nearest_black_holes(catalog=None, planetless=None):
    from .data.black_holes_loader import load_black_holes_sourced
    from .viz.black_holes import build_black_holes_figure
    holes, source = load_black_holes_sourced()
    if not holes.get("confirmed"):
        raise LookupError("the workbook has no 100 Nearest Black Holes tab")
    return build_black_holes_figure(holes, source)


def _nearest_pulsars(catalog=None, planetless=None):
    from .data.pulsars_loader import load_neutron_stars_sourced
    from .viz.pulsars import build_pulsars_figure
    stars, source = load_neutron_stars_sourced()
    if not stars.get("pulsar"):
        raise LookupError("the workbook has no 100 Nearest Pulsars tab")
    return build_pulsars_figure(stars, source)


# key -> (button label, builder), in button order.
FEATURED_VIEWS: dict[str, tuple[str, Callable]] = {
    "nearby-star-motion": ("Nearby Stellar Motion", _nearby_star_motion),
}

# Views with no featured button: the web app lists them under Stellar Motion, after the featured
# views -- or, where their index fields name a `kind` of their own (Nearest Galaxies: "galaxies"),
# under the Other System Type -- and nothing else shows them.  key -> (name, builder, index fields).
LISTED_VIEWS: dict[str, tuple[str, Callable, dict]] = {
    "brightest-star-motion": ("Brightest Stars in the Night Sky", _brightest_star_motion,
                              {"n_stars": 100,
                               "aliases": ["brightest stars", "100 brightest stars", "night sky",
                                           "brightest stars in the sky"]}),
    "nearest-galaxies": ("Nearest Galaxies", _nearest_galaxies,
                         {"kind": "galaxies",
                          "aliases": ["nearest galaxies", "100 nearest galaxies", "Local Group", "galaxies",
                                      "Milky Way satellites", "Andromeda", "M31", "Magellanic Clouds"]}),
    "nearest-bursts": ("Nearest Bursts (FRBs and GRBs)", _nearest_bursts,
                       {"kind": "bursts",
                        "aliases": ["bursts", "FRB", "FRBs", "fast radio bursts", "GRB", "GRBs", "gamma-ray bursts",
                                    "gamma ray bursts", "magnetar flares", "nearest bursts"]}),
    "nearest-black-holes": ("Nearest Black Holes", _nearest_black_holes,
                            {"kind": "black-holes",
                             "aliases": ["black holes", "black hole", "nearest black holes", "black hole candidates",
                                         "Gaia BH1", "Cygnus X-1", "Sgr A*", "X-ray binaries",
                                         "supermassive black holes"]}),
    "nearest-pulsars": ("Nearest Pulsars and Magnetars", _nearest_pulsars,
                        {"kind": "pulsars",
                         "aliases": ["pulsars", "pulsar", "magnetars", "magnetar", "neutron stars", "nearest pulsars",
                                     "millisecond pulsars", "Vela", "Geminga", "SGR 1806-20", "soft gamma repeaters"]}),
}


def view_name(key: str) -> str:
    return (FEATURED_VIEWS.get(key) or LISTED_VIEWS[key])[0]


def build_view(key: str, catalog: Optional[object] = None, planetless: Optional[dict] = None):
    """(figure, body_info) for one view, featured or listed."""
    fig, info = (FEATURED_VIEWS.get(key) or LISTED_VIEWS[key])[1](catalog, planetless)
    # The view's special objects (viz/special_objects.py), behind switches in Even more features.
    from .viz import special_objects
    special_objects.attach(fig, view_name(key), info=info)
    return fig, info


def system_kind(key: str) -> str:
    """The System Type the viewer's dropdown lists `key` under.

    "motion" for a view, unless a listed view names a kind of its own ("galaxies"), which the
    dropdown lists under Other, having no button for it;
    the `FEATURED_KINDS` entry for a built-in that has one, else "planetary" --
    every catalog system included.
    """
    if key in LISTED_VIEWS:
        return LISTED_VIEWS[key][2].get("kind", "motion")
    if key in FEATURED_VIEWS:
        return "motion"
    from .data.builtin_systems import FEATURED_KINDS
    return FEATURED_KINDS.get(key, "planetary")
