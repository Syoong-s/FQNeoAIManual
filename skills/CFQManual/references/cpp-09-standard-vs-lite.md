# Standard and Lite variants

## Shared interface, different capabilities

Both directories build an executable named `Fourier_Quad_Pipe` and implement
the same six-phase order:

```text
process_astrocat -> process_extcat -> process_init
                 -> process_main -> process_rearr -> process_fd
```

Both use `RuntimeConfig`, five INI sections, physical FITS `CCDNUM`, manifest
schema 3, and the runtime-sized catalog layout. They do **not**, however,
accept identical `[lensing]` keys: Lite rejects keys whose consuming branches
were physically removed.

## Workflow defaults

| Phase | Standard | Lite |
|:---|:---:|:---:|
| `process_astrocat` | off | off |
| `process_extcat` | off | off |
| `process_init` | on | on |
| `process_main` | on | on |
| `process_rearr` | on | off |
| `process_fd` | on | off |

CLI and INI phase switches override these compiled defaults. In Lite, the
ordinary camera, workflow, dataset, and path fallbacks are centralized in
`Initialize.hpp`; the other Lite config headers derive from it.

## Branches removed from Lite

For the original runtime-selectable branch family, Lite retains exactly one
implementation of each of these historical Standard branches:

| Standard selector | Lite behavior |
|:---|:---|
| `astrometry_trivial` / `AstroCatType` | Gaia astrometry with one-degree `astra_` tiles |
| `include_flat` | no super-flat multiplication |
| `include_mask` | per-chip DQ mask under `dirOutput/dqmask` |
| `ext_cat` | external source catalog |
| `ext_psf` | PSF measured from frame stars |
| `deblending` | enabled |
| `psf_type` | local polynomial PSF |
| `psf_ms` | no PCA/multi-scale reconstruction |

Consequently Lite has no `PSFRecons.cpp`, does not compile it, and lacks the
Standard-only alternate flat, mask, astrometry, external-PSF, hybrid-PSF, and
PCA call paths. Adding a missing selector to Lite does not recreate its deleted
implementation.

Pipeline v1.5.8 also adds three Standard-only **compile-time compatibility
selectors** in `config/LensingConfig.hpp`; Lite deliberately does not mirror
them:

| Standard selector | Standard default / modes | Lite behavior |
|:---|:---|:---|
| `PreprocsType` | `2`; 1 historical F77 background/sigma, 2 validated C++ estimator | fixed Lite preprocessing |
| `NstampType` | `2`; 1 F77 outer-ring blank, 2 QC/random physical blank, 3 local covariance power | fixed QC/random physical blank |
| `PsfGroupingType` | `4`; 1 independent F77 selection, 2 threshold graph, 3 mutual KNN, 4 adaptive pair/fraction | fixed adaptive selection |

These are not RuntimeConfig or `[lensing]` keys. Changing them in Standard
requires rebuilding.

## Runtime `[lensing]` fields

Standard accepts:

```text
astrometry_trivial, astrometry_cat_type, process_stage,
include_flat, include_mask, astrometry_cat, flat_path, psf_path,
ext_cat, ext_psf, ccd_split, deblending, psf_type, psf_ms,
gal_smooth, star_smooth, pixel_size, nmax_chip, chipnx, chipny
```

Lite accepts only fields with live consumers:

```text
process_stage, astrometry_cat, source_cat, ccd_split,
gal_smooth, star_smooth, pixel_size, nmax_chip, chipnx, chipny
```

The producer sections remain independent from the main consumer paths. In
both variants `[astrocat].output_directory` and the main astrometry path can be
overridden independently. Standard's compiled defaults initially point both
to the same location, and consuming newly generated one-degree tiles requires
`astrometry_cat_type=2`. Lite consumes one-degree tiles directly but still does
not automatically copy the producer output into its independent
`[lensing].astrometry_cat` consumer field.

For external catalogs, Standard treats `[extcat].output_directory` as the
effective external source-catalog directory. Lite deliberately keeps
`[extcat].output_directory` and `[lensing].source_cat` separate; set both when
the same run produces and then consumes the tiles.

## Scientific differences that remain live

- Standard can select its optional astrometry, flat/mask, source-catalog,
  external-PSF, hybrid/local-PSF, and PCA branches at runtime.
- Standard additionally exposes the compile-time compatibility selectors
  `PreprocsType`, `NstampType`, and `PsfGroupingType`; their current defaults
  2/2/4 preserve the validated C++ preprocessing, QC/random physical-noise, and
  adaptive PSF-selection paths. Lite keeps those paths fixed rather than
  exposing the selectors.
- Standard `PsfGroupingType=1` uses the independent historical F77 selection
  route and skips PRESS rejection after constructing the all-selected-star fit
  cache. `psf_knn_k=20` applies to Standard Type 3 (mutual KNN).
- Both variants share the current Stage-5 candidate and PRESS machinery, but
  `psf_press_rejection_enabled` defaults to `false` in Standard and `true` in
  Lite. Outside the Standard Type-1 compatibility route, both cap removals at
  5 and require at least 16 retained stars.
- Both local-polynomial writers serialize `*_star_comp_expo.dat` model columns
  from the ordinary full fit; leave-one-out models are internal to PRESS.
- Both share the 28-field Stage-7, 29-field Stage-9 payload and, with the
  default 18-field external prefix, 49-column complete catalog.
- Both use `n_user_max=200` as the astrometric bright-detection selection
  limit; `ngal_max=2000` and `nstar_max=1000` are vector reservation hints,
  not scientific caps.

## Choosing a variant

Use Standard when the run needs an alternate branch, `process_rearr`/FD by
default, or development coverage across the full implementation. Use Lite
when its fixed Gaia/external-catalog/local-PSF/no-PCA behavior is exactly the
desired production path and a smaller branch surface is valuable.

Do not copy `LensingConfig.hpp`, `RuntimeConfig.hpp`, or an INI file blindly
between variants. Move only keys supported by the destination and validate
with that variant's `--help` and runtime parser.

## Build and test rule

Both Makefiles expose only `all` and `clean`. Regression programs under
`tests/` must be compiled explicitly with the required sources and libraries;
there are no `make test-*` targets. Historical `REFACTOR_NOTES.md` counts are
refactor evidence, not current build invariants.

After modifying shared behavior, build and test both variants. For a feature
whose implementation is absent from Lite, change Standard or deliberately
port the complete branch and its dependencies instead of inserting a dormant
configuration constant.
