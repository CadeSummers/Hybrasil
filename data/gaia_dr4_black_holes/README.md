# Gaia DR4's black holes (18 December 2026)

Gaia Collaboration (Mazeh et al.) 2026, "Gaia Data Release 4: Dormant black holes discovered in binaries"
([arXiv:2612.04279](https://arxiv.org/abs/2612.04279)), and its archive table `gaiadr4.bh_two_body_orbit`
(`gaiadr4_bh_two_body_orbit.csv`, 126 rows as read from the [Gaia archive](https://gea.esac.esa.int/archive/) that day).

| The table's confidence level | Rows | What was done |
|---|---|---|
| 1, "solid" | 26 | The 23 new ones, Gaia BH4 to BH26, added to 100 Nearest Black Holes as Confirmed. BH1 to BH3 were there already and kept their values that day; on 19 Dec 2026 they took this table's mass, period and distance (`data/gaia_bh1_bh3_and_proxima_2026_12/`). |
| 2, "uncertain" | 29 | Added to Nearest Black Hole Candidates, status `Gaia DR4 candidate`, named by archive id. |
| 3, unreliable or refuted | 71 | Not added. |

The confirmed tab now ranks 124 rows and the candidates tab 97. Gaia BH21, 199 pc, is rank 1.

- **Distance** is 1000 / (parallax less `tentative_parallax_bias`), inferred and boxed orange. The paper's Table 1
  prints that corrected parallax and no distance; `write.py` checks all 26 solid rows against it (within 0.006 mas).
- **Mass** and its bounds are `m2`, `m2_lower`, `m2_upper`. Eleven uncertain candidates have no `m2`, so no Mass.
- **Companion** is worded from the table's notes (white dwarf, sdB, long-period variable) or its `m1`. No spectral types.
- Each row was inserted at its place by distance. Nothing was sorted, so no existing border or note moved.

`write.py` plans without arguments and writes with `write`; `write_log.json` records the rows it placed.
