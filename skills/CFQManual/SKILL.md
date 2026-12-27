---
name: CFQManual
description: Use for Fourier_Quad_Cpp (Fourier Quad Pipeline Neo) architecture, INI, CCD processing, PSF, shear, POFK, FD, deployment and edits. 适用于参数、掩膜、找源、选星和测光。
---

# Fourier Quad C++ · v1.5.11

Work in `cpp_Standard/`. `main.cpp` drives the MPI executable `Fourier_Quad_Pipe`. Use this map or one named page under `references/`. Check live settings before edits.

## Six phases

`[process]` switches `run_process_<name>` default off. Find each phase in `src/process_<name>/`.

- Once — `astrocat` tiles Gaia, `extcat` tiles external sources (`tiles.md`).
- Per dataset — `init` extracts CCDs and writes lists (`init.md`) → `main` measures exposures → `rearr` partitions catalogs by sky (`rearr.md`) → `fd` tests shear against field distortion (`fd.md`, requires `ext_cat=1`).

## Inside main

`[lensing] process_stage` is a product of primes. Stages run in order. Supply upstream products for skipped stages. Entries are `.cpp` files in `src/process_main/`.

| Stage | Prime | Work → product | C++ entry | Page |
|---|---|---|---|---|
| 1 | 2 | Sky, mask, Gaia matches → Norm | PreProcess | sky.md |
| 2 | 3 | Astrometry → Head | Astrometry | sky.md |
| 3 | 5 | Detect → sources, sky stamps, star candidates | SourceExtractor | sources.md |
| 4 | 7 | Candidate FFT → star power | FourierTransformSt1 | psf.md |
| 5 | 11 | Select stars → StarInfo, PSF | PSFModel | psf.md |
| 6 | 13 | Source FFT → source power | FourierTransformSt2 | shear.md |
| 7 | 17 | PSF-corrected shear → 24 fields | ShearMeasurement | shear.md |
| 8 | 19 | Optional photometry from 3 + 5 | POFKStage | pofk.md |
| 9 | 23 | Exposure diagnostics → Chi2 | ExposureInfo | rows.md |
| 10 | 29 | Combine 7 + 9 → `*_all.cat` | CatalogCombiner | rows.md |

Default `340510170` skips 8. All ten `6469693230`. Stage 10 needs 9 in the same run (`667` together).

## Settings and actions

- S3 detection uses INI `detection_sigma_type`. Noise stamps use header `NstampType`.
- S5 star selection uses header `PsfGroupingType`. The model uses INI `psf_type`.
- From the **skill directory** run `python3 scripts/lookup.py NstampType projected_sigma_tau` with your keys for defaults, location and conditions. Or use `--stages 3 4 5` and `--decode 667`. Read only the results. Without Python search matching lines in `references/parameters.tsv`.
- Build, MPI, INI and restarts → `run.md`. The binary accepts only `--config PATH`.
- Docker or Slurm → `deploy.md`. Code and tests → `develop.md`.
