# Prepare and reuse sky tiles

Run `run_process_astrocat` or `run_process_extcat` once to create tiles. When tiles exist, leave those phases off and configure their readers. Both producers use `src/general/CatalogTilePipeline.cpp`. Keep raw and published directories separate and non-nested. Existing tile policy defaults to `fail`.

| Producer | Raw input | Publication → consumer |
|---|---|---|
| `src/process_astrocat/` | Flat directory, RA and Dec first, degrees. `add_header=true` means data starts on line 1. False skips one line | `[astrocat].output_directory` → `[lensing].astrometry_cat`, S1 with `astrometry_cat_type=2` |
| `src/process_extcat/` | `[extcat].input_directory`, optional `filename_tokens`, `delimiter` and `header_mode` | `[extcat].output_directory` and `[lensing].source_cat` set the same native field. S3 reads it with `ext_cat=1` |

Set both Gaia paths in a native producer+consumer run. Tiling creates one-degree files such as `astra_RA_030_031_Dec_m02_m01.dat` and `extern_RA_030_031_Dec_m02_m01.dat` with a header. Deduplication compares both coordinates within one floating-point step, including across tile boundaries. Check log counts and sky coverage. Stage 1 also reads legacy large Gaia tiles with `astrometry_cat_type=1`.

## External columns

All `[extcat]` column settings are **one-based raw positions**. Header detection can locate RA/Dec for tiling. Downstream `src/CatalogLayout.cpp` still uses the configured positions. Set `use_explicit_coordinate_columns=true` for unambiguous raw coordinates.

- Pass through `total_columns` (18 by default), or set `use_explicit_columns=true` and give distinct `input_columns` in output order.
- Retain RA, Dec and photo-z (`zp_column`). With the stock raw layout these are 5, 6, 17. Magnitudes g/r/i/z/y are 7/9/11/13/15. Zero disables a band. FD needs a retained magnitude.
- Example — `input_columns=5,6,17,11` keeps RA, Dec, photo-z and i. Keep the raw indices, including `mag_i_column=11`. The effective prefix is 4, giving 31 complete fields. Use the same mapping from tiling through FD. Set or retain a nonempty source tile path for `ext_cat=1` main runs. The exact S8-only selector `19` bypasses this requirement. Verify zero-based positions in the startup `Catalog layout` log.
