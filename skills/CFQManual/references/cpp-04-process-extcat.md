# process_extcat: External Catalog Repartitioning

## Purpose and placement

`process_extcat` is the second optional phase. It parses raw source catalogs,
optionally projects/reorders fields, and publishes deterministic one-degree
tiles consumed by the external-source branch. It runs once before the dataset
loop.

In Standard its output is the effective main source-catalog path. Lite keeps
producer `[extcat].output_directory` and consumer
`[lensing].source_cat` independent; set both when needed.

## Source

- `config/ExtCatConfig.hpp`, `config/pathconfig.hpp`
- `include/process_extcat/process_extcat.hpp`
- `src/process_extcat/process_extcat.cpp`
- `include/general/CatalogTileNaming.hpp`
- `include/CatalogLayout.hpp`, `src/CatalogLayout.cpp`

## Discovery and parser controls

Input is a directory of regular files. Discovery is recursive by default;
`filename_tokens` are case-sensitive basename-substring filters combined by
OR. Files and byte-range jobs are ordered deterministically.

Supported delimiters are automatic, whitespace, comma, and tab. Header mode is
automatic, present, or absent. Malformed rows either fail the phase or are
skipped. `chunk_mib` (default 64) controls newline-aligned MPI byte-range
tasks.

The output directory must not equal or lie below the input directory. Existing
output may be `fail` or `overwrite`. Publication uses staged shards and
rollback so a failed merge does not intentionally leave a mixed tile set.

## Column projection and named fields

Pass-through mode expects `total_columns` fields (default 18). Explicit mode
emits `input_columns` in the configured order. All configured identities are
raw one-based column numbers.

RA, Dec, and ZP are mandatory. The five magnitudes are optional: zero or
projection omission means absent. Named fields must be distinct and in range.
An explicit projection must retain each mandatory raw identity.

The startup `CatalogLayout` converts raw identities to effective projected
positions and derives every downstream offset. Never keep a historical absolute
FD/rearr column alongside a changed projection.

## Tiling and output

Coordinates must lie in RA [0,360] and Dec [-90,90]; exactly RA=360 wraps to
zero and Dec=90 enters the final band. The default build-time prefix is
`SOURCE_CAT_TILE_PREFIX="extern_"`. Names use the shared one-degree grammar,
for example:

`extern_RA_007_008_Dec_m03_m02.dat`

Each tile begins with a commented projected header (`# ...`) followed by
space-separated projected rows. The 0.1-degree grid belongs to
`process_rearr`; it is not the producer tile size.

## Runtime controls

Use `[extcat]` for the complete configuration. CLI provides input/output,
filename tokens, recursion, delimiter, header mode, projection, RA/Dec/ZP,
chunk size, malformed policy, and existing policy. Magnitude fields,
`total_columns`, and the explicit-coordinate flag are INI-only.

A standalone run must disable the other five phases. See
`cpp-03a-runtime-parameters.md` for exact keys and list-replacement rules.

## Validation boundary

This phase normalizes catalog syntax and field order; it does not generate the
survey catalog upstream or decide scientifically correct column identities.
Confirm the raw survey schema before configuring projection and named fields.
