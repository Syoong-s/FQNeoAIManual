# Runtime / Workflow Parameters

## Resolution model

The executable builds a default `RuntimeConfig`, applies `--config` INI
text transactionally, applies CLI overrides, validates the complete value on
every MPI rank, and freezes it in `RuntimeConfigStore`.

`compiled defaults < INI < CLI`

The INI sections are `[process]`, `[astrocat]`, `[extcat]`, `[init]`,
and `[lensing]`. This file covers the first four; see
`cpp-03b-main-parameters.md` for lensing.

## `[process]`

| INI key | CLI | Standard default | Lite default |
|---|---|---:|---:|
| `run_process_astrocat` | `--run-astrocat` | false | false |
| `run_process_extcat` | `--run-extcat` | false | false |
| `run_process_init` | `--run-init` | true | true |
| `run_process_main` | `--run-main` | true | true |
| `run_process_rearr` | `--run-rearr` | true | false |
| `run_process_fd` | `--run-fd` | true | false |
| `expo_list` | `--expo-list` | empty | empty |
| `rearr_output_directory` | `--rearr-output-dir` | `baked` | same |
| `rearr_output_base_directory` | `--rearr-output-base` | empty | same |
| `rearranged_expo_list_filename` | `--rearr-list-name` | `cat_gband_ori.list` | same |
| `rearranged_expo_list_directory` | `--rearr-list-dir` | empty | same |
| `fd_expo_list` | `--fd-expo-list` | empty | same |
| `fd_output_directory` | `--fd-output-dir` | `fdout` | same |
| `fd_output_base_directory` | `--fd-output-base` | empty | same |

At least one phase must be enabled. Astrocat and extcat run once before the
per-dataset loop. Empty output bases are resolved from the selected dataset
root.

## `[astrocat]`

| INI key | CLI | Standard compiled default | Lite compiled default |
|---|---|---|---|
| `input_directory` | `--astrocat-input` | empty | `Initialize::ASTROCAT_INPUT_DIRECTORY` (empty) |
| `output_directory` | `--astrocat-output` | compiled `ASTROMETRY_CAT` | empty |
| `add_header` | `--astrocat-add-header` | true | `Initialize::ASTROCAT_ADD_HEADER` (true) |
| `existing_policy` | `--astrocat-existing` | `fail` | `fail` |

`add_header=true` means input starts with data; `false` skips exactly one
input line. Existing policy is `fail` or `overwrite`. Input and output must
not overlap.

Astrocat output and `[lensing].astrometry_cat` are independent runtime fields.
Set both when the newly published tiles should be consumed in the same run.
Set `astrometry_cat_type=2` for the one-degree tile layout.

## `[extcat]`

| INI key | CLI | Default |
|---|---|---|
| `input_directory` | `--extcat-input` | empty |
| `output_directory` | `--extcat-output` | Standard: compiled `SOURCE_CAT`; Lite: empty |
| `filename_tokens` | `--extcat-contains` | empty (all regular files) |
| `recursive` | `--extcat-recursive` | true |
| `delimiter` | `--extcat-delimiter` | `auto` |
| `header_mode` | `--extcat-header` | `auto` |
| `malformed_policy` | `--extcat-malformed` | `fail` |
| `existing_policy` | `--extcat-existing` | `fail` |
| `chunk_mib` | `--extcat-chunk-mib` | 64 |
| `total_columns` | INI only | 18 |
| `use_explicit_columns` | implied by `--extcat-columns` | false |
| `input_columns` | `--extcat-columns` | 1..18 |
| `use_explicit_coordinate_columns` | INI only | false |
| `ra_column` | `--extcat-ra-column` | 5 |
| `dec_column` | `--extcat-dec-column` | 6 |
| `mag_g_column` | INI only | 7 |
| `mag_r_column` | INI only | 9 |
| `mag_i_column` | INI only | 11 |
| `mag_z_column` | INI only | 13 |
| `mag_y_column` | INI only | 15 |
| `zp_column` | `--extcat-zp-column` | 17 |

Delimiter values are `auto/whitespace/comma/tab`; header values are
`auto/present/absent`; malformed policy is `fail/skip`; existing policy is
`fail/overwrite`.

All column numbers in configuration are raw one-based identities. RA, Dec, and
ZP must be positive, distinct, and present in an explicit projection. A
magnitude value of zero marks that band absent; projection omission also makes
it unavailable. FD selects the first available retained band in
`i → z → r → g → y` order.

In Standard, `[extcat].output_directory` is also the effective main source
catalog and `--extcat-output` has final precedence. Lite has a separate
`[lensing].source_cat` consumer field; set it alongside extcat output when a
single invocation should publish and consume the same tiles.

## `[init]`

| INI key | CLI | Default |
|---|---|---|
| `science_root` | `--science-root` | selected variant's compiled path |
| `dq_root` | `--dq-root` | selected variant's compiled path |
| `output_root` | `--output-root` | selected variant's compiled path |
| `datasets` | `--dataset TARGET:PREFIX` | `gband:c4d_` |
| `contains` | `--contains` | `v1` |
| `existing` | `--existing` | `fail` |
| `f77_max_path` | `--f77-max-path` | 0 (disabled) |

Existing mode is `fail/resume/overwrite`. Dataset targets must be unique
single directory names; prefixes and filter tokens must be nonempty.
`contains` values are OR-matched against archive basenames.

The first explicit CLI list option replaces its configured list; later
occurrences append. Legacy `--target` and `--prefix` configure one dataset.
Archive suffix, `CCDNUM` keyword, DQ stem mapping, tile prefixes, and fixed
output-layout names are header-only settings.

## Lite compiled-default ownership

In Lite, edit `Initialize.hpp` for ordinary instrument, workflow, dataset,
path, catalog-schema, archive, and FITS defaults. The compatibility config
headers refer to those values. Per-run INI/CLI still overrides the copied
RuntimeConfig values without changing `Initialize.hpp`.
