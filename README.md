# CFQManual

[中文](README.zh-CN.md) · [Skill entry](skills/CFQManual/SKILL.md) · [Changes](CHANGELOG.md)

Manual **1.6.0** targets [Fourier Quad Pipeline Neo v1.5.11](https://github.com/Syoong-s/Fourier_Quad_Pipeline_Neo/tree/v1.5.11) (`Fourier_Quad_Cpp`, `0e74f28`). The manual and program are versioned separately.

The entry page maps six phases and ten main stages to products, source files and short topic pages. For a parameter, the lookup returns the shipped default, INI key or build requirement, C++ declaration, effect and relevant page. It works offline without a checkout. Check the actual build and INI for site overrides.

## Choose one installation

| Package | How to use |
|---|---|
| `CFQManual-plugin-1.6.0.zip` or `.tar.gz` | Extract the complete folder. Codex and Claude plugin name stays `CFQManual`. In Codex invoke `$CFQManual`. |
| `cfq-manual-1.6.0.zip` | For standalone skill clients requiring a lowercase name, place its single `cfq-manual/` folder in the client's skills directory. Invoke `$cfq-manual` where supported. |

Both packages use the same manual. Neither installs hooks or the C++ program. For an extracted plugin, run `codex plugin marketplace add /path/to/CFQManual-plugin-1.6.0` then `codex plugin add CFQManual@CFQManual-plugin`, or `claude --plugin-dir /path/to/CFQManual-plugin-1.6.0`. The marketplace repository is `Syoong-s/FQNeoAIManual`.

## Query only what you need

From [the skill directory](skills/CFQManual), with Python 3.8+ (standard library, tested on 3.12.13). No compilation needed.

```sh
python3 scripts/lookup.py NstampType projected_sigma_tau
python3 scripts/lookup.py chi2_thresh
python3 scripts/lookup.py --stages 3 4 5
python3 scripts/lookup.py --decode 667
```

For instance, `chi2_thresh` returns both the catalog and FD cuts. Qualify with `FDConfig::chi2_thresh` to narrow it down. Without Python search matching lines in [parameters.tsv](skills/CFQManual/references/parameters.tsv). Labels distinguish runtime keys, rebuilds, derived and fixed values and unused declarations.

For batch jobs see [deployment](skills/CFQManual/references/deploy.md). The direct template uses Bash 5 (tested with 5.3.9), Apptainer (tested with 1.5.3), a matching SIF and the site's Slurm PMI2 launcher. Example from the skill directory, with shared paths and an INI using `/input` and `/output`, is `sbatch templates/runner/direct-pipeline.slurm.example /shared/fq.sif /shared/cpp_Standard /shared/run.ini /shared/input /shared/output`. Adapt the site directives first.

## Maintain and verify

From this repository root, use the same Python locally or on Linux/HPC.

```sh
python3 -B tests/check_manual.py
python3 -B tests/check_manual.py --cpp-standard ../Fourier_Quad_Cpp/cpp_Standard
python3 tools/pack_skill.py cfq-manual.zip
```

The first command checks lookups, stage selection and an isolated portable package. The second also compares the supplied checkout's example, parser keys, header symbols and literal defaults. Check derived expressions and behavior against source when upgrading. The last writes a new ZIP and refuses to overwrite one.

Edit only `skills/CFQManual/` for manual content. The portable export adapts the invocation name. A `v*` tag matching both plugin manifests runs the [release workflow](.github/workflows/release.yml), packaging both formats and SHA256 checksums.

[MIT license](LICENSE)
