# process_main Detailed Stage Reference

## Stage 6: Galaxy Power Spectra

| | |
|---|---|
| Prime | 13 |
| Entry | `FourierTransformSt2::procFourierTSt2(int iexpo)` |
| Files | `FourierTransformSt2.cpp/.hpp`, `ImageProcessing.cpp/.hpp` |
| Runtime | `gal_smooth` |
| Build time | `ns=64` and numerical power-processing settings |

For each Stage-3 source, Stage 6 reads the source stamp and its configured noise
product, computes normalized shifted Fourier power, subtracts noise, applies the
runtime smoothing choice, removes the outer-edge mean, and writes a
shape-described source-power FITS cube for Stage 7.

The shared power path supports Type-1 real-space noise stamps and Standard's
Type-2 stored covariance power. Missing/unreadable source metadata or a
shape-incompatible required cube aborts the MPI job. An explicit invalid norm
skips the chip.
