# process_main Detailed Stage Reference

## Stage 5: PSF Modeling

| | |
|---|---|
| Prime | 11 |
| Entry | `PSFModel::procPSF(int iexpo)` |
| Files | `PSFModel.cpp/.hpp`, `PSFStarSelection.cpp/.hpp`, `PSFCandidateQuality.hpp`, `PSFModelState.hpp`; Standard `PSFRecons.cpp/.hpp` |
| Runtime | Standard `psf_type`, `psf_ms`, geometry |
| Build time | selection/grouping/PRESS thresholds and polynomial/PCA sizes |

## Local model path

Both variants retain the local polynomial path:

1. Load every chip's complete Stage-4 candidate metadata and power cube.
2. Apply candidate quality and exposure-locus gates.
3. Build the current pair/group selection state.
4. Fit a local spatial polynomial model per valid chip.
5. Publish physical-CCD-keyed star/exposure tables and local PSF products.
6. Optionally perform exposure-wide PRESS cleanup and transactional refits.

Candidate and exposure state is runtime-sized. `nstar_max=1000` is an initial
vector reservation, not a per-chip cap. The complete chip-local pair matrix is
allocated from the actual candidate count rather than one fixed
`NMAX_CHIP × nstar_max²` exposure buffer.

For Standard grouping types 2/3/4, the exposure gate is 60 candidates. Every
same-chip unordered pair in the FWHM locus contributes to true per-candidate
minimum chi. The exposure threshold sample uses pairs touching deterministic
top-size reference stars (top third, at most five per chip, no backfill).
`PsfGroupingType=2` selects threshold-graph grouping, 3 mutual KNN, and 4 the
adaptive pair/fraction path; the current default is 4 and `psf_knn_k=20`
applies only to Type 3.

`PsfGroupingType=1` is a separate historical F77 compatibility route. It drops
numerically unsafe candidates individually, requires at least
`2*nstar_min` safe exposure candidates (192 with the current `nstar_min=96`),
computes the historical exposure size and pair-chi threshold statistics, and
keeps only the largest qualifying connected component on each chip. It then
builds the mandatory all-selected-star fit cache but skips PRESS rejection.
Lite has no grouping selector and retains its fixed adaptive route.

PRESS records raw leave-one-out RMS, leverage, and standardized
`raw * sqrt(1-leverage)`. Outlier removal is exposure-level and
transactional: at most five removals, at least
`nstar_min_local=16` retained stars, and no persistent flag/stamp mutation
until a temporary refit succeeds. A failed refit restores the initial model.
Diagnostics remain available when rejection is disabled. Current removal
defaults are Standard false and Lite true; Standard Type 1 bypasses rejection
regardless of that switch.

For the local-polynomial writer, `*_star_comp_expo.dat` compares each fitted
star with the ordinary PSF model fitted using all retained stars. Analytic
leave-one-out calculations remain internal to PRESS selection and no longer
define the serialized model-shape columns. Lite uses the same full-fit contract.

## Standard-only branches

- `psf_type=2`: hybrid polynomial plus very-local interpolation.
- `psf_ms=1`: after local fitting, `PSFRecons::chipPSFRecons` loads PCA
  components, fits coefficient surfaces, and reconstructs residuals.
- PCA products and exposure tables are keyed and resolved by physical CCDNUM;
  sparse or shuffled chip IDs must not be translated through list position.

Lite retains only local polynomial `psf_type=1` and no PCA/multi-scale path.

## Required products and validation

Required candidate catalogs, power cubes, model files, and shape contracts use
the fatal MPI path. Explicit invalid norms are skipped.

Focused validation sources include `PSFCandidateQualityTest.cpp`,
`PSFModelStateTest.cpp`, `PSFStarSelectionTest.cpp`,
`PSFExposureTableCCDNUMTest.cpp`, and Standard PSFRecons tests. Compile and
run the relevant test explicitly; the Makefiles expose no test target.
