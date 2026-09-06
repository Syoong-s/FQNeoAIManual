# process_main: Nine-stage Numerical Pipeline

## Entry and configuration

The current entry points are:

```cpp
int process_main(const std::string& exposure_list);
int process_main(const std::string& exposure_list,
                 const RuntimeConfig& runtime_config);
int process_main(const std::string& exposure_list,
                 const RuntimeConfig& runtime_config,
                 const PipelineCatalog::CatalogLayout* external_layout);
```

The one-argument form is compatibility-only. Normal driver execution freezes
RuntimeConfig, resolves the external CatalogLayout once when needed, and passes
it into `process_main`.

Rank zero loads the top-level exposure list, accepts quoted paths and a trailing
legacy chip count, and broadcasts the paths. Exposure state and Stage-8 storage
are runtime-sized; there is no `NMAX_EXPO`.

## Stage schedule

| Stage | Prime | Entry | Main output |
|---:|---:|---|---|
| 1 | 2 | `PreProcess::preProcess` | normalized/mask products |
| 2 | 3 | `Astrometry::procAstrometry` | keyed astrometry products |
| 3 | 5 | `SourceExtractor::procSource` | source/star catalogs and stamps |
| 4 | 7 | `FourierTransformSt1::procFourierTSt1` | star powers |
| 5 | 11 | `PSFModel::procPSF` | local PSF model; optional Standard PCA |
| 6 | 13 | `FourierTransformSt2::procFourierTSt2` | source powers |
| 7 | 17 | `ShearMeasurement::procShear` | 28-field shear rows |
| 8 | 19 | `ExposureInfo::procInfo` | `expo_info.dat` and per-exposure Chi2 |
| 9 | 23 | `CatalogCombiner::procComb` | complete `*_all.cat` |

A stage runs when runtime `[lensing].process_stage` is divisible by its prime.
The full product is 223092870. Stage 9 requires Stage 8 and is rejected at both
startup and process-main boundaries otherwise.

Exposure-local stages are dynamically scheduled, with barriers between stages.
Stage 5 performs Standard PCA reconstruction collectively when `psf_ms=1`;
Stage 8 all-reduces exactly `6 * exposure_count` floats.

## Runtime scientific state

Deep stages read the immutable `RuntimeConfigStore`. Runtime-selectable
Standard branches, paths, smoothing, stage set, pixel scale, chip count, and
geometry therefore must not be documented as compile-time-only. Fixed numerical
thresholds and dimensions remain in `LensingConfig.hpp`.

When `ext_cat=1`, `ExternalCatalogReader`, Stage 9, rearrangement, and FD all
consume the same startup-resolved CatalogLayout. Explicit projection changes
absolute offsets but not the fixed 29-field process-main payload.

## Physical CCD identity

Per-exposure chip lists point to files named `<exposure>_<CCDNUM>.fits`.
`UniversalUtils::getChipId` extracts the physical suffix. Persistent Stage
tables and chip-local paths use that identity, including direct Standard
`PSFRecons` lookup. Do not translate through list position or assume dense
CCD numbering.

## Failure and empty-output contract

`MPIFailure::abortWorld` is used for missing/unreadable/malformed required
stage products so worker failures cannot strand other ranks. A Stage-1 norm
that is explicitly marked invalid causes dependent chip work to skip. A missing
or malformed norm is fatal.

Catalog writers create a header before data. Header-only catalogs are valid
zero-row products and must not be treated as truncated merely because they have
no data lines. Paired Stage-7/external rows are counted and consumed in lockstep;
mismatched or malformed pairs are fatal.

## Support modules

| Module | Role |
|---|---|
| `ProcessMainState` | runtime-sized exposure paths |
| `RuntimeConfigStore` | immutable finalized configuration |
| `CatalogLayout` | external fields, identities, payload offsets, row widths |
| `MPIScheduler` | dynamic task distribution and barriers |
| `MPIUtils` | checked string/vector collectives |
| `MPIFailure` | world-aborting required-input failures |
| `ExposureList` | shared quoted path/list parsing |
| `OutputLayout` | physical-CCD product paths |
| `Universalblock` | norm lifecycle and common stage I/O |
| `FitsIO`, `OutputFile` | checked FITS/text output |
| `LinearSolve`, `UniversalUtils`, `NumericalRecipes` | numerical infrastructure |

## Intermediate tree

Fixed base/product names come from `config/pathconfig.hpp`. Key directories
below one dataset include `science/`, `dqmask/`, `result/`,
`astrometry/Head/`, `astrometry/dat_Astro/`, and `stamps/` products such
as `Norm`, `cat_Orig`, `dat_StarCanInfo`, `fits_StarCanP`,
`dat_SrcInfo`, `fits_SrcP`, `dat_PsfFit`, `fits_PsfLocal`,
`dat_Shear`, and `dat_ExpoInfo`.

Load only the detailed stage reference needed for algorithm-specific work.
