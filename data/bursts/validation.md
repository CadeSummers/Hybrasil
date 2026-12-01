# The burst sheet, checked (1 Dec 2026)

What was checked in the owner's sheet (`data/Burst_distance_rankings.xlsx`, 100 FRB sources and
100 GRBs), against what, and what came of it. `research.py` reruns every comparison from
`research/*.json` and prints the lists below.

## Sources read

| Source | Used for |
|---|---|
| Wang & Fang 2026, arXiv:2611.31805, Table A1 (117 FRBs) | FRB position, redshift, dispersion measure |
| Zhang et al. 2026, arXiv:2606.29761, Appendix A (127 FRBs) | FRB galactic position, redshift, dispersion measure, repeater type |
| GRBweb summary table | GRB position, T90, time, fluence, redshift |
| J. Greiner's table of localized GRBs | GRB redshift, the instrument that found it |
| McGill Online Magnetar Catalog | the three giant-flare magnetars |

Not read: the BRIGHT short-burst catalogue, the Swift table and the GCN circulars the sheet's
Methods tab also names. Rows that rest on those alone were not checked against them.

## What passed

- **Internal consistency.** Ranks in order, no name twice, the ranking tab agrees with both
  detail tabs, galactic and equatorial coordinates agree to under 0.4 arcsec.
- **Distances from redshift.** All 143 rows with a redshift reproduce as comoving distance in
  flat LCDM (H0 70, Omega_m 0.3), to 0.2%.
- **FRB positions and redshifts.** 98 of 100 are in one or both papers; positions agree to a
  few arcsec and redshifts to 0.0006, apart from the rows below.
- **GRB positions.** 96 of 100 are in GRBweb and agree to its precision. GRB 170817A's GRBweb
  position is Fermi's 12-degree error circle; the sheet uses the kilonova's position, correctly.
- **GRB distances without a redshift.** For the 50 rows whose distance came with no redshift,
  the redshift the distance implies agrees with GRBweb or Greiner to 0.003, apart from the
  rows below.

## What changed

- **Two FRB pairs are one source each.** FRB 20231204A and FRB 20190303A are 0.5 arcmin apart
  with dispersion measures 221.0 and 222.4 and redshifts 0.0644 and 0.064; FRB 20231128A and
  FRB 20191106C are 0.4 arcmin apart with 331.6 and 332.2 and 0.1079 and 0.1077. Each later
  name is a burst of the repeater. The tab keeps the repeater's row.
- **Two FRBs added** to make up the hundred, the next two by redshift in Table A1:
  FRB 20211203C (z = 0.34386) and FRB 20230808F (z = 0.3472).
- Nothing else on the tabs differs from the sheet's own value.

## What disagrees, left as the sheet has it

| Row | Sheet | Other source | Note |
|---|---|---|---|
| FRB 20231120A | z 0.0368 | 0.070 (Zhang) | the sheet flags it tentative and says why |
| FRB 20211212A | z 0.0707 | 0.0715 (Zhang) | 1% in distance |
| FRB 20200430A | z 0.161 | 0.16 (Zhang) | rounding |
| FRB 20220831A | position | 2 degrees away in Zhang | Wang & Fang agrees with the sheet; Zhang's row is wrong |
| FRB 20121102A | position | 49 arcsec away in Zhang | Wang & Fang agrees with the sheet |
| GRB 211211A | z 0.0763 | 0.108 (GRBweb) | the published redshift is 0.0763; GRBweb is wrong |
| GRB 050724 | z 0.254 implied | 0.2575 (GRBweb) | 1% in distance |
| GRB 140129B | z 0.43 | 0.515 (GRBweb) | not settled; the sheet's is BRIGHT's |
| GRB 061006 | z 0.461 | 0.4377 (GRBweb) | not settled; the sheet's is BRIGHT's |
| GRB 070809 | z 0.473 | 0.3459 (GRBweb) | the sheet flags it tentative |
| GRB 060512A | z 0.4428 | 1.2714 (GRBweb), 2.1 (Greiner) | the sheet flags it tentative |
| GRB 050803A | z 0.422 | 3.5 photometric (Greiner) | the sheet flags it tentative |

## Open

- **The GRB list's membership is not settled.** GRBweb gives 33 bursts a redshift under the
  hundredth row's 0.542 that the sheet does not list (`research/grbweb_nearer.json`; GRB
  100216A at 0.038 is the nearest). Many are candidate host associations of the kind the sheet
  marks tentative elsewhere, and GRBweb's redshift column has errors (GRB 211211A above), so
  none was added. Each needs a ruling before the tab can be called the nearest 100.
- **FRB 20221027A** has z = 0.229 in Zhang et al. and is not on the sheet. Wang & Fang's
  verified catalogue gives it a different redshift; left out.
- **FRB 20221022A, FRB 200428, GRB 050709 and XRF 020903** are in none of the tables read.
  Their sheet values agree with the literature as recalled.
- **Recalled, not re-read.** The repeaters paper B does not mark (4), the GRB classes that are
  exceptions to the duration rule (9), the supernova and kilonova names (29), the notes, and
  the flares tab's dates, hosts and papers are the literature as the assistant recalled it on
  the day, each with its paper named. The three magnetars' positions and distances are the
  McGill catalogue's.
- **Not researched.** The discovering telescope of each FRB, host galaxy names beyond the five
  the sheet gives, and GRB energies.
- **Events after mid-2026** (GRB 260708A, 261010A, 260310A, 260610B, 260114A) were checked
  against GRBweb and Greiner only.
