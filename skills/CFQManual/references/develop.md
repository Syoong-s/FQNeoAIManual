# Find the edit and a small test

Baseline `Fourier_Quad_Cpp` / `Fourier_Quad_Pipeline_Neo` v1.5.11, commit `0e74f28`. This tree ships `cpp_Standard` and `cpp_docker`. Check the target checkout first. In a source archive start in the directory containing `main.cpp`. Prefer the invoked code and tests if comments differ.

| Change | Follow this chain in cpp_Standard |
|---|---|
| Phase order, inputs, MPI startup | `main.cpp` → `src/RuntimeConfig.cpp` → `src/process_<name>/process_<name>.cpp` |
| INI key | `config/*.hpp` → `include/RuntimeConfig.hpp` → `makeDefaultRuntimeConfig`, `applyIniValue`, `validateRuntimeConfig` → consumer. Sync `pipeline.example.ini` and sibling `cpp_docker/schema.py`, `fqctl.py` |
| Stages / workers | `src/process_main/process_main.cpp` → stage file in the entry map. `src/general/MPIScheduler.cpp` dispatches 1-based jobs. Keep collective calls in the same order on all ranks |
| File layout | `config/pathconfig.hpp`, `include/general/OutputLayout.hpp`, `src/general/ExposureList.cpp` and init publication |
| FITS and buffers | `FitsIO.cpp`, `Universalblock.cpp` and `include/process_main/PowerCube.hpp`. Preserve validity gates, batch boundaries, axis order and row pairing |
| Changed catalog fields | Writers → `config/LensingConfig.hpp` indices → `src/CatalogLayout.cpp` → rearr and FD readers. Recheck both prefix modes |

Search by exact symbol or error. Compare outputs on the same exposure and CCD IDs. Record settings, ranks and RNG seeds. Random draws depend on execution order. For speed changes also compare elapsed time and peak memory per rank.

## Checkout tests

From `cpp_Standard/` GNU Make automatically includes `GNUmakefile` for these targets.

| Command | Scope |
|---|---|
| `make stage1-test` | SIP, astrometry capacity, defects and image kernels |
| `make main-science-test` | Runtime config, sky, source and noise contracts |
| `make stage5-selection-test` | PSF selection and morphology |
| `make pofk-stamp-test pofk-psf-test pofk-inference-test pofk-catalogue-test` | S3/5 photometry inputs, inference and catalog |
| `make architecture-test TEST_RANKS=2` | Serial and MPI paths, I/O, PSF, rearr and FD |
| `python3 -B tests/MainProcessSynthetic.py --compare-detection-sigma --local-noise` | Injected S1–5 comparison. Add `--external-targets` for projection. Requires NumPy, SciPy and Astropy |

Release ZIPs omit `tests/` and `GNUmakefile`. Their `Makefile` builds the executable and supports `clean`. Use a matching full checkout to run test targets. For deployment tests from the repository root use `python3 -B -m unittest discover -s cpp_docker/tests -p 'test_launcher.py'`.
