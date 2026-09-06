# `process_fd`: field-distortion shear test

## Role and preconditions

`process_fd` is the sixth and final pipeline phase. It consumes the catalog
list produced by `process_rearr` (or an explicit `fd_expo_list`), applies the
FD quality and point-source cuts, bins by field distortion, and writes the
shear-recovery diagnostic `FD_test_comb.dat`.

The phase requires the external-catalog layout (`ext_cat=1`). Configuration
validation rejects a Standard run that enables FD with `ext_cat=0`; Lite is
already fixed to the external-catalog path.

Source of truth:

| File | Responsibility |
|:---|:---|
| `src/process_fd/process_fd.cpp` | orchestration and MPI scheduling |
| `src/process_fd/ShearCatalogReader.cpp` | exact-width parsing, duplicate sampling, cuts |
| `src/process_fd/FDMagnitudeSelector.cpp` | runtime magnitude-band selection |
| `src/process_fd/StarCutCalculator.cpp` | global/per-exposure star-bar fitting |
| `src/process_fd/KMeansClusterer.cpp` | spherical jackknife regions |
| `src/process_fd/FDMeasurement.cpp` | binning and shear recovery |
| `src/process_fd/QuadraticFitting.cpp` | PDF-chi-square quadratic minimum |
| `include/process_fd/FDData.hpp` | aligned in-memory fields |
| `config/FDConfig.hpp` | compile-time scientific settings |

## Runtime catalog layout

`process_fd` receives the same immutable `CatalogLayout` used by the preceding
catalog phases. Rows are parsed at exactly `layout.all_columns`; non-finite,
missing, or extra fields are rejected. The default pass-through schema has 49
columns:

```text
18 external + EXPO_NUM + CCD_NUM + 29 Stage-9 payload
```

With an explicit external projection the total is `external_width + 31`, and
all external/source positions are resolved from `CatalogLayout`. In the
default layout, `delta_chi2`, `orth_ext`, and exposure `Chi2` are at zero-based
positions 46, 47, and 48. Do not restore the former 48-column constants or
hand-derived offsets.

The current reader logs and skips an unreadable listed catalog, and silently
skips rows that fail exact-width/finite parsing. This is intentionally
different from the fatal required-input policy inside `process_main`; change
it only with an explicit pipeline-policy decision.

Before file I/O, `FDMagnitudeSelector` chooses the first available configured
magnitude in the order **i, z, r, g, y**. The run fails collectively if none
is present in the effective external schema.

## Data and processing flow

`FDData` stores aligned arrays for:

- field distortion `x1/x2`, shear `y1/y2`, responses `de1/de2`, and weight
  `ww`;
- selected `star_mag`, `sizerel`, source SNR, `delta_chi2`, and `orth_ext`;
- sky coordinates `rra/ddec`;
- per-exposure fields `iexpo/snrf` when that mode is active;
- jackknife `labels` and accepted count `ng`.

The flow is:

1. Load and broadcast the catalog list.
2. Allocate `nmax_per_core` aligned entries on each rank and read assigned
   catalogs.
3. Group measurements by external RA/Dec before scientific cuts; uniformly
   retain at most `MAX_DUP=5` using reservoir sampling.
4. Apply geometry, SNR, magnitude, PSF, source, redshift, and FD cuts.
5. Fit and apply either one global star bar or per-exposure star bars.
6. In jackknife modes, assign spherical k-means regions.
7. Recover `g1` and `g2` in each FD bin and write the combined table on rank 0.

The chip mask uses the runtime `chipnx/chipny` and a symmetric
`chip_mask_edge=50`, not fixed DES maxima. `bad_ccds={-1}` is only storage;
`n_bad_ccds=0` means the current default excludes no CCDs.

`delta_chi2` and `orth_ext` are copied into `FDData` for calibration work, but
the current `StarCutCalculator` does not cut on them. Point-source removal is
still the size-magnitude star-bar method.

## Estimator modes

`FD_STATIC_MODE` selects one compile-time estimator:

| Mode | Estimate | Uncertainty | Jackknife/k-means |
|:---|:---|:---|:---:|
| `PDF_SIGMA` (default) | PDF chi-square sign test + quadratic fit | fitted PDF curvature | no |
| `PDF_JACK` | PDF chi-square sign test | jackknife | yes |
| `SWSE_JACK` | ratio estimator | jackknife | yes |

In PDF modes, each of the `fd_num=21` field-distortion bins uses
`PDF_BINS=4` approximately equal-probability residual bins. Trial shear is
searched and the local chi-square curve is fitted quadratically; the minimum
gives the recovered shear and its curvature gives the analytic error in
`PDF_SIGMA` mode.

`FD_PER_EXPOSURE_STAR_BAR=false` (default) fits one global stellar locus.
Setting it true enables per-exposure star bars and their additional SNR,
clipping, active-window, and fallback logic.

## Important compile-time defaults

| Parameter | Value | Meaning |
|:---|:---:|:---|
| `nmax_per_core` | `20000000` | allocated capacity per MPI rank; exceeding it stops the reader |
| `fd_num` / `gf_lim` | `21` / `0.0015` | FD bins and symmetric accepted range |
| `PDF_BINS` / `NMAX` | `4` / `200` | inner bins and fine trial grid |
| `N_jack` | `50` | jackknife regions |
| `snrfcut` | `4.0` | minimum Fourier SNR |
| `starcut` | `20.0` | minimum `star` field accepted by the reader |
| `chi2_thresh` | `0.01` | global-star-bar exposure-chi-square maximum |
| `chip_mask_edge` | `50` | pixels removed on every chip edge |
| `bad_ccds` / `n_bad_ccds` | `{-1}` / `0` | storage and active exclusion count |

Other active cuts are defined beside these in `FDConfig.hpp`; consult the
reader before changing their inequality direction. For example, the current
source flag is accepted only when it is greater than `flagcut`.

## Output and path resolution

Rank 0 writes `FD_test_comb.dat` with one header and 21 data rows:

```text
Selected_NUM1  g1(FD)  g1(GAL)  sigma1  Selected_NUM2  g2(FD)  g2(GAL)  sigma2
```

The `[process]` runtime fields are:

| Field | Fallback | Meaning |
|:---|:---|:---|
| `fd_expo_list` | empty | explicit input list; otherwise use the rearranged list |
| `fd_output_directory` | `fdout` | output directory or name |
| `fd_output_base_directory` | empty | base; empty means dataset root |

See [rearr/FD parameters](cpp-03c-rearr-fd-parameters.md) for the complete map.
The scientific PDF/equal-probability method is continuous with the historical
Fortran measurement program, but this implementation is an integrated MPI C++
phase with runtime catalog layout and compile-time estimator switches.
