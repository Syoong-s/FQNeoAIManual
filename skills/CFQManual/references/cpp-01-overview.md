# C++ Pipeline: Architecture & Execution Model

## Overview

Both `cpp_Standard` and `cpp_Lite` build the MPI executable
`Fourier_Quad_Pipe`. Standard retains optional scientific branches. Lite fixes
one production path and removes the unused alternatives; ordinary Lite defaults
are centralized in `Initialize.hpp`.

The live driver owns MPI initialization, configuration, schema resolution, and
six-phase dispatch. Phase implementations do not initialize or finalize MPI.

## Six-phase architecture

The fixed order is:

`process_astrocat → process_extcat → process_init → process_main → process_rearr → process_fd`

| Phase | Scope | Purpose |
|---|---|---|
| `process_astrocat` | once per invocation | Repartition/deduplicate raw two-column Gaia files into one-degree tiles. |
| `process_extcat` | once per invocation | Parse/project raw source catalogs and publish one-degree tiles. |
| `process_init` | per dataset | Discover `.fits.fz` archives, extract physical-CCD Science/DQ images, and publish lists. |
| `process_main` | per dataset | Run the nine numerical stages. |
| `process_rearr` | per dataset | Spatially repartition complete `*_all.cat` rows. |
| `process_fd` | per dataset | Recover shear in field-distortion bins. |

The two producer phases have independent outputs. In particular,
`[astrocat].output_directory` is not propagated to
`[lensing].astrometry_cat`. Standard's compiled astrocat output happens to
seed from the compiled astrometry path, but the RuntimeConfig fields are
independent after startup. Standard uses extcat output as its effective source
catalog; Lite keeps `[extcat].output_directory` and
`[lensing].source_cat` independent.

Datasets execute sequentially. If initialization succeeds, its generated
absolute exposure list is used by later phases. The first collective failure
stops the remaining work.

## Source layout

Each variant contains:

```text
main.cpp                         MPI/config/schema/phase driver
pipeline.example.ini             complete runtime template
config/
  ProcessConfig.hpp              phase defaults
  AstroCatConfig.hpp             Gaia producer defaults
  ExtCatConfig.hpp               external-catalog parser/schema defaults
  InitConfig.hpp                 initializer defaults and FITS conventions
  LensingConfig.hpp              runtime seeds + fixed numerical settings
  ProcessRearrConfig.hpp         fixed rearrangement settings
  FDConfig.hpp                   fixed FD settings
  pathconfig.hpp                 compiled paths and fixed output names
include/RuntimeConfig.hpp
src/RuntimeConfig.cpp            INI/CLI parser, validation, immutable store
include/CatalogLayout.hpp
src/CatalogLayout.cpp            runtime catalog widths and offsets
include/general/, src/general/   lists, paths, MPI, scheduling, layout, numerics
include/process_*/, src/process_* phase implementations
tests/                           focused standalone regressions
Makefile                         explicit C++17/MPI source list; all/clean only
```

Lite additionally has `Initialize.hpp`, which owns its ordinary instrument,
workflow, dataset, path, catalog-schema, archive, and FITS defaults. Its
`config/*.hpp` files retain namespace compatibility and refer back to that
header where appropriate.

## Startup configuration

Runtime precedence is:

`compiled defaults < --config INI < CLI`

Rank zero reads the INI text, broadcasts it, and every rank applies and validates
the same transaction. The finalized `RuntimeConfig` becomes immutable through
`RuntimeConfigStore` before any phase runs. Unknown INI sections/keys,
malformed values, illegal Lite-only choices, and inconsistent stage/schema
choices fail startup.

The five INI sections are `[process]`, `[astrocat]`, `[extcat]`,
`[init]`, and `[lensing]`. CLI covers workflow/catalog/initializer controls;
Standard lensing branch, path, and geometry controls are INI fields. Constants
without RuntimeConfig fields remain build-time controls.

## MPI execution model

`MPIScheduler::distribute` dynamically assigns exposure/file tasks. Stages
separate dynamically scheduled work with barriers; schema validation and
Stage-8 aggregation use collectives. A required product failure inside a
numerical stage uses `MPIFailure::abortWorld` so peer ranks cannot remain
blocked.

Within one exposure, chip-local work is normally iterated sequentially by
physical chip records. Parallelism is primarily across exposures or producer
tasks, not one MPI rank per CCD.

## Data and identity flow

```text
raw Gaia files ── process_astrocat ──> one-degree astra_* tiles
raw source cats ─ process_extcat ────> one-degree extern_* tiles

Science/DQ .fits.fz
  └─ process_init (manifest schema 3; positive unique FITS CCDNUM)
       ├─ <dataset>/science/<exposure>/<exposure>_<CCDNUM>.fits
       ├─ <dataset>/dqmask/<mapped exposure>/<mapped>_<CCDNUM>.fits
       ├─ per-exposure chip lists
       └─ expo_<dataset>.list
            └─ process_main stages 1..9
                 └─ result/<exposure>_all.cat
                      └─ process_rearr → subcat_*.cat
                           └─ process_fd → FD_test_comb.dat
```

Science and DQ filenames use physical `CCDNUM`, not HDU occurrence or
exposure-list position. Non-image/non-2D HDUs and 2D images without `CCDNUM`
are ignored. A present but malformed or non-positive `CCDNUM`, or a duplicate
physical ID, fails planning for that archive. Resume mode validates the
existing primary image and its CCDNUM before reuse.

Stage 7 writes 28 fields. Stage 9 adds exposure `Chi2`, so the process-main
payload has 29 fields. The canonical complete external-catalog row is:

`external prefix + EXPO_NUM + ccD_NUM + 29-field payload`

With the default 18-field prefix this is 49 fields. Explicit projection changes
the prefix width; `CatalogLayout` resolves all downstream indices. Older
sequential-chip and 48-column products must be regenerated.

Header-only catalogs are the valid representation of zero accepted rows.
Missing/unreadable required `process_main` inputs are fatal; rearrangement and
FD use their own documented skip behavior. A deliberately invalid Stage-1 norm
sentinel causes dependent chip work to be skipped instead of fabricating
products.

## Stage scheduling

| Stage | Prime | Module |
|---:|---:|---|
| 1 | 2 | `PreProcess` |
| 2 | 3 | `Astrometry` |
| 3 | 5 | `SourceExtractor` |
| 4 | 7 | `FourierTransformSt1` |
| 5 | 11 | `PSFModel` / Standard `PSFRecons` |
| 6 | 13 | `FourierTransformSt2` |
| 7 | 17 | `ShearMeasurement` |
| 8 | 19 | `ExposureInfo` |
| 9 | 23 | `CatalogCombiner` |

A stage runs when `process_stage` is divisible by its prime. The full product
is `223092870`; Stage 9 without Stage 8 is rejected.

## Configuration ownership rule

Do not classify settings solely by header location:

- RuntimeConfig fields can be set in INI; only options shown by `--help` also
  have CLI forms.
- Fixed constants in `LensingConfig.hpp`, `ProcessRearrConfig.hpp`, and
  `FDConfig.hpp` require rebuilding.
- `config/pathconfig.hpp` owns Standard compiled paths and fixed layout names.
- Lite's ordinary compiled defaults originate in `Initialize.hpp`.
- Some knobs are implementation-local, such as Stage-7
  `PSFr_ratio=0.75f`.

Always verify the live symbol, selected variant, consumers, and focused tests
before changing behavior.
