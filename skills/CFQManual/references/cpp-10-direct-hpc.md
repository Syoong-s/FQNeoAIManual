# Direct HPC Slurm deployment

Use this path when the user wants a compact, directly runnable Slurm job rather
than the complete production validation stack. Preserve the actual image,
source-bind, runtime-config, and PMI2 contracts even when the script is short.

## Required facts

- The SIF contains the toolchain, not the pipeline source or INI.
- Bind `cpp_Standard` or `cpp_Lite`, normally at `/workspace/src_pipe`.
- Compile once before `srun` if the executable is absent. Rebuild after a
  source or compile-time config change; clean only when requested or necessary.
- All ranks must see the same SIF, source, configuration, inputs, and outputs.
- Launch one container per rank with `srun --mpi=pmi2`; do not launch with a
  host OpenMPI.

## Image acquisition

Acquire one SIF before MPI launch, not once per rank:

```bash
apptainer pull "$CPP_SIF" "docker://$OCI_IMAGE_URI"
# or, for an existing Docker archive supported by the site runtime:
apptainer build "$CPP_SIF" "docker-archive:$CPP_DOCKER_ARCHIVE"
```

Skip acquisition when the user supplies a valid existing SIF. If compute
nodes cannot reach the registry, stage it from a login node or shared archive
instead of putting a doomed pull in the job.

## Phase-driven binds

| Phase | Required path categories |
|:---|:---|
| astrocat | raw two-column Gaia input (`ro`) and one-degree tile output (`rw`) |
| extcat | raw external catalog (`ro`) and tiled output (`rw`) |
| init | science/DQ archives (`ro`) and processing root (`rw`) |
| main | processing root, configured astrometry/source catalogs, and active Standard calibration paths |
| rearr | processing root; independent output/list binds only when placed elsewhere |
| FD | rearranged list/catalogs and independent FD output only when placed elsewhere |

Producer and consumer paths are not all coupled. Astrocat output and
`[lensing].astrometry_cat` are independent. Standard must use
`astrometry_cat_type=2` for produced one-degree tiles. Standard uses extcat
output as its effective external source directory, whereas Lite requires its
separate `[lensing].source_cat` to be set as well.

Keep host and container paths explicit, and put container paths—not host
paths—in `pipeline.ini`. The source bind may carry `pipeline.ini`; otherwise
bind the INI separately read-only.

## Compile once

```bash
apptainer exec --cleanenv --no-home \
  --bind "$CPP_SOURCE_HOST:$CPP_SOURCE_CONTAINER:rw" \
  "$CPP_SIF" \
  make -C "$CPP_SOURCE_CONTAINER" -j"$BUILD_JOBS"
```

The source and resulting executable must be on shared storage. Do not compile
inside every rank.

## Pipeline arguments

Prefer one INI plus only intentional CLI overrides:

```bash
PIPELINE_ARGS=(
  --config "$CPP_SOURCE_CONTAINER/pipeline.ini"
  --run-astrocat false
  --run-extcat false
  --run-init true
  --run-main true
  --run-rearr false
  --run-fd false
)
```

Precedence is `compiled defaults < INI < CLI`. All six phase switches should
be considered explicitly when a generated script is meant to document its
scope. For a downstream-only run, supply `[process].expo_list`/`--expo-list`
or the compatible single positional list. When init runs, the driver uses the
list it generates for the dataset; do not invent a positional list.

## Clean PMI2 launch

When using `--cleanenv`, compactly forward scheduler/PMI state and request the
container's PMI ESS component:

```bash
MPI_ENV_ARGS=()
while IFS='=' read -r name value; do
    case "$name" in
        SLURM_*|PMI_*|PMI2_*) MPI_ENV_ARGS+=(--env "$name=$value") ;;
    esac
done < <(env)
MPI_ENV_ARGS+=(--env OMPI_MCA_ess=pmi)

srun --mpi=pmi2 \
  apptainer exec --cleanenv --no-home \
  "${MPI_ENV_ARGS[@]}" "${BIND_ARGS[@]}" \
  --pwd "$PROCESS_DATA_CONTAINER" \
  "$CPP_SIF" "$CPP_EXECUTABLE" "${PIPELINE_ARGS[@]}"
```

Keep `BIND_ARGS` and `PIPELINE_ARGS` as Bash arrays so repeated flags and paths
remain quoted. The packaged starting points are
`../templates/runner/direct-pipeline.slurm.example` and
`../templates/runner/direct-hpc.env.example`.

## Generation checklist

1. Use supplied site partition/account/resources; do not invent cluster policy.
2. Select variant and exact phases.
3. Resolve existing SIF, OCI pull, or archive conversion.
4. Add only phase-required binds, with correct `ro`/`rw` modes.
5. Ensure an edited `pipeline.ini` is visible inside the container.
6. Compile once if required, then launch through PMI2.
7. If asked to deploy remotely and access exists, submit and report the real
   job ID/status; otherwise report only the generated file and submit command.

Direct mode may omit checksums, image-identity assertions, helper scripts, and
smoke jobs. It should retain short failure checks such as `set -euo pipefail`,
runtime availability, source existence, and output-directory creation.
