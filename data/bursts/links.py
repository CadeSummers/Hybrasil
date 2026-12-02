# SPDX-FileCopyrightText: 2026 Cade Summers
# SPDX-License-Identifier: AGPL-3.0-or-later
"""A link a reader can open for every source a burst row names: research/links.json.

    python data/bursts/links.py          look up what list.json cites and links.json lacks; check every URL
    python data/bursts/links.py check    only re-check the URLs already on file

Three kinds of citation are read out of a row's source cells (`found()`):

    GCN 4792, 4803           https://gcn.nasa.gov/circulars/4792            the number is the address
    arXiv:2307.03344         https://arxiv.org/abs/2307.03344               the ID is the address
    doi:10.3847/2041-8213/aba262             https://doi.org/...            the DOI is the address
    Galama et al. 1998, Nature 395, 670      https://doi.org/10.1038/27150  looked up, below

A paper's DOI is looked up at Crossref (api.crossref.org) by its journal, year and first
author, and taken only where one record has the cited volume AND first page or article
number. Nothing is guessed: a citation with no such record stays unlinked and is listed
under "unresolved". Every URL is then fetched once, and one that does not answer is listed
under "dead" and left off the tabs.

`research.py` reads links.json to build each row's Links cell, so the order is research.py
(the rows), links.py (their citations), research.py again (the rows with their links).
"""
from __future__ import annotations

import datetime
import json
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
LINKS = HERE / "research" / "links.json"
AGENT = "Mozilla/5.0 (link check)"
GCN_URL, ARXIV_URL = "https://gcn.nasa.gov/circulars/{}", "https://arxiv.org/abs/{}"
# The journal as a citation abbreviates it -> as Crossref titles it.
JOURNALS = {
    "Nature": "Nature", "Nat. Astron.": "Nature Astronomy", "Nat. Commun.": "Nature Communications",
    "ApJ": "The Astrophysical Journal", "ApJL": "The Astrophysical Journal Letters",
    "ApJS": "The Astrophysical Journal Supplement Series", "A&A": "Astronomy & Astrophysics",
    "MNRAS": "Monthly Notices of the Royal Astronomical Society", "Astron. Lett.": "Astronomy Letters",
    "Adv. Astron.": "Advances in Astronomy", "PASA": "Publications of the Astronomical Society of Australia",
    "Science": "Science", "AJ": "The Astronomical Journal", "PASJ": "Publications of the Astronomical Society of Japan",
}
_J = "|".join(re.escape(j) for j in sorted(JOURNALS, key=len, reverse=True))
PAPER = re.compile(r"((?:[A-Z][\w'’\-]+|CHIME/FRB)(?: Collab\.| Collaboration)?(?: (?:&|and) [A-Z][\w'’\-]+| et al\.)?),? "
                   r"\(?(\d{4})\)?,? (" + _J + r"),? (\d+), ([A-Z]?\d+)")
GCN = re.compile(r"GCNs? ((?:\d{3,6})(?:(?:, | and |; )\d{3,6})*)")
DOI = re.compile(r"doi:\s?(10\.\d{4,9}/[^\s;,)]*[^\s;,).])")
ARXIV = re.compile(r"arXiv:\s?((?:\d{4}\.\d{4,5})|(?:[a-z\-]+/\d{7}))")


def paper_key(m: re.Match) -> str:
    """One spelling per paper, whatever commas the cell used."""
    return f"{m.group(1)} {m.group(2)}, {m.group(3)} {m.group(4)}, {m.group(5)}"


def found(text: str) -> dict:
    """What a cell cites: {"gcn": [numbers], "arxiv": [ids], "doi": [DOIs], "papers": [keys]}, each once."""
    out = {"gcn": [], "arxiv": [], "papers": []}
    out["doi"] = list(dict.fromkeys(DOI.findall(text or "")))
    for m in GCN.finditer(text or ""):
        out["gcn"] += [n for n in re.findall(r"\d+", m.group(1)) if n not in out["gcn"]]
    out["arxiv"] = list(dict.fromkeys(ARXIV.findall(text or "")))
    out["papers"] = list(dict.fromkeys(paper_key(m) for m in PAPER.finditer(text or "")))
    return out


def links_in(texts, book: dict) -> list[list[str]]:
    """[label, url] for everything the texts cite that `book` (links.json) has a live address for."""
    out, seen = [], set()

    def add(label, url):
        if url and url not in seen and url not in book.get("dead", {}):
            seen.add(url)
            out.append([label, url])
    for t in texts:
        f = found(t)
        for n in f["gcn"]:
            add(f"GCN {n}", GCN_URL.format(n))
        for p in f["papers"]:
            add(p, (book.get("papers", {}).get(p) or {}).get("url"))
        for d in f["doi"]:
            add(f"doi:{d}", "https://doi.org/" + d)
        for a in f["arxiv"]:
            add(f"arXiv:{a}", ARXIV_URL.format(a))
    return out


def get(url: str, tries: int = 4):
    """(status, body) of one GET; a refusal for going too fast is waited out."""
    for n in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": AGENT}), timeout=40) as r:
                return r.status, r.read()
        except urllib.error.HTTPError as e:
            if e.code not in (429, 500, 502, 503) or n == tries - 1:
                return e.code, b""
        except (urllib.error.URLError, TimeoutError, ConnectionError):
            if n == tries - 1:
                return 0, b""
        time.sleep(3 * (n + 1))
    return 0, b""


def crossref(key: str):
    """The one Crossref record with the cited journal, year, volume and first page, or None."""
    m = PAPER.fullmatch(key)
    author, year, journal, volume, page = m.groups()
    family = "CHIME" if author.startswith("CHIME") else re.split(r" (?:&|and|et al\.)", author)[0]
    q = urllib.parse.urlencode({
        "query.author": family, "query.container-title": JOURNALS[journal].replace("&", " "), "rows": 300,
        "select": "DOI,title,volume,page,article-number,container-title",
        "filter": f"from-pub-date:{int(year) - 1},until-pub-date:{int(year) + 1}"})
    status, body = get("https://api.crossref.org/works?" + q)
    if status != 200:
        return None
    # A letter of before 2009 is filed under the main journal; Crossref spells "&" as an entity.
    titles = {JOURNALS[journal]} | ({JOURNALS["ApJ"]} if journal == "ApJL" else set())

    def journal_of(i):
        return {t.replace("&amp;", "&") for t in i.get("container-title") or []}
    hits = [i for i in json.loads(body)["message"]["items"]
            if str(i.get("volume")) == volume and journal_of(i) & titles
            and (page in (str(i.get("page", "")).split("-")[0], str(i.get("article-number", "")))
                 or i["DOI"].endswith("/" + page))]
    if len(hits) != 1:
        return None
    return {"url": "https://doi.org/" + hits[0]["DOI"], "title": (hits[0].get("title") or [""])[0],
            "how": "Crossref: one record with this journal, volume and first page"}


def cited(lst: dict) -> list[str]:
    """Every string cell of every row of list.json."""
    return [v for k in ("frb", "grb", "flare") for r in lst[k] for v in r.values() if isinstance(v, str)] + \
           [u for k in ("frb", "grb", "flare") for r in lst[k] for _, u in r.get("links", [])]


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    book = json.loads(LINKS.read_text(encoding="utf-8")) if LINKS.exists() else {}
    book.setdefault("papers", {})
    book.setdefault("unresolved", [])
    book.setdefault("fixed", {})
    lst = json.loads((HERE / "list.json").read_text(encoding="utf-8"))
    texts = cited(lst)
    if "check" not in sys.argv[1:]:
        want = list(dict.fromkeys(p for t in texts for p in found(t)["papers"]))
        for key in want:
            if key in book["papers"]:
                continue
            rec = crossref(key)
            time.sleep(1.0)
            if rec:
                book["papers"][key] = rec
                print("found", key, rec["url"])
            elif key not in book["unresolved"]:
                book["unresolved"].append(key)
                print("UNRESOLVED", key)
        book["unresolved"] = [k for k in book["unresolved"] if k not in book["papers"]]
    urls = {u for t in texts for _, u in links_in([t], {"papers": book["papers"]})}
    urls |= {u for t in texts if t.startswith("http") for u in [t]} | set(book["fixed"].values())
    dead = {}
    for u in sorted(urls):
        status, _ = get(u)
        # A publisher that refuses a script (403) or holds it at a challenge page (202) still serves a
        # reader: the DOI itself resolved.
        if status not in (200, 202, 403):
            dead[u] = status
            print("DEAD", status, u)
        time.sleep(7.0 if "wis-tns.org" in u else 0.3)        # the name server allows ten requests a minute
    book["dead"] = dead
    book["checked"] = f"{len(urls)} URLs fetched {datetime.date.today().isoformat()}; {len(dead)} did not answer"
    LINKS.write_text(json.dumps(book, indent=1, ensure_ascii=False, sort_keys=True), encoding="utf-8")
    print(book["checked"], "| papers", len(book["papers"]), "| unresolved", len(book["unresolved"]))


if __name__ == "__main__":
    main()
