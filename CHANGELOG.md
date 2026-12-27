# Changelog

## 1.6.0 - 2026-12-27

- Align the manual with Fourier Quad Pipeline Neo v1.5.11 (`0e74f28`). Cover ten main stages, optional POFK, the INI-only override interface, manifest schema 4 and dynamic 27/45-field catalogs.
- Replace chained reference navigation with a stage map and one short page per task. Separate detection noise, projected rechecks, blank stamps, PSF grouping and PSF models.
- Add offline lookup for the 74 example INI keys and the complete configuration header inventory. Encode or decode stage primes and reject invalid combinations.
- Use the current `fqctl.py` and Slurm runners. Replace obsolete environment templates and CLI switches.
- Keep the `CFQManual` plugin ID. Export a standalone `cfq-manual` skill for clients requiring lowercase names. Add offline checks and optional comparison with a C++ checkout.

## 1.5.0 - 2026-09-21

- Resynchronized CFQManual with Fourier_Quad_Pipeline_Neo v1.5.8.
- Documented the three Standard-only compile-time compatibility selectors:
  `PreprocsType=2`, `NstampType=2`, and `PsfGroupingType=4`, including their
  historical F77-compatible value-1 routes and the fact that Lite does not
  expose these selectors.
- Updated Stage 1 for the legacy background/sigma estimator path and its
  normalized downstream coefficient contract.
- Updated Stage 3 from the former two-way noise description to the current
  three-way F77 blank / QC-random blank / local-covariance contract.
- Updated Stage 5 for the renumbered grouping modes, the independent F77
  selection path, its PRESS behavior, and the current adaptive default.
- Corrected `*_star_comp_expo.dat` diagnostics to ordinary full-fit model
  semantics in both local Standard and Lite PSF output.

## 1.4.0 - 2026-09-06

- Resynchronized the complete knowledge tree with the live Standard and Lite
  source, configuration, tests, and container runner.
- Added `process_astrocat` and updated the driver contract from five phases to
  six, including independent producer/consumer catalog paths.
- Replaced the obsolete `RuntimeOptions` model with immutable `RuntimeConfig`
  resolved as compiled defaults, then INI, then CLI; documented Lite's
  `Initialize.hpp` ownership and rejection of Standard-only lensing keys.
- Updated initialization to manifest schema 3 and physical-`CCDNUM` naming,
  including malformed/duplicate identity failures and resume validation.
- Updated the default complete catalog contract to 49 columns: 18 external,
  `EXPO_NUM`, `ccD_NUM`, and the 29-field process-main payload.
- Synchronized current Stage 1/3 noise handling, Stage 5 dynamic storage and
  selection/PRESS controls, Stage 8 dynamic exposure storage, required-input
  failure behavior, and direct physical-CCD product lookup.
- Removed nonexistent Make test targets from the guidance; focused tests under
  `tests/` are compiled explicitly.
- Refreshed the Docker, production-runner, and direct-HPC templates for INI
  configuration and the astrocat phase.

## 1.3.0 - 2026-08-10

- Synchronized Stage 7 with the current C++ pipeline's `gal_size_T` and
  `psf_size_T` low-frequency Fourier-power curvature estimators.
- Documented the single-beta `delta_chi2` and `orth_ext` point-source
  morphology statistics, including their reliable Fourier window, taper,
  formulas, validity sentinels, interpretation, and offline-calibration
  boundary.
- Updated the Stage 7, exposure, combination, rearrangement, and FD catalog
  contracts from 24/25/44 columns to 28/29/48 columns.
- Replaced the removed `npara` description with the live `src_npara`,
  `shear_cat_ncols`, and `expo_cat_ncols` symbols.
- Added the current `test-point-source-statistics` Make target to build and
  developer-validation guidance for both Standard and Lite.

## 1.2.1 - 2026-08-08

- Removed the upstream source-repository snapshot files and routing.
- Removed repository/branch/commit provenance from the skill and README.
- Generalized source-inspection and runner guidance so CFQManual describes Fourier Quad Pipeline Neo (C++) independent of any upstream Git repository.
- Corrected README package paths, skill casing, installation commands, and current plugin version.

## 1.2.0 - 2026-08-08

- Renamed the plugin and skill to `CFQManual`.
- Set author metadata to `Syoong-s` with `https://github.com/Syoong-s`.
- Set the plugin repository/homepage to `https://github.com/Syoong-s/FQNeoAIManual`.
- Added a `v*` tag-triggered GitHub Release workflow that packages `.agents/`, `.claude-plugin/`, `.codex-plugin/`, and `skills/`.
- Updated README installation and release instructions.

## 1.1.0 - 2026-08-07

- Added a dedicated `cpp-10-direct-hpc.md` routing path for lightweight directly runnable HPC Slurm jobs.
- Added direct-HPC templates for an inline single-file Slurm job and an optional small reusable Bash env file.
- Direct mode can acquire/build a shared SIF, generate phase-dependent binds, compile the mounted pipeline when required, build the pipeline CLI, forward Slurm/PMI state under `--cleanenv`, and launch with `srun --mpi=pmi2`.
- Documented that the current runtime image contains the toolchain but not the `cpp_Standard`/`cpp_Lite` source tree, so source binding and executable availability are mandatory.
- Explicitly separated lightweight direct deployment from the repository production runner, preventing unnecessary smoke tests, checksum/image-version checks, and helper validation framework from being copied into simple jobs.

## 1.0.0 - 2026-08-07

- Reworked the uploaded CFQManual into a selective-loading knowledge hierarchy.
- Removed the rule that forced `cpp-01-overview.md` into every task.
- Split the monolithic parameter reference into runtime, main-science, rearr/FD, and tuning-guide references.
- Split the monolithic `process_main` reference into an orchestration router plus nine per-stage detailed references.
- Distinguished `RuntimeOptions`/CLI overrides from build-time scientific constants.
- Corrected current Lite defaults (`F77_MAX_PATH=150`, `gal_smooth=0`).
- Corrected Stage-4 external-PSF routing and Stage-7 `PSFr_ratio` location.
- Documented the current Stage-9 `ext_cat=1` zero-correction branch.
- Removed references to nonexistent current Makefile targets `test-extcat-reader` and `test-rearr`.
- Added source-aware developer modification protocol and Standard/Lite branch-safety rules.
- Added exact runner generation contract plus Docker/HPC environment templates.
- Packaged as a dual-host Codex + Claude plugin using the same manifest/marketplace shape as Superplan, without unnecessary hooks.
