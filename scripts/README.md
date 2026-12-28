# scripts

Run these from the repository root. Python scripts need `pixi run python scripts/<name>.py`, and most of them explain their options with `--help`.

**Setting up**

| Script | What it does |
|---|---|
| `install_roofer.sh` | Installs roofer, which reconstructs roofs. Builds from LiDAR need it. |
| `install_citymodel_tools.sh` | Installs the tools that check city models (`--citymodel`) |

**Libraries and schemas**

| Script | What it does |
|---|---|
| `gen_source_schemas.py` | Writes the schemas in `config/sources/` |
| `library_build.py` | Builds the tree library and checks it against its lock |
| `catalogue/building_styles_join.py`, `catalogue/building_geography.py` | Join the building survey's tables, and work out where each style pack applies |
| `catalogue/` (the others) | Pictures and tables for the pages in `docs/catalogue/` |
| `spike_instancing/` | Exports tree models from EZ-Tree and prepares their textures |
| `phenology/build_profiles.py` | Writes the table of seasonal colours |
| `guti_species_areas.py` | Writes a species-area file from the Global Urban Tree Inventory |

**Testing and evidence**

| Script | What it does |
|---|---|
| `ci_local.sh` | Runs the CI checks on your own machine |
| `make_fixture.py`, `make_synthetic_fixtures.py` | Make the test data |
| `citydb_roundtrip.sh` | Loads a city model into 3DCityDB and exports it again |
| `eddie_*.py`, `eddie_plugin_tests.sh` | Test the EDDIE plugin |
| `evaluate/` | Compare products with reference data, and take street-level pictures |
| `evidence_*.py`, `propose_viewpoints.py`, `spike_season_s2.py` | Made the reports and viewpoints of earlier milestones |
