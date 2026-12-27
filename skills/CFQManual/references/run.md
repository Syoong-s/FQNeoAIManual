# Native run and restart

Work in `cpp_Standard/`. `make -j4` builds `Fourier_Quad_Pipe` with C++17, MPI, CFITSIO, FFTW3 (float + double), Eigen3, BLAS and LAPACK. For nonstandard installs pass `STACK_PREFIX=/prefix` and/or `EIGEN_INCLUDE=/path/to/eigen3`. Limit BLAS/OpenMP threads per rank to the allocation.

`mpirun -np 2 ./Fourier_Quad_Pipe --config /work/run.ini` also works with one rank. Rank 0 reads and broadcasts the INI. Each rank parses, validates and freezes `RuntimeConfigStore`. Main schedules exposures within each enabled stage, synchronizing between stages. Rank 0 dispatches work or runs locally without workers.

## Small example

From a prepared exposure list, run Stages 1–5 with blind detections, existing DQ and Gaia tiles. Replace paths and match camera geometry.

```ini
[process]
run_process_main = true
expo_list = /work/expo_rband.list

[lensing]
process_stage = 2310
ext_cat = 0
astrometry_cat = /work/gaia
include_mask = 2
```

- `--config PATH` or `--config=PATH` once. No implicit INI. Without overrides the stock build disables all phases, so validation fails. No per-option CLI flags.
- `config/*.hpp` → explicit INI entries in file order. `pipeline.example.ini` is a commented key list. Omit a key to inherit. An active blank is a value or an error. Repeated sections work. Section/key case is ignored. Quote paths containing `#` or `;`. Unknown keys fail.
- `[section].key` in lookup output means `key = value` **under** `[section]`. For a rebuild entry edit its header and run `make`. No `[fd]` or `[rearr]` sections. Check the actual INI and build headers or archived build settings. An unknown executable has no config-dump flag. Label stock defaults as such.
- Stock main expects Gaia, external targets (`ext_cat=1`) and DQ (`include_mask=2`). Camera defaults are 2046 × 4094 pixels, 0.2628 arcsec/pixel, two amplifier halves. Check `chipnx`, `chipny`, `pixel_size`, `ccd_split` and `nmax_chip`. A single CCD can have a large physical ID.

## Where to restart

For a replay, match lists, layout, options and revision. When testing changes isolate outputs and keep a compatible copy of any inputs you reuse. Check upstream files before a partial run.

| Change | First work to repeat |
|---|---|
| Sky, mask, SIP, shared `source_thresh` or `area_thresh` | S1 then dependent stages |
| Detection, projection, noise | S3, then both star and source paths |
| Fitted star selection | S5 from S4 power, then S7, S9+10 and optionally S8 |
| Photometry redistribution only | S8 from S3 and S5 |
| Recombine existing shear | S9+10 with `667` and original inputs |
| FD selection only | `run_process_fd` on compatible rearranged rows |

A positive `process_stage` activates only divisible primes. `223092870` ends at S9. Keep `run_process_main=true` for stage work. `init.existing=resume` handles extraction only.
