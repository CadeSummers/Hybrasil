# SPDX-FileCopyrightText: 2026 Cade Summers
# SPDX-License-Identifier: AGPL-3.0-or-later
"""Five of the 67 rows write_known.py marked `only cited in Gaia DR3` have a CNS5 entry too: say so.

The doubt stands. CNS5 (Golovin et al. 2023) is compiled from Gaia EDR3, so its entry is the same astrometry again.

    python data/corrections_2026_12/write_cns5_wording.py          # plan
    python data/corrections_2026_12/write_cns5_wording.py write
"""
from common import KN, Batch

STEP = "cns5 wording"
OLD, NEW = "only cited in Gaia DR3 (", "only cited in Gaia DR3 and in CNS5, which is compiled from Gaia ("


def main():
    b = Batch(STEP)
    k = b.tab(KN)
    for i in range(2, len(k.v) + 1):
        x = k.row(i)
        if str(x["Existence"]).startswith("unconfirmed") and str(x["CNS5 id"]).strip():
            assert OLD in x["Existence"], x["Existence"]
            b.edit(KN, x[k.h[0]], "Existence", ..., x["Existence"].replace(OLD, NEW),
                   "The row has a CNS5 id, so `only cited in Gaia DR3` was not true of it.", note=False, row=i)
    assert len(b.rows) == 5, len(b.rows)
    b.commit()


if __name__ == "__main__":
    main()
