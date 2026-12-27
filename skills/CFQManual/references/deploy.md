# Docker and Slurm

Use the source and `cpp_docker` from the same version. The image supplies the toolchain. Mount `cpp_Standard` and the INI. Keep source, configuration and outputs separate. Match paths recorded inside exposure lists to paths visible at execution.

## Managed runs

From the C++ repository root, `python3 cpp_docker/fqctl.py init` creates `cpp_docker/project.json`. For another location append `--json /path/project.json` to each subcommand.

1. Start with `project.example.json` or `project.full.example.json`. Version 1. `source` points to the Makefile directory. `run_directory` must sit outside it. Relative host paths resolve beside the JSON. Use a matching `image` and set `build_jobs`.
2. `mounts` maps each `host` to an absolute `container` directory, with `mode` ro for inputs or rw for outputs. `create=true` is for writable directories. `paths` uses keys such as `init.output_root` and **container** paths. Bind all archives, catalogs and outputs used by enabled phases. Reserve `/workspace/src_pipe` and `/fq-config` for the launcher.
3. Run `configure`. It generates `pipeline.ini` and `cpppipeline.env` together. Edit science settings **outside** the managed INI block, including explicit phase switches. Edit paths in JSON and rerun `configure`, which preserves science settings. The generated env is sourced as Bash. Use trusted files.
4. Run `check`. This checks explicit settings, paths and generation IDs offline. Verify compiled defaults and actual FITS inputs separately.

**Docker** — Use `pull` if needed, `build`, then `run`. Docker uses JSON `ranks` and runs MPI with `--config /fq-config/pipeline.ini`. Rebuild after source/header changes. Reconfigure after JSON changes.

**Slurm + Apptainer** — Set `hpc.sif` to a shared image and `hpc.runtime` to the site runtime. Set resources in the job script. `hpc.srun_args` handles placement only. From `cpp_docker/runner/`, using the absolute generated env path below.

- Validate with `bash run.sh --check "$env_file"`.
- Compile once with `bash build.sh "$env_file"` on one task.
- In the allocation invoke `bash run.sh "$env_file"` once. It launches its own `srun --mpi=pmi2` using Slurm's task count. `runtime.sh` forwards each task's PMI/Slurm variables. Avoid an outer launcher.

## Single job without fqctl

Use `../templates/runner/direct-pipeline.slurm.example` relative to this page. Supply the site allocation, pre-staged SIF, matching source tree, INI, input root and output root. In this template the INI uses `/input` and `/output`. Change bindings for other layouts. Build once before launch. Native Slurm can instead use the site's compatible MPI launcher with the binary and a **host** INI.
