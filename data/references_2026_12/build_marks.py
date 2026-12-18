# SPDX-FileCopyrightText: 2026 Cade Summers
# SPDX-License-Identifier: AGPL-3.0-or-later
"""Build hybrasil/data/object_marks.json: what the workbook marks pink (from Wikipedia) and orange (inferred), per object.

    python data/references_2026_12/build_marks.py

Reads the snapshot in data/.  Output:

    {"methods": [[text, url], ...],
     "tabs": {tab: {object: {"wiki": [[label, url], ...], "est": [[fields, index into methods], ...]}}}}

- **wiki** comes from the Wikipedia sources tab's VALUES WRITTEN FROM WIKIPEDIA table, found by the star's name (never
  by its row or its border, which a sort moves): the article, and the source the article cites for that number.
- **est** comes from the hover notes that say INFERRED, and from orange borders.  On Planetless 4+ Stars the borders
  were displaced by a sort (data/verification_2026_12/REPORT.md) and the notes are right, so only notes count there.
  The text is the cell's own note, cut to a few lines; its link is the first address the note names, else the dataset.

Tabs and names are those of object_sources.json, so object_sources.add() finds both by the same key.
"""
import glob
import json
import re
from pathlib import Path

import openpyxl

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "hybrasil" / "data" / "object_marks.json"
DATASET_URL = "https://github.com/CadeSummers/Hybrasil/tree/main/data"
ORANGE = "FFFF9900"
NOTES_ONLY = {"Planetless 4+ Stars"}
WIKI_TAB, WIKI_HEAD = "Wikipedia sources", "VALUES WRITTEN FROM WIKIPEDIA"
LONGEST = 300
NO_NOTE = "Marked as inferred in the dataset, with no note on the cell; the method is on its Sources & Provenance tab."

LINKS = [(re.compile(r"https?://[^\s)\]>'\"]+"), lambda m: m[0].rstrip(".,;:")),
         (re.compile(r"\bdoi:\s*(10\.\d{4,9}/[^\s,;)\]]+)", re.I), lambda m: "https://doi.org/" + m[1].rstrip(".")),
         (re.compile(r"\barXiv:\s*(\d{4}\.\d{4,5}|[a-z-]+/\d{7})", re.I), lambda m: "https://arxiv.org/abs/" + m[1]),
         (re.compile(r"\b((?:19|20)\d{2}[A-Za-z&]{2,9}[.\d]{2,9}[A-Z.]\.{0,4}[\d.]{1,5}[A-Z])(?![\w.])"),
          lambda m: f"https://ui.adsabs.harvard.edu/abs/{m[1]}/abstract")]


def link(note: str) -> str:
    """The first address a note names (a URL, then a DOI, an arXiv id, a bibcode), else the dataset."""
    for pattern, url in LINKS:
        m = pattern.search(note)
        if m:
            return url(m)
    return DATASET_URL


def method(note: str) -> str:
    """A hover note as one short line: its markers off, 'Weak' kept in words, cut at a sentence."""
    note = note.split("\n\nEarlier note:")[0]
    weak = bool(re.search(r"\bWEAK\b", note))
    text = re.sub(r"\bINFERRED\b(\s*\(model\))?\s*[,:]?\s*", "", note)
    text = re.sub(r"\bWEAK\b\s*(--|[:,])?\s*", "", text)
    text = re.sub(r"\s*/?\s*\n+\s*", " ", text)
    text = re.sub(r"\s+", " ", text).strip(" -/:,")
    if len(text) > LONGEST:
        cut = text[:LONGEST]
        stop = max(cut.rfind(". "), cut.rfind("; "))
        text = (cut[:stop + 1] if stop > LONGEST // 2 else cut.rsplit(" ", 1)[0]).rstrip(" ;,") + " …"
    text = text[:1].upper() + text[1:]
    return f"Rests on an assumption. {text}" if weak else text


def field(header) -> str:
    """A column header without its unit: 'Luminosity (L-sun)' -> 'Luminosity'."""
    h = re.sub(r"\s+", " ", str(header)).strip()
    while re.search(r"\s*\([^()]*\)$", h) and len(re.sub(r"\s*\([^()]*\)$", "", h)) > 2:
        h = re.sub(r"\s*\([^()]*\)$", "", h)
    return h


def orange(cell) -> bool:
    side = cell.border.left if cell.border else None
    return bool(side and side.color is not None and side.color.rgb == ORANGE)


def key_column(headers) -> int:
    return headers.index("Star (component)") if "Star (component)" in headers else 0


def estimates(ws, methods):
    """{object: [[fields, method index], ...]} for one tab."""
    headers = [c.value for c in ws[1]]
    k, out = key_column(headers), {}
    for row in ws.iter_rows(min_row=2):
        name = str(row[k].value).strip() if row[k].value is not None else ""
        if not name:
            continue
        groups = {}
        for cell in row:
            if cell.value in (None, "") or cell.column > len(headers) or not headers[cell.column - 1]:
                continue
            note = cell.comment.text if cell.comment else ""
            said = bool(re.search(r"\bINFERRED\b", note.split("\n\nEarlier note:")[0]))
            if not (said or (orange(cell) and ws.title not in NOTES_ONLY)):
                continue
            entry = (method(note), link(note)) if note.strip() else (NO_NOTE, DATASET_URL)
            groups.setdefault(entry, []).append(field(headers[cell.column - 1]))
        if groups:
            # an assumption first, then what names a source, then arithmetic
            ranked = sorted(groups.items(), key=lambda g: (not g[0][0].startswith("Rests on"), g[0][1] == DATASET_URL))
            out[name] = [[", ".join(dict.fromkeys(f)), methods.setdefault(e, len(methods))] for e, f in ranked]
    return out


def wikipedia(wb, tabs):
    """{tab: {object: [[label, url], ...]}} from the log table: the article, then what it cites."""
    ws, out, on = wb[WIKI_TAB], {}, False
    pages, cited = {}, {}
    for r in ws.iter_rows(values_only=True):
        if r[0] == WIKI_HEAD:
            on = True
        elif on and r[0] == "SHEET":
            continue
        elif on and r[0] and not r[3]:
            break                                             # the next block's heading
        elif on and r[0] in tabs and r[3] and str(r[6] or "").startswith("http"):
            name, _, what = str(r[3]).partition(" -- ")
            at = (r[0], name.strip())
            pages.setdefault(at, {}).setdefault((str(r[5]).strip(), str(r[6]).strip()), []).append(field(what))
            if r[7]:
                src = re.sub(r"\s+", " ", str(r[7])).strip()
                cited.setdefault(at, {}).setdefault((src, str(r[8] or "").strip()), []).append(field(what))
    for at, by_page in pages.items():
        rows = [[f"From Wikipedia ({', '.join(dict.fromkeys(f))}): {page}", url] for (page, url), f in by_page.items()]
        for (src, url), f in cited.get(at, {}).items():
            if src.startswith("Wikipedia"):                   # the article cites nothing for it: the article is the source
                continue
            what = ", ".join(dict.fromkeys(f))
            src = src if len(src) <= LONGEST else src[:LONGEST].rsplit(" ", 1)[0] + " …"
            rows.append([f"{what}, the source Wikipedia cites: {src}" if url.startswith("http")
                         else f"{what}, the source Wikipedia cites (no address on file; the link is the article): {src}",
                         url if url.startswith("http") else next(iter(by_page))[1]])
        out.setdefault(at[0], {})[at[1]] = rows
    return out


def main():
    book = sorted(glob.glob(str(ROOT / "data" / "hybrasil-*.xlsx")))[-1]
    wb = openpyxl.load_workbook(book)
    tabs = [t for t in json.loads((ROOT / "hybrasil" / "data" / "object_sources.json").read_text("utf-8")) if not t.startswith("builtin:")]
    methods, out = {}, {}
    wiki = wikipedia(wb, set(tabs))
    for tab in sorted(tabs):
        est = estimates(wb[tab], methods)
        names = {str(r[key_column([c.value for c in wb[tab][1]])]).strip() for r in wb[tab].iter_rows(min_row=2, values_only=True)}
        assert set(wiki.get(tab, {})) <= names, (tab, set(wiki[tab]) - names)
        for name in sorted(set(est) | set(wiki.get(tab, {}))):
            mark = {}
            if name in wiki.get(tab, {}):
                mark["wiki"] = wiki[tab][name]
            if name in est:
                mark["est"] = est[name]
            out.setdefault(tab, {})[name] = mark
        print(f"{tab}: {len(est)} objects with estimates, {len(wiki.get(tab, {}))} with Wikipedia values")
    dump = lambda x: json.dumps(x, ensure_ascii=False, separators=(",", ":"))  # noqa: E731
    body = ",\n".join(dump(t) + ":{\n" + ",\n".join(dump(n) + ":" + dump(m) for n, m in o.items()) + "\n}" for t, o in out.items())
    OUT.write_text('{"book":' + dump(Path(book).stem) + ',\n"methods":[\n' + ",\n".join(dump(list(m)) for m in methods)
                   + '\n],\n"tabs":{\n' + body + "\n}}\n", encoding="utf-8", newline="\n")
    print(len(methods), "methods;", OUT.stat().st_size // 1024, "kB")


if __name__ == "__main__":
    main()
