# SPDX-FileCopyrightText: 2026 Cade Summers
# SPDX-License-Identifier: AGPL-3.0-or-later
"""A system's slug, its link and its facts file (web/links.py, web/facts.py).

The facts file is what an AI assistant is handed in place of a scene: it must
be small, carry the published numbers with their sources, and name its author.
"""

import json
import threading
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET

import pytest

from hybrasil.web import discovery
from hybrasil.web.app import make_server
from hybrasil.web.facts import credit, system_facts
from hybrasil.web.links import slug, slugs, system_url
from hybrasil.web.static_site import MCP_FILE, MCP_PANEL_FILE, SITEMAP_FILE, build_site
from tests.test_static_site import small_library


@pytest.fixture(scope="module")
def library():
    return small_library()


@pytest.fixture(scope="module")
def site(library, tmp_path_factory):
    out = tmp_path_factory.mktemp("facts") / "site"
    build_site(library, out, "solar")
    return out


def _json(path):
    return json.loads(path.read_text(encoding="utf-8"))


class TestLinks:
    def test_a_link_names_a_system_by_its_slug(self):
        assert system_url("https://hybrasil.app", slug("catalog:tau Cet")) == "https://hybrasil.app/?system=catalog-tau-cet"
        assert system_url("https://hybrasil.app/", "solar", "Earth") == "https://hybrasil.app/?system=solar&body=Earth"
        assert system_url("https://x.test", "a", "Proxima Centauri b").endswith("&body=Proxima%20Centauri%20b")

    def test_slugs_are_unique_where_ids_slug_alike(self):
        s = slugs(["catalog:HD 1", "catalog:hd-1", "solar"])
        assert s["solar"] == "solar" and len(set(s.values())) == 3
        assert all(v.startswith("catalog-hd-1-") for k, v in s.items() if k != "solar")

    def test_every_index_entry_has_its_slug(self, library):
        index = library.index()
        assert all(e["slug"] == slug(e["id"]) for e in index)       # no clash in the test library
        assert len({e["slug"] for e in index}) == len(index)
        assert library.entry("catalog-test-a")["id"] == "catalog:Test A" == library.entry("catalog:Test A")["id"]
        assert library.entry("no-such") is None


class TestSystemFacts:
    def test_a_system_is_its_bodies_with_their_numbers_and_sources(self, library):
        facts, objects = library.facts("trappist-1")
        assert objects == [] and facts["slug"] == "trappist-1" and facts["kind"] == "planetary"
        assert facts["url"] == "https://hybrasil.app/?system=trappist-1"
        by = {b["name"]: b for b in facts["bodies"]}
        star = by["TRAPPIST-1"]
        assert star["type"] == "star" and "orbit" not in star and star["luminosity_sun"] > 0
        e = by["TRAPPIST-1e"]
        assert e["type"] == "planet" and e["orbits"] == "TRAPPIST-1" and e["status"] == "confirmed"
        assert e["orbit"]["semi_major_axis_au"] == pytest.approx(0.0293, rel=0.02)
        assert e["orbit"]["period_days"] == pytest.approx(6.1, rel=0.01)
        assert e["sources"] and e["sources"][0][1].startswith("http")
        assert len([b for b in facts["bodies"] if b["type"] == "planet"]) == 7

    def test_it_is_read_from_the_system_the_scene_was_drawn_from(self, library):
        # One build: the facts cannot disagree with the picture.
        system, _ = library._system("trappist-1")
        facts, _ = library.facts("trappist-1")
        el = next(b for b in system.bodies if b.name == "TRAPPIST-1b").elements
        got = next(b for b in facts["bodies"] if b["name"] == "TRAPPIST-1b")["orbit"]
        assert got["semi_major_axis_au"] == pytest.approx(el.semi_major_axis, rel=1e-5)
        assert got["eccentricity"] == pytest.approx(el.eccentricity, abs=1e-6)
        assert library._system("trappist-1")[0] is system

    def test_a_band_is_two_radii_round_its_star(self, library):
        facts, _ = library.facts("alpha-centauri")
        water = [b for b in facts["solvent_bands"] if b["solvent"] == "water"]
        assert {b["star"] for b in water} == {"Alpha Centauri A", "Alpha Centauri B",
                                              "Proxima Centauri (hypothetical orbit)"}
        drawn = [b for b in facts["solvent_bands"] if "inner_au" in b]
        assert len(drawn) > 12 and all(0 < b["inner_au"] < b["outer_au"] for b in drawn)
        # Carbon dioxide has no liquid phase at 1 bar: said so, never given as a ring of radius 0.
        dry = [b for b in facts["solvent_bands"] if "inner_au" not in b]
        assert {b["solvent"] for b in dry} == {"carbon-dioxide"} and all(b["liquid"] is False for b in dry)
        # Per star and scaling with sqrt(L): never one AU figure for all three.
        assert len({b["inner_au"] for b in water}) == 3
        assert "liquid" in facts["solvent_bands_note"]

    def test_a_candidate_and_a_hypothetical_say_so_and_a_barycentre_is_left_out(self, library):
        facts, _ = library.facts("alpha-centauri")
        by = {b["name"]: b for b in facts["bodies"]}
        assert by["Proxima Centauri (hypothetical orbit)"]["status"] == "hypothetical"
        assert by["Alpha Centauri Ab (candidate)"]["status"] == "candidate"
        assert by["Proxima Centauri b"]["status"] == "confirmed"
        castor, _ = library.facts("castor")
        assert castor["bodies"] and not any(b["type"] == "barycentre" for b in castor["bodies"])

    def test_every_name_in_orbits_and_star_is_listed(self, library):
        for e in library.index():
            if e.get("view"):
                continue
            facts, _ = library.facts(e["id"])
            stars = {b["name"] for b in facts["bodies"]}
            names = stars | {b["name"] for b in facts.get("barycentres", [])}
            for b in facts["bodies"] + facts.get("barycentres", []):
                assert b.get("orbits") is None or b["orbits"] in names, (e["id"], b["name"], b["orbits"])
            assert all(z["star"] in stars for z in facts.get("solvent_bands", [])), e["id"]
        castor, _ = library.facts("castor")
        assert len(castor["barycentres"]) == 4 and "not objects" in castor["barycentres_note"]

    def test_an_assumed_element_is_named_and_never_given(self, library):
        by = {b["name"]: b["orbit"] for b in library.facts("alpha-centauri")[0]["bodies"] if "orbit" in b}
        b = by["Proxima Centauri b"]
        assert b["semi_major_axis_au"] and b["period_days"] and "eccentricity" not in b and "inclination_deg" not in b
        assert b["not_measured"] == ["eccentricity", "inclination_deg", "ascending_node_deg", "argument_of_periapsis_deg"]
        # A binary whose orbit is measured keeps all of it; one detection's distance is a projected separation.
        assert by["Alpha Centauri B"]["inclination_deg"] == 79.2 and "not_measured" not in by["Alpha Centauri B"]
        assert by["Alpha Centauri Ab (candidate)"]["projected_separation_au"] == 1.1
        assert "semi_major_axis_au" not in by["Alpha Centauri Ab (candidate)"]
        # A transit gives an inclination and no node.  Earth's zeros are the ecliptic's definition, so they stay.
        e = next(x for x in library.facts("trappist-1")[0]["bodies"] if x["name"] == "TRAPPIST-1e")["orbit"]
        assert e["inclination_deg"] > 89 and e["not_measured"] == ["ascending_node_deg"]
        # Planet b's plane round ups And is one stable trial, not an observation.
        ups = {b["name"]: b for b in library.facts("upsilon-andromedae")[0]["bodies"]}
        assert "inclination_deg" not in ups["ups And b"]["orbit"] and ups["ups And c"]["orbit"]["inclination_deg"] == 12.62
        # A minimum mass says it is one.
        prox = next(x for x in library.facts("proxima-centauri")[0]["bodies"] if x["name"] == "Proxima Centauri b")
        assert "minimum mass" in prox["mass_note"]
        earth = next(x for x in library.facts("solar")[0]["bodies"] if x["name"] == "Earth")["orbit"]
        assert earth["inclination_deg"] == 0 and "not_measured" not in earth
        # The catalog has no angle columns at all.
        facts, _ = library.facts("catalog:Test A")
        for body in facts["bodies"]:
            if "orbit" in body:
                assert not {"inclination_deg", "ascending_node_deg", "argument_of_periapsis_deg"} & set(body["orbit"])
        assert "not_measured" in facts["orbits_note"]

    def test_the_galactic_centre_is_a_black_hole_and_its_stars_bring_their_panel_rows(self, monkeypatch):
        monkeypatch.setenv("HYBRASIL_DATA_SOURCE", "snapshot")
        from hybrasil.data.sgr_a_loader import build_sgr_a_system, load_sgr_a
        facts = system_facts({"id": "galactic:sgr-a", "name": "Sgr A* Cluster"}, "galactic-sgr-a",
                             build_sgr_a_system(load_sgr_a()), {})
        by = {b["name"]: b for b in facts["bodies"]}
        hole = by["Sgr A* (supermassive black hole)"]
        assert hole["type"] == "supermassive black hole" and any(r[0] == "Distance from the Sun" for r in hole["rows"])
        s2 = {r[0]: r[1] for r in by["S2"]["rows"]}
        assert by["S2"]["type"] == "star" and by["S2"]["orbits"] == hole["name"]
        assert s2["Stellar class"] and s2["Pericentre"] and s2["Orbit source"]
        assert any("GRAVITY does not see it" in r[2] for r in by["S62 (disputed)"]["rows"])
        assert not any(r[1] in ("", "Unknown") for b in facts["bodies"] for r in b.get("rows", []))
        # The largest facts file there is, and no longer one answer's worth: its sources alone are 90,000
        # characters.  The file is not capped.  What the server answers from it is, in
        # tests/test_mcp.py::TestTheTools::test_a_system_of_many_bodies_is_given_in_brief.

    def test_an_estimate_is_not_listed_as_a_source(self, monkeypatch):
        from hybrasil.data.object_sources import ESTIMATE
        from hybrasil.web.facts import ESTIMATES_NOTE, _sources
        got = _sources([["Orbit: a paper", "https://a.test"], ["Mass, Radius: 2 x 3, both published", "https://b.test", ESTIMATE],
                        ["no method named", "https://c.test", ESTIMATE]])
        assert got["sources"] == [["Orbit: a paper", "https://a.test"]]
        assert got["estimates"] == [{"values": "Mass, Radius", "method": "2 x 3, both published", "url": "https://b.test"},
                                    {"method": "no method named", "url": "https://c.test"}]
        assert _sources(None) == {"sources": [], "estimates": []}
        # The workbook's own: the S-stars' periods are worked out from each orbit, and say so apart from the papers.
        monkeypatch.setenv("HYBRASIL_DATA_SOURCE", "snapshot")
        from hybrasil.data.sgr_a_loader import build_sgr_a_system, load_sgr_a
        system = build_sgr_a_system(load_sgr_a())
        facts = system_facts({"id": "galactic:sgr-a", "name": "Sgr A* Cluster"}, "galactic-sgr-a", system, {})
        assert facts["estimates_note"] == ESTIMATES_NOTE and "not sources" in ESTIMATES_NOTE
        s2 = next(b for b in facts["bodies"] if b["name"] == "S2")
        assert any(e["values"] == "Orbital period" and e["method"] and e["url"].startswith("http") for e in s2["estimates"])
        marked = sum(1 for b in system.bodies for s in b.sources or [] if len(s) > 2)
        assert marked == sum(len(b.get("estimates", [])) for b in facts["bodies"]) > 40
        assert all(len(s) == 2 for b in facts["bodies"] for s in b.get("sources", []))

    def test_the_tabs_inferred_orbits_are_known_for_what_they_are(self, monkeypatch):
        monkeypatch.setenv("HYBRASIL_DATA_SOURCE", "snapshot")
        from hybrasil.data.planetless_loader import load_planetless
        rows = [r for ps in load_planetless()[0].values() for r in ps.rows if r.separation_from]
        wide = [r for r in rows if r.projected]
        assert len(wide) > 100 and all("period" in r.assumed and "semi_major_axis" not in r.assumed for r in wide)
        assert any("semi_major_axis" in r.assumed for r in rows) and any(not r.assumed for r in rows)
        # A member's share of a projected separation is worked out from the masses: not a separation.
        from hybrasil.data.hierarchy import _scaled, relative_orbit
        rel = relative_orbit(wide[0])
        part = _scaled(rel, rel.semi_major_axis / 3, flip=True)
        assert not part.projected and "semi_major_axis" in part.assumed
        assert _scaled(rel, rel.semi_major_axis, flip=True).projected

    def test_a_mutual_inclination_is_not_called_an_inclination(self, monkeypatch):
        monkeypatch.setenv("HYBRASIL_DATA_SOURCE", "snapshot")
        from hybrasil.data.catalog_loader import build_star_system, parse_workbook
        from hybrasil.data.snapshot import load_snapshot_workbook
        catalog = parse_workbook(load_snapshot_workbook())
        host = next(h for h in catalog.hosts() if h.lower().startswith("nu oct"))
        facts = system_facts({"id": host, "name": host}, "x", build_star_system(catalog, host), {})
        b = next(x for x in facts["bodies"] if x.get("orbit_direction"))
        assert b["orbit"]["mutual_inclination_deg"] == 174 and "inclination_deg" not in b["orbit"]
        assert "inclination_deg" in b["orbit"]["not_measured"]

    def test_the_bands_note_says_the_pressure_they_were_built_at(self):
        from hybrasil.mechanics.solvent_bands import SolventChoice
        lib = small_library()
        lib.bands = SolventChoice.parse("water", pressure_bar=50)
        assert "at 50 bar" in lib.facts("solar")[0]["solvent_bands_note"]

    def test_it_names_its_author_and_its_licence(self, library):
        a = discovery.about()
        for sid in ("solar", "nearest-galaxies"):
            c = library.facts(sid)[0]["credit"]
            assert c == credit() and c["creator"] == a["author"]["name"] and c["licence"] == "CC BY-SA 4.0"
            assert a["site"] in c["notice"] and a["author"]["name"] in c["notice"] and c["cite"]

    def test_it_is_small(self, library):
        # A scene is hundreds of kilobytes; this is what a model is handed whole.
        for e in library.index():
            if not e.get("view"):
                assert len(json.dumps(library.facts(e["id"])[0])) < 60_000, e["id"]

    def test_no_value_is_a_stand_in(self, library):
        text = json.dumps(library.facts("solar")[0])
        assert "NaN" not in text and "Infinity" not in text and "null" not in text


class TestViewFacts:
    def test_a_view_is_a_list_of_names_and_an_object_a_file(self, library):
        summary, objects = library.facts("nearest-galaxies")
        assert summary["kind"] == "galaxies" and summary["n_objects"] == len(objects) == len(summary["objects"]) > 50
        assert [o["n"] for o in summary["objects"]] == list(range(len(objects)))
        assert summary["object_url"] == "facts/nearest-galaxies/{n}.json"
        n = next(o["n"] for o in summary["objects"] if o["name"] == "Large Magellanic Cloud")
        lmc = objects[n]
        assert lmc["view"] == "nearest-galaxies" and "LMC" in lmc["aliases"]
        assert all(len(r) == 3 for r in lmc["rows"]) and any(r[0] == "Type" for r in lmc["rows"])
        assert lmc["url"] == "https://hybrasil.app/?system=nearest-galaxies&body=Large%20Magellanic%20Cloud"
        assert lmc["credit"]["creator"] == "Cade Summers"
        # The summary is a few kilobytes however many objects; none of them is large.
        assert len(json.dumps(summary)) < 60_000 and max(len(json.dumps(o)) for o in objects) < 20_000

    def test_a_star_of_the_motion_view_names_the_system_it_opens(self, library):
        from hybrasil.web.facts import view_facts
        entry = {"id": "nearby-star-motion", "name": "Nearby Stellar Motion", "kind": "motion"}
        payload = {"scene": {"title": "t", "units": "ly", "info": {"Sun": {"rows": [["Position", "the origin", ""]]}}},
                   "body_info": {"tau Cet": {"rows": [], "goto": "catalog:tau Cet", "aka": ["Durre Menthor"],
                                             "sources": [["Exists: SIMBAD", "https://s.test"],
                                                         ["Galactic longitude l: RA and Dec, rotated", "https://d.test", "estimate"]]},
                                 "Kapteyn": {"rows": [], "goto_note": "Exoplanet system recently refuted"}}}
        summary, objects = view_facts(entry, "nearby-star-motion", payload, "https://hybrasil.app",
                                      slug_of={"catalog:tau Cet": "catalog-tau-cet"})
        assert [o["name"] for o in summary["objects"]] == ["Sun", "tau Cet", "Kapteyn"]
        tau = objects[1]
        assert tau["system"] == "catalog-tau-cet" and tau["aliases"] == ["Durre Menthor"]
        assert tau["system_url"] == "https://hybrasil.app/?system=catalog-tau-cet"
        assert objects[2]["note"] == "Exoplanet system recently refuted" and "system" not in objects[2]
        # How a value was worked out is told apart from where one was found, and the summary says what that is.
        assert tau["sources"] == [["Exists: SIMBAD", "https://s.test"]]
        assert tau["estimates"] == [{"values": "Galactic longitude l", "method": "RA and Dec, rotated", "url": "https://d.test"}]
        assert "not sources" in summary["estimates_note"] and "estimates" not in objects[2]
        del payload["body_info"]["tau Cet"]["sources"]
        assert "estimates_note" not in view_facts(entry, "nearby-star-motion", payload, "https://hybrasil.app")[0]


class TestTheServerAndTheSite:
    def test_the_server_serves_facts_by_slug(self, library):
        srv = make_server(library, "solar", port=0)
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        base = f"http://127.0.0.1:{srv.server_address[1]}"
        get = lambda p: json.loads(urllib.request.urlopen(base + p).read())          # noqa: E731
        try:
            index = get("/api/systems")["systems"]
            e = next(x for x in index if x["id"] == "catalog:Test A")
            assert e["slug"] == "catalog-test-a" and e["facts_url"] == "/api/facts/catalog-test-a.json"
            assert get(e["facts_url"])["name"] == "Test A"
            assert get("/api/facts/nearest-galaxies/0.json")["view"] == "nearest-galaxies"
            for missing in ("/api/facts/no-such.json", "/api/facts/nearest-galaxies/99999.json", "/api/facts/solar/0.json"):
                with pytest.raises(urllib.error.HTTPError) as err:
                    get(missing)
                assert err.value.code == 404
        finally:
            srv.shutdown()
            srv.server_close()

    def test_the_site_has_a_facts_file_for_every_system(self, library, site):
        index = _json(site / "api" / "systems.json")["systems"]
        assert len(index) == len(library.index())
        for e in index:
            assert e["facts_url"] == f"api/facts/{e['slug']}.json" and e["url"] == f"api/systems/{e['slug']}.json"
            facts = _json(site / e["facts_url"])
            assert facts["slug"] == e["slug"] and facts["credit"]["creator"] == "Cade Summers"
            if e.get("view"):
                assert len(list((site / "api" / "facts" / e["slug"]).glob("*.json"))) == facts["n_objects"]
        assert _json(site / "api/facts/nearest-galaxies/0.json") == library.facts("nearest-galaxies")[1][0]

    def test_the_data_may_be_read_from_another_origin(self, site):
        # The panel an assistant shows the map in is on its host's origin, not ours.
        headers = (site / "_headers").read_text(encoding="utf-8")
        for block in ("/api/*", "/sky/*"):
            assert "Access-Control-Allow-Origin: *" in headers.split(block)[1].split("\n\n")[0]

    def test_llms_full_and_the_sitemap_list_every_link(self, library, site):
        a = discovery.about()
        text = (site / discovery.LLMS_FULL_FILE).read_text(encoding="utf-8")
        urls = [loc.text for loc in ET.parse(site / SITEMAP_FILE).getroot().iter(
            "{http://www.sitemaps.org/schemas/sitemap/0.9}loc")]
        assert urls[0] == a["site"] + "/" and len(urls) == len(library.index()) + 1
        for e in library.index():
            link = system_url(a["site"], e["slug"])
            assert f"[{e['name']}]({link})" in text and link in urls
        assert a["author"]["name"] in text and "CC BY-SA 4.0" in text
        assert f"Sitemap: {a['site']}/{SITEMAP_FILE}" in (site / "robots.txt").read_text(encoding="utf-8")

    def test_llms_txt_says_where_the_data_and_the_connector_are(self):
        text, a = discovery.llms_txt(), discovery.about()
        for needle in (f"{a['site']}/mcp", f"{a['site']}/api/systems.json", "api/facts/<slug>.json",
                       "?system=<slug>", f"{a['site']}/{discovery.LLMS_FULL_FILE}"):
            assert needle in text, needle

    def test_the_site_has_what_the_mcp_server_reads(self, site):
        about, panel = _json(site / MCP_FILE), _json(site / MCP_PANEL_FILE)
        assert about["credit"] == credit() and about["site"] == "https://hybrasil.app"
        assert about["panel_uri"] == panel["uri"] and panel["uri"].startswith("ui://hybrasil/viewer-")
