# process_main Detailed Stage Reference

## Stage 9: Catalog Combination

| | |
|---|---|
| Prime | 23; requires Stage 8 (19) |
| Entry | `CatalogCombiner::procComb(int iexpo)` |
| Files | `CatalogCombiner.cpp/.hpp` |
| Runtime | `ext_cat`, RuntimeConfig/CatalogLayout, physical identities |
| Build time | `chi2_thresh=0.1`, `g1_c=0`, `g2_c=0`, payload indices |

## Flow

For each exposure and valid-norm physical CCD:

1. Resolve Stage-7 shear and optional original-catalog paths directly from
   `<exposure>_<CCDNUM>`.
2. In the external branch, count both physical files, retry both once after a
   mismatch, and freeze a paired data-row count.
3. Treat a one-line shear file as a valid header-only zero-row sentinel; a
   zero-line or unreadable file is fatal.
4. Read original and shear rows in lockstep. Empty, incomplete, mismatched, or
   unexpectedly short paired input is fatal.
5. Reject peak coordinates outside the stamp and bad-row `poly_chi2`
   sentinels; reject the exposure when Chi2 exceeds 0.1.
6. Apply the active calibration branch and write the per-exposure result.

A paired original row is consumed before scientific rejection so filtering one
source cannot shift subsequent external fields.

## Complete row schema

External mode writes:

`external fields + EXPO_NUM + ccD_NUM + 28 Stage-7 fields + Chi2`

`EXPO_NUM` is the original 1-based exposure index and `ccD_NUM` is the
physical CCD suffix, not list position. With the default 18-field prefix the
zero-based positions are external 0..17, exposure 18, CCD 19, Stage-7 base 20,
and Chi2 48: 49 fields total.

Explicit projection changes the external width, so readers use CatalogLayout.
Standard `ext_cat=0` writes the fixed 31-field
`EXPO_NUM + ccD_NUM + 29 payload` row. Historical 48/30-field products are
incompatible with rearrangement and FD.

The final four Stage-7 fields before Chi2 are `gal_size_T`,
`psf_size_T`, `delta_chi2`, and `orth_ext`. Combination preserves them
and applies no point-source-statistic cut.

## Calibration warning

The external branch initializes local `g1c=g2c=0`; current
`LensingConfig::g1_c/g2_c` values are also zero and are not read into that
branch. The non-external branch uses `gf + g_c`. Modify and test the active
branch rather than changing constants under the assumption that external rows
will respond.
