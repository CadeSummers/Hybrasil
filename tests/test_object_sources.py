# SPDX-FileCopyrightText: 2026 Cade Summers
# SPDX-License-Identifier: AGPL-3.0-or-later
"""The papers behind each object (data/object_sources.py): the file is sound, and the panels carry it."""

import dataclasses
import importlib.util
import json
import re
from pathlib import Path

import pytest

from hybrasil.data import black_holes_loader, bursts_loader, pulsars_loader
from hybrasil.data import object_sources as src
from hybrasil.data.builtin_systems import BUILTIN_NAMES, get_builtin_system
from hybrasil.data.catalog_loader import PlanetRecord, _planet_body, build_star_system, parse_workbook
from hybrasil.data.nearby_loader import nearby_stars, planetless_nearby
from hybrasil.data.planetless_loader import parse_planetless
from hybrasil.data.snapshot import load_snapshot_workbook
from hybrasil.viz.black_holes import black_holes_info
from hybrasil.viz.bursts import bursts_info
from hybrasil.viz.pulsars import pulsars_info
from hybrasil.viz.star_motion import star_motion_info

ROOT = Path(__file__).resolve().parents[1]
VERIFICATION = ROOT / "data" / "verification_2026_12"
DIFFERS = "Gives a different value"


def outside(sources):
    return [s for s in sources or [] if s[1] and s[1] != src.DATASET_URL and "docs.google.com" not in s[1]]


def dataset(sources):
    """The tabs a panel's sources name the published copy for: one, where the panel has no link to the sheet."""
    return [label.split(": ", 1)[1] for label, url in src.found(sources) if label.startswith("Hybrasil dataset: ")]


def builder():
    """data/verification_2026_12/build_object_sources.py, which writes the file."""
    spec = importlib.util.spec_from_file_location("build_object_sources", VERIFICATION / "build_object_sources.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


@pytest.fixture(scope="module")
def catalog():
    return parse_workbook(load_snapshot_workbook())


class TestTheFile:
    data = json.loads(src.PATH.read_text(encoding="utf-8"))

    def test_every_entry_is_a_label_and_a_web_address(self):
        for tab, objects in self.data.items():
            for name, rows in objects.items():
                assert rows, f"{tab}: {name} has no source"
                for label, url in rows:
                    assert label.strip() and re.match(r"https?://\S+$", url), (tab, name, label, url)

    def test_the_tabs_the_code_asks_for_are_there(self):
        tabs = {src.SYSTEMS, src.MULTI, src.PLANETS, src.UNCONFIRMED, src.EXOMOONS, src.PLANETLESS, src.BRIGHTEST,
                src.SGR_A, src.GALAXIES, src.SPECIAL, *src.BURSTS, *src.BLACK_HOLES, *src.NEUTRON_STARS}
        assert tabs <= set(self.data)
        assert {f"builtin:{k}" for k in BUILTIN_NAMES} <= set(self.data)


class TestAdd:
    def test_the_workbook_stays_first_and_the_papers_follow(self):
        sheet = ["hybrasil (Google Sheets)", "https://docs.google.com/spreadsheets/d/x/edit"]
        out = src.add([sheet], "AU Mic b", src.PLANETS)
        assert out[0] == sheet
        assert any("Plavchan et al. 2020" in label for label, _ in out[1:])
        assert not any(url == src.DATASET_URL for _, url in src.found(out)), "the sheet is linked once"

    def test_an_object_with_no_workbook_link_gets_the_published_copy(self):
        assert src.found(src.add([], "AU Mic b", src.PLANETS))[-1] == [f"Hybrasil dataset: {src.PLANETS}", src.DATASET_URL]

    def test_a_mirror_is_the_same_record(self):
        a = "https://simbad.cds.unistra.fr/simbad/sim-id?Ident=Vega"
        assert src.same_record(a) == src.same_record("https://simbad.harvard.edu/simbad/sim-id?Ident=Vega")

    def test_an_unknown_object_changes_nothing_but_the_dataset_link(self):
        assert src.add(None, "no such thing", "builtin:solar") == []
        assert outside(src.add(None, "no such thing", src.PLANETS)) == []

    def test_the_input_is_not_changed(self):
        given = [["x", "https://example.org"]]
        src.add(given, "AU Mic b", src.PLANETS)
        assert given == [["x", "https://example.org"]]

    def test_the_published_copy_is_named_for_the_tab_the_row_is_on(self):
        """A row added since the verification is in no tab's sources: without `own` the first tab is a guess."""
        confirmed, candidates = src.BLACK_HOLES
        assert src.add([], "no such thing", *src.BLACK_HOLES, own=candidates) == [
            [f"Hybrasil dataset: {candidates}", src.DATASET_URL]]
        assert dataset(src.add([], "no such thing", *src.BLACK_HOLES)) == [confirmed]
        # The sources still come from every tab given: PSR J0437-4715's are the pulsar tab's.
        on_the_map = src.add([], "PSR J0437-4715", *src.NEUTRON_STARS, own=src.NEUTRON_STARS[2])
        assert dataset(on_the_map) == [src.NEUTRON_STARS[2]] and outside(on_the_map)


class TestTheDatasetLink:
    """A view that draws rows of more than one tab names, in each panel, the tab that row is on."""

    workbook = staticmethod(load_snapshot_workbook)

    def test_the_tabs_are_the_loaders_own(self):
        assert src.BLACK_HOLES == tuple(t[0] for t in black_holes_loader.TABS.values())
        assert src.NEUTRON_STARS == tuple(t[0] for t in pulsars_loader.TABS.values())
        assert src.BURSTS == tuple(t[0] for t in bursts_loader.TABS.values())

    def test_a_black_hole_names_its_own_tab(self):
        """Gaia DR4's 29 uncertain candidates were added after the verification, and read '100 Nearest Black
        Holes' until 19 Dec 2026."""
        holes = black_holes_loader.load_black_holes(self.workbook())
        assert holes["confirmed"] and holes["candidate"]
        for key, rows in holes.items():
            info = black_holes_info(rows, {})
            wrong = {h.name: dataset(info[h.name]["sources"]) for h in rows
                     if dataset(info[h.name]["sources"]) != [black_holes_loader.TABS[key][0]]}
            assert wrong == {}, key
        info = black_holes_info(holes["candidate"], {})
        assert dataset(info["Gaia-BHOI-099"]["sources"]) == ["Nearest Black Hole Candidates"]

    def test_a_neutron_star_names_its_own_tab(self):
        stars = pulsars_loader.load_neutron_stars(self.workbook())
        assert all(stars[key] for key in pulsars_loader.TABS)
        for key, rows in stars.items():
            info = pulsars_info(rows, {})
            wrong = {s.name: dataset(info[s.name]["sources"]) for s in rows
                     if dataset(info[s.name]["sources"]) != [pulsars_loader.TABS[key][0]]}
            assert wrong == {}, key
        new = dataclasses.replace(stars["magnetar"][0], name="no such magnetar", links=[])
        assert dataset(pulsars_info([new], {})[new.name]["sources"]) == ["Magnetars"]

    def test_a_burst_names_its_own_tab(self):
        bursts = bursts_loader.load_bursts(self.workbook())
        assert all(bursts[kind] for kind in bursts_loader.TABS)
        for kind, rows in bursts.items():
            info = bursts_info(rows, {})
            wrong = {b.name: dataset(info[b.name]["sources"]) for b in rows
                     if dataset(info[b.name]["sources"]) != [bursts_loader.TABS[kind][0]]}
            assert wrong == {}, kind
        new = dataclasses.replace(bursts["flare"][0], name="no such flare", links=[])
        assert dataset(bursts_info([new], {})[new.name]["sources"]) == ["Magnetar Giant Flares"]

    def test_a_planet_names_its_own_tab(self, catalog):
        """A catalog planet's panel links the workbook already; a hierarchy's brown dwarf (planetless_loader) with
        no orbit source on its row does not, and is named for the tab its row is on."""
        held = [r for rows in (*catalog.planets_by_host.values(), *catalog.planetless_planets.values()) for r in rows]
        assert {r.tab for r in held} == {src.PLANETS, src.UNCONFIRMED}
        new = PlanetRecord(name="no such planet", host="x", semi_major_axis_au=1.0, period_days=365.25,
                           tab=src.UNCONFIRMED)
        assert dataset(_planet_body(new, "x", 1.0, [], src.DATASET_URL).sources) == [src.UNCONFIRMED]

    def test_a_star_of_the_motion_view_names_its_own_tab(self, catalog):
        stars = [s for s in nearby_stars(catalog) if s.has_position and not s.is_sun]
        planetless = [s for s in planetless_nearby(parse_planetless(self.workbook())) if s.has_position]
        assert stars and planetless and all(s.planetless for s in planetless)
        new = dataclasses.replace(planetless[0], name="no such system", sources=[])
        info = star_motion_info(stars + planetless + [new])
        assert {s.name for s in stars if dataset(info[s.name]["sources"]) != [src.SYSTEMS]} == set()
        assert {s.name for s in planetless + [new] if dataset(info[s.name]["sources"]) != [src.PLANETLESS]} == set()


class TestWhatStillDiffers:
    """'Gives a different value' is a claim about the value on file today.  When a value is corrected, its source is
    settled in build_object_sources.py (SETTLED, or MOVED with its row) and the file rebuilt; these fail when that
    step is skipped, which is how sources that agreed went on reading as if they did not."""

    data = json.loads(src.PATH.read_text(encoding="utf-8"))
    # A featured system is hardcoded.  What its remaining labels disagree with, as the check found it:
    FEATURED = {
        # Agol et al. 2021, Table 7: 1.786e29 kg, 82,930 km, 2566 K.
        ("trappist-1", "TRAPPIST-1"): {"mass_kg": 1.687e29, "radius_km": 84550.0, "teff_k": 2516.0},
        # Akeson et al. 2021, Table 8: 1.0788 and 0.9092 M-sun, 1.2175 and 0.8591 R-sun.  On file: 1.100 and 0.907,
        # 1.226 and 0.864.
        ("alpha-centauri", "Alpha Centauri A"): {"mass_kg": 2.187e30, "radius_km": 852800.0},
        ("alpha-centauri", "Alpha Centauri B"): {"mass_kg": 1.804e30, "radius_km": 601200.0},
        # Batygin et al. 2019: e 0.2 to 0.5, i 15 to 25 deg.  On file is the 2016 nominal orbit, on purpose.
        ("solar", "Planet Nine"): {"eccentricity": 0.60, "inclination": 30.0},
    }
    # (tab, object, column) of a cell that was changed to a value its source still differs from.
    CHANGED_AND_STILL_DIFFERENT: set = set()
    # (tab, object, column) of a cell corrected to what its source gives, whose label is settled, on an object that
    # keeps another source that differs: Proxima Cen c's distance is Gaia DR3's since 19 Dec 2026, and two papers
    # still dispute that the planet exists.
    CORRECTED_AND_SETTLED = {(src.UNCONFIRMED, "Proxima Cen c", "Distance (ly)")}

    def differing(self):
        return {(tab, name) for tab, objects in self.data.items() for name, rows in objects.items()
                if any(label.startswith(DIFFERS) for label, _ in rows)}

    def test_the_file_is_what_the_build_writes(self):
        assert builder().build() == self.data, "rebuild: python data/verification_2026_12/build_object_sources.py"

    def test_a_settled_source_says_what_it_supports(self):
        def label(tab, name, cite):
            return next(text for text, _ in self.data[tab][name] if cite in text)

        assert label("builtin:solar", "Earth", "JPL Horizons") == "Position: JPL Horizons"
        # Its mass on file is this catalogue's 0.04 M-sun, and always was.
        assert label(src.PLANETS, "ksi UMa D", "Multiple Star Catalog").startswith("Mass: ")
        # Proxima b's period and mass are Suarez Mascareno et al. 2025's since 17 Dec 2026.
        for system in ("alpha-centauri", "proxima-centauri"):
            assert label(f"builtin:{system}", "Proxima Centauri b", "Faria et al. 2022").startswith("See also: ")
        # Withdrawn in version 2 of the paper; the row went to Rejected candidates, and its sources with it.
        for name in ("GJ 4274 (Gaia DR4 candidate)", "GJ 518 (Gaia DR4 candidate)"):
            assert name not in self.data[src.UNCONFIRMED]
            assert label("Rejected candidates", name, "Kervella et al. 2026").startswith("Withdrawn by its authors: ")
        # Proxima's planets hold Proxima's own distance since 19 Dec 2026, the one this record gives.
        assert label(src.UNCONFIRMED, "Proxima Cen c", "Gaia DR3 star record") == "Distance: Gaia DR3 star record, Proxima Cen"
        # Gaia BH1 to BH3 hold Gaia DR4's mass, period and distance since the same day: the discovery paper is what
        # the earlier values agree with, and Gaia DR4's paper what the row holds.
        for name, paper in (("Gaia BH1", "MNRAS 518, 1057"), ("Gaia BH2", "MNRAS 521, 4323"), ("Gaia BH3", "A&A 686, L2")):
            assert label("100 Nearest Black Holes", name, paper).startswith("Discovery, earlier values: ")
            assert label("100 Nearest Black Holes", name, "Mazeh et al.").startswith("Orbit, mass, distance: ")

    def test_what_a_source_differs_from_is_still_a_row_of_its_tab(self):
        """A row taken off its tab was corrected: its sources go with it, and are settled where they now agree."""
        tabs = load_snapshot_workbook()["tabs"]
        gone = []
        for tab, name in sorted(self.differing()):
            if tab.startswith("builtin:"):
                continue
            header = [str(h) for h in tabs[tab][0]]
            named = {0, header.index("Star (component)")} if "Star (component)" in header else {0}
            if not any(row[i] == name for row in tabs[tab][1:] for i in named if i < len(row)):
                gone.append((tab, name))
        assert gone == []

    def test_a_cell_a_source_differs_from_holds_what_the_check_found(self):
        """Where the check set one number on file against a source, and the object still has a source that reads
        as differing, the cell holds that number.  Correct the cell and this fails, until the source is settled or
        the cell is listed in CHANGED_AND_STILL_DIFFERENT."""
        tabs = load_snapshot_workbook()["tabs"]
        differing, compared, changed = self.differing(), 0, []
        for path in sorted((VERIFICATION / "agent_output").glob("?.json")):
            for f in json.loads(path.read_text(encoding="utf-8"))["findings"]:
                tab, name, column = f.get("tab"), f.get("object"), f.get("column")
                if (tab, name) not in differing or (tab, name, column) in (self.CHANGED_AND_STILL_DIFFERENT
                                                                         | self.CORRECTED_AND_SETTLED):
                    continue
                header = [str(h) for h in tabs.get(tab, [[]])[0]]
                try:
                    was = float(f["on_file"])
                except (TypeError, ValueError):
                    continue                    # prose, or several cells at once: nothing to compare by rule
                if column not in header:
                    continue
                key = header.index("Star (component)") if "Star (component)" in header else 0
                now = next(row for row in tabs[tab][1:] if name in (row[key], row[0]))[header.index(column)]
                compared += 1
                if not isinstance(now, (int, float)) or now != pytest.approx(was):
                    changed.append((tab, name, column, was, now))
        assert compared, "nothing was compared"
        assert changed == []

    def test_a_featured_value_a_source_differs_from_is_as_the_check_found_it(self):
        """Change one and this fails, until its source is settled or the new value is pinned in FEATURED."""
        labelled = {(tab.split(":", 1)[1], name) for tab, name in self.differing() if tab.startswith("builtin:")}
        assert labelled == set(self.FEATURED)
        for (key, name), values in self.FEATURED.items():
            body = next(b for b in get_builtin_system(key).bodies if b.name == name)
            for field, value in values.items():
                held = getattr(body, field) if hasattr(body, field) else getattr(body.elements, field)
                assert held == pytest.approx(value), (name, field)


class TestTheMarks:
    """What the workbook boxes pink (from Wikipedia) and orange (inferred): data/references_2026_12/build_marks.py."""
    data = json.loads(src.MARKS.read_text(encoding="utf-8"))

    def test_it_was_built_from_the_snapshot_in_the_repository(self):
        assert (ROOT / "data" / f"{self.data['book']}.xlsx").exists(), "rebuild: python data/references_2026_12/build_marks.py"

    def test_every_row_has_words_and_a_web_address(self):
        for text, url in self.data["methods"]:
            assert text.strip() and re.match(r"https?://\S+$", url), (text, url)
        for tab, objects in self.data["tabs"].items():
            for name, mark in objects.items():
                assert mark.get("wiki") or mark.get("est"), (tab, name)
                for label, url in mark.get("wiki", ()):
                    assert label.strip() and re.match(r"https?://\S+$", url), (tab, name, label)
                for fields, i in mark.get("est", ()):
                    assert fields.strip() and 0 <= i < len(self.data["methods"]), (tab, name)

    def test_a_wikipedia_value_links_the_article_and_the_source_it_cites(self):
        """GJ 338 A's luminosity: the log's first row, found by the star's name and not by its border."""
        out = dict(s[:2] for s in src.found(src.add([], "GJ 338 A", src.MULTI, src.SYSTEMS)))
        assert out["From Wikipedia (Luminosity): ADS 7251"] == "https://en.wikipedia.org/wiki/ADS_7251"
        cited = [label for label in out if label.startswith("Luminosity, the source Wikipedia cites: ")]
        assert len(cited) == 1 and out[cited[0]] == "https://doi.org/10.1051/0004-6361/201937050"

    def test_an_inferred_value_is_a_footnote_and_not_a_source(self):
        out = src.add([], "PSR J0437-4715", *src.NEUTRON_STARS)
        notes = src.estimated(out)
        assert notes and out[-len(notes):] == notes, "the footnote rows come last"
        assert any(label.startswith("Distance") for label, _, _ in notes)
        assert all(": " in label and url.startswith("http") for label, url, _ in notes)
        assert not any("INFERRED" in label for label, _, _ in notes)
        assert src.found(out)[-1] == ["Hybrasil dataset: 100 Nearest Pulsars", src.DATASET_URL]

    def test_a_featured_system_is_hardcoded_and_carries_no_mark(self):
        assert all(len(s) == 2 for b in get_builtin_system("solar").bodies for s in b.sources)

    def test_the_panel_draws_the_footnote_under_an_asterisk(self):
        kit = (ROOT / "hybrasil" / "viz" / "band_kit.js").read_text(encoding="utf-8")
        assert "=== 'estimate'" in kit and "Sources' + (est.length ? '*' : '')" in kit
        assert src.ESTIMATE == "estimate"


class TestThePanels:
    @pytest.mark.parametrize("key", BUILTIN_NAMES)
    def test_every_featured_body_has_an_outside_source(self, key):
        assert [b.name for b in get_builtin_system(key).bodies if not outside(b.sources)] == []

    def test_nearly_every_catalog_body_has_one(self, catalog):
        """Not all: a row added to the sheet after the last verification has none until it is researched."""
        bodies = [b for h in catalog.hosts() for b in build_star_system(catalog, h).bodies]
        missing = [b.name for b in bodies if not outside(b.sources)]
        assert len(missing) <= 0.05 * len(bodies), missing

    def test_no_link_is_blank_when_the_sheet_is_not_reachable(self, catalog):
        for h in catalog.hosts()[:60]:
            for b in build_star_system(catalog, h).bodies:
                assert all(s[1] for s in b.sources), b.name


def test_the_hardcoded_dois_are_the_papers_they_name():
    """Five opened another paper, or none, until the December 2026 verification."""
    links = {url for k in BUILTIN_NAMES for b in get_builtin_system(k).bodies for _, url in b.sources}
    for wrong in ("0004-6361:20011605", "201629201", "asna.200510539", "201833620", "S1063773715010041",
                  "titanfact", "tritonfact"):
        assert not any(wrong in u for u in links), wrong
