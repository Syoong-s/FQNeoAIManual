# S6 (13) and S7 (17) · Fourier power and shear

`FourierTransformSt2.cpp` reads S3 source metadata, `fits_Src` and `fits_Noise` in matching order. `include/process_main/PowerCube.hpp` shares bounded-batch transforms with S4. Noise is real-space for `NstampType=1/2` and already power for Type 3. Keep that build setting consistent between stages. `gal_smooth` controls galaxy smoothing. Output is `stamps/fits_SrcP/<exposure>/*_source_p.fits`.

`ShearMeasurement.cpp` combines source power, source info, Norm, Head and PSF to measure Fourier_Quad shear quantities. The 24 fields in `stamps/dat_Shear/<exposure>/*_shear.dat` include distortion `gf1,gf2`, estimators `g1,g2` and responses `de,h1,h2`. Preserve their order for S10. `PSFr_ratio=0.75` is local to the implementation.

| S7 model | Required PSF | `poly_chi2` diagnostic |
|---|---|---|
| `ext_psf=0, psf_type=1` | S5 `*_PSF_coe_local.dat`, plus saved components and block coefficients if `psf_ms=1` | Polynomial at normalized CCD position, before PCA |
| `ext_psf=0, psf_type=2` | Coefficients and matching `*_PSF_local.fits` grid from the same fit | Base polynomial at native pixel position |
| `ext_psf=1` | Finite `ns × ns` image of nonzero flux in `psf_path/PSF.fits` | 0 with `nstar=0` |

A successful coefficient header holds `nstar 1 mean sample_std`. The diagnostic standardizes the squared power distance from a constant reference relative to fitted stars. It can be negative. This differs from S9's exposure Chi2. Zero scatter accepts only an exact match. Fit status −1 yields header-only shear. A missing required model for a successful fit is an error.

For a replay keep the S5 mode, CCD numbering, geometry and all model files. PCA reloads saved data collectively before an S7-only dispatch.
