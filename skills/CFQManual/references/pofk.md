# S8 (19) · optional single-exposure POFK photometry

Use `run_process_main=true` and `process_stage=19` with the exposure list after S3 and S5. Both `ext_cat` modes work. S6, S7 and S9–10 are independent. The default shear run prepares inputs but skips S8.

## Three files per CCD under stamps/

| Producer | Input to S8 |
|---|---|
| S3 | `dat_SrcInfo/<exposure>/*_source_info.dat` supplies order and positions |
| S3 | `fits_Photometry/<exposure>/*_photometry.fits` contains fixed-center stamps, sky and calibration |
| S5 | `dat_Psfreal/<exposure>/*_PSF_real_cubic.dat` holds an empirical real-space PSF. Use fitted stars (`ext_psf=0`) |

Before S3, supply gain (`GAIN` or amplifier gains) and an integrated zeropoint. `POFKCalibration.hpp` checks CCD `MAGZERO1`, CCD `MAGZERO`, parent `MAGZERO`, then rate `MAGZPT` with positive `EXPTIME`. If parent lookup is needed set `[init].science_root` to uniquely matching original archives even with init disabled. Check `15 < PFKZP < 40` and `PFKZPSRC` on the stamp primary HDU. Missing stamp calibration needs a new S3 run.

`POFKStage.cpp` launches `src/process_main/pofk/worker.py` (Python 3, NumPy, SciPy, Astropy). `FQ_POFK_PYTHON` and `FQ_POFK_WORKER` override paths visible to each rank. `pofk_mask_radius` selects 1 (3×3) or 2 (5×5) for weight redistribution. `POFKInference.cpp` estimates signed total flux from six measurements and covariance.

## Read the result

`cat_photometry/<exposure>/*_photometry.cat` keeps S3 row order. The 33 fields are flags, six signed fluxes, 21 lower-triangular covariance entries and `flux error lo68 hi68 mag`. Zeropoint 22.5. Nonpositive flux can be valid with missing magnitude. Missing values use `-99999.9`.

Inspect `# status=`, `signed=` and flag bits. 4 invalid stamp, 32 missing calibration or unavailable PSF, 64 failed measurement/inference. 8 masked pixels and 16 outside the PSF support are informational. A nonempty file can have zero measurements.
