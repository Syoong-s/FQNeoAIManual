# process_main Detailed Stage Reference

## Stage 3: Source Detection and Noise Products

| | |
|---|---|
| Prime | 5 |
| Entry | `SourceExtractor::procSource(int iexpo)` |
| Files | `SourceExtractor.cpp/.hpp`, `ImageProcessing.cpp/.hpp`; Standard `F77NoiseSelection.hpp`, `NoiseCovariance.cpp/.hpp` |
| Runtime | external-source/deblend/flat branches in Standard, `ccd_split`, catalog paths/layout |
| Build time | detection thresholds, stamp geometry, `NstampType`, noise-quality controls |

### Flow

For each chip with a valid Stage-1 norm:

1. Read the Science image and norm map; dimensions must match.
2. Reconstruct/subtract the Stage-1 background model where required.
3. Detect sources above `source_thresh=2` with cores above
   `core_thresh=4`.
4. Standard optionally deblends; Lite always uses the retained deblending path.
5. Standard can build an internal source catalog; the default and Lite match
   runtime CatalogLayout RA/Dec/ZP fields from external one-degree tiles.
6. Extract source stamps and a noise product using the selected path.
7. Publish source metadata/stamps and star-candidate products.

Missing optional sky tiles may yield no matches, but missing/unreadable required
chip/norm/product inputs use the MPI failure path. An explicitly invalid norm
skips the chip.

### Noise paths

In Standard, `NstampType` now selects the complete Stage-3 producer and
Stage-4/6 consumer contract:

- `NstampType=1` is the historical F77 blank-noise path. It scans the 5x5
  outer ring around the source in Fortran order, considers only edge-ring
  positions that satisfy the legacy defect-count and chip-edge rules, and
  retains the candidate with the smallest raw maximum. It does not apply the
  modern QC/random blank-stamp gates.
- `NstampType=2` is the current QC/random physical blank-stamp path and the
  Standard default. Candidate acceptance uses fixed geometry, amplifier, mask,
  local-sigma, MAD, and positive-tail gates, then takes the first complete
  passing candidate in the deterministic randomized search. It does not rank
  candidates by peak, MAD, RMS, or mask fraction.
- `NstampType=3` estimates signed local masked covariance power from a
  same-amplifier outer shell, excludes the central source/neighbor region, fits
  one plane, retains short lags, validates pair counts/sigma/negative power/
  imaginary residuals, and can synthesize correlated fill. This branch and
  `NoiseCovariance` are physically absent from Lite.

Types 1 and 2 publish real-space noise stamps that are Fourier-transformed by
downstream consumers; Type 3 already publishes Fourier noise power. Lite keeps
its fixed QC/random physical blank-stamp path and has no `NstampType` selector.

`ngal_max=2000` and `nstar_max=1000` are vector reservation hints, not
catalog caps. `n_user_max=200` remains a deliberate bright-detection
astrometric selection limit.

Focused regressions include `F77NoiseSelectionTest.cpp` for Type 1 and
`PowerProcessingTest.cpp` for the producer/consumer noise-product contract.
