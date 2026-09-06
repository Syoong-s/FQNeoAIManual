# process_astrocat: Gaia Catalog Repartitioning

## Purpose and placement

`process_astrocat` is the first optional phase. It reads raw two-column Gaia
catalog files, removes coordinate duplicates, and publishes deterministic
one-degree tiles for the Type-2 astrometry reader. It runs once before
`process_extcat` and before the dataset loop.

Producer output is independent from the `process_main` consumer path. To use
new tiles immediately, also point `[lensing].astrometry_cat` at them; Standard
must select `astrometry_cat_type=2`. Lite always uses the one-degree layout.

## Source

- `config/AstroCatConfig.hpp`, `config/pathconfig.hpp`
- `include/process_astrocat/process_astrocat.hpp`
- `src/process_astrocat/process_astrocat.cpp`
- `include/general/CatalogTileNaming.hpp`
- `tests/AstroCatProcessTest.cpp`

## Runtime configuration

| INI key | CLI | Values |
|---|---|---|
| `[process].run_process_astrocat` | `--run-astrocat` | boolean |
| `[astrocat].input_directory` | `--astrocat-input` | required when enabled |
| `[astrocat].output_directory` | `--astrocat-output` | required when enabled |
| `[astrocat].add_header` | `--astrocat-add-header` | true: data starts immediately; false: skip one line |
| `[astrocat].existing_policy` | `--astrocat-existing` | `fail` or `overwrite` |

Input and output are normalized absolute paths and must be distinct and
non-nested in either direction. Only direct regular files under the input
directory are discovered, in lexical order.

## Processing contract

1. Dynamic MPI scheduling reads complete input files.
2. Comma and whitespace separators are accepted. Lines without two readable
   doubles are skipped.
3. Coordinates are assigned to integral-degree tiles; exactly RA=360 becomes
   zero and Dec=90 is placed in [89,90].
4. Rows are redistributed to deterministic tile owners.
5. Exact or one-ULP-neighbor RA/Dec pairs are deduplicated, including across
   integer tile boundaries.
6. Each nonempty owned tile is written once in deterministic coordinate order.

The expected physical domain is RA [0,360] and Dec [-90,90]. Supply validated
Gaia coordinates; unlike extcat, this parser does not expose a malformed-row
policy or general schema projection.

## Output

The build-time prefix is `ASTROMETRY_TILE_PREFIX` (default `astra_`). The
canonical name is:

`astra_RA_<lower>_<upper>_Dec_<signed-lower>_<signed-upper>.dat`

Example: `astra_RA_007_008_Dec_m03_m02.dat`.

Every file begins with exactly `RA    DEC` and writes doubles at round-trip
precision. Only nonempty tiles are created.

With `existing_policy=fail`, any generated tile already present stops the
phase. Overwrite delays deletion until read/redistribution/deduplication
succeeds, removes only filenames matching the configured tile grammar, and
preserves unrelated files. A write failure cleans partial generated tiles.

## Focused validation

Compile and run `tests/AstroCatProcessTest.cpp` explicitly with the variant's
normal sources/libraries. It covers header behavior, ULP and boundary
deduplication, tile edges, literal prefixes, overwrite cleanup, and independent
paths. The Makefile has no test target.

