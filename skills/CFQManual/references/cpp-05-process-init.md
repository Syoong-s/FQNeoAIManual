# process_init: Archive Initializer

## Purpose

`process_init` discovers compressed Science and DQ archives, reads them in
place with CFITSIO, extracts usable two-dimensional chip HDUs, publishes
pipeline lists, creates fixed downstream directories, and writes a durable
manifest. It runs per configured dataset.

## Source

- `config/InitConfig.hpp`, `config/pathconfig.hpp`
- Lite compiled defaults: `Initialize.hpp`
- `include/process_init/FitsExtractor.hpp`, `src/process_init/FitsExtractor.cpp`
- `include/process_init/Initializer.hpp`, `src/process_init/Initializer.cpp`
- `src/process_init/process_init.cpp`
- `include/general/OutputLayout.hpp`
- focused `InitializerCCDNUMTest` and `InitializerPublicationCCDNUMTest`

## Configuration

Runtime `[init]` fields are `science_root`, `dq_root`, `output_root`,
`datasets`, `contains`, `existing`, and `f77_max_path`; all have CLI
forms. Defaults are copied from Standard config headers or Lite
`Initialize.hpp`.

Archive/FITS conventions are build-time:

- `ARCHIVE_SUFFIX=".fits.fz"`;
- `CCDNUM_KEYWORD="CCDNUM"`;
- DQ stem replacement `ood → ooi`;
- fixed base and per-chip product directories in `config/pathconfig.hpp`.

## Discovery and dataset rules

A dataset is `TARGET:PREFIX`. Target must be a unique single directory name;
prefix is matched at the start of archive basenames. `contains` tokens are
OR-matched against basenames. Discovery is deterministic and rejects duplicate
output exposure stems. Science and DQ repositories must both contain matches,
and the target output must not be inside either source repository.

Datasets execute sequentially. The default is `gband:c4d_` with token `v1`.

## Physical CCDNUM contract

For every archive:

1. Ignore non-image and non-two-dimensional HDUs.
2. Ignore a two-dimensional image HDU only when `CCDNUM` is absent.
3. Fail planning for a malformed, non-convertible, non-positive, or duplicate
   `CCDNUM`.
4. Name both Science and DQ outputs with that physical identity, irrespective
   of archive HDU order or gaps.
5. Preserve `CCDNUM` in the extracted primary image header.

Science output:
`<science stem>_<CCDNUM>.fits`.

DQ output uses the configured DQ stem mapping, then:
`<mapped stem>_<CCDNUM>.fits`.

Missing detector numbers are not synthesized and chip-list order is not an
identity source. This schema is incompatible with older sequential-HDU output
trees.

## Publication layout

For target `T` below output root `OUT`:

```text
OUT/
├── T/
│   ├── science/<EXPOSURE>/<EXPOSURE>_<CCDNUM>.fits
│   ├── dqmask/<DQ_EXPOSURE>/<DQ_EXPOSURE>_<CCDNUM>.fits
│   ├── expolists/<EXPOSURE>.list
│   ├── result/
│   ├── astrometry/...
│   └── stamps/<fixed base and per-exposure product directories>/...
├── expo_T.list
├── fits_T.list
└── init_T_manifest.json
```

Each `expolists/<EXPOSURE>.list` contains the absolute Science chip paths.
`expo_T.list` contains quoted per-exposure list paths plus a trailing chip
count. `fits_T.list` records the selected Science archives. Exposure order is
corrected lexical order with no rotation.

When init and downstream phases are enabled together, the driver uses the
newly generated absolute `expo_T.list`.

## Existing-output lifecycle

- `fail`: reject an archive when any planned output already exists.
- `resume`: reuse only a valid two-dimensional uncompressed primary image
  whose header `CCDNUM` matches its planned filename; re-extract missing or
  invalid products.
- `overwrite`: replace planned products.

Extraction stages files below a run-specific `.fq_init_tmp` tree and commits
with same-filesystem rename. An individual HDU extraction failure is recorded
as skipped/partial; available products and lists may still be published with a
warning. Planning/required-root/publication failures return nonzero.

## Manifest schema 3

`init_T_manifest.json` records status, direct-read/no-copy provenance,
corrected exposure order, `science_numbering="CCDNUM"`,
`dq_numbering="CCDNUM"`, normalized roots, dataset/filter/policy settings,
source/image/resume/skip counts, list/directory publication flags, errors, and
failed/partial source paths.

Do not describe current output as manifest schema 2.

## Path guard

`f77_max_path=0` disables the optional generated-path length guard. A positive
value checks paths that must cross historical interfaces; it is not a general
C++ `std::string` limit.
