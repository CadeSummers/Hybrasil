# SPDX-FileCopyrightText: 2026 Cade Summers
# SPDX-License-Identifier: AGPL-3.0-or-later
"""The papers behind each object (data/object_sources.py): the file is sound, and the panels carry it."""

import json
import re
from pathlib import Path

import pytest

from hybrasil.data import object_sources as src
from hybrasil.data.builtin_systems import BUILTIN_NAMES, get_builtin_system
from hybrasil.data.catalog_loader import build_star_system, parse_workbook
from hybrasil.data.snapshot import load_snapshot_workbook

ROOT = Path(__file__).resolve().parents[1]


def outside(sources):
    return [s for s in sources or [] if s[1] and s[1] != src.DATASET_URL and "docs.google.com" not in s[1]]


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
