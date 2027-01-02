# Changelog

Notable changes to 3DGeo-Tiles. Versions follow [Semantic Versioning](https://semver.org); [VERSIONING.md](VERSIONING.md) has the project's policy.

Version 0.1.0 is the first release. It brings together all the work since the project began on 8 December 2026, listed below by date, oldest first. The numbers ADR 0001 to ADR 0161 refer to the [decision records](docs/decisions/README.md), which give the reasons and the measurements.

## [Unreleased]

## [0.1.0] — 2027-01-02

The pipeline turns open geodata for an area into OGC 3D Tiles 1.1, with terrain, buildings, roads, railways, water, vegetation, fences and street objects.

- **Two kinds of site:** places with airborne LiDAR, and places that have only global data.
- **Traceable output:** every feature records its sources, their licences, and whether each part was observed, modelled or invented.
- **Off by default:** most street-level detail, the detailed trees, the season slider and the regional building styles. `--style detailed`, `--detail`, `--season time-slider` and `--vehicles` turn them on ([docs/detail.md](docs/detail.md)).

### 2026-12-08

- The project starts: the design, the implementation plan, the Kaiapoi area of interest and the AGPL-3.0-or-later licence.

### 2026-12-09

**Added**
- The `three_dgeo_tiles` package, the `3dgeo-tiles` command, a locked pixi environment and continuous integration.
- Coordinate handling from New Zealand's map projection and height system to the globe, with a required geoid grid.
- A glTF writer with per-feature metadata, a 3D Tiles writer, the `validate` command and a CesiumJS viewer with automated browser tests.

### 2026-12-10

**Added**
- **Sources:** downloads of LiDAR, elevation, imagery and Overture Maps data, recorded with checksums in a source lock, so that a build can be repeated.
- **Pipeline stages** with cached results: preparing the data, then canonical features with stable IDs.
- **Terrain** from the 1 m ground model, with measured error at each level.
- **Buildings** with roof shapes (LoD2.2) from roofer, and simpler blocks where that fails. Footprints with no building in the LiDAR are left out.
- **Roads, paths and water** draped on the terrain, and **trees and canopy** from the LiDAR.
- **Style profiles**, a GeoParquet table of all features, a quality report, and publishing only when the quality checks pass.
- The Kaiapoi proof of concept, accepted by the project's owner.

### 2026-12-11

**Added**
- Bridges with decks, railways with sleepers and rails, and narrow channels for streams.
- Textures for foliage, walls and roofs, with wall patterns by type of building.
- A Canterbury style, and the `style-calibrate` command that measures colours from aerial photos.
- Two larger sites: central Christchurch (20 km²) and central Auckland (48 km²).

**Changed**
- Compressed tiles: the Kaiapoi product shrinks from 262 to 165 MB.
- Distant terrain is lowered under roads and water, so that it never covers them.

### 2026-12-12

**Added**
- Road markings, car parks with bays, and a layer of fences, hedges and walls.
- Generated ground and roof textures. The aerial photo is now used only as evidence of colour.
- More variety in the colours and windows of buildings.

**Fixed**
- Stray LiDAR points no longer make buildings far too tall.
- The viewer's sun stands still, so that colours don't depend on the time of day.

### 2026-12-13

**Added**
- Region profiles for the map projection, heights and tile grid, and the first sites in Europe: central Zurich and central Luxembourg.
- Official 3D buildings as a source, used ahead of reconstructed ones.

**Changed**
- Terrain quality is judged on LiDAR points within 1 m of the surface, with a separate limit on the share beyond it.
- The manifest's anchor fields no longer have New Zealand names.

### 2026-12-14

**Added**
- Swiss official buildings (swissBUILDINGS3D 3.0) as Zurich's default.
- A rural site in Northland, with mangroves and shaded distant bush, and canopy surfaces at middle distances.
- A service API (`3dgeo-tiles api`) to submit builds and follow them.
- The licences of its sources on every feature, checked before publishing.

### 2026-12-15

**Changed**
- Rails, sleepers and bridge structures have their own surface roughness.

**Fixed**
- The cache takes the software version and the copied source records into account.
- 3D Tiles sources without a version number no longer share a cache folder.

### 2026-12-16

**Fixed**
- Paths of local source files are expanded wherever a file is opened.

### 2026-12-17

**Added**
- A plugin for the EDDIE v5 digital twin platform, with its own routes, jobs and catalogue entries.
- An optional CityJSON and CityGML city model (`--citymodel`).
- A context analysis that labels street blocks and 100 m cells by their character.
- Tucson, the first site in the United States, and sources for Southland, New Zealand.
- Dry channels: streams and ponds without water are drawn as bare beds.

### 2026-12-18

**Added**
- Evidence from Sentinel-2 images of where water usually stands.
- Desert plants and a Sonoran style, with the Catalina Foothills as a second site in Tucson.
- Building types (house, apartment block, shop, shed and others), and styles for buildings and trees that depend on their surroundings.
- The Swiss building register as evidence of a building's class and storeys.

**Fixed**
- Wires, bridge decks, poles and masts in the LiDAR are no longer drawn as trees.

### 2026-12-19

**Added**
- Seasonal colours for deciduous trees.
- The `evaluate-structure` command and side-by-side renders, to compare styles and sites.
- A 100 km² scale test at Franz Josef.

**Changed**
- Windows are fitted to each wall in whole bays and storeys, and walls shared with a neighbour have none.
- Every source profile must name its region. New Zealand is no longer assumed.
- Style calibration is tested on separate blocks and gives its uncertainty.

### 2026-12-20

**Added**
- Detailed trees as shared models placed many times, with photo textures, as an option.
- An illustrated catalogue of buildings.
- Checks that prepare for 3D Tiles 2.0. Output stays at version 1.1.

### 2026-12-21

**Added**
- **The season slider** (`--season time-slider`): trees change colour and lose their leaves by date, from each site's temperatures.
- Tree species from recorded names and from a style's species weights.
- The first 17 Amazon tree models, and hedges that look like foliage close up.
- Sites in Ottawa, Burlington (Vermont) and Porirua.
- Reference tables of the open data available in 87 countries.

**Fixed**
- Car-park bays on curves no longer overlap.

### 2026-12-22

**Added**
- Tapajós in the Amazon, the first site without LiDAR: global terrain, modelled canopy heights and satellite colour.
- A versioned tree library, licensed CC BY 4.0.
- Shares of street-tree species for cities around the world, from open inventories and OpenStreetMap.
- A licence gate: a source with a restrictive licence stops the build until the user accepts it.

**Changed**
- Individual trees are drawn out to about 1 km, and distant trees follow the seasons too.
- Whether a tree loses its leaves comes from its species or from land cover.

**Fixed**
- White roofs are no longer drawn yellow.

### 2026-12-23

**Added**
- **Street-level detail as style options:** ground and road surface detail, shadows where walls and trees meet the ground, kerbs, and a street furniture layer with its own model library.
- **Regional building styles:** a survey of building styles in ten countries, and the format of the style packs.
- Twenty tree genera in two sizes each, and a tree gallery.
- The `species-priors` command, which gives a site the tree mix of the nearest surveyed city.
- A draft policy on models of landmark buildings.

**Changed**
- Large sites need much less memory.

### 2026-12-24

**Added**
- The first 71 regional building style packs and a gallery to view them.
- Many more trees, among them New Zealand natives, conifers and common street trees.
- Mamirauá, a flooded forest in the Amazon.

**Changed**
- Trees that fill a canopy no longer stand in rows.

**Fixed**
- Distant water no longer disappears in steps on wide rivers.

### 2026-12-25

**Added**
- Building style packs for 128 countries.
- As style options: raised footpaths, parked cars, pedestrian crossings, give-way and stop signs, bicycle stands, water ripples and roof relief.
- Spring blossom, flowers and fruit on trees in their season.
- Water colour measured from satellite images.
- A limit on what optional detail may add to a product's size and drawing time (ADR 0120).

**Changed**
- Without LiDAR, the modelled ground takes tree height into account, which more than halves its error under forest at Tapajós.

**Fixed**
- Bark no longer renders nearly black.
- Generated models have the same bytes on every processor.

### 2026-12-26

**Added**
- As style options: traffic signals, small street objects such as hydrants and post boxes, gates, and overhead wires.
- Street widths measured from the 1 m ground model.
- Characteristic trees of many regions, from giant sequoia to the durian, and five of Malaysia's rainforest.
- A list of which OpenStreetMap tags are drawn, and which are not.

**Changed**
- Measured water colour is on by default.
- The colours of most country style packs are checked against open photographs, and the country survey is complete.

### 2026-12-27

**Added**
- Style packs now shape the buildings. Where nothing was observed, a typical local building can be drawn.
- Regional packs for India and China, and looks for landmarks such as castles, chosen by OpenStreetMap tags.
- As style options: grass tufts on open ground, kerbside parking strips, and cars parked along the kerb.
- OpenStreetMap road tags as a source, used for mapped lanes and parking.
- Trees that lose their leaves in the dry season.

### 2026-12-28

**Added**
- `--style auto`: each building takes the style of the country or region it stands in.
- Looks for churches, mosques, temples and other landmarks worldwide, and a Greek islands pack.
- Balconies, porches, parapets and roof overhangs.
- Tree models for more of the genera most often mapped in OpenStreetMap.
- A guide to adding a style pack.

**Changed**
- Parked cars have a less boxy shape.
- An optional source that fails to download is left out with a warning.

**Fixed**
- Leaf pictures stand the right way up in all viewers.

### 2026-12-29

**Added**
- Regional packs for France, Italy, Japan, Mexico and Türkiye.
- Garden shrubs, hedge plants, succulents and more grasses, which follow the seasons.
- Plinth bands, soffits and plain gable ends on buildings.
- Ground from national and global data together, where LiDAR covers only part of a site.
- Guides: getting started, products, architecture and extending, and an index of decisions.
- The plan for version 1.0.

**Fixed**
- Doors, porches, signs and signals stand in sensible places, and trees no longer stand in living streets.
- Without LiDAR, building heights no longer come from noise.
- Ground models made of several tiles use all of them.

### 2026-12-30

**Added**
- **Plants from the land map,** as an option: species by land cover, ecoregion and mapped trees.
- New Zealand wetland plants, and kānuka and mānuka.
- The licence, credits, software version and commit in every product.
- `pixi run fetch-library`, which downloads the plant library from 3DGeo-Flora.
- Scripts that score terrain and buildings against independent data.
- A contributor guide and licence pages.

**Changed**
- roofer 1.1.0-beta.2: repeated builds are identical, and fewer buildings fall back to a block.
- Roads and railways marked as abandoned, under construction or indoor are left out.
- Plain block buildings are no taller than their footprint supports, and cranes no longer become towers.

**Fixed**
- Sites in North America sit at their true place on the globe.
- Official buildings with ellipsoidal heights are converted correctly.

### 2026-12-31

**Added**
- **The `detailed` style preset,** with regional building styles and street detail.
- **Evidence for every feature:** whether its position, shape, height and appearance were observed, modelled or invented.
- GEDTM30 as the ground where there is no LiDAR, with an estimate of its error.
- The Sky Tower, the first model of a single building, and rules for such models.
- Ferns, forest-floor plants, desert plants and garden plants, with their scientific, English and te reo Māori names.
- Plant mixes for all 14 of the world's biomes.
- Checks of trees against a city's register, and of what each input adds to a product.

**Changed**
- Landmarks get windows of their own, and newer churches their own look.
- Products hold only the plant models they use: the seasonal Kaiapoi sample shrinks from 409 to 12.5 MB.
- Trees from canopy heights are separate trees, not one wide crown.

**Fixed**
- Furniture, walls and footpaths on a bridge stand on its deck, and shelters on a bridge are left out.
- Buildings under a high bridge no longer become towers.
- Modelled ground no longer rises through large buildings.

### 2027-01-01

**Added**
- `--detail`, which adds street detail to any regional style.
- Fifty-five models of landmark buildings in New Zealand.
- The natural range of each plant, used to choose species on natural land.
- A frame-time test in the viewer (`?bench=1`).
- Looks for tanks, silos, water towers and glasshouses.

**Changed**
- The `detailed` preset draws the library's trees.
- Ten grasses and flaxes are redrawn for close views.
- Older churches have round-headed windows.
- Distant trees are faster to draw.
- The desert style draws no hedges from scrub and no fences in open desert.

**Fixed**
- Towers that a survey cut off get their tops back.
- Bridge decks stay below the trees and wires over them, and stairs on footbridges keep their slope.
- Fences stop at streams, and a river keeps one colour and a sensible level.
- Products with both seasons and street furniture display correctly.

### 2027-01-02

This section includes work that was finished on separate branches and brought together for this release on 3 January.

**Added**
- Eighteen more models of landmark buildings in New Zealand.
- Glass roofs for glasshouses, and real steps on stairs.
- A denser forest understorey, with nine more forest-floor plants. Low plants follow each part of a site's ecoregions and their natural range.
- An optional middle version of each tree, for distances of about 40 to 150 m.
- Models of grape vines, hops and kiwifruit in rows. Builds don't place them yet.
- Porches and balconies in the building gallery.

**Changed**
- The prayer plant has thicker stalks (tree library 1.51.0).

**Fixed**
- Railway tracks share one height where they join.
- Roofs under trees are found below the leaves, and small buildings under trees are no longer as tall as the trees.
- A site can be acquired when Overture's catalogue has no page for the release. The schema version is then recorded as unknown.
