# SPDX-FileCopyrightText: 2026 Cade Summers
# SPDX-License-Identifier: AGPL-3.0-or-later
"""Check the agents' citations against Crossref, DataCite and arXiv: does each id exist, and is it that paper?

    python data/verification_2026_12/check_links.py [cache.json]

For every DOI and arXiv id in agent_output/*_sources.json, look the record up and compare its first author and year
with what `cite` says.  Writes link_check.json: one line per id that fails or does not match.
"""
import collections
import concurrent.futures as cf
import glob
import json
import re
import sys
import time
import unicodedata
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent


def get(url, tries=4):
    for k in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "citation-check/1.0"}),
                                        timeout=40) as r:
                return r.read().decode("utf-8", "replace")
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return None
            time.sleep(3 * (k + 1))
        except Exception:  # noqa: BLE001 - a timeout is retried, then reported as unreachable
            time.sleep(3 * (k + 1))
    return "ERR"


def plain(s):
    s = unicodedata.normalize("NFKD", s or "").replace("ß", "ss").replace("ø", "o").replace("ł", "l")
    return re.sub(r"[^a-z]", "", s.lower().replace("ue", "u").replace("oe", "o").replace("ae", "a"))


def doi_record(doi):
    q = urllib.parse.quote(doi, safe="")
    t = get(f"https://api.crossref.org/works/{q}")
    if t and t != "ERR":
        m = json.loads(t)["message"]
        years = {m[k]["date-parts"][0][0] for k in ("issued", "published-print", "published-online", "created")
                 if k in m and m[k]["date-parts"][0][0]}
        people = [a.get("family") or a.get("name") or "" for a in m.get("author", [])]
        return {"authors": people, "years": sorted(years), "title": (m.get("title") or [""])[0]}
    d = get(f"https://api.datacite.org/dois/{q}")
    if d and d != "ERR":
        a = json.loads(d)["data"]["attributes"]
        return {"authors": [c.get("familyName") or c.get("name") or "" for c in a["creators"]],
                "years": [a.get("publicationYear")], "title": a["titles"][0]["title"]}
    return "ERR" if "ERR" in (t, d) else None


def arxiv_records(ids):
    out = {}
    for i in range(0, len(ids), 50):
        t = get("https://export.arxiv.org/api/query?max_results=50&id_list=" + ",".join(ids[i:i + 50])) or ""
        for e in re.findall(r"<entry>.*?</entry>", t, re.S):
            k = re.search(r"<id>.*?/abs/(.*?)(?:v\d+)?</id>", e)
            if k:
                years = {int(y) for y in re.findall(r"<(?:published|updated)>(\d{4})", e)}
                out[k[1]] = {"authors": [n.split()[-1] if " " in n else n for n in re.findall(r"<name>(.*?)</name>", e)],
                             "years": sorted(years), "title": re.sub(r"\s+", " ", re.search(r"<title>(.*?)</title>", e, re.S)[1])}
        time.sleep(3)
    return out


def main():
    uses = collections.defaultdict(set)
    for f in sorted(glob.glob(str(HERE / "agent_output" / "*_sources.json"))):
        for tab, objs in json.load(open(f, encoding="utf-8")).items():
            for name, entries in objs.items():
                for e in entries if isinstance(entries, list) else []:
                    u = urllib.parse.unquote(e.get("url") or "")
                    m = re.search(r"doi\.org/(10\..+)$", u)
                    a = re.search(r"arxiv\.org/(?:abs|pdf|html)/([^?#]+?)(?:v\d+)?(?:\.pdf)?$", u)
                    if m or a:
                        uses["doi", m[1].lower()] .add(e["cite"]) if m else uses["arxiv", a[1]].add(e["cite"])
    cache_path = Path(sys.argv[1]) if len(sys.argv) > 1 else None
    cache = json.loads(cache_path.read_text("utf-8")) if cache_path and cache_path.exists() else {}
    dois = [i for k, i in uses if k == "doi" and cache.get("doi:" + i, "ERR") == "ERR"]
    with cf.ThreadPoolExecutor(5) as ex:
        cache.update({"doi:" + d: r for d, r in zip(dois, ex.map(doi_record, dois))})
    need = [i for k, i in uses if k == "arxiv" and not cache.get("arxiv:" + i)]
    got = arxiv_records(need)
    cache.update({"arxiv:" + i: got.get(i) for i in need})
    if cache_path:
        cache_path.write_text(json.dumps(cache, ensure_ascii=False), encoding="utf-8")
    bad = []
    for (kind, i), cites in sorted(uses.items()):
        rec = cache[f"{kind}:{i}"]
        for cite in sorted(cites):
            why = []
            if not rec or rec == "ERR":
                why = ["unreachable" if rec == "ERR" else "no such record"]
            else:
                year = [int(y) for y in re.findall(r"\b(1[89]\d\d|20\d\d)\b", cite)]
                if year and not any(abs(y - r) <= 1 for y in year for r in rec["years"] if r):
                    why.append("year")
                if rec["authors"] and not any(plain(a) and plain(a) in plain(cite) for a in rec["authors"][:3]):
                    why.append("author")
            if why:
                bad.append({"id": f"{kind}:{i}", "cite": cite, "problem": why, "record": rec})
    (HERE / "link_check.json").write_text(json.dumps(
        {"distinct": len(uses), "flagged": len(bad), "items": bad}, indent=1, ensure_ascii=False), encoding="utf-8")
    print(len(uses), "ids,", len(bad), "flagged", collections.Counter("+".join(b["problem"]) for b in bad))


if __name__ == "__main__":
    main()
