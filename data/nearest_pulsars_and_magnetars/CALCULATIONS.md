# Mathematical functions and data dictionary

All implementation functions are in `code/calculations.py`. `build_snapshot.py` uses these for the provided files. The ATNF script preserves catalog-provided timing quantities where available instead of overwriting them.

## Distances and positions

- `distance_ly = distance_kpc * 3261.563777`. Distances are heliocentric/solar-system-centric for the visualization. The Earth–Sun separation is negligible at these distances.
- RA (hours, minutes, seconds): `ra_deg = 15 * (hours + minutes/60 + seconds/3600)`.
- Declination: `dec_deg = sign * (degrees + minutes/60 + seconds/3600)`.
- Coordinates inferred from a J-name are truncated/approximate, not a substitute for astrometry. Short names may only constrain declination to a degree.

Given right ascension α and declination δ in radians and distance r in ly:

```python
ux = cos(delta) * cos(alpha)
uy = cos(delta) * sin(alpha)
uz = sin(delta)
x_ly, y_ly, z_ly = r * ux, r * uy, r * uz
```

The x-axis points toward RA=0°, Dec=0°; y toward RA=90°, Dec=0°; z toward the north celestial pole. `geometry()` also applies the standard ICRS-to-Galactic rotation matrix to the unit direction, obtaining Galactic longitude/latitude and Galactic Cartesian positions. Galactic x points toward the Galactic center, y toward Galactic longitude 90°, z toward the north Galactic pole. This is a heliocentric Galactic frame, not Galactocentric. For sky-only candidates the unit direction is available but the distance-scaled vector is not. For parallax p in mas, the simple high-S/N relation is `d_kpc = 1/p`; for low-S/N or asymmetric posteriors use the published distance rather than naive inversion. DM is an integrated electron column; distance from DM requires a model such as YMW16 or NE2001 and is not a direct conversion.

## Rotational and magnetic proxies

For period P in seconds, positive intrinsic period derivative Pdot in s/s, assumed moment of inertia I = 10^45 g cm² and c = 299792.458 km/s:

```python
rotation_hz = 1 / P
light_cylinder_km = 299792.458 * P / (2 * pi)
b_dipole_g = 3.2e19 * sqrt(P * Pdot)
characteristic_age_yr = P / (2 * Pdot) / (365.25 * 86400)
spin_down_erg_s = 4 * pi**2 * 1e45 * Pdot / P**3
```

B is the conventional equatorial surface dipole proxy, not a measured total surface field; the polar field in the centered dipole approximation is twice the equatorial value. The standard coefficient assumes a canonical 10 km radius and moment of inertia. The 12 km radius suggested for an illustrative drawing does not change that catalog convention. The spin-down age assumes magnetic dipole-like braking and a small birth period; it is not necessarily the true age. Magnetar torque changes during bursts; catalog periods and derivatives are historical measurements and may not correspond to the current epoch. Kinematic acceleration or cluster acceleration can contaminate observed Pdot; use intrinsic corrected values when available. A Pdot upper bound yields upper bounds on B and spin-down power and a lower bound on characteristic age. Zero or negative derivatives do not produce these proxies. RCW 103's long modulation is not used to compute spin quantities here.

### Field falloff (local schematic)

For an ideal equatorial dipole outside the surface, `B(r) = B_s * (R_s/r)**3`. With magnetic colatitude θ, the magnitude is `B_s * (R_s/r)**3 * sqrt(1 + 3*cos(theta)**2)`. A field contour radius is `R_s * (B_s/B_target)**(1/3)` in the equatorial plane. These equations are near-zone approximations and should not be extended through the light cylinder as a physical description of the wind. The light cylinder is not the end of magnetic influence. Spin and magnetic axes need measured orientation to depict actual beam directions.

## Fields

| Field | Definition |
|---|---|
| name, status, subclass | Source label, evidential status, approximate catalog class |
| snapshot_rank | Ordering within only the retrieved pulsar subset |
| adopted_distance_order | Magnetar ordering by heterogeneous adopted values, not a confidence ranking |
| distance_kpc, distance_ly | Adopted or secondary distance; null if unavailable |
| distance_method, position_method | Provenance/quality qualifiers |
| ra_deg, dec_deg | Equatorial coordinates, degrees |
| galactic_l_deg, galactic_b_deg | Derived Galactic coordinates, degrees |
| ux, uy, uz | Dimensionless equatorial direction |
| x_ly, y_ly, z_ly | Equatorial Cartesian coordinates, ly |
| gal_x_ly, gal_y_ly, gal_z_ly | Heliocentric Galactic Cartesian coordinates, ly |
| period_s, pdot_s_s, pdot_limit | Rotation or flagged modulation, derivative, limit qualifier |
| rotation_hz, light_cylinder_km | Derived rotation and light cylinder |
| b_dipole_g, characteristic_age_yr, spin_down_erg_s, spin_proxy_limit | Derived proxies, with limit direction when relevant |
| dm_pc_cm3 | Dispersion measure in pc cm^-3 |
| candidate_family, source_rank | Candidate discovery method and paper table order |
| joint_pulsar_association_probability | Published Fermi/eROSITA joint probability, not a measured distance or confirmation |
| localization_radius_deg, reported_p_src | Proposed magnetar source localization/probability as reported; not interchangeable with Fermi probabilities |
| source_url, additional_source_url, period_source_url | Row provenance; not every value individually checked |
| notes, host, skip_spin | Caveats, candidate event host, skip spin derivation |

Live ATNF additionally returns standard fields such as P0, P1, F0, AGE, BSURF, EDOT, DM, RM, S1400, PX, proper motion, binary model, orbital period, eccentricity, projected semimajor axis, companion type, associations and available errors/reference tags. Individual mass and radius measurements are not universally available and must not be filled with assumed values without a separate model flag.
