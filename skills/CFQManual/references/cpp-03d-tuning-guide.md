# Parameter Tuning Guide: Goal → Exact Knob

Start with the smallest row below, then verify the selected variant's live
definition and consumer before changing a value.

| Goal / symptom | First setting or code to inspect | Mutability / warning |
|---|---|---|
| Run or skip a phase | `[process].run_process_*` or matching CLI | Runtime. Six phases include astrocat. |
| Change archive/output/dataset | `[init]` or initializer CLI | Runtime. |
| Change main stage set | `[lensing].process_stage` | Runtime INI; Stage 9 requires 8. |
| Generate/consume Gaia one-degree tiles | astrocat output + lensing astrometry path/layout | Runtime; producer and consumer paths are independent. |
| Generate/consume external tiles | extcat output; Lite also lensing source path | Runtime; Standard couples these, Lite does not. |
| Change external width/order | extcat explicit projection and named raw fields | Runtime; keep RA/Dec/ZP and an FD magnitude. |
| Change detector geometry | `pixel_size/nmax_chip/chipnx/chipny/ccd_split` | Runtime INI. Stage 1 still reads FITS axes. |
| Change Standard science branch | `astrometry_trivial/include_flat/include_mask/ext_cat/ext_psf/deblending/psf_type/psf_ms` | Runtime INI; keys are rejected by Lite. |
| Change source sensitivity | `source_thresh/core_thresh/area_thresh/SNR_PSF` + Stage 3 | Build time; validate completeness/false detections. |
| Change blank-noise quality | `noise_*ratio*, noise_tail_*, noise_max_mask_fraction` | Build time; do not add ranking bias. |
| Enable covariance noise | Standard `NstampType=2` and covariance controls | Standard only; test power and correlated decoration. |
| Change stamp/FFT size | `ns` plus derived dimensions and I/O | High-impact rebuild across stages 3–7. |
| Change PSF grouping | Standard `PsfGroupingType`, KNN/group thresholds | Build time; Lite's sole path is fixed. |
| Enable PRESS removal | `psf_press_rejection_enabled` | Build time; Standard false, Lite true. Preserve transactional refit safeguards. |
| Change local PSF fit | `npl/nstar_min_local` and Stage 5 basis | Build time; retain enough stars. |
| Enable PCA/multi-scale | Standard `psf_ms=1` plus PCA settings | INI selects branch, compiled constants tune it; absent in Lite. |
| Change Fourier smoothing | `[lensing].gal_smooth/star_smooth` | Runtime INI. |
| Change FQ PSF radius | local `PSFr_ratio=0.75f` in `getShear` | Implementation edit + rebuild. |
| Change curvature scale | `size_fit_rmax` | Build time; measure invalid/positive distributions. |
| Tune point/extended separation | `point_stat_beta`, then `point_stat_k_frac` | Build time; calibrate offline on labels. |
| Change rearr partition size | `TARGET_SUBCAT_ROWS` | Build time; not the 0.1-degree counting grid. |
| Change rearr sky grid | `SKY_GRID_DEGREES/RA_BIN_COUNT/DEC_BIN_COUNT` | Build time; preserve consistency. |
| Change FD bins/range | `fd_num/gf_lim` | Build time. |
| Change FD estimator/star model | `FD_STATIC_MODE/FD_PER_EXPOSURE_STAR_BAR` | Build time. |

## Selection protocol

1. Define a measurable desired effect.
2. Change the phase that directly produces it rather than compensating
   downstream without evidence.
3. Classify each candidate as CLI, INI, header-only, or implementation-local.
4. Check Standard/Lite availability, derived values, schema, and producer/
   consumer coupling.
5. Preserve a baseline and change one uncertain factor at a time.
6. Validate on the smallest representative dataset, then scale out.
7. Report file/symbol, old/new value, expected direction, rebuild requirement,
   and the observation that would reject the change.

Do not treat numerical guards as science cuts, reservation hints as hard
capacities, or historical absolute catalog columns as a current schema.
