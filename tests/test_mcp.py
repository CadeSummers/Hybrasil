# SPDX-FileCopyrightText: 2026 Cade Summers
# SPDX-License-Identifier: AGPL-3.0-or-later
"""The MCP server (hybrasil/web/mcp_core.js, functions/mcp.js) and the panel it shows the map in.

The server runs under node against a site built here, with no Cloudflare: the
same `handle()` the hosted function calls.  It must answer today's stateless
clients (2026-07-28) and last year's `initialize` handshake alike, from the
facts files alone, and put the link and the credit in every result.

The panel runs in Chromium inside a frame served with the content policy the
MCP Apps specification gives a panel, talking to a stand-in host: what it can
load there, it can load in an assistant.  docs/architecture/mcp.md.
"""

import functools
import json
import shutil
import subprocess
import threading
import time
from http.server import BaseHTTPRequestHandler, SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import pytest

from hybrasil.web.facts import credit
from hybrasil.web.mcp_panel import UI_MIME, panel
from hybrasil.web.static_site import build_site
from tests.test_static_site import small_library

ROOT = Path(__file__).resolve().parent.parent
CORE = ROOT / "hybrasil" / "web" / "mcp_core.js"
FUNCTION = ROOT / "functions" / "mcp.js"
NODE = shutil.which("node")
needs_node = pytest.mark.skipif(NODE is None, reason="node is not installed")
MODERN = "2026-07-28"
NOTICE = credit()["notice"]

HARNESS = r"""
import { pathToFileURL } from 'node:url';
import fs from 'node:fs';
import path from 'node:path';
const [corePath, fnPath, siteDir, scenarioPath] = process.argv.slice(2);
const { handle } = await import(pathToFileURL(corePath));
const { siteFiles } = await import(pathToFileURL(fnPath));
const read = { async json(p) { try { return JSON.parse(fs.readFileSync(path.join(siteDir, p), 'utf8')); } catch (e) { return null; } } };
// The hosted function's reader, over a stand-in for Cloudflare's ASSETS: a missing file is the front page, 200.
const ASSETS = { async fetch(url) {
  const f = path.join(siteDir, decodeURIComponent(new URL(url).pathname));
  return fs.existsSync(f) && fs.statSync(f).isFile()
    ? new Response(fs.readFileSync(f), { headers: { 'Content-Type': 'application/json' } })
    : new Response('<!DOCTYPE html>', { headers: { 'Content-Type': 'text/html' } });
} };
const out = [];
for (const s of JSON.parse(fs.readFileSync(scenarioPath, 'utf8'))) {
  const headers = { 'Content-Type': 'application/json', Accept: 'application/json, text/event-stream', ...(s.headers || {}) };
  for (const k of Object.keys(headers)) if (headers[k] === null) delete headers[k];
  const method = s.http || 'POST';
  const req = new Request('https://hybrasil.app/mcp', { method, headers,
    body: method === 'POST' ? (typeof s.body === 'string' ? s.body : JSON.stringify(s.body)) : undefined });
  const r = await handle(req, s.assets ? siteFiles(req, s.assets === 'none' ? {} : { ASSETS }) : read);
  const text = await r.text();
  out.push({ status: r.status, type: r.headers.get('Content-Type'), cors: r.headers.get('Access-Control-Allow-Origin'),
             allow: r.headers.get('Allow'), session: r.headers.get('Mcp-Session-Id'), body: text ? JSON.parse(text) : null });
}
console.log(JSON.stringify(out));
"""


@pytest.fixture(scope="module")
def library():
    return small_library()


@pytest.fixture(scope="module")
def site(library, tmp_path_factory):
    out = tmp_path_factory.mktemp("mcp") / "site"
    build_site(library, out, "solar")
    return out


@pytest.fixture(scope="module")
def run(site, tmp_path_factory):
    tmp = tmp_path_factory.mktemp("mcp-run")
    harness = tmp / "run.mjs"
    harness.write_text(HARNESS, encoding="utf-8")

    def go(scenarios):
        sc = tmp / "scenarios.json"
        sc.write_text(json.dumps(scenarios), encoding="utf-8")
        out = subprocess.run([NODE, str(harness), str(CORE), str(FUNCTION), str(site), str(sc)],
                             capture_output=True, text=True, encoding="utf-8")
        assert out.returncode == 0, out.stderr
        return json.loads(out.stdout)
    return go


def modern(method, params=None, rid=1, **over):
    """A request as a 2026-07-28 client sends it: its version in `_meta` and the headers that mirror the body."""
    params = dict(params or {})
    params["_meta"] = {"io.modelcontextprotocol/protocolVersion": MODERN,
                       "io.modelcontextprotocol/clientCapabilities": {}}
    headers = {"MCP-Protocol-Version": MODERN, "Mcp-Method": method}
    name = params.get("name") or params.get("uri")
    if name:
        headers["Mcp-Name"] = name
    headers.update(over.pop("headers", {}))
    return {"body": {"jsonrpc": "2.0", "id": rid, "method": method, "params": params}, "headers": headers, **over}


def legacy(method, params=None, rid=1, **over):
    body = {"jsonrpc": "2.0", "id": rid, "method": method}
    if params is not None:
        body["params"] = params
    return {"body": body, **over}


def call(name, arguments=None, **over):
    return modern("tools/call", {"name": name, "arguments": arguments or {}}, **over)


def results(run, *scenarios):
    out = run(list(scenarios))
    for r in out:
        assert r["status"] == 200 and "error" not in r["body"], r
    return [r["body"]["result"] for r in out]


pytestmark = needs_node


class TestTheProtocol:
    def test_a_modern_client_discovers_the_server_with_no_handshake(self, run):
        r, = run([modern("server/discover")])
        assert r["status"] == 200 and r["type"].startswith("application/json") and r["session"] is None
        res = r["body"]["result"]
        assert res["resultType"] == "complete" and res["supportedVersions"][0] == MODERN
        assert res["ttlMs"] > 0 and res["cacheScope"] == "public"
        assert set(res["capabilities"]) >= {"tools", "resources"}
        assert "io.modelcontextprotocol/ui" in res["capabilities"]["extensions"]
        assert res["_meta"]["io.modelcontextprotocol/serverInfo"]["name"] == "hybrasil"
        # What it is for, who made it, and that the credit is owed; short enough for every client.
        assert "Cade Summers" in res["instructions"] and "CC BY-SA 4.0" in res["instructions"]
        assert "rather than drawing one" in res["instructions"] and len(res["instructions"]) < 4096

    def test_an_older_client_still_shakes_hands(self, run):
        init, note, ping, tools = run([
            legacy("initialize", {"protocolVersion": "2025-06-18", "capabilities": {}, "clientInfo": {"name": "t", "version": "0"}}),
            {"body": {"jsonrpc": "2.0", "method": "notifications/initialized"}},
            legacy("ping"), legacy("tools/list", headers={"MCP-Protocol-Version": "2025-06-18"})])
        res = init["body"]["result"]
        assert res["protocolVersion"] == "2025-06-18" and res["serverInfo"]["name"] == "hybrasil"
        assert "Cade Summers" in res["instructions"] and "resultType" not in res
        assert (note["status"], note["body"]) == (202, None)
        assert ping["body"]["result"] == {}
        assert len(tools["body"]["result"]["tools"]) == 5 and "ttlMs" not in tools["body"]["result"]
        # A version it does not have: it offers its newest handshake version, as the rule says.
        other, = run([legacy("initialize", {"protocolVersion": "2024-11-05", "capabilities": {}})])
        assert other["body"]["result"]["protocolVersion"] == "2025-11-25"

    def test_each_era_keeps_to_its_own_methods(self, run):
        a, b, c = run([modern("initialize"), legacy("server/discover"), modern("ping")])
        assert (a["status"], a["body"]["error"]["code"]) == (404, -32601)
        assert (b["status"], b["body"]["error"]["code"]) == (200, -32601)
        assert c["status"] == 404

    def test_a_modern_request_must_agree_with_its_headers(self, run):
        wrong_method, no_version, wrong_name, b64 = run([
            modern("tools/list", headers={"Mcp-Method": "tools/call"}),
            modern("tools/list", headers={"MCP-Protocol-Version": None}),
            call("find_system", {"query": "sun"}, headers={"Mcp-Name": "system_facts"}),
            call("find_system", {"query": "sun"}, headers={"Mcp-Name": "=?base64?ZmluZF9zeXN0ZW0=?="})])
        for r in (wrong_method, no_version, wrong_name):
            assert (r["status"], r["body"]["error"]["code"]) == (400, -32020), r
        assert b64["status"] == 200 and "result" in b64["body"]

    def test_an_unsupported_version_is_named_with_those_it_has(self, run):
        s = modern("tools/list")
        s["body"]["params"]["_meta"]["io.modelcontextprotocol/protocolVersion"] = "2031-01-01"
        s["headers"]["MCP-Protocol-Version"] = "2031-01-01"
        r, = run([s])
        err = r["body"]["error"]
        assert (r["status"], err["code"]) == (400, -32022)
        assert err["data"] == {"supported": [MODERN, "2025-11-25", "2025-06-18"], "requested": "2031-01-01"}

    def test_it_answers_post_only_and_keeps_no_session(self, run):
        get, delete, options = run([{"http": "GET"}, {"http": "DELETE"}, {"http": "OPTIONS"}])
        assert get["status"] == delete["status"] == 405 and "POST" in get["allow"]
        assert options["status"] == 204 and options["cors"] == "*"

    def test_what_is_not_one_request_is_refused(self, run):
        garbage, batch, not_rpc, big, bad_params = run([
            {"body": "{not json"}, {"body": [legacy("ping")["body"]]}, {"body": {"id": 1, "method": "ping"}},
            {"body": "x" * 70_000}, {"body": {"jsonrpc": "2.0", "id": 1, "method": "tools/list", "params": [1]}}])
        assert (garbage["status"], garbage["body"]["error"]["code"]) == (400, -32700)
        assert (batch["status"], batch["body"]["error"]["code"]) == (400, -32600)
        assert not_rpc["status"] == 400 and big["status"] == 413
        assert (bad_params["status"], bad_params["body"]["error"]["code"]) == (400, -32602)

    def test_any_web_origin_may_call_it_and_nothing_else(self, run):
        # Public, read-only, no cookies, no sign-in: the panel's origin is its host's, and may be any.
        ok, none, bad = run([modern("tools/list", headers={"Origin": "https://abc.claudemcpcontent.com"}),
                             modern("tools/list"), modern("tools/list", headers={"Origin": "file://x"})])
        assert ok["status"] == none["status"] == 200 and ok["cors"] == "*"
        assert bad["status"] == 403


class TestTheTools:
    def test_every_tool_is_named_titled_and_read_only(self, run, site):
        res, = results(run, modern("tools/list"))
        tools = {t["name"]: t for t in res["tools"]}
        assert list(tools) == ["find_system", "list_systems", "system_facts", "find_object", "show_system"]
        for t in tools.values():
            assert t["title"] and len(t["description"]) > 80 and t["inputSchema"]["type"] == "object"
            assert t["inputSchema"]["additionalProperties"] is False
            # What a directory listing asks of every tool.
            assert t["annotations"] == {"title": t["annotations"]["title"], "readOnlyHint": True,
                                        "destructiveHint": False, "idempotentHint": True, "openWorldHint": False}
        # Only show_system has a panel, the one the site was built with.
        uri = json.loads((site / "api/mcp.json").read_text(encoding="utf-8"))["panel_uri"]
        assert tools["show_system"]["_meta"]["ui"]["resourceUri"] == uri
        assert not any("_meta" in t for n, t in tools.items() if n != "show_system")

    def test_find_system_knows_names_planets_nicknames_and_typos(self, run):
        by_planet, by_long_name, typo, view, none = [r["structuredContent"] for r in results(
            run, call("find_system", {"query": "TRAPPIST-1e"}), call("find_system", {"query": "alpha centauri"}),
            call("find_system", {"query": "trapist"}), call("find_system", {"query": "galaxies", "kind": "galaxies"}),
            call("find_system", {"query": "qqqqzz"}))]
        assert by_planet["matches"][0]["slug"] == "trappist-1" and by_planet["matches"][0]["matched_on"] == "TRAPPIST-1e"
        top = by_long_name["matches"][0]
        assert top["slug"] == "alpha-centauri" and top["url"] == "https://hybrasil.app/?system=alpha-centauri"
        assert typo["matches"][0]["slug"] == "trappist-1"
        assert [m["slug"] for m in view["matches"]] == ["nearest-galaxies"]
        assert none["matches"] == [] and "find_object" in none["hint"]

    def test_every_result_carries_the_link_and_the_credit(self, run):
        out = results(run, call("find_system", {"query": "trappist"}), call("list_systems"),
                      call("system_facts", {"system": "trappist-1"}), call("find_object", {"query": "Large Magellanic Cloud"}),
                      call("show_system", {"system": "trappist-1"}))
        for r in out:
            s = r["structuredContent"]
            assert s["credit"] == NOTICE and "https://hybrasil.app/?system=" in r["content"][0]["text"]
            # The text is the same answer, for a client that reads only text.
            assert json.loads(r["content"][0]["text"]) == s and "isError" not in r

    def test_system_facts_is_the_facts_file(self, run, site):
        by_slug, by_name = [r["structuredContent"] for r in results(
            run, call("system_facts", {"system": "catalog-test-a"}), call("system_facts", {"system": "Solar System"}))]
        file = json.loads((site / "api/facts/catalog-test-a.json").read_text(encoding="utf-8"))
        assert {**file, "credit": NOTICE} == by_slug
        assert by_name["slug"] == "solar" and any(b["name"] == "Earth" for b in by_name["bodies"])

    def test_a_name_that_is_not_on_the_map_is_never_answered_for_another(self, run):
        # Each of these is a typo away from something that is there.
        out = run([call(tool, {"system": name}) for tool in ("system_facts", "show_system")
                   for name in ("trapist", "Solar Sistem", "Nearest Galaxy", "Rigil")])
        for r in out:
            res = r["body"]["result"]
            assert res["isError"] is True and "structuredContent" not in res
            assert "not the name of a system" in res["content"][0]["text"]
        assert "TRAPPIST-1 (trappist-1)" in out[0]["body"]["result"]["content"][0]["text"]
        # Written another way, one of its planets, or whole words of one name only: still an answer, and marked.
        for asked, slug in (("trappist", "trappist-1"), ("TRAPPIST-1e", "trappist-1"), ("galaxies", "nearest-galaxies")):
            r, = results(run, call("show_system", {"system": asked}))
            assert r["structuredContent"]["slug"] == slug and r["structuredContent"]["matched_on"]
        # Words that fit several are offered, not chosen between.
        many, = run([call("show_system", {"system": "nearest"})])
        assert many["body"]["result"]["isError"] is True

    def test_gliese_and_gj_are_one_catalog(self, tmp_path):
        js = tmp_path / "s.mjs"
        js.write_text("const { search } = await import(" + json.dumps(CORE.as_uri()) + ");"
                      "const pool = [{name: 'GJ 581'}, {name: 'Gliese 12'}];"
                      "console.log(JSON.stringify(['Gliese 581', 'GJ 12', 'Gl 581'].map((q) => "
                      "{ const h = search(pool, q, 5)[0]; return [h.entry.name, h.tier]; })));", encoding="utf-8")
        out = subprocess.run([NODE, str(js)], capture_output=True, text=True, encoding="utf-8")
        assert json.loads(out.stdout) == [["GJ 581", "exact"], ["Gliese 12", "exact"], ["GJ 581", "exact"]], out.stderr

    def test_a_spelling_guess_is_marked_as_one(self, run):
        typo, right, obj = [r["structuredContent"] for r in results(
            run, call("find_system", {"query": "trapist"}), call("find_system", {"query": "trappist"}),
            call("find_object", {"query": "large magelanic cloud"}))]
        assert typo["matches"][0]["approximate"] is True and "Check the name" in typo["note"]
        assert "approximate" not in right["matches"][0] and "note" not in right
        assert obj["objects"][0]["approximate"] is True and obj["note"]
        # Letters inside another word are a guess too; a whole word of a longer name is not.
        inside, word = [r["structuredContent"] for r in results(
            run, call("find_object", {"query": "agellan"}), call("find_object", {"query": "LMC"}))]
        assert inside["objects"][0]["approximate"] is True and "note" not in word

    def test_a_body_that_is_not_there_is_refused(self, run):
        gone, gone_too = run([call("show_system", {"system": "trappist-1", "body": "TRAPPIST-1z"}),
                              call("system_facts", {"system": "trappist-1", "body": "TRAPPIST-1z"})])
        for r in (gone, gone_too):
            assert r["body"]["result"]["isError"] is True and "TRAPPIST-1" in r["body"]["result"]["content"][0]["text"]
        star, view, one = [r["structuredContent"] for r in results(
            run, call("show_system", {"system": "alpha-centauri", "body": "Proxima Centauri"}),
            call("show_system", {"system": "nearest-galaxies", "body": "LMC"}),
            call("system_facts", {"system": "trappist-1", "body": "TRAPPIST-1e"}))]
        assert star["body"] == "Proxima Centauri (hypothetical orbit)"
        assert view["body"] == "Large Magellanic Cloud"
        assert [b["name"] for b in one["bodies"]] == ["TRAPPIST-1e"] and one["bodies"][0]["sources"]
        assert one["solvent_bands"] and one["url"].endswith("&body=TRAPPIST-1e")

    def test_a_planet_and_a_star_that_differ_by_a_capital_are_two(self, run):
        asked = ("ups And b", "ups And B", "Upsilon Andromedae b", "Upsilon Andromedae B")
        got = [r["structuredContent"]["bodies"][0] for r in results(
            run, *(call("system_facts", {"system": "upsilon-andromedae", "body": n}) for n in asked))]
        assert [(b["name"], b["type"]) for b in got] == [("ups And b", "planet"), ("ups And B", "star")] * 2

    def test_a_moon_has_its_stars_bands_and_a_belt_can_be_shown(self, run, site):
        moon, cc, belt = [r["structuredContent"] for r in results(
            run, call("system_facts", {"system": "solar", "body": "Europa"}),
            call("system_facts", {"system": "castor", "body": "Castor Cc"}),
            call("show_system", {"system": "solar", "body": "Kuiper Belt"}))]
        assert moon["solvent_bands"] and {z["star"] for z in moon["solvent_bands"]} == {"Sun"}
        assert cc["solvent_bands"]
        assert "Kuiper" in belt["body"]

    @staticmethod
    def _one_system(site, tmp_path, facts, scenarios):
        """The server's answers over a site that holds this one system's facts file and nothing else."""
        entry = {k: facts[k] for k in ("id", "slug", "name", "kind")}
        files = {"api/systems.json": {"systems": [entry]},
                 "api/mcp.json": json.loads((site / "api/mcp.json").read_text(encoding="utf-8")),
                 f"api/facts/{facts['slug']}.json": facts}
        for name, value in files.items():
            (tmp_path / name).parent.mkdir(parents=True, exist_ok=True)
            (tmp_path / name).write_text(json.dumps(value), encoding="utf-8")
        for name, text in (("run.mjs", HARNESS), ("s.json", json.dumps(scenarios))):
            (tmp_path / name).write_text(text, encoding="utf-8")
        out = subprocess.run([NODE, str(tmp_path / "run.mjs"), str(CORE), str(FUNCTION), str(tmp_path),
                              str(tmp_path / "s.json")], capture_output=True, text=True, encoding="utf-8")
        assert out.returncode == 0, out.stderr
        return json.loads(out.stdout)

    def test_a_system_of_many_bodies_is_given_in_brief(self, site, tmp_path, monkeypatch):
        monkeypatch.setenv("HYBRASIL_DATA_SOURCE", "snapshot")
        from hybrasil.data.sgr_a_loader import build_sgr_a_system, load_sgr_a
        from hybrasil.web.facts import system_facts
        entry = {"id": "galactic:sgr-a", "slug": "galactic-sgr-a", "name": "Sgr A* Cluster", "kind": "motion"}
        facts = system_facts(entry, "galactic-sgr-a", build_sgr_a_system(load_sgr_a()), {})
        # The file is the largest there is, and more than one answer may hold said twice.
        assert len(json.dumps(facts)) > 100_000 and "estimates_note" in facts
        every, one, resource = self._one_system(site, tmp_path, facts, [
            call("system_facts", {"system": "galactic-sgr-a"}),
            call("system_facts", {"system": "galactic-sgr-a", "body": "S2"}),
            modern("resources/read", {"uri": "hybrasil://system/galactic-sgr-a"})])
        s = every["body"]["result"]["structuredContent"]
        assert len(s["bodies"]) > 50 and "in brief" in s["bodies_note"] and len(json.dumps(every["body"])) < 60_000
        assert s["bodies_note"].endswith("https://hybrasil.app/api/facts/galactic-sgr-a.json")
        assert "estimates_note" not in s and not any("sources" in b or "estimates" in b for b in s["bodies"])
        assert [b["name"] for b in one["body"]["result"]["structuredContent"]["bodies"]] == ["S2"]
        s2 = one["body"]["result"]["structuredContent"]
        assert s2["bodies"][0]["rows"] and s2["bodies"][0]["sources"] and s2["bodies"][0]["estimates"]
        assert "not sources" in s2["estimates_note"]
        # The resource is the same answer, not the file: a client that reads it whole is held to the same limit.
        text = resource["body"]["result"]["contents"][0]["text"]
        assert len(json.dumps(resource["body"])) < 60_000
        assert json.loads(text) == {**s, "credit": facts["credit"]}

    def test_a_system_of_few_bodies_and_long_facts_is_given_in_brief_too(self, site, tmp_path):
        # The bound is the server's own, on what it is about to say: not a count of bodies the data may outgrow.
        long = [[f"Orbit, mass: a paper with a long title, number {n}", f"https://example.test/{n:040d}"] for n in range(120)]
        star = {"name": "Long A", "type": "star", "sources": long}
        planet = lambda n: {"name": f"Long A {n}", "type": "planet", "orbits": "Long A", "sources": long,      # noqa: E731
                            "orbit": {"semi_major_axis_au": n, "eccentricity": 0.1, "period_days": 10 * n}}
        facts = {"id": "catalog:Long A", "slug": "catalog-long-a", "name": "Long A", "kind": "planetary",
                 "url": "https://hybrasil.app/?system=catalog-long-a", "bodies": [star] + [planet(n) for n in range(1, 8)],
                 "credit": credit()}
        assert len(facts["bodies"]) == 8 and 60_000 < len(json.dumps(facts)) < 150_000
        every, one, resource = self._one_system(site, tmp_path, facts, [
            call("system_facts", {"system": "catalog-long-a"}),
            call("system_facts", {"system": "catalog-long-a", "body": "Long A 3"}),
            modern("resources/read", {"uri": "hybrasil://system/catalog-long-a"})])
        s = every["body"]["result"]["structuredContent"]
        assert "8 bodies, in brief" in s["bodies_note"] and not any("sources" in b for b in s["bodies"])
        assert s["bodies"][3] == {"name": "Long A 3", "type": "planet", "orbits": "Long A",
                                  "semi_major_axis_au": 3, "eccentricity": 0.1, "period_days": 30}
        assert len(one["body"]["result"]["structuredContent"]["bodies"][0]["sources"]) == 120
        assert "in brief" in json.loads(resource["body"]["result"]["contents"][0]["text"])["bodies_note"]
        for r in (every, one, resource):
            assert len(json.dumps(r["body"])) < 60_000

    def test_list_systems_pages_through_the_index(self, run, library):
        n = len(library.index())
        first, planetary = [r["structuredContent"] for r in results(run, call("list_systems"),
                                                                       call("list_systems", {"kind": "planetary"}))]
        assert first["total"] == n == sum(first["kinds"].values()) and first["from"] == 0
        assert len(first["systems"]) == min(n, 50) and ("nextCursor" in first) == (n > 50)
        assert planetary["total"] == first["kinds"]["planetary"]
        end, = results(run, call("list_systems", {"cursor": str(n)}))
        assert end["structuredContent"]["systems"] == []
        bad, = run([call("list_systems", {"cursor": "abc"})])
        assert bad["body"]["error"]["code"] == -32602

    def test_find_object_reads_one_object_of_a_view(self, run):
        lmc, typo, narrowed, none = [r["structuredContent"] for r in results(
            run, call("find_object", {"query": "LMC"}), call("find_object", {"query": "large magelanic cloud"}),
            call("find_object", {"query": "Large Magellanic Cloud", "view": "Nearest Galaxies"}),
            call("find_object", {"query": "qqqqzz"}))]
        obj = lmc["objects"][0]
        assert obj["name"] == "Large Magellanic Cloud" and obj["view"] == "nearest-galaxies"
        assert obj["url"].startswith("https://hybrasil.app/?system=nearest-galaxies&body=") and obj["rows"]
        assert "credit" not in obj                      # said once, on the result
        assert typo["objects"][0]["name"] == "Large Magellanic Cloud"
        assert narrowed["objects"][0]["name"] == "Large Magellanic Cloud"
        assert none["objects"] == [] and "find_system" in none["hint"]

    def test_show_system_gives_the_link_a_panel_opens(self, run):
        r, = results(run, call("show_system", {"system": "Alpha Centauri", "body": "Proxima Centauri b", "bands": True}))
        s = r["structuredContent"]
        assert (s["slug"], s["body"], s["bands"]) == ("alpha-centauri", "Proxima Centauri b", True)
        assert s["url"] == "https://hybrasil.app/?system=alpha-centauri&body=Proxima%20Centauri%20b&bands=1"

    def test_a_bad_argument_is_an_answer_and_an_unknown_tool_an_error(self, run):
        out = run([call("system_facts", {"system": "qqqqzz"}), call("system_facts"), call("find_system", {"query": 5}),
                   call("find_system", {"query": "x", "extra": 1}), call("find_object", {"query": "x", "limit": 99}),
                   call("show_system", {"system": "solar", "bands": "yes"}), call("no_such_tool")])
        for r in out[:-1]:
            res = r["body"]["result"]
            assert r["status"] == 200 and res["isError"] is True and res["content"][0]["text"], r
        assert out[-1]["body"]["error"] == {"code": -32602, "message": "Unknown tool: no_such_tool"}

    def test_no_answer_is_too_large_for_a_conversation(self, run, library):
        # Claude gives a tool result about 150,000 characters, and a resource is read as whole as a result is.
        scenarios = [call("system_facts", {"system": e["slug"]}) for e in library.index()] + [call("list_systems")]
        scenarios += [modern("resources/read", {"uri": f"hybrasil://system/{e['slug']}"}) for e in library.index()]
        scenarios += [modern("resources/read", {"uri": "hybrasil://index"})]
        for r in run(scenarios):
            assert r["status"] == 200 and len(json.dumps(r["body"])) < 100_000


class TestResources:
    def test_the_index_the_about_text_and_a_system_are_resources(self, run, library, site):
        listed, templates, about, index, system = results(
            run, modern("resources/list"), modern("resources/templates/list"),
            modern("resources/read", {"uri": "hybrasil://about"}), modern("resources/read", {"uri": "hybrasil://index"}),
            modern("resources/read", {"uri": "hybrasil://system/trappist-1"}))
        uris = [r["uri"] for r in listed["resources"]]
        assert uris[:2] == ["hybrasil://about", "hybrasil://index"] and uris[2].startswith("ui://hybrasil/viewer-")
        assert templates["resourceTemplates"][0]["uriTemplate"] == "hybrasil://system/{slug}"
        text = about["contents"][0]["text"]
        assert "Cade Summers" in text and "CC BY-SA 4.0" in text and "?system=<slug>" in text
        entries = json.loads(index["contents"][0]["text"])["systems"]
        assert len(entries) == len(library.index()) and entries[0]["url"].startswith("https://hybrasil.app/?system=")
        assert json.loads(system["contents"][0]["text"]) == json.loads(
            (site / "api/facts/trappist-1.json").read_text(encoding="utf-8"))
        assert system["ttlMs"] > 0 and system["resultType"] == "complete"

    def test_the_panel_is_a_resource_with_what_it_may_load(self, run, site):
        p = json.loads((site / "api/mcp-panel.json").read_text(encoding="utf-8"))
        res, = results(run, modern("resources/read", {"uri": p["uri"]}))
        c, = res["contents"]
        assert c["mimeType"] == UI_MIME == "text/html;profile=mcp-app" and c["text"] == p["html"]
        assert c["_meta"]["ui"]["csp"] == {"connectDomains": ["https://hybrasil.app"],
                                           "resourceDomains": ["https://hybrasil.app", "https://cdn.jsdelivr.net"]}

    def test_a_panel_address_from_before_a_deploy_still_opens(self, run, site):
        p = json.loads((site / "api/mcp-panel.json").read_text(encoding="utf-8"))
        old = "ui://hybrasil/viewer-0123456789.html"
        res, = results(run, modern("resources/read", {"uri": old}))
        assert res["contents"][0]["uri"] == old and res["contents"][0]["text"] == p["html"]
        bad, = run([modern("resources/read", {"uri": "ui://hybrasil/other.html"})])
        assert bad["body"]["error"]["code"] == -32602

    def test_a_missing_resource_is_an_error_in_each_eras_code(self, run):
        new, old, odd = run([modern("resources/read", {"uri": "hybrasil://system/no-such"}),
                             legacy("resources/read", {"uri": "hybrasil://system/no-such"}),
                             modern("resources/read", {"uri": "hybrasil://system/../../index"})])
        assert new["body"]["error"]["code"] == odd["body"]["error"]["code"] == -32602
        assert new["body"]["error"]["data"] == {"uri": "hybrasil://system/no-such"}
        assert old["body"]["error"]["code"] == -32002


class TestTheHostedFunction:
    def test_it_reads_the_sites_own_files(self, run):
        r, = run([dict(call("system_facts", {"system": "trappist-1"}), assets="site")])
        assert r["body"]["result"]["structuredContent"]["slug"] == "trappist-1"

    def test_a_file_that_is_missing_is_not_mistaken_for_the_front_page(self, run):
        # Cloudflare answers a missing file with index.html and 200.
        r, = run([dict(modern("resources/read", {"uri": "hybrasil://system/no-such"}), assets="site")])
        assert r["body"]["error"]["code"] == -32602

    def test_without_its_files_it_says_so(self, run):
        r, = run([dict(modern("tools/list"), assets="none")])
        assert r["body"]["error"]["code"] == -32603 and "api/mcp.json" in r["body"]["error"]["message"]


# ── The panel, in Chromium, under the policy a host gives it ────────────────

@pytest.fixture(scope="session")
def browser_type_launch_args(browser_type_launch_args):
    # Software WebGL, as tests/test_browser.py runs it.
    args = list(browser_type_launch_args.get("args", []))
    args += ["--use-angle=swiftshader", "--enable-unsafe-swiftshader"]
    return {**browser_type_launch_args, "args": args}


HOST_PAGE = """<!doctype html><body style="margin:0;background:#222">
<iframe id="v" sandbox="allow-scripts allow-same-origin" style="width:900px;height:560px;border:0"
        src="http://localhost:%d/panel.html"></iframe>
<script>
window.log = []; window.opened = null;
const f = document.getElementById('v');
window.addEventListener('message', (ev) => {
  const m = ev.data; if (!m || m.jsonrpc !== '2.0') return;
  window.log.push(m.method || 'answer');
  const send = (x) => f.contentWindow.postMessage(x, '*');
  if (m.method === 'ui/initialize') {
    window.hello = m.params;
    send({jsonrpc: '2.0', id: m.id, result: {protocolVersion: '2026-01-26', hostInfo: {name: 'test', version: '0'},
      hostCapabilities: {openLinks: {}}, hostContext: {displayMode: 'inline', containerDimensions: {width: 900, maxHeight: 480}}}});
  }
  if (m.method === 'ui/notifications/initialized') {
    send({jsonrpc: '2.0', method: 'ui/notifications/tool-input', params: {arguments: window.TOOL.arguments}});
    const result = () => send({jsonrpc: '2.0', method: 'ui/notifications/tool-result', params: window.TOOL.result});
    if (window.TOOL.delay === 0) result(); else setTimeout(result, 200);
  }
  if (m.method === 'ui/notifications/size-changed') window.size = m.params;
  if (m.method === 'ui/open-link') { window.opened = m.params.url; send({jsonrpc: '2.0', id: m.id, result: {}}); }
});
</script>"""


@pytest.fixture(scope="module")
def panel_host(site, library):
    """(url of a stand-in host page, the panel): the built site on one origin, the panel on another."""
    class Site(SimpleHTTPRequestHandler):
        def end_headers(self):
            self.send_header("Access-Control-Allow-Origin", "*")        # the site's _headers, for api/ and sky/
            super().end_headers()

        def log_message(self, *a):
            pass

    site_srv = ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Site, directory=str(site)))
    p = panel(library.bands, "solar", f"http://127.0.0.1:{site_srv.server_address[1]}")
    res, con = " ".join(p["ui"]["csp"]["resourceDomains"]), " ".join(p["ui"]["csp"]["connectDomains"])
    # The specification's policy for a panel, with what the resource declares and nothing more.
    policy = (f"default-src 'none'; script-src 'self' 'unsafe-inline' {res}; style-src 'self' 'unsafe-inline' {res}; "
              f"img-src 'self' data: {res}; font-src 'self' {res}; media-src 'self' data: {res}; "
              f"connect-src {con}; frame-src 'none'; object-src 'none'; base-uri 'self'")

    class Host(BaseHTTPRequestHandler):
        def log_message(self, *a):
            pass

        def do_GET(self):
            is_panel = self.path.startswith("/panel.html")
            body = (p["html"] if is_panel else HOST_PAGE % self.server.server_address[1]).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            if is_panel:
                self.send_header("Content-Security-Policy", policy)
            self.end_headers()
            self.wfile.write(body)

    host_srv = ThreadingHTTPServer(("127.0.0.1", 0), Host)
    for s in (site_srv, host_srv):
        threading.Thread(target=s.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{host_srv.server_address[1]}/", p
    for s in (site_srv, host_srv):
        s.shutdown()
        s.server_close()


def _open_panel(page, url, tool):
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.on("console", lambda m: errors.append(m.text) if "Content Security Policy" in m.text else None)
    page.set_viewport_size({"width": 920, "height": 600})
    page.add_init_script("window.TOOL = " + json.dumps(tool))
    page.goto(url)
    frame = next(f for f in page.frames if "panel.html" in f.url)
    # A function, not a string: the panel's policy has no 'unsafe-eval'.
    frame.wait_for_function("() => !!(window.__SA3 && window.__SA3.ready)", timeout=60_000)
    return frame, errors


@pytest.mark.browser
def test_the_panel_opens_the_system_its_tool_call_named(page, panel_host):
    url, _ = panel_host
    tool = {"arguments": {"system": "alpha centauri", "bands": True},
            "result": {"content": [], "structuredContent": {"slug": "alpha-centauri", "bands": True}}}
    frame, errors = _open_panel(page, url, tool)
    state = frame.evaluate("""() => ({key: window.__SA3.key, bands: window.__SA3.bandState(),
        intro: window.__SA3.intro().arrived, sky: window.__SA3.sky().url,
        row: getComputedStyle(document.querySelector('#sa3-bar > div')).display,
        credit: document.getElementById('sa3-open-full').textContent,
        flat: window.__SA3.bands().filter((m) => m.visible).every((m) => m.isMesh)})""")
    assert state["key"] == "alpha-centauri" and state["bands"] == "On" and state["flat"]
    assert not state["intro"] and state["sky"]
    assert "Cade Summers" in state["credit"] and "open the full map" in state["credit"]
    # It said it was ready before it had a scene, and asked for a height within the host's limit.
    log = page.evaluate("window.log")
    assert log[:2] == ["ui/initialize", "ui/notifications/initialized"]
    assert page.evaluate("window.hello")["protocolVersion"] == "2026-01-26"
    assert 0 < page.evaluate("window.size")["height"] <= 480
    # The way out goes through the host: a panel cannot open a window.
    frame.click("#sa3-open-full")
    page.wait_for_function("() => !!window.opened")
    assert page.evaluate("window.opened") == "https://hybrasil.app/?system=alpha-centauri"
    assert not errors, errors


@pytest.mark.browser
def test_the_panel_frames_the_body_asked_for_and_offers_no_other_system(page, panel_host):
    url, _ = panel_host
    tool = {"arguments": {"system": "trappist-1", "body": "TRAPPIST-1e"},
            "result": {"content": [], "structuredContent": {"slug": "trappist-1", "body": "TRAPPIST-1e"}}}
    frame, errors = _open_panel(page, url, tool)
    frame.wait_for_function("() => window.__SA3.key === 'trappist-1' && !window.__SA3.flying()")
    shown = frame.evaluate("""() => ({
        featured: [...document.querySelectorAll('button')].filter((b) => b.offsetParent && /Featured|More Modeled/.test(b.textContent)).length,
        suggest: [...document.querySelectorAll('button')].filter((b) => b.offsetParent && /Suggest Changes/.test(b.textContent)).length,
        info: document.body.innerText.includes('TRAPPIST-1e')})""")
    assert shown == {"featured": 0, "suggest": 0, "info": True}
    assert not errors, errors


@pytest.mark.browser
def test_the_panel_does_not_wait_for_a_result_it_already_has(page, panel_host):
    url, _ = panel_host
    # The host answers at once and the index is slow: the result is there before the viewer listens.
    page.route("**/api/systems.json", lambda route: (time.sleep(1.5), route.continue_()))
    page.add_init_script("""const t0 = performance.now(); window.waited = null;
        const t = setInterval(() => { if (window.__SA3 && window.__SA3.key) { window.waited = performance.now() - t0;
          clearInterval(t); } }, 20);""")
    tool = {"delay": 0, "arguments": {"system": "trappist-1"},
            "result": {"content": [], "structuredContent": {"slug": "trappist-1"}}}
    frame, errors = _open_panel(page, url, tool)
    assert frame.evaluate("window.__SA3.key") == "trappist-1"
    assert 1500 < frame.evaluate("window.waited") < 8000        # not the eight-second wait
    assert not errors, errors


@pytest.mark.browser
@pytest.mark.parametrize("result, says", [
    ({"isError": True, "content": [{"type": "text", "text": "'Sirius' is not the name of a system"}]}, "not found"),
    ({"content": []}, "Sirius"),
])
def test_the_panel_never_shows_another_system_for_one_it_lacks(page, panel_host, result, says):
    url, _ = panel_host
    frame, errors = _open_panel(page, url, {"arguments": {"system": "Sirius"}, "result": result})
    notice = frame.locator("#sa3-panel-notice")
    assert notice.is_visible() and says in notice.inner_text()
    assert not frame.evaluate("window.__SA3.key")
    # A later call for a system that is there clears it.
    page.evaluate("""() => document.getElementById('v').contentWindow.postMessage({jsonrpc: '2.0',
        method: 'ui/notifications/tool-result', params: {structuredContent: {slug: 'trappist-1'}}}, '*')""")
    frame.wait_for_function("() => window.__SA3.key === 'trappist-1'")
    frame.wait_for_function("() => !document.getElementById('sa3-panel-notice')")
    assert not errors, errors


@pytest.mark.browser
def test_the_panel_says_so_when_a_scene_will_not_load(page, panel_host):
    url, _ = panel_host
    page.route("**/api/systems/trappist-1.json", lambda route: route.abort())
    frame, _ = _open_panel(page, url, {"arguments": {"system": "trappist-1"},
                                       "result": {"content": [], "structuredContent": {"slug": "trappist-1"}}})
    assert "could not be loaded" in frame.locator("#sa3-panel-notice").inner_text()
    assert not frame.evaluate("window.__SA3.key")


@pytest.mark.browser
def test_a_source_in_the_panel_opens_through_the_host(page, panel_host):
    url, _ = panel_host
    tool = {"arguments": {"system": "trappist-1", "body": "TRAPPIST-1e"},
            "result": {"content": [], "structuredContent": {"slug": "trappist-1", "body": "TRAPPIST-1e"}}}
    frame, errors = _open_panel(page, url, tool)
    frame.locator("#_sa_info_sources summary").click()     # sources fold behind their heading
    source = frame.locator("#_sa_info_panel a[target=_blank]").first
    source.wait_for(state="visible")
    href = source.evaluate("a => a.href")
    source.evaluate("a => a.click()")
    page.wait_for_function("() => !!window.opened")
    assert page.evaluate("window.opened") == href
    assert not errors, errors
