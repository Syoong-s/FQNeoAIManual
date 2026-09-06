# Docker and HPC deployment

## Deployment contract

`cpp_docker/` builds an x86_64 Rocky Linux 8.10 toolchain/runtime image. The
image contains G++ 12.3.0, OpenMPI 4.1.8 with Slurm PMI2 support, CFITSIO
4.6.4, FFTW 3.3.11, Eigen 3.4.0, LAPACK 3.11.0, and OpenBLAS 0.3.33.

The image deliberately does **not** contain `cpp_Standard`, `cpp_Lite`, a
run-specific INI, observation data, catalogs, or outputs. Bind the selected
source tree and data paths at runtime. A source or compile-time header change
requires rebuilding `Fourier_Quad_Pipe`; it does not require rebuilding the
SIF unless the toolchain image changed.

Use:

- local Docker/Compose for a reproducible local build and run;
- the checked `cpp_docker/runner/` workflow for reusable production Slurm;
- [direct HPC mode](cpp-10-direct-hpc.md) for a compact single-job deployment.

## Local Docker

The current files are `Dockerfile`, `compose.yaml`, `compose.optional.yaml`,
`.env.example`, `pixi.toml`/`pixi.lock`, verification scripts, and provenance
notices.

```bash
cd cpp_docker
cp .env.example .env
# Edit the selected source and phase-required host/container paths.
docker build --platform linux/amd64 --target runtime \
  --build-arg BUILD_JOBS=4 \
  -t cpppipeline-dev:gxx12.3-openmpi4.1.8-pmi2 .
bash scripts/verify-image.sh cpppipeline-dev:gxx12.3-openmpi4.1.8-pmi2
docker compose run --rm FourierQuad-CPP
```

Inside the container:

```bash
make -C /workspace/src_pipe -j4
cp /workspace/src_pipe/pipeline.example.ini \
   /workspace/src_pipe/pipeline.ini
# Edit pipeline.ini so every path is a container path.
mpirun -np 4 /workspace/src_pipe/Fourier_Quad_Pipe \
  --config /workspace/src_pipe/pipeline.ini
```

The base Compose file binds source, astrometry/source catalogs, flat
calibration, and writable processing data. `compose.optional.yaml` adds the
science root, DQ root, raw extcat input, independent rearr output, exposure-list
directory, and FD output. Include optional mounts only when selected phases
need them.

`process_astrocat` has independent raw-input and tile-output paths. Place them
under existing suitable binds or add a small Compose override: raw input is
read-only and output must be writable. Its output does not rewrite the
`[lensing].astrometry_cat` consumer. Standard also needs
`astrometry_cat_type=2` to consume the generated one-degree tiles; Lite uses
that layout directly.

All effective paths come from `RuntimeConfig`: compiled fallbacks, then INI,
then CLI. They no longer need to match a compile-time path string. Lite still
keeps `[extcat].output_directory` and `[lensing].source_cat` independent;
configure both if one invocation produces and consumes the same tiles.

## Production Slurm/Apptainer runner

The current runner contains:

| File | Role |
|:---|:---|
| `cpppipeline.env.example` | executable Bash configuration template |
| `build-sif.slurm` / `pull-sif.sh` | archive conversion or registry acquisition |
| `compile-pipeline.slurm` | build the mounted source once |
| `mpi-smoke-test.slurm` | one-/multi-node PMI2 test |
| `cpppipeline.slurm` | production job wrapper |
| `run-apptainer.sh` | checked bind/environment launcher |
| `inspect-cluster-mpi.sh` | read-only cluster compatibility audit |
| `site-env.example.sh` | optional site initialization |

The supported boundary is:

```text
srun --mpi=pmi2 -> run-apptainer.sh
                  -> apptainer exec --cleanenv -> Fourier_Quad_Pipe
```

The cluster must provide x86_64 nodes, `pmi2` in `srun --mpi=list`,
Apptainer/Singularity, a shared filesystem visible at identical paths, and
routable inter-node TCP. Do not load a host OpenMPI into the application.

```bash
bash inspect-cluster-mpi.sh
cp cpppipeline.env.example cpppipeline.env
# Edit shared paths and site settings.
bash run-apptainer.sh --check
sbatch compile-pipeline.slurm
sbatch --nodes=1 --ntasks=2 --ntasks-per-node=2 mpi-smoke-test.slurm
sbatch mpi-smoke-test.slurm
sbatch cpppipeline.slurm \
  --config /workspace/src_pipe/pipeline.ini
```

Arguments after `cpppipeline.slurm` are forwarded unchanged. With no
arguments, the wrapper passes `CPP_EXPO_LIST_CONTAINER` as the legacy
exposure-list argument. Prefer an explicit `--config` for reproducible new
runs; the INI may live in the mounted source tree or any other bind.

The runner has fixed first-class binds for source, astrometry/source catalogs,
flat calibration, processing data, and its documented optional phase paths.
Add files not represented by those variables—such as a separate raw Gaia
directory and astrocat output outside processing data—through
`HPC_EXTRA_BINDS=("host:container:ro" "host:container:rw")`.

## Production validation order

1. Acquire/build one shared SIF and record its SHA256 sidecar.
2. Run `run-apptainer.sh --check`.
3. Compile the mounted source once; never let concurrent jobs clean/build it.
4. Run one-node and then multi-node smoke tests.
5. Submit a representative pipeline job with the intended INI and binds.

See [runner generation](cpp-10-runner-generation.md) when creating site files
from the packaged templates.
