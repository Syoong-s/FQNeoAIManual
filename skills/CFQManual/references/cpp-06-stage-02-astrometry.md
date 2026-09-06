# process_main Detailed Stage Reference

## Stage 2: Astrometry

| | |
|---|---|
| Prime | 3 |
| Entry | `Astrometry::procAstrometry(int iexpo)` |
| Files | `Astrometry.cpp/.hpp` |
| Runtime | Standard `astrometry_trivial`, `astrometry_cat_type`; both variants `astrometry_cat` |
| Build time | `npd=33` and numerical matching/fit constants |

### Flow

1. Read Stage-1 candidate data keyed by physical `CCDNUM`.
2. Standard selects Gaia solution or identity mapping; Lite always uses Gaia.
3. The Gaia reader uses either Standard legacy large `gaia_*.cat` tiles
   (type 1) or canonical one-degree `<prefix>RA_*.dat` tiles (type 2).
   Lite fixes the one-degree layout.
4. Match astrometric point catalogs and fit the 33-term PU mapping.
5. Write chip astrometry data, WCS headers, and check products.

Exposure-level keyed rows are resolved by physical CCDNUM, not their order in a
table. The smallest valid physical CCDNUM supplies the shared projection center
where the algorithm needs one; sparse/shuffled detector IDs remain valid.

`coordinateTransferPU` maps pixel and sky coordinates.
`fieldDistortionPU` produces `gf1/gf2`, spin rotation, and parity consumed
by Stage 7 and FD. Standard's `genAstrometryDataTrivial` branch is absent in
Lite.

When using freshly produced astrocat tiles, configure the main astrometry
consumer path separately. Standard must also select type 2.
