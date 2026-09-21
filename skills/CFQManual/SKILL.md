---
name: CFQManual
description: Background manual for the current six-phase Fourier Quad Pipeline Neo (C++) (cpp_Standard, cpp_Lite, cpp_docker). Use for architecture, INI/CLI/build-time configuration, parameter tuning, production or direct-HPC deployment, debugging, and source changes. Route to the smallest relevant reference set and verify live source symbols before edits.
---

# CFQManual — Fourier Quad Pipeline Neo (C++)

Use this skill to understand, configure, run, deploy, debug, or modify a
compatible C++ Fourier_Quad pipeline without loading the complete manual.

## Core operating rule

**Route first, read second.** Select the minimum reference set below, then
inspect the live checkout whenever it is available. The references describe the
current contract, but source, tests, variant INI templates, and `--help` remain
authoritative for a checkout that has moved ahead.

## Pipeline identity

Both variants build `Fourier_Quad_Pipe`. The driver coordinates six phases in
fixed order:

`process_astrocat → process_extcat → process_init → process_main → process_rearr → process_fd`

The two catalog-producing phases run once; the other enabled phases run once per
dataset. `process_main` contains nine prime-gated numerical stages.
`cpp_Standard` retains optional scientific branches. `cpp_Lite` fixes one
production path and physically removes alternate branches, including the
Standard-only Stage-1/3/5 compatibility selectors added in Pipeline v1.5.8;
its ordinary compiled defaults are centralized in `Initialize.hpp`.

## Task router

| Task | Minimum references |
|---|---|
| Architecture, data flow, MPI model | `cpp-01-overview.md` |
| Build, INI/CLI, phase combinations, local/MPI execution | `cpp-02-build-and-run.md` |
| Locate or tune a parameter | `cpp-03-parameters.md` → one detailed parameter file |
| Choose values from a desired outcome | `cpp-03d-tuning-guide.md` + one detailed parameter file |
| Raw Gaia repartition/deduplication | `cpp-04-process-astrocat.md` + `cpp-03a-runtime-parameters.md` |
| External source-catalog repartition/projection | `cpp-04-process-extcat.md` + `cpp-03a-runtime-parameters.md` |
| Archive initialization / exposure lists / CCDNUM | `cpp-05-process-init.md` + `cpp-03a-runtime-parameters.md` |
| `process_main` orchestration or stage dependency | `cpp-06-process-main.md` |
| One numerical stage | `cpp-06-process-main.md` + exactly one `cpp-06-stage-*.md` |
| Catalog rearrangement | `cpp-07-process-rearr.md` + `cpp-03c-rearr-fd-parameters.md` |
| FD shear test | `cpp-08-process-fd.md` + `cpp-03c-rearr-fd-parameters.md` |
| Standard/Lite choice or migration | `cpp-09-standard-vs-lite.md` |
| Choose Docker/Apptainer/HPC deployment style | `cpp-10-deployment.md` |
| Generate production Docker/HPC environment files | `cpp-10-runner-generation.md` + packaged template |
| Generate one lightweight runnable Slurm job | `cpp-10-direct-hpc.md` + direct-HPC template(s) |
| Modify/debug implementation | `cpp-11-code-modification.md` + affected phase/stage reference |

Load `cpp-01-overview.md` only when orientation is needed; do not make it a
mandatory dependency of an already-localized task.

## Configuration contract

For run-selectable values, precedence is:

`compiled defaults < --config INI < CLI`

`main.cpp` resolves one `RuntimeConfig` on every rank, validates it, and freezes
it in `RuntimeConfigStore` before phase dispatch. The INI sections are
`[process]`, `[astrocat]`, `[extcat]`, `[init]`, and `[lensing]`. CLI does not
cover every INI lensing field. Header-only numerical values still require a
rebuild, and some values remain implementation-local (for example the current
Stage-7 `PSFr_ratio=0.75f`). Lite rejects Standard-only lensing keys.

Do not infer a setting's mutability from its namespace. Confirm whether it has
a `RuntimeConfig` field and whether the desired interface is INI, CLI, or
header-only.

## Catalog and identity contract

Initialization manifest schema 3 names both Science and DQ products by positive,
unique physical FITS `CCDNUM`; downstream filenames and keyed products preserve
that identity. Stage 7 writes 28 fields and Stage 9 adds `Chi2`, making a
29-field process-main payload. With the default 18-field external prefix, a
complete row is:

`18 external + EXPO_NUM + ccD_NUM + 29 payload = 49 fields`

Explicit external projection changes the prefix width, so downstream code must
use the startup-resolved `PipelineCatalog::CatalogLayout`, not hard-coded
absolute offsets. Older sequential-chip or 48-column products are incompatible.

Required `process_main` inputs use collective fatal handling; rearrangement and
FD have their own documented skip policies.

## Numerical-stage router

1. `cpp-06-stage-01-preprocess.md`
2. `cpp-06-stage-02-astrometry.md`
3. `cpp-06-stage-03-source.md`
4. `cpp-06-stage-04-fft-stars.md`
5. `cpp-06-stage-05-psf.md`
6. `cpp-06-stage-06-fft-galaxies.md`
7. `cpp-06-stage-07-shear.md`
8. `cpp-06-stage-08-exposure.md`
9. `cpp-06-stage-09-combine.md`

`process_stage` uses primes `2,3,5,7,11,13,17,19,23`; a stage runs when the
value is divisible by its prime. Stage 9 requires Stage 8.

## Source-inspection policy

1. Resolve `cpp_Standard` or `cpp_Lite`.
2. Search for the exact symbol, function, test, or error text.
3. Read declaration, implementation, direct call sites, schema consumers, and
   focused tests as needed.
4. For Lite, confirm that the requested branch still exists before proposing a
   change.

Do not invent a config symbol, assume a historical array limit, or hard-code a
catalog offset merely because an older pipeline used it.

## Parameter-adjustment response contract

Return the exact variant/file/symbol, current live value, proposed value or
bounded experiment, coupled invariants, runtime-versus-rebuild classification,
and the smallest validation that can falsify the change. Prefer a scan over an
unsupported single-number guess.

## Deployment contract

- Production/reusable/validated runner: use `cpp-10-runner-generation.md` and
  preserve Bash arrays plus `srun --mpi=pmi2`.
- Direct/lightweight/one-job Slurm: use `cpp-10-direct-hpc.md` and include only
  required image, bind, compile, INI/CLI, and MPI plumbing.

The image supplies the toolchain, not the pipeline source or run configuration.
Bind the selected source tree and a readable INI when `--config` is used. Keep
host and container paths distinct and do not fabricate site values.

## Developer-change contract

Use `cpp-11-code-modification.md`, inspect the live variant, rebuild after source
or header changes, and validate the exercised branch. Current Makefiles expose
only `all` and `clean`; focused `tests/*.cpp` programs require explicit
compile/run commands rather than invented Make targets.
