# Rearrangement & FD Parameters

## Runtime catalog layout

`PipelineCatalog::CatalogLayout` resolves widths and named offsets at startup.
For external catalogs:

`all_columns = external_columns + EXPO_NUM + ccD_NUM + expo_cat_ncols`

Since `expo_cat_ncols=29`, this is `external_columns + 31`. With the
default 18-field prefix:

| Field group | Zero-based position / width |
|---|---|
| external fields | 0..17 |
| `EXPO_NUM` | 18 |
| `ccD_NUM` | 19 |
| Stage-7 base | 20 |
| `gal_size_T`, `psf_size_T` | 44, 45 |
| `delta_chi2`, `orth_ext` | 46, 47 |
| exposure `Chi2` | 48 |
| total | 49 |

When Standard uses `ext_cat=0`, rearrangement resolves the fixed 31-field
`EXPO_NUM + ccD_NUM + 29 payload` schema. Do not use historical 48/30-field
rows or derive offsets from `EXTCAT_TOTAL_COLUMNS` when explicit projection is
active.

## `ProcessRearrConfig`

These values are build-time constants:

| Symbol | Current value | Meaning |
|---|---:|---|
| `SKY_GRID_DEGREES` | 0.1 | Full-sky counting-grid width. |
| `RA_BIN_COUNT` | 3600 | RA grid bins. |
| `DEC_BIN_COUNT` | 1800 | Dec grid bins. |
| `SKY_TILE_COUNT` | 6,480,000 | Derived grid size. |
| `TARGET_SUBCAT_ROWS` | 500000 | Target rows per weighted k-d partition. |
| `SUBCAT_PREFIX` | `subcat_` | Output prefix. |
| `SUBCAT_EXTENSION` | `.cat` | Output suffix. |
| `SUBCAT_ID_WIDTH` | 6 | Minimum zero-padded ID width. |
| `SUMMARY_FILENAME` | `catalog_summary.txt` | Summary filename. |
| `OUTPUT_PRECISION` | 10 | Catalog significant digits. |
| `SUMMARY_PRECISION` | 4 | Summary decimal places. |
| `SKIP_MISSING_CATALOGS` | true | Count/report absent input catalogs. |
| `SKIP_MALFORMED_ROWS` | true | Count/report rows not matching the exact finite numeric schema. |

The four fixed names are physically owned by `config/pathconfig.hpp`; the
remaining values are in `config/ProcessRearrConfig.hpp`.
Output base/directory/list settings are RuntimeConfig fields in `[process]`.

## `FDConfig`

All values below are build-time controls shared by Standard and Lite.

### Estimator modes

| Symbol | Current value | Meaning |
|---|---|---|
| `FD_STATIC_MODE` | `PDF_SIGMA` | Also supports `PDF_JACK` and `SWSE_JACK`. |
| `FD_PER_EXPOSURE_STAR_BAR` | false | false global N-to-1; true per-exposure N-to-N. |
| `FD_USE_PDF_STATIS` | derived true | PDF sign-test path. |
| `FD_USE_JACKKNIFE` | derived false | Jackknife uncertainty path. |
| `FD_USE_SWSE_DATA` | derived false | SWSE data path. |

### Capacity, bins, and sampling

| Symbol | Value |
|---|---:|
| `nmax_per_core` | 20000000 reserved sources per MPI rank |
| `fd_num` | 21 |
| `PDF_BINS` | 4 |
| `gf_lim` | 0.0015 |
| `NMAX` | 200 |
| `MAX_DUP` | 5 |
| `N_jack` | 50 |
| `nmax_total` | 1000000 |
| `Km_iter` | 100 |

### Source cuts

| Symbol | Value | Rule/purpose |
|---|---:|---|
| `snrfcut` | 4.0 | Minimum Fourier SNR. |
| `snrlow`, `snrhigh` | 0.0, 0.0 | Optional source-SNR interval; zero disables each bound. |
| `starcut` | 20.0 | Minimum available-star count in the current reader. |
| `chi2_thresh` | 0.01 | Maximum exposure Chi2 in global-star-bar mode. |
| `flagcut` | 0.0 | Reader accepts rows with flag above this current threshold. |
| `imaxcut`, `jmaxcut` | 64.0, 64.0 | Upper peak-coordinate cuts. |
| `zplow`, `zphigh` | 0.0, 3.0 | Strict photo-z interval. |
| `r_half_thresh` | 0.0 | Optional half-light-size/PSF cut; zero disables. |
| `psf_chi2_mltp` | 3.0 | Maximum normalized local PSF chi-square. |
| `gf_lim` | 0.0015 | Absolute field-distortion bound. |

There are no current hard-coded DES `flags_ft/flags_fg/flags_gold/ext_mash`
column cuts. Named external fields come from CatalogLayout.

### Stellar-locus controls

| Symbol group | Current values |
|---|---|
| global multipliers | `star_bar_mltp=3.0`, `psf_chi2_mltp=3.0` |
| histogram bins | `n_size_bins=100`, `n_mag_bins=20` |
| ranges | size [-2,2], magnitude [10,30] |
| peak quality | `min_bin_count=100`, `peak_match_tol=0.05`, `min_concentration=0.6` |
| physical star size | [-0.5,0.2] |
| per-exposure SNR | `stage1_snr=40`, `stage2_snr=0` |
| initial windows | active 0.1, fallback 0.15 |
| initial/fallback size | `default_s_init=0.5`, `fallback_scut_default=0.6` |
| clipping | `clip_nsigma=3`, `min_clip_limit=0.015`, `default_s_std=0.05` |

Per-exposure arrays are sized from the MPI-global maximum valid serialized
`EXPO_NUM`; there is no configured exposure cap.

### Detector rules

`bad_ccds={-1}` is a sentinel backing array while `n_bad_ccds=0`, so no CCD
is excluded by default. `chip_mask_edge=50` creates inclusive runtime bounds
`[edge, chipnx-edge]` and `[edge, chipny-edge]`. Geometry comes from
RuntimeConfig rather than fixed `npx/npy`.

### Magnitude and morphology fields

FD selects the first available external magnitude in `i → z → r → g → y`
order. At least one band must survive the runtime schema. It stores
`delta_chi2` and `orth_ext` for offline calibration but applies no fixed cut
to them. Curvature sizes remain serialized but are not copied into dedicated
FDData arrays.
