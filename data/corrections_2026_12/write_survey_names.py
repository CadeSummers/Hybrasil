# SPDX-FileCopyrightText: 2026 Cade Summers
# SPDX-License-Identifier: AGPL-3.0-or-later
"""Four of the 67 rows write_known.py marked `only cited in Gaia DR3` carry another survey's name in SIMBAD: say so.

The star is real; what only Gaia says, with an astrometric fidelity of 0.00, is that it is within 100 light years.

    python data/corrections_2026_12/write_survey_names.py          # plan
    python data/corrections_2026_12/write_survey_names.py write
"""
from common import KN, Batch

STEP = "survey names"
OLD = "only cited in Gaia DR3 ("
NAMES = ("PSO J119.8087-26.6249", "UCAC4 321-042755", "PSO J118.4759-26.8629", "2MASS J20140174+2713319")


def main():
    b = Batch(STEP)
    k = b.tab(KN)
    for i in range(2, len(k.v) + 1):
        x = k.row(i)
        n = x["SIMBAD main_id"]
        if str(x["Existence"]).startswith("unconfirmed") and n and not str(n).startswith("Gaia DR3"):
            assert n in NAMES and OLD in x["Existence"], x
            b.edit(KN, x[k.h[0]], "Existence", ..., x["Existence"].replace(
                OLD, f"a real star ({n}), but only Gaia DR3 puts it within 100 ly ("),
                "SIMBAD's name for it is another survey's, so `only cited in Gaia DR3` was not true of it.", note=False, row=i)
    assert len(b.rows) == len(NAMES), len(b.rows)
    b.commit()


if __name__ == "__main__":
    main()
