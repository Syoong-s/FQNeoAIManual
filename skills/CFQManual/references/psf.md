# S4 (7) and S5 (11) · PSF stars and models

**Start with the right switch.** `[lensing].ext_psf=0` fits stars. With `ext_psf=1` S4 skips, S5 records zero fitted stars and unavailable empirical PSFs. S7 reads `psf_path/PSF.fits`, S8 can set bit 32 and default FD rejects `nstar=0`.

## From candidates to fitted stars

`FourierTransformSt1.cpp` transforms S3 star stamps with matching noise and `star_smooth` into `stamps/fits_StarCanP/*/*_star_can_power.fits`. S5 needs candidate metadata, powers and the original star stamps for the empirical PSF. Keep the lists, Norm, astrometric products and stamp order together.

`config/LensingConfig.hpp` controls **selection** at build time. `PsfGroupingType` is 1 F77, 2 threshold graph, 3 mutual nearest neighbours, or 4 adaptive (default). `PSFModel.cpp` orchestrates, `PSFStarSelection.cpp` groups, `PSFMorphology.cpp` checks Type 4 shapes.

- Type 4 requires ≥60 quality candidates per exposure by default. It finds an area locus and adaptive pair-distance cuts. Gaia matches support selection. A Gaia count is not a cap.
- Recovery checks rejected candidates against a frozen set of nearby peers. Recovered stars cannot vote. Shape checks compare power and ellipticity with neighbours on the CCD and a spatial prediction trained outside the candidate's tile. They also test extent and weighted moments. A large absolute ellipticity alone need not imply a galaxy.
- Default local minimum is 16 retained stars per CCD. Check fit rank too. Type 4 bounds SNR weights. PRESS rejection defaults off. A log entry with `decision=DISABLED` counts diagnostics only.

## Which model goes downstream?

`[lensing].psf_type` selects the **fit** at run time. 1 local polynomial with optional `psf_ms=1` PCA residuals (`PSFRecons.cpp`), 2 hybrid with a local grid. S5 also fits a real-space PSF for S8 (`EmpiricalPSF.cpp`).

## Count the fitted stars

Read `stamps/dat_StarInfo/<exposure>_star_info_expo.dat`. Skip the header. Columns 1–2 are **physical ccdnum, final nstar** followed by FWHM, e1, e2, chi_d. Zero means no usable stellar fit on that CCD. Sum column 2 for the exposure.

For contamination compare S3 candidate counts with these counts. Under `stamps/`, inspect `svg_StarLocus/*_locus.svg` and `*_type4_morphology.svg` before the final count gate. Check `dat_StarComp` and `fits_StarP/*_star_power_expo.fits` for the selected sample. Compare matched stars, extended interlopers, lost CCDs and spatial residuals. A tighter cut can invalidate a whole CCD near the minimum.
