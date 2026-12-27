# S3 (5) · detection, noise and candidate stars

`SourceExtractor.cpp` uses Science, S1 Norm with sky/noise metadata and, for projection, S2 Head. Under `stamps/` each per-CCD product has an exposure subdirectory.

## Which list changed?

| List | Meaning |
|---|---|
| `cat_Orig/<exposure>/<chip>.cat` | Blind detections in both modes. Eight-connected pixels at 2σ, peak ≥4σ, minimum 6 pixels by default |
| `dat_SrcInfo/*/*_source_info.dat` | Accepted targets, 12 fields. Aligned with `fits_Src`, `fits_Noise` and `fits_Photometry` |
| `cat_Orig/*/*_orig.cat` | `ext_cat=1` only. Retained external rows in target order for S10 |
| `dat_StarCanInfo/*/*_star_can_info.dat` | S4 candidates, only for `ext_psf=0`. S5 still has to select stars |

`ext_cat=0` takes targets from blind detections and candidates from accepted stamps. `ext_cat=1` projects external positions, checks footprints (`ext_source_tolerance`), and optionally tests blends (`deblending`, `dz_thresh`). With `ext_psf=0` it extracts star candidates separately from blind peaks. Thus stars can be absent from the external list. An explicitly rejected S2 CCD can have empty projected tables. A missing required input is an error.

## Three independent controls

1. **Detection** — `[lensing].detection_sigma_type=1` uses the fitted σ₀ = √((a+bx+cy)/2) for each amplifier, with 1-based pixels. Mode 2 estimates a nearby sky factor r in [0.75, 1.25] outside the central cutout, then redetects on Norm/r. Blind σ uses the island mean of σ₀ times r at the peak. Projection evaluates both at the nearest pixel.
2. **Projected stamp recheck** — `[lensing].projected_sigma_tau` acts only with `ext_cat=1`, detection mode 2 and `NstampType=2/3`. Default 0 keeps the correction. At 0.01 (1%), d = r−1 shrinks to d³/(d²+0.01²) for check thresholds only. Reported σ remains σ₀r. Selected pixels and membership may change.
3. **Noise product** — `LensingConfig.hpp`, rebuild. `NstampType=1` deterministic F77 blank. Type 2 (default) randomly tests same-amplifier blanks against independent local sky widths, falling back to the plane for weak estimates. MAD checks quality. Scale accepted noise by predicted target/blank width. No passing blank rejects the stamp. Type 3 stores covariance **power**, consumed directly by S4/S6.

`SNR_PSF=100` cuts candidate half-light flux / √area. Compare repeated runs by position, SNR and ellipticity. Changing accepted targets can shift later random draws even when the candidate IDs match.
