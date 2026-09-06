# `process_rearr`: spatial catalog rearrangement

## Role and order

`process_rearr` is the fifth of six pipeline phases. It runs once per dataset
after `process_main`, reads the per-exposure `_all.cat` catalogs, partitions
their complete rows spatially, and publishes a new catalog list for
`process_fd`. It may also run independently against existing Stage-9 outputs.

Source of truth:

| File | Responsibility |
|:---|:---|
| `src/process_rearr/process_rearr.cpp` | input discovery, MPI redistribution, output publication |
| `src/process_rearr/CatalogRearranger.cpp` | exact-width parsing, sky tiles, weighted k-d partitioning, row ordering |
| `include/process_rearr/*.hpp` | phase and partitioner interfaces |
| `config/ProcessRearrConfig.hpp` | compile-time partition and error-policy constants |
| `config/pathconfig.hpp` | compiled output-name fallbacks |

## Input contract

For each exposure-list entry, the phase derives the corresponding
per-exposure list and uses its first chip entry to locate `_all.cat`. Every
data row must contain exactly the width returned by the resolved rearr schema,
must contain only finite numeric values, and must have no trailing columns.

With `ext_cat=1`, a complete row is:

```text
[effective external fields] [EXPO_NUM] [CCD_NUM] [29 Stage-9 payload fields]
```

Thus the row width is `external_width + 31`. The default pass-through external
width is 18, so the default row contains **49 columns**. Under explicit
projection, the external prefix and all downstream offsets change together.
`CatalogLayout`/`RearrCatalogSchema` is authoritative; do not hard-code legacy
48-column offsets.

Standard also permits `ext_cat=0`. In that case the fixed internal schema is
`[EXPO_NUM] [CCD_NUM] [29 payload fields]`, or 31 columns. Lite fixes the
external-catalog path structurally and does not expose `ext_cat`.

Missing catalogs and malformed rows follow the compile-time policies
`SKIP_MISSING_CATALOGS` and `SKIP_MALFORMED_ROWS` (both `true` by default).
If the relevant policy is false, the failure is collective.

## Algorithm

1. Read and validate catalogs in parallel while retaining complete rows.
2. Accumulate source counts on a full-sky 0.1-degree RA/Dec grid.
3. Choose approximately `ceil(total_rows / 500000)` partitions. A header-only
   input still creates one logical empty partition.
4. Build weighted k-d partitions from indivisible sky tiles, alternating Dec
   and RA split axes.
5. Redistribute complete rows with MPI `Alltoallv`.
6. Sort each non-empty partition by Dec, then RA, with stable source keys as
   deterministic tie breakers.
7. Publish partition catalogs, a summary, and a recursively generated catalog
   list for the final phase.

The sky-index code applies the current F77-compatible single-step RA wrap and
pole clamping. It is not a general spherical-coordinate normalizer.

## Outputs

```text
<resolved rearr output>/
├── subcat_000001.cat
├── subcat_000002.cat
├── ...
└── catalog_summary.txt
```

Partition IDs are one-based and zero-padded to at least six digits. Only
non-empty partition files are written, their shared input header is copied,
and an existing same-name file is truncated. `catalog_summary.txt` records
global/partition counts and coordinate bounds.

After publication, the phase recursively scans the output tree for `.cat`
files, excludes directories named `Large_Field`, sorts absolute paths, and
writes the rearranged exposure list (default `cat_gband_ori.list`). The final
phase uses this list when `fd_expo_list` is empty.

## Runtime paths

These values live in `[process]` and may also be overridden by their CLI
equivalents:

| Runtime field | Compiled fallback | Meaning |
|:---|:---|:---|
| `rearr_output_directory` | `baked` | output directory or name |
| `rearr_output_base_directory` | empty | base; empty means dataset root |
| `rearranged_expo_list_filename` | `cat_gband_ori.list` | published list filename |
| `rearranged_expo_list_directory` | empty | list directory |

An absolute output directory wins directly. Otherwise it is joined to the
configured base, and an empty base resolves from the current dataset root.
See [rearr/FD parameters](cpp-03c-rearr-fd-parameters.md) for the complete
runtime and compile-time parameter map.

## Compile-time defaults

| Constant | Value |
|:---|:---:|
| `SKY_GRID_DEGREES` | `0.1` |
| `RA_BIN_COUNT` / `DEC_BIN_COUNT` | `3600` / `1800` |
| `SKY_TILE_COUNT` | `6480000` |
| `TARGET_SUBCAT_ROWS` | `500000` |
| `SUBCAT_PREFIX` / extension | `subcat_` / `.cat` |
| `SUBCAT_ID_WIDTH` | `6` |
| `SUMMARY_FILENAME` | `catalog_summary.txt` |
| `OUTPUT_PRECISION` / `SUMMARY_PRECISION` | `10` / `4` |
