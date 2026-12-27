# S9 diagnostics and S10 combined rows

Run both with `[lensing].process_stage=667` on prepared data. Factor 29 alone fails because S10 reads S9's in-memory result. S8 photometry is independent.

- S9 (23), `ExposureInfo.cpp`, reads S5 `*_star_info_expo.dat` and astrometry, skips zero-star CCDs in averages and writes `stamps/dat_ExpoInfo/*_expo_info.dat`. The MPI reduction supplies six numbers per exposure. Rank 0 writes `expo_info.dat` beside the top list. Mean `chi_d` becomes the final `Chi2`.
- S10 (29), `CatalogCombiner.cpp`, needs valid Norm and S7 `*_shear.dat`. External runs pair rows in order with S3 `*_orig.cat` **before** scientific cuts. Preserve equal row counts. Header-only shear is a valid empty sentinel. Check `imax,jmax < ns`, `poly_chi2 >= -900` and exposure `Chi2 <= 0.1` (`LensingConfig::chi2_thresh`). Stale output is removed first. An exposure can have no output.
- Output is `result/<exposure>_all.cat` under the dataset root. Count data fields, excluding a possible leading `#` in the header.

## Row arithmetic

`[external prefix E] EXPO_NUM ccD_NUM [24 S7 fields] Chi2`. EXPO_NUM is the 1-based exposure job index. ccD_NUM is physical. Internal rows receive field-distortion calibration in S10.

| Mode | E | Data width | RA/Dec used by rearr |
|---|---:|---:|---|
| `ext_cat=0` | 0 | 27 | S7 coordinates |
| `ext_cat=1` | 18 by default | 45 by default | External coordinates |
| Projected external | retained count | E + 27 | Remapped external coordinates |

S7 order is `poly_chi2 xc yc sigma nstar imax jmax half_light_flux half_light_area flag psf_FWHM SNR_F ra dec gf1 gf2 g1 g2 de h1 h2 cos2 sin2 parity`.

Use `src/CatalogLayout.cpp`. Zero-based source base = E+2, appended Chi2 = E+26. `poly_chi2` is a per-row PSF diagnostic. FD applies separate cuts to it and to exposure Chi2.
