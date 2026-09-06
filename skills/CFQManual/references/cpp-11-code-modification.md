# Source-aware code modification guide

Use this reference for developer changes. The live checkout is authoritative:
find the exact symbol in the selected variant, inspect declaration,
implementation, call sites, schema effects, and tests before editing.

## File-to-feature map

| Change | Primary locations |
|:---|:---|
| Runtime config, INI/CLI, phase dispatch | `include/RuntimeConfig.hpp`, `src/RuntimeConfig.cpp`, `main.cpp`, `config/ProcessConfig.hpp` |
| Gaia tile producer | `config/AstroCatConfig.hpp`, `src/process_astrocat/`, `include/process_astrocat/` |
| External-catalog producer/projection | `config/ExtCatConfig.hpp`, `src/process_extcat/` |
| Shared catalog schema and offsets | `include/CatalogLayout.hpp`, `src/CatalogLayout.cpp` |
| Initializer/archive/manifest schema | `config/InitConfig.hpp`, `src/process_init/` |
| Main phase/stage scheduling | `src/process_main/process_main.cpp`, `config/LensingConfig.hpp` |
| Stage 1 preprocessing/background | `src/process_main/PreProcess.cpp`, corresponding header |
| Stage 2 astrometry/distortion | `src/process_main/Astrometry.cpp`, corresponding header |
| Stage 3 detection/deblend/noise | `src/process_main/SourceExtractor.cpp`, corresponding header |
| Stage 4 star FFT | `src/process_main/FourierTransformSt1.cpp`, corresponding header |
| Stage 5 PSF | `src/process_main/PSFModel.cpp`; Standard PCA also `PSFRecons.cpp` |
| Stage 6 galaxy FFT | `src/process_main/FourierTransformSt2.cpp`, corresponding header |
| Stage 7 estimator/sizes/classification | `ShearMeasurement.cpp`, `CurvatureSizeMeasurement.cpp`, `PointSourceStatistics.cpp` |
| Stage 8 exposure state/diagnostics | `ExposureInfo.cpp`, corresponding header |
| Stage 9 combine/calibration | `CatalogCombiner.cpp`, corresponding header |
| Rearrangement | `config/ProcessRearrConfig.hpp`, `src/process_rearr/` |
| FD selection/statistics | `config/FDConfig.hpp`, `src/process_fd/` |
| MPI failure/scheduling | `MPIFailure`, `MPIScheduler`, `MPIUtils` sources and headers |
| Build inputs/libraries | selected variant's `Makefile` |
| Container/HPC | `cpp_docker/`, especially `cpp_docker/runner/` |

## Required workflow

1. Resolve Standard, Lite, or both. Lite has physically removed Standard
   branches; the same symbol set cannot be assumed.
2. Load the narrow phase/stage reference and search the current tree for the
   symbol or error text.
3. Trace declarations, implementation, callers, runtime/default ownership,
   output consumers, and focused regression coverage.
4. Classify the change as runtime config, compiled default, local literal,
   algorithm, schema, failure policy, or deployment.
5. Make the smallest coherent patch, including both variants only when the
   behavior is genuinely shared.
6. Rebuild every affected variant and validate the exercised path.
7. Update this skill's smallest affected reference and routing when behavior
   or contracts changed.
8. Report exact old/new behavior, rebuild needs, tests run, and intentional
   Standard/Lite divergence.

## Runtime behavior

The current model is one `RuntimeConfig`, resolved before phase dispatch:

```text
compiled defaults < --config INI < CLI
```

It becomes immutable in `RuntimeConfigStore`. When adding a run-selectable
behavior:

- add the field to the correct runtime substructure;
- seed it in `makeDefaultRuntimeConfig()`;
- parse its INI key transactionally in the correct section;
- add CLI parsing only if a CLI form is intended;
- validate cross-field and Standard/Lite constraints before MPI work;
- consume the frozen value instead of adding a second mutable global;
- update `--help`, `pipeline.example.ini`, tests, and runtime documentation.

CLI accepts the supported `--name value` and `--name=value` forms. Do not
revive the removed `RuntimeOptions` type or compiled-only path assumptions.

## High-coupling changes

### Catalog schema

Prefer runtime explicit projection for dataset-specific external schemas. For
a canonical layout change, inspect together:

- extcat defaults/projection and `ExternalCatalogReader`;
- `CatalogLayout` construction and its regression tests;
- Stage-7/Stage-9 producer widths and headers;
- rearr exact-width parsing and sky columns;
- FD magnitude selection and source-field accesses.

The current complete external row is:

```text
[external_width] + [EXPO_NUM] + [CCD_NUM] + [29 payload]
```

Default width is 49, but explicit projection makes it
`external_width + 31`. Standard `ext_cat=0` rearr rows are 31 fields. Never
derive downstream offsets from a hard-coded 48/49-column assumption when a
`CatalogLayout` is available.

### FITS chip identity and manifests

Initializer science/DQ filenames, lists, resume validation, and downstream PSF
tables use the positive unique FITS `CCDNUM`, not HDU occurrence or list
position. A change here must preserve schema-3 manifest planning and the
resume check that the uncompressed primary image is 2D and its header CCDNUM
matches the planned filename/ID.

### Numerical stages

`process_stage` is a product of unique prime factors, not a bit mask. Adding a
stage requires a new prime, dependency validation, scheduling/barriers,
failure behavior, product-range checks, and producer/consumer definitions.
Prefer extending an existing stage unless a new pipeline boundary is needed.

Not every scientific knob is in config. For example, locate an
implementation-local literal before promoting it; do not document a fictional
config symbol. Preserve adjacent file contracts or update both producer and
consumer transactionally.

### Required-input failures

Main-stage required inputs are coordinated through `MPIFailure::abortWorld`.
Do not replace a collective fatal condition with a local return that lets
other ranks enter incompatible collectives. Conversely, documented tolerant
cases—such as a header-only Stage-7 catalog in Stage-9 preflight—must remain
distinguishable from malformed/unreadable inputs.

## Standard and Lite

Lite keeps only Gaia one-degree astrometry, no flat, per-chip DQ, external
source catalogs, frame-star/local-polynomial PSF, deblending on, and no PCA.
Its ordinary fallbacks live in `Initialize.hpp`, and its `[lensing]` runtime
surface is smaller. A feature using a deleted branch belongs naturally in
Standard unless the complete implementation and dependencies are deliberately
ported.

Shared source edits should be applied and tested in both variants; do not copy
entire config headers between them. In particular, producer outputs and main
consumer fields are not uniformly coupled across variants.

## Build and validation

The Makefiles enumerate production `SRCS` explicitly and expose only `all` and
`clean`. Add new `.cpp` files to the correct list. Regression sources under
`tests/` are compiled explicitly with their required production sources and
libraries; there are no `make test-*` targets.

Proportional validation normally includes:

1. build the affected variant(s), clean first only when dependency state
   warrants it;
2. run `./Fourier_Quad_Pipe --help`;
3. compile/run focused regressions for config, catalog layout, CCDNUM, required
   inputs, or the modified numerical module;
4. run a representative MPI phase/smoke path when collective control flow or
   I/O changed;
5. run container/runner shell and image checks when deployment changed.

For diagnosis, separate host binds from container paths, runtime values from
compiled defaults, physical `CCDNUM` from vector indices, and tolerant skips
from collective fatal errors.
