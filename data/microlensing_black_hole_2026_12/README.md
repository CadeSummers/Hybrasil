# The microlensing black hole Izanamisia (19 December 2026)

Kaczmarek, Wyrzykowski, Wicker, Kruszyńska & Rybicki 2026, "Microlensing black holes from Gaia Data Release 4"
([arXiv:2612.06217](https://arxiv.org/abs/2612.06217), v1 of 3 Dec 2026, "to be submitted to A&A"), read in full on
19 Dec 2026. The December verification found its black hole on neither black hole tab; the owner asked for it.

**One row, on 100 Nearest Black Holes**: Izanamisia, the lens of the event GaiaDR4-ULENS-0826, Confirmed, an isolated
lens like OGLE-2011-BLG-0462. It went in between Gaia BH24 and OGLE-2011-BLG-0462 at rank 21 (sheet row 22), and the
104 ranks after it moved down one, so the tab ranks 125 rows. Written as `hybrasil-20261219-0105`, and the snapshot in
`data/` is that workbook.

| Cell | Value | From |
|---|---|---|
| Mass | 5.44 (+0.82 / −0.70) Msun | the paper's Table 3 (`paper_table3.csv`), sections 4.2 and 5 |
| Distance | 1.51 (+0.40 / −0.29) kpc | the same: the paper's own lens distance (its Eq. 10), so not boxed |
| RA, Dec | 281.48820954, 16.96680868 | Gaia DR4 archive, `gaiadr4.gaia_source`, for the lensed star the table names, source 4511290951726598656 (`gaia_dr4_source.csv`). The paper prints no position. |
| Distance (ly), l, b, X, Y, Z, rank | | inferred, boxed orange, as on every row of the tab |

- **The name** is the lens's in the Gaia DR4 microlensing catalogue; the event's name is in Notes. The tab's other
  lens is named by its event.
- **Two fits of one event.** The catalogue paper (Wyrzykowski et al. 2026,
  [arXiv:2612.04044](https://arxiv.org/abs/2612.04044)) gives 5.81 (+11.18 / −2.71) Msun at 1.33 (+0.93 / −0.47) kpc
  from the pipeline's fit. The row takes the later joint fit, the one that calls it a black hole; at 1.33 kpc it would
  rank 17. Distance basis says so.
- **The archive row is the right star**: its RUWE 1.085, excess noise 0.41 and G 18.46 are those of the paper's
  section 4.2, and the catalogue paper names the same source for event 0826. `write.py` checks the first.
- **The peak, August 2016**, is the archive's (`gaia_dr4_vari_microlensing.csv`, times of maximum as BJD less
  2455197.5); the paper prints no date. It is in Notes only.
- **A preprint**, not refereed yet, and Checked says so. No independent analysis was found on arXiv.
- **Borders**, as `data/border_reconciliation_2026_12/README.md` asks of a row inserted later: the row's 19 unboxed
  cells are ruled the tab's thin grey (`BFBFBF`), never black; its seven inferred cells are boxed orange; then the
  boxes of Gaia BH24 (eight) and OGLE-2011-BLG-0462 (seven) are drawn again, since ruling a row takes the facing side
  off the rows beside it. Read back, all 22 boxes were whole at the first pass, and that directory's `reconcile.py`
  plans nothing on the tab afterwards: 958 boxes stand (951 before), no cut box, no black rule.

## Not added: the paper's other candidates

Table 3 of the paper, medians with 16th to 84th percentiles. Event numbers are the paper's text, or the catalogue
paper's Table 3 where marked *.

| Sample | Lens | Event | Mass (Msun) | Lens distance (kpc) | Gaia DR4 id of the lensed star |
|---|---|---|---|---|---|
| silver | Acherysia | GaiaDR4-ULENS-0648 | 13.1 (+23.6 / −8.1) | 9.7 (+12.8 / −4.8) | 5968055622725412736 |
| silver | Velysia | GaiaDR4-ULENS-0323 | 12.6 (+8.4 / −4.0) | 19.0 (+9.4 / −7.4) | 4055680099471023616 |
| silver | Anubysia | GaiaDR4-ULENS-0521 | 8.5 (+10.3 / −2.9) | 5.4 (+3.9 / −1.6) | 5254312773454650880 |
| bronze | Nyxia | GaiaDR4-ULENS-0356 * | 4.9 (+8.0 / −2.2) | 7.2 (+8.5 / −2.6) | 5958235373313851904 |
| bronze | Arawnisia | GaiaDR4-ULENS-0263 | 4.3 (+5.2 / −1.4) | 3.66 (+0.63 / −0.48) | 1863548552693642496 |
| bronze | Asphodelysia | GaiaDR4-ULENS-0555 | 2.59 (+0.45 / −0.38) | 1.88 (+0.31 / −0.27) | 4056592213195572736 |
| bronze | Erebysia | GaiaDR4-ULENS-0559 | 1.86 (+0.39 / −0.37) | 1.64 (+0.42 / −0.29) | 5864390372320262144 |

- Silver: "strong black hole candidates"; a neutron star is still allowed. Velysia's astrometry is flagged as possibly
  contaminated. Bronze: black hole or neutron star, all four flagged; Arawnisia's fit prefers a lens that shines.
- The paper's section 4.4.1 calls GaiaDR4-ULENS-0559 the event of Ereshkysia. By the catalogue paper 0559 is the
  source the paper's Table 3 gives Erebysia, and Ereshkysia's is 0664.
- The PDF's Table 3 reads one line out of step when its text is extracted (each name against the numbers of the row above).
  The HTML has the cells; `paper_table3.csv` is the HTML's, and Izanamisia's row agrees with the paper's text.

`write.py` plans without arguments and writes with `write`; `write_log.json` records what it placed.
