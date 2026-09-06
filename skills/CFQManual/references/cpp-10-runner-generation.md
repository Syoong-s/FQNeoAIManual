# Production runner generation contract

Use this reference to generate or adapt Docker `.env`, HPC
`cpppipeline.env`, site initialization, or the checked Slurm runner. Start
from the packaged templates instead of inventing field names. Route a request
for one small job to [direct HPC mode](cpp-10-direct-hpc.md).

## Packaged templates

- `../templates/docker/.env.example`
- `../templates/runner/cpppipeline.env.example`
- `../templates/runner/site-env.example.sh`

These track the corresponding examples in the current `cpp_docker` tree.
`cpppipeline.env` is sourced as Bash: preserve indexed arrays such as
`HPC_MODULES=()`, `SRUN_ARGS=()`, and `HPC_EXTRA_BINDS=()` and preserve quoted
parameter expansions.

## Core runner fields

| Field | Contract |
|:---|:---|
| `CPP_SIF` | shared SIF path visible on every allocated node |
| `CPP_SOURCE_HOST/CONTAINER` | writable selected source bind, normally `/workspace/src_pipe` |
| `ASTROMETRY_CAT_HOST/CONTAINER` | required existing directory pair for the runner's fixed read-only bind |
| `SOURCE_CAT_HOST/CONTAINER` | required existing directory pair for the runner's fixed read-only bind |
| `FLAT_PATH_HOST/CONTAINER` | required existing directory pair for the runner's fixed read-only bind |
| `PROCESS_DATA_HOST/CONTAINER` | shared writable processing area |
| `CPP_EXPO_LIST_CONTAINER` | absolute legacy fallback exposure-list path |
| `CPP_EXECUTABLE` | absolute container path to `Fourier_Quad_Pipe` |
| `APPTAINER_CACHE_DIR/TMP_DIR` | sufficiently large shared writable paths |
| `MPI_LAUNCH_MODE` / `SLURM_MPI_TYPE` | exactly `srun` / `pmi2` for this runner |

Set `OCI_IMAGE_URI` or `CPP_DOCKER_ARCHIVE` according to acquisition, and set
`CPP_SIF_SHA256_EXPECTED` after the SIF sidecar is available. Image component
expectations must match the actual SIF.

## Phase-dependent paths

- The current production launcher always validates and binds the astrometry,
  source-catalog, and flat directory pairs above, even if a selected run does
  not consume all three. Point inactive pairs at harmless existing shared
  directories; do not leave them empty.
- Astrocat: add raw Gaia input and, if outside an existing writable bind, tile
  output through `HPC_EXTRA_BINDS`; set producer and consumer paths separately.
- Extcat: use `EXTCAT_INPUT_*` plus a writable output/source bind. Lite also
  needs `[lensing].source_cat`.
- Init: make science/DQ roots and writable output root visible.
- Main: make the configured astrometry/source catalogs and active Standard
  calibration paths agree with the already-present fixed bind destinations.
- Rearr/FD: use `REARR_OUTPUT_*`, `EXPOLIST_DIR_*`, or `FD_OUTPUT_*` only when
  their outputs lie outside the processing bind.

Runtime paths belong in the INI or supported CLI options and need not equal
compiled strings. The run-specific INI must itself be visible inside a bind;
placing it beside the selected source is the simplest option.

## Wrapper invariants

The supplied `cpppipeline.slurm`:

1. sources `cpppipeline.env` and optional `SITE_ENV_SCRIPT`;
2. validates its Bash arrays and absolute container paths;
3. requires `srun` plus `pmi2` and checks `srun --mpi=list`;
4. invokes `run-apptainer.sh --check` once;
5. verifies the executable and launches one checked container per rank;
6. forwards all supplied pipeline arguments unchanged, or uses
   `CPP_EXPO_LIST_CONTAINER` when none are supplied.

Do not load a host MPI through modules or pass broad host state into
`--cleanenv`. Preserve the runner's Slurm/PMI forwarding and
`OMPI_MCA_ess=pmi` behavior.

## Generation procedure

1. Determine Standard/Lite and the six phase switches.
2. Collect shared host paths only for those phases plus SIF/cache/tmp.
3. Copy templates, fill site values, and retain Bash array syntax.
4. Ensure INI paths use matching absolute container destinations.
5. Add separate astrocat or other exceptional paths with
   `HPC_EXTRA_BINDS=("host:container:mode")`.
6. Adjust `#SBATCH` resources in the Slurm file, not the env file.
7. Validate in order: runner check, compile, one-node smoke test, multi-node
   smoke test, representative `--config` pipeline job.

Report generated paths, variant/phases, unresolved placeholders, bind table,
Slurm resources, MPI mode, validation commands, and whether a rebuild is
required. Do not claim a remote submit or validation occurred unless it did.
