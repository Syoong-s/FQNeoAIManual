# FD · compare measured shear with field distortion

`[process].run_process_fd=true` requires `[lensing].ext_cat=1` and the matching `[extcat]` schema. Keep the original list for path resolution. FD reads the rearranged list (quoted paths, no counts) or `[process].fd_expo_list`. The first available magnitude wins in order **i, z, r, g, y**. No band fails startup. A missing listed catalog, missing header or per-rank capacity failure stops the run. Malformed numeric rows can be skipped.

## If few sources survive

`src/process_fd/ShearCatalogReader.cpp` groups consecutive external positions (tolerance 1e−7° per coordinate) and reservoir-samples at most `MAX_DUP=5` raw measurements before scientific cuts. Storage grows to `nmax_per_core` as needed. One rank can read and measure.

Check `config/FDConfig.hpp` and the startup layout. These are **build settings**. Stock acceptance includes

- At least 50 pixels from chip edges using configured geometry. Check `bad_ccds` and `n_bad_ccds`. Require positive half-light area and PSF size.
- `SNR_F ≥ 4`, magnitude 10–30 inclusive, `0 < zp < 3` (photo-z), both absolute distortion components ≤0.0015.
- `nstar ≥ 20` excludes fixed external PSFs. `poly_chi2 ≤ 3` tests S7 quality. `Chi2 ≤ 0.01` tests S9 exposure quality in default global mode. S10 already has its own 0.1 threshold.
- `flag > 0`, `imax < 64`, `jmax < 64`. Check the actual comparisons before changing cuts.

`StarCutCalculator.cpp` fits a global stellar-size cut by default. `FD_PER_EXPOSURE_STAR_BAR=true` uses compact exposure IDs and separate fits, bypassing the FD exposure Chi2 cut. `FDMeasurement.cpp` uses `FD_STATIC_MODE` — `PDF_SIGMA` (default), `PDF_JACK` or `SWSE_JACK`. The latter two use jackknife regions.

`[process].fd_output_directory` defaults to `fdout` under the dataset root or `fd_output_base_directory`. Read `FD_test_comb.dat` as count, distortion center, measured shear and uncertainty for each component. Check bin counts before interpreting zero results.
