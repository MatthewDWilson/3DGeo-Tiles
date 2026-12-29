# City model: CityJSON and CityGML (opt-in)

A product can also carry its buildings, water and terrain as a semantic 3D city model: **CityJSON 2.0**, and optionally **CityGML 3.0** XML. The objects use the same feature IDs as the tiles and the companion layer. Design: ADR 0053; implementation: ADR 0054.

## Build it

```bash
pixi run install-citymodel-tools        # once: val3dity, cjval, citygml-tools (pinned; ADR 0054)
P=config/sources/profiles/nz-poc.yml                # any source profile
pixi run 3dgeo-tiles build --aoi aoi.geojson --profile $P --citymodel        # CityJSON
pixi run 3dgeo-tiles build --aoi aoi.geojson --profile $P --citymodel-xml    # CityJSON and CityGML 3.0
```

`pixi run doctor` reports whether the tools are installed. The settings are in the `citymodel:` block of `config/pipeline.yml`:
- `layers`;
- `xml`;
- `materials`;
- `material_palette`;
- `include_procedural`;
- `validity`.

## What the product holds

```text
citymodel/1/<ix>_<iy>.city.json      # one file per level-1 tile (1024 m)
citymodel/1/<ix>_<iy>.city.gml       # with --citymodel-xml
citymodel/3dgeo-tiles.ext.json       # the CityJSON Extension the files name (a copy)
qa/stages/citymodel_qa.json          # val3dity, cjval and XML validation results
```

The manifest's `citymodel` block lists the files.

| Layer | City object | Geometry |
|---|---|---|
| Buildings (roofer) | `Building` | `Solid` LoD1.2 and, where the tiles show it, LoD2.2, with `GroundSurface`, `WallSurface`, `RoofSurface` |
| Buildings (official 3D, Luxembourg and Zurich) | `Building` | the publisher's triangles as a `MultiSurface` LoD2.2, beside a `Solid` LoD1.2 block |
| Buildings (other) | `Building` | `Solid` LoD1 (an extrusion) |
| Water | `WaterBody` | flat `MultiSurface` LoD1 (`WaterSurface`) |
| Terrain | `TINRelief` | `CompositeSurface`, one per level-3 tile |

**Attributes:**
- **Same as the companion:** `feature_id`, heights and elevations, `height_source`, `lod`, `reconstruction_method`, `source_*`, `licence_refs`, `synthetic_appearance`, plus `procedural` (true for procedural buildings).
- **Validity:**
  - `lod22_valid` and `lod12_valid` (val3dity, ISO 19107);
  - on an invalid solid, `lod22_val3dity_errors` or `lod12_val3dity_errors` with the error codes.

  An invalid solid is kept: most invalid LoD2.2 solids have a valid LoD1.2 beside them.

**Colours:**
- Roof and facade colours are materials in the theme `3dgeo-tiles`, the colours the tiles show.
- Some viewers (ninja) draw nothing with more than about 200 materials in a file. Set `material_palette: 192` for such viewers.

**Coordinates:**
- Each file names the EPSG compound CRS where there is one:
  - 11460: NZTM + NZVD2016;
  - 9897: LUREF + NG95;
  - 6661: NAD83(CSRS) UTM 18N + CGVD2013 (Ottawa).
- Otherwise it names the horizontal CRS, for example 2056 for Zurich.
- Every file carries `+verticalReferenceSystem`. The XML uses the compound URN.

**Attribution:** each file's `+sources` lists the sources of the layers it holds, with licences and credits, as `attribution.json` does.

## Load it into 3DCityDB

`scripts/citydb_roundtrip.sh <product dir>` starts a throw-away 3DCityDB 5 in Docker (on 127.0.0.1:5439), imports every file with citydb-tool, exports them again and prints the counts. The commands it runs are the ones to use against your own database:

```bash
docker run --rm -v <product>:/data 3dcitydb/citydb-tool:1.4.1 \
    import cityjson -H <host> -d <db> -u <user> /data/citymodel/1/*.city.json
```

Create the database with the product's horizontal CRS as `SRID` and its vertical CRS as `HEIGHT_EPSG` (the manifest's `anchor`). Booleans come back from 3DCityDB as the strings `"true"` and `"false"`.

## View it
- **ninja** (<https://ninja.cityjson.org>): open a `.city.json` file. Turn on the material theme `3dgeo-tiles` for the colours.
- **cjio:** `cjio <file> info`; `cjio <file> export obj out.obj`.
- **QGIS:** with the CityJSON loader plugin.
