# SPDX-FileCopyrightText: 2026 Cade Summers
# SPDX-License-Identifier: AGPL-3.0-or-later
"""Corrections, step 8: photosynthesis, chemistry and the legend.

    python write_chemistry.py          plan
    python write_chemistry.py write    write, rename

Left alone: sulfuric acid's boiling points at 0.1 and 0.5 bar (Liquid Range vs Pressure, marked as estimates there). The
curve the tab names was fitted between 338 and 445 K; carrying it to 550-600 K swaps one estimate for another.
"""
from common import PH, Batch

LG, CM, CO, SS, LR = "Legend & Notes", "Solvent Compatibility Matrix", "Cosmic Occurrence", "Solar System Reference", "Liquid Range vs Pressure"


def main():
    b = Batch("chemistry")
    lg = b.tab(LG)                                  # its header row is one cell wide
    lg.h += [f"column {c}" for c in "BCDE"[len(lg.h) - 1:]]
    lg.col = {h: i for i, h in enumerate(lg.h)}

    def sub(tab, row, col, old, new, why):
        t = b.tab(tab)
        have = t.row(row)[t.h[col]]
        assert have.count(old) == 1, (tab, row, old, have)
        b.edit(tab, f"row {row}", t.h[col], have, have.replace(old, new), why, note=tab != LG, row=row)

    parra = ("Parra et al. 2015, Table 2 (full text): light compensation 1.45 +/- 0.07 for H. cruentum, 4.9 +/- 0.15 for H. dentatum. 3.9 "
             "is nowhere in the paper.")
    ph = b.tab(PH)
    assert ph.row(15)["Example species"] == "Hymenoglossum cruentum"
    b.edit(PH, "Hymenoglossum cruentum, growth limit", "PAR (umol photons m-2 s-1)", 3.9, 1.45, parra, row=15)
    sub(LG, 892, 0, "Filmy ferns still gain at 3.9 umol (0.2%)", "Filmy ferns still gain at 1.45 umol (0.07%)", parra)

    sub(SS, 5, 6, "Ammonia, Ethane", "Ammonia", "At this row's -47.7 C ethane is a gas (it boils at -88.6 C at 1 bar).")
    sub(SS, 7, 6, "Methane, Ethane", "Ethane", "At this row's -151.1 C methane is a gas (it boils at -161.5 C at 1 bar).")
    sub(CO, 19, 2, "H2 accounts for roughly 90% of all atoms in the universe", "hydrogen is roughly 92% of all atoms in the universe, and H2 its commonest molecule",
        "H2 is a molecule, not an atom; the share is hydrogen's in all its forms.")
    sub(CO, 23, 0, "Phosphorus is the rarest element life depends on", "Phosphorus is the rarest of the six bulk elements of life (C, H, N, O, P, S)",
        "Life also uses zinc, selenium and molybdenum, which are rarer (Asplund et al. 2021).")
    sub(CO, 18, 1, "Comets and Titan", "Comets", "Seen at comet 67P. No detection at Titan was found, only models.")
    sub(CM, 2, 12, "Works in exactly the three high-dielectric protic solvents and nowhere else.", "Works in two of the three high-dielectric protic solvents, water and formamide, and nowhere else.",
        "This row's own ratings: it fails in sulfuric acid, the third.")
    sub(CM, 17, 12, "One of only two entries that score HIGHER outside water than in it.", "One of six entries that score HIGHER outside water than in it (with PEP, creatine phosphate, the thiol/disulfide couple, HNCO and acetylene + H2).",
        "Counted from the matrix.")
    sub(CM, 15, 12, "and the reason is worth noting: polyphosphoric acid is industrially MADE in sulfuric and oleum media, because a dehydrating solvent drives P-O-P condensation rather than hydrolysis.",
        "by reasoning, not from a source: a dehydrating solvent should drive P-O-P condensation rather than hydrolysis.",
        "The claim that industry makes it in sulfuric acid had no source; it is made by removing water from phosphoric acid, often by heating.")
    sub(CM, 8, 12, "S-methyl thioacetate melts near 216 K, well above", "S-methyl thioacetate is put at a melting point near 216 K (UNSOURCED: NIST, PubChem and Wikipedia give only its boiling point), well above",
        "No source for the melting point was found; the 'frozen' ratings rest on it.")
    sub(LR, 6, 9, "near 180degC", "near 180degC\n(a convention: it decomposes\nslowly from about 100degC)", "No source gives 180 C as a limit: formamide decomposes slowly from about 100 C and faster above 160 C.")
    sub(LG, 9, 2, "min -0.89", "min -1.695", "LP 627-13, counted from the Systems tab.")
    sub(LG, 145, 0, "the lowest metallicity in the whole table at -0.89. Those two facts are the same fact.",
        "a very low metallicity, -0.89. Those two facts are the same fact. (The lowest on the tab is LP 627-13's -1.695.)", "Counted from the Systems tab.")
    erratum = "The coefficients that reproduce the limits on the tab are the 2013 paper's, with its erratum."
    sub(LG, 35, 0, "Kopparapu et al. (2014)", "Kopparapu et al. (2013, with erratum)", erratum)
    sub(LG, 716, 0, "Kopparapu et al. (2014)", "Kopparapu et al. (2013, with erratum)", erratum)
    b.commit()


if __name__ == "__main__":
    main()
