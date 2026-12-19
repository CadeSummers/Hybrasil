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


# What the corrections of 17 Dec 2026 changed (data/corrections_2026_12/): the value on file now is the source's.
# (tab, object, start of the citation) -> the new label's words.  A source is added here only once the value on
# file has been read again and is the source's; tests/test_object_sources.py::TestWhatStillDiffers fails when a
# value a source was found to differ from changes and the label is left.
SOLAR, CENTAURI, PROXIMA = "builtin:solar", "builtin:alpha-centauri", "builtin:proxima-centauri"
UNCONFIRMED, REJECTED = "Unconfirmed within 100 ly", "Rejected candidates"
WITHDRAWN = ("GJ 4274 (Gaia DR4 candidate)", "GJ 518 (Gaia DR4 candidate)")
SETTLED = {
    ("100 Nearest FRBs", "FRB 20181119A", "CHIME/FRB Collaboration 2019, ApJL 885"): "Class",
    ("Special Objects", "BLC1", "Gaia DR3 parallax of Proxima"): "Distance",
    ("Planetless 4+ Stars", "GJ 586 C", "Tokovinin 2018"): "Separation",
    (SOLAR, "Earth", "JPL Horizons"): "Position",
    (SOLAR, "Moon", "JPL Planetary Satellite Mean Elements"): "Orbit",
    # The orbit drawn is Horizons', in the ecliptic frame; this table's is measured from Neptune's equator.
    (SOLAR, "Triton", "JPL Planetary Satellite Mean Elements"): "See also",
    **{(t, "Proxima Centauri c", c): w for t in (CENTAURI, PROXIMA)
       for c, w in (("Damasso et al. 2020", "Discovery, orbit, mass"), ("Kervella et al. 2020", "See also"))},
    # The period and mass on file are Suarez Mascareno et al. 2025's now (11.18465 d, 1.055 M-earth); this paper's
    # 11.1868 d and 1.07 +/- 0.06 agree with them within its errors.  The 11.2186 d it differed from is gone.
    **{(t, "Proxima Centauri b", "Faria et al. 2022"): "See also" for t in (CENTAURI, PROXIMA)},
    # Version 2 of the paper no longer lists either orbit, and on 17 Dec both rows went to Rejected candidates as
    # withdrawn by their authors (MOVED, below).
    **{(UNCONFIRMED, n, "Gaia Collaboration, Kervella et al. 2026"): "Withdrawn by its authors" for n in WITHDRAWN},
    # Not a correction: the 0.04 M-sun on file (13317.8 M-earth) was this catalogue's all along.  The paper the
    # check found to differ is the discovery paper, Wright et al. 2013, which bounds the mass at 14 to 38 M-Jup.
    ("Planets within 100 ly", "ksi UMa D", "Multiple Star Catalog, Tokovinin 2018"): "Mass",
    # 19 Dec 2026 (data/gaia_bh1_bh3_and_proxima_2026_12/): Proxima's planets hold Proxima's own distance, this
    # record's 4.2465 ly, and no longer Alpha Centauri AB's 4.344.
    (UNCONFIRMED, "Proxima Cen c", "Gaia DR3 star record, Proxima Cen"): "Distance",
    # The same day Gaia BH1 to BH3 took Gaia DR4's mass, period and distance (the Mazeh et al. 2026 source each row
    # lists already).  Each discovery paper is what the values held until then agree with: it stays, named as that.
    **{("100 Nearest Black Holes", n, c): "Discovery, earlier values" for n, c in (
        ("Gaia BH1", "El-Badry et al. 2023, MNRAS 518, 1057"), ("Gaia BH2", "El-Badry et al. 2023, MNRAS 521, 4323"),
        ("Gaia BH3", "Gaia Collaboration (Panuzzo et al.) 2024"))},
}
# Rows that changed tab: {(old tab, object): new tab}.  The first two went on being drawn.  A row of Rejected
# candidates is drawn nowhere; its sources are filed where the row is, not left on the tab it was taken off.
MOVED = {("Planets within 100 ly", "alf Gem Cc"): UNCONFIRMED,
         ("100 Nearest Black Holes", "M63 (NGC 5055) nucleus"): "Nearest Black Hole Candidates",
         **{(UNCONFIRMED, n): REJECTED for n in WITHDRAWN},
         # No such star (17 Dec): what each catalogue lists is the claim, so its label stays as the check wrote it.
         **{("Planetless 4+ Stars", n): REJECTED for n in ("GJ 119 C", "GJ 187.2 Ab", "GJ 2130 C")}}
# Rows added that day, with what each was checked against.
GONZALEZ = ["Companion, separation: González-Payo et al. 2024, A&A 689, A302, table B", "https://arxiv.org/abs/2407.20138"]
ADDED = {("Multi-stars within 100 ly", n): [GONZALEZ, [
    f"Distance, position, motion: Gaia DR3 {g}, Gaia Collaboration 2023, A&A 674, A1",
    f"https://vizier.cfa.harvard.edu/viz-bin/VizieR-3?-source=I/355/gaiadr3&Source={g}"]]
    for n, g in (("HD 101930", "5341787994441794176"), ("HD 101930 B", "5341793904317279488"))}


def settle(out: dict) -> None:
    """Apply SETTLED, MOVED and ADDED; each must name something that is there."""
    for (tab, name, cite), words in SETTLED.items():
        hit = [r for r in out[tab][name] if r[0].split(": ", 1)[-1].startswith(cite)]
        assert len(hit) == 1, (tab, name, cite, len(hit))
        hit[0][0] = f"{words}: {hit[0][0].split(': ', 1)[-1]}"
        out[tab][name].sort(key=lambda r: 2 if r[0].startswith("Gives a") else r[0].startswith("See also"))
    for (tab, name), new in MOVED.items():
        assert name not in out[new], (new, name)
        out[new][name] = out[tab].pop(name)
    for (tab, name), rows in ADDED.items():
        assert name not in out[tab]
        out[tab][name] = rows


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


def build() -> dict:
    """{tab: {object: [[label, url], ...]}}: what main() writes, and what tests/test_object_sources.py holds the
    file to."""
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
    settle(out)
    return out


def main():
    out = build()
    # One object a line: a change to one star's sources is a one-line diff.
    body = ",\n".join(json.dumps(t, ensure_ascii=False) + ": {\n" + ",\n".join(
        json.dumps(n, ensure_ascii=False) + ":" + json.dumps(r, ensure_ascii=False, separators=(",", ":"))
        for n, r in sorted(o.items())) + "\n}" for t, o in sorted(out.items()))
    OUT.write_text("{\n" + body + "\n}\n", encoding="utf-8", newline="\n")
    for t, o in sorted(out.items()):
        print(f"{t}: {len(o)} objects, {sum(map(len, o.values()))} links, {sum(not r for r in o.values())} without")


if __name__ == "__main__":
    main()
