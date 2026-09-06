# C++ Pipeline: Build & Run Guide

## Build

Required libraries are CFITSIO, FFTW3 double and float, Eigen3, LAPACK, and
BLAS. Use an MPI C++ wrapper with C++17 support.

```bash
cd cpp_Standard                 # or cpp_Lite
make -j4
./Fourier_Quad_Pipe --help
```

Common Make overrides:

```bash
make CXX=/path/to/mpicxx STACK_PREFIX=/opt/science-stack -j4
make STACK_PREFIX=/opt/science-stack \
     EIGEN_INCLUDE=/opt/eigen/include/eigen3 -j4
```

The live Makefiles expose only `all` and `clean`. `make` equals
`make all`. Run `make clean && make` after changing compiled configuration,
sources, compiler, ABI, or dependency stack. Files below `tests/` are focused
standalone regressions and require explicit compile/run commands; do not invent
Make test targets.

## Configure a run

Start from the template belonging to the selected variant:

```bash
cp pipeline.example.ini pipeline.ini
```

Runtime precedence is:

`compiled defaults < --config INI < CLI`

The sections are:

- `[process]`: six phase switches and downstream output/list paths;
- `[astrocat]`: raw Gaia input, independent tile output, header mode, and
  existing-output policy;
- `[extcat]`: source-catalog parsing, projection, named fields, and output;
- `[init]`: archive roots, datasets, filters, and publication policy;
- `[lensing]`: stage selection, paths, runtime branches, and geometry.

Lite accepts only the lensing fields that survive its fixed production path and
rejects Standard-only keys. Use `./Fourier_Quad_Pipe --help` as the exhaustive
CLI contract. INI supports additional lensing fields that intentionally have no
CLI spelling.

CLI options accept `--name value` and `--name=value`. Booleans accept
`true/false`, `1/0`, `yes/no`, and `on/off`. Duplicate scalars use the
last value. The first explicit CLI `--dataset`, `--contains`, or
`--extcat-contains` replaces the configured list; later occurrences append.
One bare path remains a legacy alias for `--expo-list`.

## Phase and primary CLI controls

| Phase | Switch | Key controls |
|---|---|---|
| astrocat | `--run-astrocat` | `--astrocat-input/output/add-header/existing` |
| extcat | `--run-extcat` | `--extcat-input/output/contains/recursive/delimiter/header/columns/ra-column/dec-column/zp-column/chunk-mib/malformed/existing` |
| init | `--run-init` | `--science-root`, `--dq-root`, `--output-root`, `--dataset`, `--contains`, `--existing`, `--f77-max-path` |
| main | `--run-main` | `--expo-list`; stage/branch/path/geometry values are in `[lensing]` |
| rearr | `--run-rearr` | `--rearr-output-dir/base`, `--rearr-list-name/dir` |
| FD | `--run-fd` | `--fd-expo-list`, `--fd-output-dir/base` |

Global controls are `--config PATH` and `--help`. Six phase switches must
not all be false. `process_fd` currently requires `ext_cat=1`. Stage 9
(factor 23) requires Stage 8 (factor 19).

## Catalog producer paths

Astrocat producer and consumer paths are independent at runtime. To generate and
consume the same new Gaia tiles in one invocation, set both:

```ini
[astrocat]
output_directory = /data/catalogs/gaia_tiles

[lensing]
astrometry_cat_type = 2
astrometry_cat = /data/catalogs/gaia_tiles
```

In Standard, `[extcat].output_directory` is also the effective source-catalog
directory and `--extcat-output` has final precedence. Lite keeps producer
`[extcat].output_directory` and consumer `[lensing].source_cat` independent;
set both when one run should publish and then consume the same tiles.

## Run modes

All examples use MPI because the driver owns MPI initialization. `-np 1` is a
valid small smoke run.

### Configured run

```bash
mpirun -np 8 ./Fourier_Quad_Pipe --config pipeline.ini
```

### Gaia catalog only

```bash
mpirun -np 4 ./Fourier_Quad_Pipe \
  --run-astrocat true --run-extcat false --run-init false \
  --run-main false --run-rearr false --run-fd false \
  --astrocat-input /data/raw_gaia \
  --astrocat-output /data/catalogs/gaia_tiles \
  --astrocat-add-header true --astrocat-existing fail
```

`add_header=true` means raw files start with data. `false` skips exactly one
input header. Published tiles always contain `RA    DEC`.

### External catalog only

```bash
mpirun -np 4 ./Fourier_Quad_Pipe \
  --run-astrocat false --run-extcat true --run-init false \
  --run-main false --run-rearr false --run-fd false \
  --extcat-input /data/raw_sources \
  --extcat-output /data/catalogs/source_tiles
```

Both catalog producers publish one-degree tiles. Astrocat rejects overlap in
either direction; extcat requires its output not to equal or lie below input.

### Initializer only

```bash
mpirun -np 8 ./Fourier_Quad_Pipe --config pipeline.ini \
  --run-astrocat false --run-extcat false --run-init true \
  --run-main false --run-rearr false --run-fd false \
  --science-root /data/science --dq-root /data/dq \
  --output-root /data/work --dataset gband:c4d_ --contains v1
```

### Main only

```bash
mpirun -np 8 ./Fourier_Quad_Pipe --config pipeline.ini \
  --run-astrocat false --run-extcat false --run-init false \
  --run-main true --run-rearr false --run-fd false \
  --expo-list /data/work/expo_gband.list
```

Without `--expo-list`, downstream-only mode derives
`<output_root>/expo_<target>.list` when the dataset is unambiguous. One explicit
list cannot serve multiple downstream-only datasets.

### Rearrangement only

```bash
mpirun -np 8 ./Fourier_Quad_Pipe --config pipeline.ini \
  --run-astrocat false --run-extcat false --run-init false \
  --run-main false --run-rearr true --run-fd false \
  --expo-list /data/work/expo_gband.list
```

### FD only

```bash
mpirun -np 8 ./Fourier_Quad_Pipe --config pipeline.ini \
  --run-astrocat false --run-extcat false --run-init false \
  --run-main false --run-rearr false --run-fd true \
  --expo-list /data/work/expo_gband.list \
  --fd-expo-list /data/work/cat_gband_ori.list
```

If `fd_expo_list` is empty, the driver resolves the rearranged-list filename
relative to the configured list directory or selected exposure-list parent.

### Dataset chain

```bash
mpirun -np 16 ./Fourier_Quad_Pipe --config pipeline.ini \
  --run-init true --run-main true --run-rearr true --run-fd true
```

When init is enabled, downstream phases always use the list it just published,
not a stale external list.

## Exposure-list format

A top-level exposure list contains one per-exposure chip-list path per nonblank
record. A trailing legacy chip count is accepted, and quoted paths are
supported. Each per-exposure list contains Science image paths whose basenames
end in the physical `_<CCDNUM>` suffix.

## Data compatibility and failure behavior

- Initializer schema 3 and downstream products use physical positive
  `CCDNUM`; older continuously numbered output trees are incompatible.
- Default complete rows contain 49 fields, not 48.
- Header-only catalogs are valid zero-row products.
- A deliberately invalid Stage-1 norm sentinel skips the chip in dependent
  stages.
- Missing, unreadable, truncated, or malformed required `process_main`
  products stop the MPI job rather than silently creating partial scientific
  output. Rearr and FD have their separately documented skip policies.

## Slurm and containers

Use the site's supported launcher. The supplied production container runner
requires `srun --mpi=pmi2` and launches one Apptainer process per rank. The
image provides the toolchain, not the C++ source or `pipeline.ini`; bind both
when needed. See `cpp-10-deployment.md`.

## Common pitfalls

- Using the Standard INI with Lite without removing Standard-only lensing keys.
- Setting only astrocat output while leaving the main astrometry consumer on a
  different directory/layout.
- Supplying host paths inside container-executed INI/CLI arguments.
- Reusing schema-2/sequential-chip or 48-column products.
- Enabling Stage 9 without Stage 8.
- Treating `nstar_max`/`ngal_max` as storage caps; they are reservation
  hints in current dynamic containers.
