# Archive → physical CCDs → exposure lists

`src/process_init/` — `FilenameMatcher.cpp` selects archives, `FitsExtractor.cpp` selects HDUs and writes CCDs, `Initializer.cpp` publishes the lists and manifest.

## Select inputs

- Enable `[process] run_process_init=true`. Under `[init]` set `science_root`, `output_root` and e.g. `datasets = rband: "_r_" && ("v1" || "v2")`. Expressions match case-sensitive substrings of the basename. Comma separates distinct dataset targets. The stock rule is `gband: "c4d_" && "v1"`. Archive suffixes include `.fits.fz` and `.fits`.
- `init_dq=1` extracts DQ. `decomtype=2` uses `dq_root` and maps `ood` to `ooi` in DQ stems for pairing. `decomtype=1` reads both layers from Science archives and retains paired names. For layered data set `science_ext=SCI`, `dq_ext=DQ`. With Science only set `init_dq=0` and choose a compatible `[lensing] include_mask` (0 without auxiliary masks).
- Extension filters match full EXTNAME, final dot suffix, or unquoted extension number (0 primary). Empty disables filtering. A detector's sole image bypasses the filter.
- Identity uses positive integer `CCDNUM`, then if absent `DET_ID`, `DETnn` in EXTNAME, or positive `EXTVER`. An invalid present CCDNUM blocks fallback. Unsafe or duplicate selected HDUs can be skipped. Inspect `init_<target>_manifest.json` (schema 4), skipped images and missing DQ even after a successful run.

## Read the right list

Under `output_root`, `expo_<target>.list` contains a chip-list path **and integer count** per exposure. Quote paths with spaces. Each `<target>/expolists/<exposure>.list` holds one Science FITS path per line. `fits_<target>.list` is a flat inventory. Use absolute paths visible to every rank.

The dataset root is `output_root/<target>`. Preserve `science/<exposure>/<exposure>_<CCDNUM>.fits`, matching `dqmask/` and output directories (`config/pathconfig.hpp`). Main and rearr infer roots from the image paths.

During an init run the generated list wins. Otherwise set `[process].expo_list` or derive it from `[init].output_root` and the dataset target. With a single explicit list use one dataset. Prefer distinct rearr list names or directories across datasets.
