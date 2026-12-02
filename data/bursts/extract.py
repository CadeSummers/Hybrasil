# SPDX-FileCopyrightText: 2026 Cade Summers
# SPDX-License-Identifier: AGPL-3.0-or-later
"""Pull the rows this research needs out of the downloaded catalogues, into research/*.json.

    python -I data/bursts/extract.py <owner's xlsx> <download dir> [site-packages with openpyxl]
    python -I data/bursts/extract.py greiner <greiner.html>     research/greiner.json alone, for list.json's bursts

The download dir holds, fetched 1 Dec 2026:
    frb_a.html    arxiv.org/html/2611.31805   (Table A1, "Verified Localized Fast Radio Burst Catalog")
    frb_b.html    arxiv.org/html/2606.29761   (Appendix A tables: type, l, b, DM, redshift)
    grbweb.txt    user-web.icecube.wisc.edu/~grbweb_public/Summary_table.txt
    greiner.html  www.mpe.mpg.de/~jcg/grbgen.html
    mcgill.csv    www.physics.mcgill.ca/~pulsar/magnetar/TabO1.csv

The downloads are not kept in the repository; what was read from them is. `research.py`
works from research/*.json alone.
"""
from __future__ import annotations

import csv
import html
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "research"
FIELDS = ("rank", "name", "mly", "z", "l", "b", "ra", "dec", "tentative", "basis", "position_source", "notes")
MAGNETARS = ("SGR 0526-66", "SGR 1806-20", "SGR 1900+14", "SGR 1935+2154")


def text(cell: str) -> str:
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", cell))).strip()


def tables(path: Path) -> list[list[list[str]]]:
    s = path.read_text(encoding="utf-8", errors="replace")
    return [[[text(c) for c in re.findall(r"<t[dh].*?</t[dh]>", r, flags=re.S)]
             for r in re.findall(r"<tr.*?</tr>", t, flags=re.S)] for t in re.findall(r"<table.*?</table>", s, flags=re.S)]


def num(x):
    try:
        v = float(str(x).replace("−", "-"))
    except ValueError:
        return None
    return None if v == -999 else v


def greiner_table(path: Path) -> dict:
    """Greiner's table by burst as he files it: the instrument that found it, his redshift, his page.

    His name cell carries a flag after the date and letter (S a short burst, X an X-ray flash),
    which is dropped: "060218X" is GRB 060218 and "130603BS" is GRB 130603B. The page's file
    name is the burst's name without it.
    """
    out = {}
    for row in re.split(r"<TR VALIGN=\"TOP\">", path.read_text(encoding="latin-1"))[1:]:
        cells = re.findall(r"<TD.*?</TD>", row, flags=re.S)
        page = re.search(r'href="grb(\d{6}[A-Z]?)\.html"', cells[0]) if cells else None
        if len(cells) >= 10 and page:
            c = [text(x) for x in cells]
            out[page.group(1)] = {"instrument": c[3], "z": c[9], "page": f"grb{page.group(1)}.html",
                                  "listed_as": c[0]}
    return out


def pick(table, key):
    for k in (key, key + "A", key[:-1] if key.endswith("A") else None):
        if k and k in table:
            return k, table[k]
    return None, None


def greiner_only(path: Path):
    """research/greiner.json again, for the bursts list.json holds now (6 Dec 2026: the name flags)."""
    table = greiner_table(path)
    names = [r["name"] for r in json.loads((HERE / "list.json").read_text(encoding="utf-8"))["grb"]]
    names += [g["name"] for g in json.loads((OUT / "sheet.json").read_text(encoding="utf-8"))["grb"]]
    out = {}
    for name in dict.fromkeys(names):
        _, r = pick(table, name.split()[1])
        if r:
            out[name] = r
    (OUT / "greiner.json").write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding="utf-8")
    print("greiner", len(out), "of", len(set(names)))


def main():
    if sys.argv[1] == "greiner":
        return greiner_only(Path(sys.argv[2]))
    xlsx, src = Path(sys.argv[1]), Path(sys.argv[2])
    if len(sys.argv) > 3:
        sys.path.append(sys.argv[3])
    import openpyxl
    OUT.mkdir(exist_ok=True)
    wb = openpyxl.load_workbook(xlsx)
    sheet = {key: [dict(zip(FIELDS, r)) for r in list(wb[tab].iter_rows(values_only=True))[1:]]
             for key, tab in (("frb", "FRB details"), ("grb", "GRB details"))}
    sheet["methods"] = [list(r) for r in wb["Methods"].iter_rows(values_only=True)]

    a, b = {}, {}
    for t in tables(src / "frb_a.html"):
        if t and t[0] and t[0][0] == "FRB ID":
            for r in t[2:]:
                if len(r) >= 8 and num(r[1]) is not None:
                    a[r[0]] = {"ra": num(r[1]), "dec": num(r[2]), "sigma_arcsec": num(r[3]), "dm": num(r[4]),
                               "z": num(r[7])}
    for t in tables(src / "frb_b.html"):
        if t and t[0] and t[0][0] == "FRB Type":
            for r in t[1:]:
                if len(r) >= 6 and r[1].startswith("FRB"):
                    b[r[1][3:]] = {"type": r[0], "l": num(r[2]), "b": num(r[3]), "dm": num(r[4]), "z": num(r[5])}

    web = {}
    for line in (src / "grbweb.txt").read_text(encoding="utf-8", errors="replace").splitlines():
        p = line.split()
        if len(p) >= 15 and p[0].startswith("GRB"):
            web[p[0][3:]] = {"t0": p[2], "ra": num(p[3]), "dec": num(p[4]), "pos_error_deg": num(p[5]),
                             "t90": num(p[6]), "fluence": num(p[9]), "z": num(p[11]), "mjd": num(p[14])}
    greiner = greiner_table(src / "greiner.html")
    have = set()
    grb_web, grb_greiner = {}, {}
    for g in sheet["grb"]:
        key = g["name"].split()[1]
        k, w = pick(web, key)
        have.add(k)
        if w:
            grb_web[g["name"]] = dict(w, listed_as="GRB" + k)
        k, r = pick(greiner, key)
        if r:
            grb_greiner[g["name"]] = r
    zmax = max(g["z"] for g in sheet["grb"] if g["z"] is not None)
    nearer = sorted(({"name": "GRB " + k, **v} for k, v in web.items()
                     if v["z"] and 0 < v["z"] <= zmax and k not in have), key=lambda v: v["z"])

    mcgill = {}
    with open(src / "mcgill.csv", encoding="utf-8", errors="replace", newline="") as f:
        for r in csv.DictReader(f):
            if r["Name"] in MAGNETARS:
                mcgill[r["Name"]] = {k: r[k] for k in ("RA", "Decl", "Ref_Pos", "Dist", "Dist_EUp", "Dist_EDn",
                                                        "Ref_Dist", "Assoc")}
    for name, value in (("sheet", sheet), ("frb_paper_a", a), ("frb_paper_b", b), ("grbweb", grb_web),
                        ("greiner", grb_greiner), ("grbweb_nearer", nearer), ("mcgill", mcgill)):
        (OUT / f"{name}.json").write_text(json.dumps(value, indent=1, ensure_ascii=False), encoding="utf-8")
        print(name, len(value))


if __name__ == "__main__":
    main()
