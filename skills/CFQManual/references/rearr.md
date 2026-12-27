# Rearr · split completed catalogs by sky

Set `[process].run_process_rearr=true`. Use the **original** exposure list. `src/process_rearr/process_rearr.cpp` follows the first Science path for each exposure to the dataset root and opens `result/<exposure>_all.cat`. It uses existing S10 files without rerunning main.

- Preserve the producing `[lensing].ext_cat` and `[extcat]` mapping. `resolveRearrCatalogSchema` uses external positions for mode 1 and measured S7 RA/Dec for mode 0. Default widths are 45 and 27 respectively.
- The first readable header supplies the shared schema. A differing header is fatal. `config/ProcessRearrConfig.hpp` defaults to skipping missing catalogs and malformed rows. Check `missing_catalogs` and `malformed_rows` even on success. At least one readable header is required.
- `CatalogRearranger.cpp` maps coordinates to 0.1° tiles. Populated tiles are grouped by row weight using recursive spatial splits. `TARGET_SUBCAT_ROWS=500000` is a target. MPI redistributes rows to partition owners and sorts by Dec then RA. Preserve this grouping for FD.

## Outputs

`[process].rearr_output_directory` defaults to `baked` under `rearr_output_base_directory` or the dataset root. Each `subcat_000001.cat`-style file retains the full row and header. Compare totals with `catalog_summary.txt` (partition, count, Dec and RA limits).

`rearranged_expo_list_filename` defaults to the literal `cat_gband.list`. Set `rearranged_expo_list_directory` to move it from the input list parent. This list contains quoted subcatalog paths only. Use the newly written list for FD so unrelated files in the directory stay out.
