# SPDX-FileCopyrightText: 2026 Cade Summers
# SPDX-License-Identifier: AGPL-3.0-or-later
"""Write FINDINGS.md, every finding of the nine agents as one table a tab, from agent_output/<letter>.json."""
import collections
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ORDER = ["unsubstantiated", "wrong", "bad_citation", "unsourced", "differs", "inferred", "not_checked"]


def cell(x, n=220):
    s = " ".join(str(x or "").split()).replace("|", "\\|").replace("<", "&lt;")
    return s if len(s) <= n else s[:n - 1] + "…"


def main():
    tabs = collections.defaultdict(list)
    for p in sorted((HERE / "agent_output").glob("?.json")):
        for f in json.loads(p.read_text("utf-8"))["findings"]:
            tabs[f["tab"]].append(f)
    out = ["<!--", "SPDX-FileCopyrightText: 2026 Cade Summers", "SPDX-License-Identifier: AGPL-3.0-or-later", "-->", "",
           "# Findings by tab", "", "Built by `build_findings_md.py` from `agent_output/`, where each finding's full evidence is. "
           "Verdicts are defined in `BRIEF.md`; the summary is `REPORT.md`. Row numbers are those of 17 December 2026.", ""]
    for tab, fs in sorted(tabs.items()):
        n = collections.Counter(f["verdict"] for f in fs)
        out += [f"## {tab}", "", ", ".join(f"{n[v]} {v}" for v in ORDER if n[v]), "",
                "| Verdict | Severity | Row | Object | Column | On file | Source says | Link |", "|---|---|---|---|---|---|---|---|"]
        rank = {"high": 0, "medium": 1, "low": 2}
        for f in sorted(fs, key=lambda f: (ORDER.index(f["verdict"]) if f["verdict"] in ORDER else 9, rank.get(f.get("severity"), 3))):
            url = f.get("url") or ""
            out.append("| " + " | ".join([f["verdict"], cell(f.get("severity")), cell(f.get("row") or ""), cell(f["object"], 120),
                       cell(f["column"], 90), cell(f["on_file"], 140), cell(f["source_says"]),
                       f"[source]({url.split()[0]})" if url.startswith("http") else ""]) + " |")
        out.append("")
    (HERE / "FINDINGS.md").write_text("\n".join(out), encoding="utf-8", newline="\n")
    print(sum(map(len, tabs.values())), "findings,", len(tabs), "tabs")


if __name__ == "__main__":
    main()
