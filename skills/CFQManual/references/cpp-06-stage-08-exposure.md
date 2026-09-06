# process_main Detailed Stage Reference

## Stage 8: Exposure Diagnostics

| | |
|---|---|
| Prime | 19 |
| Entry | `ExposureInfo::procInfo(int iexpo)` |
| Files | `ExposureInfo.cpp/.hpp` |
| Runtime | effective exposure count and geometry |
| Build time | `chi2_thresh`, `npd` |

For each exposure, Stage 8 reads the physical-CCD-keyed Stage-5 star table and
matching astrometry rows, writes a per-chip
`stamps/dat_ExpoInfo/<exposure>_expo_info.dat`, and accumulates six values:
valid-chip count, PSF FWHM, star chi, stars per chip, and reference RA/Dec.

The in-memory `ExposureInfo::State::parameters` vector is allocated as exactly
`6 * exposure_count`. After dynamic exposure scheduling,
`MPI_Allreduce` sums it across ranks. Rank zero writes dataset-level
`expo_info.dat` with:

```text
N-valid-chip PSF-FWHM(arcsec) chi_d-stars nstar-per-chip cRVAL1 cRVAL2 expo_name
```

There is no current `NMAX_EXPO` or fixed `6 × NMAX_EXPO` array. Per-chip
tables preserve physical CCDNUM and malformed required rows abort the MPI job.

Stage 9 requires Stage 8 and obtains the reduced per-exposure Chi2 from this
runtime-sized state. It appends that value after each 28-field Stage-7 row,
forming the 29-field process-main payload.
