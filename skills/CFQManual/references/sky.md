# S1 sky and masks · S2 astrometry

## Stage 1 (2)

`PreProcess.cpp` reads Science and calibration FITS. `include_mask` selects auxiliary masks (0 neither, 1 flat, 2 DQ, 3 both). `include_flat=1` separately corrects pixel values. Verify DQ identity and dimensions if a whole CCD disappears. The reader can remap a mismatched filename using physical CCDNUM.

- `PreprocsType` in `config/LensingConfig.hpp` selects legacy (1) or robust (2, default) sky and noise fits. `ccd_split=2` treats left/right amplifiers separately. Type 2 fits a clipped block surface, refines it with source exclusion, and adds residual sky profiles. `bg_*` controls sky fitting, `sig_*` controls the large-scale noise plane. Fit exclusions alone do not mask output pixels.
- Saturation, sharp gradients, stripes, halos, a 10-pixel border and the split-only seam can still veto pixels. `maskSourceRegions` marks eight-connected islands at ≥2 normalized units with ≥6 pixels by default. `detectArtificialStripes` suppresses an entropy component only if **every** pixel touches a marked footprint within one pixel, diagonals included. An off-rim extension can veto the component. `mergeDefects` can then reject a connected source touching a defect.
- Check `stamps/Norm/<exposure>/*_norm.fits` before blaming detection. Masked pixels are −1000. The first pixel carries status (−1 good, +1 invalid). `BGCO`/`SIGCO` or amplifier pairs, plus optional `FQSKY`, feed S3. Check false removals near real bad pixels separately from sky residuals on clean patches.

## WCS path

`astrometry_trivial=0` matches bright detections to Gaia in S1 (`n_user_max=500`). With `astrometry_use_sip=1`, `FitsIO.cpp` reads primary TAN-SIP A/B orders 2–9 and optional paired AP/BP. A/B are inverted numerically. AP/BP seed the inverse. Missing sparse coefficients are zero. SIP refines the initial footprint and predicted pixels. Plain TAN keeps the linear route. Inconsistent SIP warns on stderr with exposure/CCD and falls back. Check `FQSIPUSE` in Norm.

S2 (3), `Astrometry.cpp`, uses `astrometry/dat_Astro/*/*_astro.dat` to fit and publish `astrometry/Head/<exposure>.head`. A fitted CCD needs ≥10 usable matches. The whole fit also needs ≥3 × (33 + 3 × participating CCDs), hence ≥108 for a single CCD with default `npd`. Check conditioning and the per-CCD validity flag too. With `astrometry_trivial=1` use input CRPIX/CD, a shared CRVAL and zero PU. Keep S2 enabled when building Head. Later projections use that solution without applying input SIP again.
