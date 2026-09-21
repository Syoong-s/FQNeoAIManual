# process_main Scientific & Numerical Parameters

## Runtime lensing configuration

Runtime values are copied from compiled defaults, overridden by
`[lensing]`, validated, and frozen before any phase executes.

| INI key | Standard default | Lite default / availability | Meaning |
|---|---:|---|---|
| `process_stage` | 223092870 | same | Prime-product stage selector. |
| `astrometry_trivial` | 0 | removed; Gaia only | Standard: 0 Gaia, 1 identity. |
| `astrometry_cat_type` | 1 | removed; one-degree layout fixed | Standard: 1 legacy large tiles, 2 one-degree tiles. |
| `include_flat` | 0 | removed; no flat | Standard optional super-flat. |
| `include_mask` | 2 | removed; per-chip DQ fixed | Standard mask mode 0/1/2/3. |
| `astrometry_cat` | compiled path | `Initialize::ASTROMETRY_CAT` | Main Gaia catalog directory. |
| `source_cat` | not a separate field; extcat output is used | `Initialize::SOURCE_CAT_DEFAULT` | Lite main external-catalog directory. |
| `flat_path` | compiled path | removed | Standard flat root. |
| `psf_path` | `hahahaha` | removed | Standard external-PSF root. |
| `ext_cat` | 1 | removed; external fixed | Standard source mode. |
| `ext_psf` | 0 | removed; frame stars fixed | Standard PSF input mode. |
| `ccd_split` | 2 | `Initialize::CCD_split` | 1 whole chip, 2 amplifier halves. |
| `deblending` | 1 | removed; enabled | Standard deblend switch. |
| `psf_type` | 1 | removed; local polynomial | Standard: 1 local, 2 hybrid. |
| `psf_ms` | 0 | removed; no PCA | Standard multi-scale/PCA switch. |
| `gal_smooth` | 0 | 0 | Galaxy power smoothing mode/radius. |
| `star_smooth` | 2 | 2 | Star power smoothing mode/radius. |
| `pixel_size` | 0.2628 | same | Arcsec per pixel. |
| `nmax_chip` | 62 | `Initialize::N_CCD` | Effective CCD count/fallback. |
| `chipnx` | 2046 | same | Effective physical CCD width. |
| `chipny` | 4094 | same | Effective physical CCD height. |

These fields are INI-selectable but do not have individual CLI spellings.
Use CLI for workflow/catalog/initializer overrides and INI for lensing.

Standard compiled path defaults live in `config/pathconfig.hpp`. Lite's
ordinary defaults live in `Initialize.hpp`; its producer outputs default
empty and are intentionally independent from main catalog inputs.

## Fixed geometry, capacity, and detection settings

Unless represented in the table above, these values are build-time constants in
`config/LensingConfig.hpp`.

| Symbol | Current value | Contract |
|---|---:|---|
| `saturation_thresh` | 25000.0 | Saturated-pixel threshold. |
| `include_BGsub` | 1 (Standard) | Subtract fitted science background. |
| `PreprocsType` | 2 (Standard) | 1 = historical F77 background/sigma estimators; 2 = current validated C++ estimators. Lite keeps a fixed preprocessing path and has no selector. |
| `nct`, `ncx` | 12, 3 | Background polynomial rectangle layout. |
| `ns` | 64 | Stamp/Fourier side. |
| `chip_margin` | 8 | Expanded extraction margin. |
| `nl_2`, `nl` | 40, 80 | Derived expanded half/full sizes. |
| `flag_thresh` | 3 | Accepted extraction flag threshold. |
| `dz_thresh` | 0.1 | Catalog matching redshift tolerance. |
| `n_user_max` | 200 | Bright detections used by astrometric pattern matching; a scientific selection limit. |
| `ngal_max` | 2000 | Initial galaxy-vector reservation, not a hard cap. |
| `nstar_max` | 1000 | Initial star-vector reservation, not a hard cap. |
| `src_npara` | 12 | Shared pre-shear source row width. |
| `npd` | 33 | PU astrometric coefficients. |
| `source_thresh`, `core_thresh` | 2.0, 4.0 | Source/core SNR thresholds. |
| `area_max`, `area_thresh` | 4096, 6 | Derived maximum and minimum connected area. |
| `SNR_PSF` | 100.0 | PSF-star SNR threshold. |

There are no current `npx`, `npy`, `NMAX_EXPO`, or fixed catalog-storage
limits. Science image axes are read from FITS. Exposure and source/star storage
is runtime-sized.

## Stage-1 background and sigma controls

In Standard, `PreprocsType=2` selects the validated C++ estimators described
below and is the current default. `PreprocsType=1` dispatches background and
sigma estimation through `PreProcessLegacy`; the historical absolute-coordinate
background coefficients are converted into the current normalized downstream
basis, while RuntimeConfig geometry/mask handling and output contracts stay
unchanged. Lite exposes no `PreprocsType` selector.

The balanced background fit uses `blocksize=200`, rough grid
`32 × 32`, minimum block/clip samples `1000/200`, valid fraction
`0.25`, clipping `4.0/2.5`, plane-fit clipping `3.0`, four iterations,
and minimum-fit factor 3.

The mode-bar sigma estimator uses the current `sig_*` constants:

| Group | Current values |
|---|---|
| blocks | `sig_blocksize=200`, `sig_max_blocks=2048`, `sig_min_blocks=4` |
| samples | `sig_min_block_pixels=1000`, `sig_min_block_triples=1000`, `sig_min_fit_triples=1000`, `sig_min_fit_frac=0.20` |
| mode | `sig_hist_nbin=256`, `sig_hist_range=6.0`, `sig_min_mode_count=500`, `sig_min_lower_count=1000`, `sig_lower_quantile=0.3173105` |
| fit guards | `sig_clip_k=3.0`, `sig_clip_niter=2`, `sig_plane_min=1e-8`, `sig_max_plane_ratio=4.0`, `sig_pivot_min=1e-8` |
| calibration | `sig_median_ratio=1.2678405`, active `sig_scale=sig_scale_s2=1.027786` |

Treat this group as calibration-sensitive; do not change one derived value in
isolation.

## Stage-3 noise product

`NstampType` selects the product:

- Standard: 1 deterministic historical F77 outer-ring blank stamp; 2 the
  current QC/random physical blank stamp (default); 3 local masked-covariance
  power.
- Lite: fixed QC/random physical blank-stamp path; the compatibility selector
  and covariance branch are absent.

The QC/random blank-stamp quality gates used by Standard Type 2 and Lite are:

`noise_sigma_ratio=[0.80,1.25]`,
`noise_mad_ratio=[0.70,1.30]`,
`noise_tail_sigma=2.5`,
`noise_max_tail_fraction=0.05`, and
`noise_max_mask_fraction=0.02`.

Standard Type-3 covariance defaults are outer/inner sides 192/96, padded FFT factor
2.0 (derived side 384), max lag 63, at least 4096 valid pixels, pair fraction
0.50, sigma ratio [0.80,1.25], maximum negative-power fraction 0.25, and
imaginary residual tolerance `1e-10`.

## Stage-5 PSF selection and fitting

Shared base settings are `npo=64`, `nstar_min=96`, `npl=10`,
`nstar_min_local=16`, and a 60-candidate exposure gate. Candidate vectors are
dynamic; `nstar_max=1000` is only an initial reservation.

Current shared robust controls include a three-pass 3-sigma pilot clip,
zero-MAD quantile 0.05, histogram range 5 sigma, locus window 4 sigma,
at least 30 locus samples, top-third min-chi references capped at 5 per chip,
4-sigma min-chi rejection, 2-pixel Gaia match radius, at least 5 Gaia locus
matches, pair-chi peak fraction `exp(-1)`, bad-pair peak fraction 0.10, and
adaptive-path elbow height fraction 0.10.

Standard additionally exposes:

| Symbol | Value |
|---|---:|
| `PsfGroupingType` | 4 (1 historical F77 selection, 2 threshold graph, 3 mutual KNN, 4 adaptive pair fractions) |
| `psf_knn_k` | 20 |
| `psf_group_merge_ratio` | 0.30 |
| `psf_group_merge_min_gaia` | 1 |
| `psf_press_rejection_enabled` | false |

Type 1 is an independent F77 compatibility path: numerically unsafe candidates
are excluded individually, the historical size/chi/largest-group policy is
applied to the compact safe population, an all-selected-star fit cache is still
built, and PRESS rejection is skipped. Type 4 preserves the pre-migration
adaptive default. Lite's sole retained grouping path is adaptive and omits the
selector.

Outside the Standard Type-1 compatibility path, Lite sets
`psf_press_rejection_enabled=true` while Standard defaults it to false. Both use
`psf_press_sigma_cut=4.0`, at most 5 removals, and
`psf_loo_min_denom=1e-6`. PRESS diagnostics are computed even when Standard's
removal switch is false.

For local PSF output in both variants, `*_star_comp_expo.dat` serializes the
ordinary model fitted with all retained stars and evaluated at each fitted
star. Analytic leave-one-out models remain internal to PRESS selection.

Standard-only PSF/PCA settings are `step_psf=100`, `n_neighbor=5`,
`rescale_size=1.2`, `procs_pn=40`, `work_pn=10`, `nblocks=2`,
`n_pcs=100`, `npp6th=28`, and
`pca_negative_eigenvalue_threshold=-1e-5`.

## Stage-7 morphology and layout

| Symbol | Value | Meaning |
|---|---:|---|
| `size_fit_rmax` | 4 | Low-frequency curvature-fit radius. |
| `point_stat_beta` | 0.10 | Fixed extended-template shape. |
| `point_stat_k_frac` | 0.90 | Fraction of reliable PSF radius. |
| `point_stat_eps` | 1e-20 | Numerical floor. |
| `point_stat_min_corr` | 1e-6 | Minimum normalized correlation. |
| `shear_cat_ncols` | 28 | Stage-7 row width. |
| `expo_cat_ncols` | 29 | Stage-7 row plus exposure `Chi2`. |
| `ichi2` | 28 | Zero-based Chi2 slot in the 29-field payload. |

Stage-7 zero-based indices are:
`iid=0, ipixx=1, ipixy=2, isig=3, istar/ipeak=4, i_imax=5,
i_jmax=6, ih_flux=7, ih_area=8, iflag=9, iPSF=10, iSNR_F=11,
ira=12, idec=13, igf1=14, igf2=15, ig1=16, ig2=17, ide=18,
ih1=19, ih2=20, icos2=21, isin2=22, iparity=23, igalsizeT=24,
ipsfsizeT=25, idelta_chi2=26, iorth_ext=27`.

The current calibration constants are `g1_c=0.0`, `g2_c=0.0`, and
`chi2_thresh=0.1`. The external-catalog Stage-9 branch also initializes its
local corrections to zero; changing these constants alone does not activate a
nonzero correction in that branch.

## Implementation-local knob

`ShearMeasurement::getShear` defines `PSFr_ratio=0.75f` locally. It is not
a RuntimeConfig or LensingConfig setting; change the implementation and rebuild
if this window ratio must change.
