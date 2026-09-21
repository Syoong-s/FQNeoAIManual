# process_main Detailed Stage Reference

## Stage 1: Pre-processing

| | |
|---|---|
| Prime | 2 |
| Entry | `PreProcess::preProcess(int iexpo)` |
| Files | `PreProcess.cpp/.hpp`, `FitsIO.cpp/.hpp`, `Universalblock.cpp/.hpp`; Standard `PreProcessLegacy.cpp/.hpp` |
| Runtime | Standard mask/flat modes and paths, `ccd_split`, astrometry path/layout |
| Build time | Standard `PreprocsType`; background, sigma, threshold, artifact, and stamp constants |

### Flow

For each physical-CCD Science image:

1. Read image axes/WCS dynamically.
2. Resolve optional flat/mask filenames from physical `CCDNUM`.
3. Read/apply configured DQ and flat masks before background estimation.
4. Fit and subtract a robust background independently over the configured
   amplifier geometry.
5. Fit, validate, and immediately apply the mode-bar noise plane.
6. Locate/merge defects and mask sources, stripes, stellar halos, and dents.
7. Query the selected Gaia layout and create astrometric candidate data.
8. Write the normalized FITS product and its background/sigma coefficients.

`include_mask=2/3` reads the initializer's per-chip DQ product.
`include_flat=1` and legacy flat-mask paths exist only in Standard.

### Standard compatibility selector

`PreprocsType` is Standard-only and compile-time:

- `1` calls `PreProcessLegacy::setBackground` and `setSig` for historical
  F77-compatible background/noise estimation.
- `2` is the current validated C++ estimator and the default.

The selector changes only the Stage-1 estimators. RuntimeConfig geometry,
configured mask/flat handling, invalid-chip behavior, and the normalized
downstream coefficient contract are preserved. The Type-1 background path
converts its legacy absolute-coordinate polynomial coefficients into the
current normalized basis before publication. Lite has no selector.

### Default C++ background and sigma behavior

The background estimator uses a deterministic rough bilinear prediction,
weight-valid residual blocks, clipping, and a final plane validation. The sigma
estimator follows the F6 mode-bar sequence: robust block seeds, sky mode,
lower-side width, two symmetric clipped plane fits, four-corner positivity/
range validation, then division by `sqrt(plane/2)`. The active calibration is
`sig_scale_s2=1.027786`.

The private sigma mask is not reused as the published defect mask. Background
and sigma coefficients stored in the norm header must match the values actually
applied to the image.

### Invalid and required inputs

An unreadable Science image or processing failure publishes the explicit invalid
norm sentinel expected by downstream gates. Downstream stages skip that chip.
A norm path that is absent, unreadable, or malformed is a fatal required-input
error. Required configured DQ/flat dimension or read failures mark Stage 1
invalid rather than silently continuing with fabricated data.

For the compatibility branch, `PreProcessLegacyTest.cpp` exercises the legacy
background/sigma path. Build and run the focused regression explicitly; the
variant Makefile does not provide a generic test target.
