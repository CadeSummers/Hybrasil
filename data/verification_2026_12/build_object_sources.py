# SPDX-FileCopyrightText: 2026 Cade Summers
# SPDX-License-Identifier: AGPL-3.0-or-later
"""Build hybrasil/data/object_sources.json, the papers and catalogues an info panel lists, from the verification.

    python data/verification_2026_12/build_object_sources.py

Reads agent_output/*_sources.json and link_check.json (check_links.py).  Output: {tab: {object: [[label, url], ...]}},
the tab as the workbook names it ('builtin:<system>' for the featured systems) and the object as its first column (or
Star (component)) spells it.  A label says how far the source was checked:

- 'Orbit, mass: <paper>'                  the value on file was found there;
- 'See also: <paper>'                     it lists the object; the value was not compared;
- 'Gives a different value (mass): ...'   it was compared and disagrees with the value on file.
"""
import glob
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE.parents[1] / "hybrasil" / "data" / "object_sources.json"
# Tabs whose rows are not objects anyone clicks, and Known within 100ly, whose links star_sources.py builds per row.
SKIP = {"Known within 100ly", "Special Object Trajectories", "Reference Constants", "Liquid Range vs Pressure",
        "Orbital Bands", "CALCULATOR", "Solar System Reference", "Photosynthesis limits", "Sources for Solvent Chemistry",
        "Solvent Chemistry Reference", "Cosmic Occurrence", "Solvent Compatibility Matrix", "Vehicle & Redox Requirements",
        "Molecular Currency Assessment", "Legend & Notes", "Wikipedia sources", "mechanics constants"}
ORDER = {"confirmed": 0, "listed": 1, "differs": 2}
GAIA_ROW = re.compile(r"gea\.esac\.esa\.int/tap-server.*gaiadr3\.gaia_source\+WHERE\+source_id=(\d+)")
BARE = re.compile(r"^(?:arXiv:|doi:)\S+$", re.I)


# Drawn as the host of a binary whose other member is the planet-tab row, with no Systems row of their own: the papers
# on the pair are the papers on the host.
HOSTS_OF = {h: f"{h} b" for h in ("CFBDSIR J145829+101343", "CWISEP J193518.59-154620.3", "DENIS-P J082303.1-491201",
                                  "WISEP J121756.91+162640.2 A")}


def fixed_cites() -> dict:
    """{(id, cite): cite with its author} for the citations link_check.json flagged on the author alone."""
    out = {}
    for b in json.loads((HERE / "link_check.json").read_text("utf-8"))["items"]:
        rec, cite = b["record"], b["cite"]
        if not isinstance(rec, dict) or not rec["authors"]:
            continue
        people = [a for a in rec["authors"] if a.strip(": ") and a != "Collaboration"]
        who = (people[0] if people else "Collaboration") + (" et al." if len(rec["authors"]) > 1 else "")
        if BARE.match(cite):
            out[b["id"], cite] = f"{who} {rec['years'][0]}, {cite}"
    return out


# Names cut short on the way from the catalogue that cites them ('Keh' is the ATNF reference file's own loss).
NAMES = {"Keh et al. 2024": "Keith et al. 2024", "Marel et al. 2002": "van der Marel et al. 2002",
         "Bergh 1972": "van den Bergh 1972", " et al. 2024, A&A 685, L9": "GRAVITY Collaboration 2024, A&A 685, L9"}


def entry(e: dict, fixed: dict):
    url, cite = (e.get("url") or "").strip(), (e.get("cite") or "")
    if not url.startswith("http") or not cite.strip():
        return None
    for bad, good in NAMES.items():
        if cite.startswith(bad):
            cite = good + cite[len(bad):]
    for (i, c), new in fixed.items():
        if c == cite and i.split(":", 1)[1].lower() in url.lower():
            cite = new
    m = GAIA_ROW.search(url)
    if m:
        url = f"https://vizier.cfa.harvard.edu/viz-bin/VizieR-4?-source=I/355/gaiadr3&Source={m[1]}"
    elif "/tap" in url.lower():
        cite += " (CSV)"                    # the archive's own answer for the row: the browser downloads it
    what = ", ".join(dict.fromkeys(w.strip() for w in re.split(r"[|,]", e.get("for") or "") if w.strip()))
    cite = re.sub(r"\s+", " ", cite).strip()
    kind = e.get("supports")
    if kind == "confirmed":
        label = f"{what[:1].upper()}{what[1:]}: {cite}" if what else cite
    elif kind == "differs":
        label = f"Gives a different value{f' ({what})' if what else ''}: {cite}"
    else:
        label = f"See also: {cite}"
    return ORDER.get(kind, 1), label, url


def main():
    fixed, out = fixed_cites(), {}
    for f in sorted(glob.glob(str(HERE / "agent_output" / "*_sources.json"))):
        for tab, objects in json.loads(Path(f).read_text("utf-8")).items():
            if tab in SKIP:
                continue
            for name, entries in objects.items():
                if not isinstance(entries, list):
                    continue
                seen, rows = set(), []
                for row in sorted(filter(None, (entry(e, fixed) for e in entries)), key=lambda r: r[0]):
                    if row[2] not in seen:
                        seen.add(row[2])
                        rows.append([row[1], row[2]])
                out.setdefault(tab, {})[name] = rows
    for host, planet in HOSTS_OF.items():
        out["Systems within 100 ly"].setdefault(host, [["See also: " + label.split(": ", 1)[-1], url]
                                                       for label, url in out["Unconfirmed within 100 ly"][planet]])
    # One object a line: a change to one star's sources is a one-line diff.
    body = ",\n".join(json.dumps(t, ensure_ascii=False) + ": {\n" + ",\n".join(
        json.dumps(n, ensure_ascii=False) + ":" + json.dumps(r, ensure_ascii=False, separators=(",", ":"))
        for n, r in sorted(o.items())) + "\n}" for t, o in sorted(out.items()))
    OUT.write_text("{\n" + body + "\n}\n", encoding="utf-8", newline="\n")
    for t, o in sorted(out.items()):
        print(f"{t}: {len(o)} objects, {sum(map(len, o.values()))} links, {sum(not r for r in o.values())} without")


if __name__ == "__main__":
    main()
