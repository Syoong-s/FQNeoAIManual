# process_main Detailed Stage Reference

## Stage 4: Star Power Spectra

| | |
|---|---|
| Prime | 7 |
| Entry | `FourierTransformSt1::procFourierTSt1(int iexpo)` |
| Files | `FourierTransformSt1.cpp/.hpp`, `ImageProcessing.cpp/.hpp` |
| Runtime | Standard `ext_psf`, `star_smooth` |
| Build time | `ns=64` and numerical power-processing settings |

For each retained star candidate, Stage 4 reads the Stage-3 stamp/noise product,
computes the normalized shifted Fourier power, subtracts prepared noise power,
applies configured signed-safe smoothing, removes the outer-edge mean, and
writes the star-power cube consumed by Stage 5.

Stamp-cube shape and required input reads are validated. Missing, unreadable, or
shape-incompatible required products abort the MPI job; a chip with an explicit
invalid Stage-1 norm is skipped.

In Standard, `ext_psf=1` bypasses the normal star-power path. The external PSF
image is consumed later by the retained Standard shear/model branches; trace
Stage 5 and Stage 7 before changing that mode. Lite has no external-PSF branch.
