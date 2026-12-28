# Sources with restricted licences

Most data the pipeline reads (LINZ, OpenStreetMap, Overture, Copernicus, national
mapping agencies) lets you use and share the output freely, with credit. Some data
doesn't: a **non-commercial** licence (CC BY-NC), a **share-alike** one (CC BY-SA) or a
**no-derivatives** one (CC BY-ND) also binds the 3D tiles built from it. ODbL
(OpenStreetMap, Overture) binds only the database, not the tiles, so it is allowed
without asking.

A build that would use a restricted source or user file stops and tells you which data,
which licence and what it restricts (ADR 0105). You choose whether the product may carry
that licence:

- **On a terminal:** type the licence id when asked (Enter refuses).
- **In scripts:** `3dgeo-tiles build ... --accept-licence CC-BY-NC-4.0` (repeat for each
  licence).
- **Through the service:** `"accept_licences": ["CC-BY-NC-4.0"]` in the build request.

An accepted product says so wherever a reader looks: the top of `ATTRIBUTION.md`, the
`output_licence` field in `attribution.json`, `manifest.json` and the QA report, and the
first line of the viewer's attribution panel. Share or use it only on those terms.

## Declaring a licence the gate can't read

Creative Commons ids (`CC-BY-NC-SA-4.0`, `CC BY-NC 4.0`) are read from the id. For any
other licence text, declare what it restricts, on the source descriptor or the user
file's config:

```yaml
vegetation:
  species_areas:
    path: ~/my-areas.geojson
    licence: "Research use only (see the data's terms)"
    licence_terms: {non_commercial: true}
    attribution: "..."
```

Without `licence_terms`, free-text licences are treated as unrestricted, so check
the terms of anything you add.

## GUTI (urban tree species, non-commercial)

The Global Urban Tree Inventory (Ossola et al. 2020, *Global Ecology and Biogeography*)
lists the tree species recorded in 473 cities. It is **CC BY-NC 4.0**, so a product
built with it is non-commercial. To use it:

1. **Download it:** get the spreadsheet from figshare
   (doi:10.6084/m9.figshare.12062634.v1, `Appendix 3_GUTI_v1.0-GEB_4.07.20_FULL.xlsx`).
2. **Write a species-area file for your AOI:**

   ```bash
   pixi run python scripts/guti_species_areas.py --xlsx <the .xlsx> \
       --aoi aois/christchurch-central.geojson --out ~/chc-guti.geojson
   ```

   - **Which city:** the script picks the GUTI city nearest the AOI (within 50 km; name another with `--city`).
   - **Weights:** each species is weighted by how many GUTI cities it is recorded in.
   - **The config:** it prints the config to add.
3. **Build with that config:** the build asks you to accept CC-BY-NC-4.0, or pass `--accept-licence CC-BY-NC-4.0`.

## Generated assets (workstream H)

The street-level options (ADR 0110) add images to a product, and the furniture library (ADR 0112) adds models. None of them brings in a new source.

| Asset | Where it is made | What it is made from | Licence |
|---|---|---|---|
| Tiling normal maps for ground and roads, and the road speckle | `detail.py` | value noise and the style's numbers; no third party's work | none applies |
| Contact shadows in the ground texture | `terrain/ground.py` | the surface model's height above the ground | that of the elevation sources the product already uses and credits |
| Street-furniture models (ADR 0112) | `furniture/models.py` | boxes and posts written in code; no third party's work | CC BY 4.0, credit "3DGeo-Tiles furniture library" (`furniture/library/LICENCE.md`) |
| Building style packs (ADR 0115) | `buildings/library/` | regional looks (materials, colours, proportions) written from the building-style survey; parameters only, no image files and no third party's work. A build uses them only when its style names a pack or is `auto` | CC BY 4.0, credit "3DGeo-Tiles building style library" (`buildings/library/LICENCE.md`) |

Workstream H uses no downloaded texture so far. If one is added it must be CC0 and be listed here with its source.
