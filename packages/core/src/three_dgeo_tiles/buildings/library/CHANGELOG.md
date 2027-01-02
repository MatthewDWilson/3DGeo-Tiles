# Building style library: changelog

## 0.51.0 — 2027-01-02

- **A glass roof material, `glass`, and the glasshouse look takes it** (`materials.json`, `materials.schema.json`, `landmarks.json`; the owner's request on hub #65, 1 January 2027). `glass` is a roof material of pale panes 0.6 m wide between thin glazing bars that run down the slope, with a lap every 1.2 m, smoother than the other roofs (roughness 0.2); it is not transparent and shows no reflection. `legacy_pattern` gains the value `glass`. A look whose largest share of `roof.materials` is `glass` is drawn with it on every roof face, and takes its roof colour from its own `fallback_palette` even where the aerial photo gave a colour, because the photo sees what stands under the glass. The `glasshouse` look (greenhouses, glasshouses and conservatories) changes from `standing_seam` to `glass`; its palette is unchanged. No other look changes.

## 0.50.0 — 2027-01-01

- **Old churches get round-headed windows** (ADR 0157). The generic `church` look, the Greece pack's `church-greek` (0.6.0) and the South Aegean pack's `church-cycladic` (0.2.0) change `windows.shape` from `portrait` to `arched`: tall, narrow windows with a semicircular head, at the same sizes. In the open photographs of the landmark check (CC BY, CC0 and public domain only), round heads outnumber pointed ones, 7 of 13 against 1, with 5 flat. The post-war `church-modern` keeps flat heads. `lancet` waits for packs where open photographs support it. Only styled products with a church change.

## 0.49.0 — 2026-12-31

- **Tanks, silos and water towers matched by `man_made`, and conservatories as glasshouses** (building kinds, V2b items 1 and 1b). The `silo` look now also matches a building outline tagged `man_made=silo` or `man_made=storage_tank`. Worldwide, 285k of the 422k tank buildings are `building=yes` with `man_made=storage_tank` (taginfo, 30 Dec 2026), so matching on the building tag alone missed about three in four. A new `water-tower` look (concrete, some brick and render, small shaft windows, flat roof) matches `building=water_tower` or `man_made=water_tower`, ahead of `silo`, so a tower is not drawn as a tank. The `glasshouse` look also matches `building=conservatory`. A building's own `man_made` tag reaches the stage from 0.290.3 (#436); older locks need `osm.way_tags` locked again. The water tower's colours are judgement, not yet checked against photographs.

## 0.48.0 — 2026-12-31

- **Two window shapes: `lancet` and `arched`** (`shared.schema.json`, `windows.shape`; ADR 0157). Both are tall openings sized by `width`, `height` and `sill_m` as `portrait` is. `lancet` has a pointed head (two arcs, rising 0.87 of the window's width), `arched` a round one (a semicircle, rising half the width). The schema owner approved both. No look uses them yet: the church looks are switched in a later release, from the photograph count in ADR 0157 (round-headed about twice as common as pointed).

## 0.47.0 — 2026-12-31

- **Churches by the year they were built** (register row 47). The generic `church` look is now limited to buildings built up to 1945 (`built_years: [null, 1945]`), and a new `church-modern` look, with the same tags, takes those built from 1946. It has plain render, concrete and brick walls, tall plain windows and a lower roof, so a post-war church or parish hall reads as a church or hall, not an office. Without a known year, a building keeps the old look, as before. In Zurich, 4 of the 24 buildings with the church look change (1959, 1959, 1965 and 1980). Its colours are judgement, not yet checked against photographs.
- **`built_years` on landmark entries** (register row 47): `[from, to]`, inclusive, `null` for no bound. When set and a footprint's built year is known (the building register, or OSM `start_date`), an entry whose range excludes it is skipped. A reversed range, or two entries with the same `match` whose ranges overlap in one file, are refused when the library loads. No entry has it yet, so no look changes. The descriptive `eras` is still not read.

## 0.46.5 — 2026-12-31

- **Western US regional packs checked against photographs** (batch B: 231 Wikimedia Commons photos, 40 a region, Hawaii 31; notes `docs/reference/building-styles/photos/USA-<REGION>.md` and `USA-NATIONAL-WEST.md`). Palettes only; no look added or removed, no weight, material or roof form changed. `national/usa.json` is unchanged: the West agrees with batch A's national palettes, and where a region differs it keeps its own override.
  - `usa-mountain-west` 0.1.2: the sided override is whiter, bluer and greener, with less brown and dark (20 sided fronts); the brick override leads with red instead of buff (red on 10 of 11 brick fronts); the roof override shifts a little towards grey (31 roofs).
  - `usa-southwest` 0.1.2: the block ranch is white-led with red-orange brick (14 ranches); block ranch and duplex roofs lead with light and blue-grey asphalt, brown cut to .12 (27 pitched roofs).
  - `usa-california` 0.1.2: the stucco ranch, townhouse row and duplex add a pink-salmon and more white; the Craftsman bungalow and the sided houses are whiter, greyer and yellower, with less brown and green; house roofs lead with grey (brown .48 to .24); the Spanish revival bungalow, courtyard block and tile shop are pastel rather than white-led.
  - `usa-pacific-northwest` 0.1.2: the sided override and its Craftsman and split-entry looks are bluer, with a cream-yellow and less brown; their roofs carry more mid grey; the cedar-shingle house and shingled townhouse add painted shingle (sage, aubergine, cream).
  - `usa-alaska` 0.1.2: sided-house roofs carry lighter greys and more red and green metal (22 roofs).
  - `usa-hawaii` 0.1.2: sided and hip-roof house roofs are greyer and add a blue metal (18 roofs).
  - Not changed: Alaska and Hawaii walls and the Hawaii plantation roofs (Southeast-Alaska and rural-Hawaii samples, or 2 photos); the Southwest stucco tile-roof looks, Pacific Northwest and Mountain West apartments, log and modern looks, mobile homes and dark modern houses (few or no photos); roof forms (Southwest: pitched 27, flat with parapet 9) and look weights.

## 0.46.4 — 2026-12-31

- **Eastern and central US regional packs checked against photographs** (batch A: 240 Wikimedia Commons photos, 40 a region; notes `docs/reference/building-styles/photos/USA-<REGION>.md` and `USA-NATIONAL.md`). Palettes only; no look added or removed, no weight changed.
  - `national/usa.json`: 10 national looks. The five sided house looks are whiter (of 87 sided fronts outside New England, 41% white) and add a light grey and a barn red, with less beige and mid grey; their roof and the brick-front townhouse's are lighter, with a metal grey and less brown (of about 140 roofs, brown 14%, metal 8%). The old brick row leads with the lighter red and adds a painted red and a buff; the mobile home adds a barn red at half share (one home). The brick ranch and two-storey brick house roofs lead with grey instead of brown (South Central: brown on 5 of 32 roofs).
  - `usa-new-england` 0.1.2: the Colonial, Cape Cod, two-family and gambrel houses and the sided overrides are whiter, with a light grey and more barn red, under lighter roofs with a weathered-cedar grey-beige; the triple-decker adds a brown shingle and, at half share, the Worcester mint.
  - `usa-mid-atlantic` 0.1.2: the porch row house adds formstone grey and painted cream and sage.
  - `usa-southeast` 0.1.2: sided houses whiter, bluer and greener; house roofs add galvanised metal (6 of 28 roofs) and lose brown.
  - `usa-florida` 0.1.2: the stucco houses, townhouses and villa duplexes add a coral render and more red tile and light roofs; the Mediterranean house adds a lighter sunlit tile.
  - `usa-midwest` 0.1.2: the brick bungalow adds an orange-brown variegated brick; the split-level follows the national sided looks.
  - `usa-south-central` 0.1.2: sided houses bluer; house roofs lead with grey instead of brown.
  - Not changed: brick houses' walls (they fit), apartments, shops, offices, farm buildings and dark modern houses (few or no photos), the rock-faced stone of historic Oklahoma City and Little Rock (no look to carry it). The western packs (batch B) use the changed national looks and have not been checked yet.

## 0.46.3 — 2026-12-30

- **Luxembourg regional packs checked against photographs** (120 Wikimedia Commons photos, 40 a region; notes `docs/reference/building-styles/photos/LUX-<REGION>.md` and `LUX-NATIONAL.md`). Palettes only; no look added or removed, no weight changed.
  - `national/lux.json`: 11 national looks. Village houses, farmhouses, mansard town houses and flats, older town flats and the main-street and mansard shop houses add a stronger yellow ochre and pink or salmon render (of 147 fronts counted, 12% ochre and 11% pink or salmon; the palettes had neither); farmhouses also add terracotta and oxblood; sandstone shop fronts are yellower.
  - `lux-capital` 0.1.2: town and terrace houses and the villa add ochre and salmon or pale pink; the sandstone town house is yellower; the shop-street and village-house overrides follow the national change.
  - `lux-minett` 0.1.2: rendered workers' rows, pairs and colony houses add coral, tan, oxblood and pale blue; brick reads more orange in sun; the staff house adds ochre and salmon.
  - `lux-gutland-eislek` 0.1.2: village houses and cafés add pink, ochre and pale blue; the Moselle town house more pink; the row farmhouse follows the national farmhouse; Éislek stone is greyer.
  - Not changed: slate roofs (street photos cannot choose between the street and aerial readings the packs use), post-war and estate houses, flat-roofed residences, offices, sheds and towers (too few photos).

## 0.46.2 — 2026-12-30

- **Swiss regional packs checked against photographs** (280 Wikimedia Commons photos, 40 a region; notes `docs/reference/building-styles/photos/CHE-<REGION>.md` and `CHE-NATIONAL.md`). Palettes only; no look added or removed, no weight changed.
  - `national/che.json`: 11 of the 25 national looks. Clay-tile roofs of the rendered houses, interwar villas and terraces, the village inn and the old-town shop house take weathered brown tile (most roofs in the Mittelland, Romandie and the Jura read brown, not fresh orange-red); the rendered houses, city blocks, old-town houses and farmhouses add yellow ochre, peach and pink render; the dark timber and timber-clad row houses add a warm sun-side brown.
  - `che-graubunden` 0.1.2: Engadine render greyer and more varied, Walser log walls lighter, southern-valley stone and slab lighter, the Chur copies of the rendered houses with a little pink render and less fresh tile.
  - `che-jura` 0.1.2: ochre, yellow stone and pink in La Chaux-de-Fonds and the old towns, whiter plateau farms, weathered tile roofs.
  - `che-mittelland` 0.2.1: darker Bernese farmhouse timber and weathered roofs.
  - `che-prealps` 0.1.2: log and barn walls lighter and warmer, Appenzell roofs weathered.
  - `che-romandie` 0.1.2: more ochre and apricot render and weathered roofs; the stone farmhouse at half strength (one photo).
  - `che-ticino` 0.1.2: stronger ochre, rose and red render in the nuclei and old towns, weathered barrel tile; stone walls and slab roofs lighter, slab roofs at half strength (one photo).
  - `che-valais` 0.1.2: larch log walls lighter, raccards and barns grey-brown, slab roofs lighter, ochre and peach render in the valley towns.
  - Not changed: flat roofs, offices, towers and industry (too few photos); Riegel frame colour, masonry bases under log houses and Jura board gables need fields the palettes lack.

## 0.46.1 — 2026-12-29

- `tur-southeast` 0.1.1: the Diyarbakır black basalt courtyard house (`tur-gda-bazalt-ev`), named in 0.46.0 but cut from the pack's seven row-house looks by weight, is now in (weight 0.06); row villas, rare in the region, drop to 0.03 and out of the seven.

## 0.46.0 — 2026-12-29

- **Nine Turkish regional packs** covering all 81 provinces (opt-in through `--style`, or chosen by `--style auto` from the ISO 3166-2 province code), all 0.1.0, 269 new looks: `tur-istanbul`, `tur-marmara`, `tur-aegean`, `tur-mediterranean`, `tur-central-anatolia`, `tur-west-black-sea`, `tur-east-black-sea`, `tur-east-anatolia` and `tur-southeast`, following the NUTS-1 regions (Istanbul alone, the two Marmara regions together). Each copies the `tur-country` looks under regional ids in the region's palettes and roof mixes, reweights them from the regional survey, takes its house storeys and apartment heights from TÜİK's 2021 Building and Dwelling Characteristics Survey (households by storeys of their building, by province), and adds the region's own looks: Ottoman timber town houses in Istanbul, Cumalıkızık village houses, Bodrum's white cubes and whitewashed Aegean villages, Antakya stone houses, Cappadocian tuff under earth roofs, Safranbolu houses, the eastern Black Sea's stone-and-timber houses and serender granaries, earth-roofed plateau houses and Kars basalt, Mardin limestone and Diyarbakır basalt. Survey: TUR.md "Regional packs". Wall and roof material shares, roof forms and colours are judgement from planning rules and literature (no province tables of materials exist), not yet checked against photographs. `tur-country` is unchanged.

## 0.45.0 — 2026-12-29

- **Seven Mexican regional packs** covering all 32 states (opt-in through `--style`, or chosen by `--style auto` from the ISO 3166-2 state code), all 0.1.0, 223 new looks: `mex-north`, `mex-west-bajio`, `mex-valley-of-mexico`, `mex-centre`, `mex-gulf`, `mex-south-pacific` and `mex-yucatan`. The house, row-house, flat and farm look weights follow each region's 2020 census microdata shares of sheet roofs, bare block, adobe, tile and palm, and the palettes are the regional surveys' colour lists. Each pack copies the `mex-country` looks under regional ids and adds the region's own looks: Sonora's exposed brick and Baja California's timber houses, the Bajío's colonial town houses, red-tiled hill towns and Purépecha trojes, Mexico City's self-built three-storey block houses and tezontle fronts, Puebla's brick fronts and Real del Monte's red sheet roofs, the Gulf's timber houses and Tlacotalpan, the south's plank houses and highland tile towns, and Yucatán's palm-roofed Maya houses, parapeted colonial row fronts and coastal condominiums. Survey: MEX.md "Regional packs". Most colours are judgement, not yet checked against photographs. `mex-country` is unchanged.

## 0.44.0 — 2026-12-29

- **Eight Japanese regional packs** covering all 47 prefectures (opt-in through `--style`, or chosen by `--style auto` from the ISO 3166-2 prefecture code), all 0.1.0, 258 new looks: `jpn-hokkaido`, `jpn-tohoku`, `jpn-kanto`, `jpn-chubu`, `jpn-kinki`, `jpn-chugoku-shikoku`, `jpn-kyushu` and `jpn-okinawa`. Each copies the `jpn-country` looks under regional ids in the region's palettes, moves tile roofs to metal where new roofs are mostly metal (Hokkaido, Tohoku, the highlands), reweights them from the 2023 Housing and Land Survey and adds the region's own looks: Hokkaido's snow-holding flat roofs and gambrel barns, Tohoku's L-plan farmhouses, Tokyo's three-storey houses, Hokuriku's black-glazed tile and the gassho farmhouses, Kyoto machiya, red Sekishu tile, Kyushu's single-storey hipped houses, Okinawa's flat-roofed concrete and red-tile houses. Survey: JPN.md "Regional packs". Material shares of the stock and most colours are judgement, not yet checked against photographs. `jpn-country` is unchanged.

## 0.43.0 — 2026-12-29

- **Fourteen Italian regional packs** covering all twenty regions (opt-in through `--style`, or chosen by `--style auto` from the ISO 3166-2 region code), all 0.1.0, 439 new looks: `ita-piedmont-aosta`, `ita-lombardy`, `ita-liguria`, `ita-trentino-alto-adige`, `ita-veneto-friuli`, `ita-emilia-romagna`, `ita-tuscany-umbria`, `ita-adriatic-centre` (Marche, Abruzzo, Molise), `ita-lazio`, `ita-campania`, `ita-apulia`, `ita-calabria-basilicata`, `ita-sicily` and `ita-sardinia`. Each copies the `ita-country` looks under regional ids in the region's palettes, reweights them from the Istat 2011 census (storeys, structure, flat against pitched roofs) and adds the region's own looks: stone-slab Alpine houses, Turin and Genoa blocks, Milan's case di ringhiera, masi, Venetian town houses and barchesse, Bologna's porticoed houses, the Tuscan casa colonica, Rome's tuff houses, unfinished concrete-and-brick houses in the south, Lecce stone, Sicilian lava and baroque limestone, Sardinian earth-block courtyard houses. Survey: ITA.md "Regional packs". Finishes, roof coverings and colours are judgement, not yet checked against photographs. `ita-country` is unchanged.

## 0.42.0 — 2026-12-29

- **Nine French regional packs** (opt-in through `--style`, or chosen by `--style auto` from the ISO 3166-2 region code): `fra-brittany`, `fra-normandy`, `fra-ile-de-france`, `fra-hauts-de-france`, `fra-grand-est`, `fra-auvergne-rhone-alpes`, `fra-provence`, `fra-occitanie` and `fra-nouvelle-aquitaine`, all 0.1.0, 225 new looks. Each starts from the `fra-country` looks and changes walls, roofs, colours and template shapes from a regional survey (FRA.md, "Regional packs"): white render, granite and steep slate in Brittany; half-timbering, Caen stone and the Reconstruction in Normandy; Haussmann stone, zinc and meulière in Île-de-France; red brick, pantiles and whitewashed Flemish farms with tarred plinths in the north; Alsatian half-timbering and Lorraine's low-roofed village rows in the east; chalets, canut buildings, pisé and basalt in Auvergne-Rhône-Alpes; ochre render and canal tile with Marseille's three-window houses in Provence; Toulouse brick in Occitanie; Bordeaux échoppes and Basque houses in Nouvelle-Aquitaine. Census figures are Insee 2023; material shares and most colours are judgement, not yet checked against photographs. `fra-country` is unchanged and still serves Corsica, Centre-Val de Loire, Bourgogne-Franche-Comté, Pays de la Loire and the overseas departments.

## 0.41.0 — 2026-12-29

- **Plain parapets, first trial pack** (ADR 0138): `nzl-canterbury` 0.4.0 gives six shop and apartment looks a plain parapet on a share of their template buildings.

  | Look | Share | Height | Thickness |
  |---|---|---|---|
  | brick shops | 0.9 | 1.2 m | 0.3 m |
  | rendered shops | 0.8 | 1.0 m | 0.25 m |
  | precast retail boxes | 0.7 | 0.9 m | 0.2 m |
  | concrete-block shops | 0.6 | 0.6 m | 0.2 m |
  | rendered blocks | 0.5 | 0.6 m | 0.2 m |
  | brick walk-ups | 0.4 | 0.6 m | 0.25 m |

  The values are the compiler's judgement from photographs of central Christchurch and Canterbury towns. They are set on the pack's `use` entries, so the national and shared looks (and other packs) are unchanged.

## 0.40.0 — 2026-12-29

- **Plain parapets on class looks** (ADR 0138 step 2; `pack.schema.json`): `parapet.form` gains `plain` (a low upstand with a 5 cm coping in the look's trim tone; `merlon_m` and `gap_m` are not allowed with it), `parapet.share` (0–1, default 1) gives the share of buildings with the look that get it, drawn from `<feature_id>/pack-parapet`, and a `use` entry may override the shared look's `parapet` key by key, as `roof`. Plain parapets are drawn on template buildings only. No pack uses them yet.

## 0.39.0 — 2026-12-28

- **Ridge rise for unobserved buildings** (`no_lidar.<class>.max_ridge_rise_m`, the field of 0.38.0), so deep farmhouses keep their steep roofs under the 6 m default cap (hub #65, 28 December):
  - `deu-southwest` 0.2.0: farm buildings 10 m and houses 8 m, for Black Forest farmhouses at 45–50° over 16–18 m;
  - `che-mittelland` 0.2.0: farm buildings 9 m, for Bernese and Emmental farmhouses at 42–45° over 16 m or more.

  The values are the compiler's, from the survey's pitches and the looks' typical sizes. `che-prealps` keeps the default, because its farmhouses (about 10–12 m at 38–40°) stay under 6 m.
- **`roof.eaves_m` on the last five looks without it,** so every look has an overhang for the coming eaves drawing:
  - 0 on three flat roofs: `can-prairies` office block and grain terminal, `deu-berlin` block-edge office;
  - 0.3 m on two sheds: `can-prairies` arched machine shed, `deu-north` brick workshop hall.

## 0.38.0 — 2026-12-28

- `no_lidar.<class>.max_ridge_rise_m` (optional, 2–25 m): how high a template roof of the class may rise above its eaves before its pitch is lowered to fit (ADR 0115 ridge cap, 6 m when absent). For regions whose deep buildings keep steep roofs; workstream I fills it from the survey.

## 0.37.0 — 2026-12-28

- **New pack `grc-south-aegean` 0.1.0** (GR-L, the Cyclades and the Dodecanese), as the owner asked on hub #41 and #65: white and blue is the island style, not the national one.
  - **Survey:** a new region in the Greece survey, with ELSTAT 2021 Buildings Census rows for GR-L. Flat terraces cover 86.8% of buildings against 38.8% for Greece, stone frames 27.5%, and four storeys or more 1.2%. The 1989 decree for the Cyclades' traditional settlements requires white limewash.
  - **Looks:**
    - whitewashed cubic houses and village rows with blue, green, oxblood, wood or turquoise joinery;
    - stone houses and field houses;
    - colour-washed and neoclassical Dodecanese houses;
    - the tiled minority of Andros, Kea, Symi and Kastellorizo;
    - small white blocks, white shops and rooms-to-let;
    - `church-cycladic`: whitewashed walls under blue or white domes.
  - **Colours** checked against 40 Commons photographs of Naxos, Santorini, Symi and Lindos (`docs/reference/building-styles/photos/GRC-SA.md`): neutral whites, deeper blues, pale ochre and apricot Dodecanese renders, weathered tiles, buff Dodecanese flat roofs.
- **`grc-country` 0.5.0:** its church becomes the mainland Byzantine look (stone and brick under red tile). The white and blue church moves to the island pack.
- `geography.json` 0.1.0 is regenerated, and `grc-south-aegean` claims GR-L.

## 0.36.0 — 2026-12-28

- **`geography.json` 0.1.0** (P2-57, `--style auto`): where each of the 214 packs applies, generated from the survey tables by `scripts/catalogue/building_geography.py`.
  - Regional packs list their ISO 3166-2 subdivisions.
  - England's five packs list GSS codes instead of the shared `GB-ENG`: their ONS regions and every county, unitary and district authority in them, 2019 and 2025 codes both (`tables/GBR-gss.csv`, from the ONS lookups; Open Government Licence v3, credited in `LICENCE.md`). OSM carries them as `ref:gss` on county and district boundaries.
  - Country packs list only their ISO 3166-1 code.
  - `aus-arid-interior` is `auto: false`, reached only by name.
- The library check rejects a subdivision or country claimed by two packs, a code outside the pack's country, and a pack missing from the file. The file is in the lock but not in `pack_sha256`, so builds that name their pack are unchanged.

## 0.35.0 — 2026-12-28

- More landmark looks, as the owner asked on hub #41 (27 December; ADR 0136 amendment):
  - **`landmarks.json` 0.3.0:**
    - `japanese-castle` (castle_type shiro): white plaster, black boarding, grey tile tiers;
    - `country-house` (castle_type chateau or mansion): pale stone, render and brick under slate or tile, mansard.
  - **Temples and mosques split through country packs,** each pack's entry winning over the generic look:
    - East Asian temples: China (country and six regions), Japan, Korea, Taiwan, Viet Nam;
    - Theravada: Thailand, Myanmar, Laos, Cambodia, Sri Lanka;
    - South Asian: India (country and seven regions), Nepal;
    - Himalayan: Tibet, Indian Himalaya;
    - Ottoman mosques: Türkiye, Bosnia and Herzegovina, Albania, North Macedonia, Bulgaria;
    - tiered-roof mosques: Indonesia, Malaysia;
    - Sahel earth mosques: Mali, Burkina Faso.
  - **`church-greek`** in the Greece pack: Cycladic white under blue roofs, with mainland stone, brick and red tile as the smaller share.
- 38 packs gain `landmark_looks`, and their minor versions go up. Temple and mosque colours come from the Commons readings of the generic check for each region; the other four new looks are judgement.

## 0.34.0 — 2026-12-27

- Generic landmark looks (ADR 0136), as the owner asked on hub #41 (27 December): `landmarks.json` 0.1.0 gives one look per type of building, the same in every country, tried after a pack's own `landmark_looks`. Eight entries, by OSM tag:
  - **castle:** `historic=castle` or `city_gate`, or `building=castle`, but never ruins, mottes, earthworks, ringworks, country houses (stately, manor, palace, chateau, mansion) or Japanese castles (`shiro`, white plaster under tile, which the grey masonry look does not fit). Grey and buff stone, few small windows, and a crenellated parapet.
  - **church:** `building` church, chapel or cathedral. Stone, brick and pale render, tall narrow windows, and a steep slate, tile or metal roof.
  - **mosque:** white, cream and sand render, with flat roofs in pale, green or grey.
  - **temple:** temple or shrine. Red, ochre and pale walls, dark tiled roofs and deep eaves.
  - **stadium:** stadium or grandstand. Grey and white concrete and ribbon openings.
  - **glasshouse:** greenhouse or glasshouse. Glass walls, with a pale metal roof, since the library has no glass roof material.
  - **silo:** silo or storage tank. Galvanised steel and concrete, with no windows.
  - **hangar:** grey, green and white metal cladding and wide roller doors.
- Photo check (owner-approved, hub #41, 27 December): 299 Commons photos, several countries per look, with no refusals (`docs/reference/building-styles/photos/LM-<LOOK>.md`). The cell-grid readings went in at half share, and seven looks changed (`landmarks.json` 0.2.0). The castle did not change, because only 9 photos were usable.
  - **church:** more white and cream render, less brick; red clay roofs lead, and grey metal joins them.
  - **mosque:** mud brick and colour accents join the walls; lead-grey and teal domes join the green.
  - **temple:** whitewash is now the commonest wall; grey, brown and gold roofs.
  - **glasshouse:** darker grey-green walls, because glass seen from outside shows the plants and shade inside.
  - **silo:** warmer, lighter concrete greys (concrete elevators outnumber steel bins about two to one).
  - **hangar:** darker military green, plus khaki cladding.
  - **stadium:** small changes.
  - **Too varied for one look,** in the photos: temples (East Asian, South Asian and Theravada) and mosque roofs (Ottoman, tiered tile, Sahel earth). Splitting them is left for later.
- They apply only when a pack is chosen, and match nothing until a lock has the OSM tags source (ADR 0131). Only the look changes, never the LiDAR geometry.
- `gbr-northern-england` 0.2.1: its `fortified-masonry` entry also matches `historic=city_gate`, so Carlisle Castle's gatehouses take the red sandstone. Found by matching the real OSM areas of the castle.
- `landmarks.json` enters every pack's hash, so every pack's sha256 in `library.lock` changes. No pack file changes.

## 0.33.0 — 2026-12-27

- First landmark look (ADR 0133). `gbr-northern-england` 0.2.0 gains `fortified-masonry`, the opt-in castle look the owner chose for Carlisle Castle (hub #24, option B):
  - **Matching:** given by OSM tag `building=castle` or `historic=castle`; never `ruins=yes`, and never castle_type motte, earthworks, ringwork, stately, manor or palace.
  - **Look:** red sandstone with buff and grey stone, few small windows, and a crenellated parapet on flat roof parts (1.2 m high, 0.6 m thick, merlons 1.5 m, gaps 0.8 m; rendered by workstream H's facade code).
  - It changes the look only, never the LiDAR geometry. Colours are judgement.
- The same pack's gritstone house, gritstone terrace and stone high-street shop gain red sandstone at 0.12 (Carlisle, the Eden Valley, Furness), judgement.

## 0.32.0 — 2026-12-27

- Photo check of the India regional packs (owner-approved, hub #41, 26 December): 315 Commons photos across eight regions, with no refusals (`docs/reference/building-styles/photos/IND-<REGION>.md`). Cell-grid readings went in at half share; eye counts, single photos and low-confidence readings were not applied. All eight packs change (0.1.2):
  - **Central:** blue, teal and green limewash join the mud country-tile house.
  - **Roofs:** weathered grey-brown tile across the tiled looks of the east, west, central and south, the Gangetic country-tile house and the south's laterite tile house.
  - **Himalaya:** lighter, greyer slate.
  - **North:** darker, greyer Rajasthan sandstone, with Jaisalmer orange.
  - **Gangetic:** browner bare brick.
  - **North-east:** bamboo and timber walls and maroon sheet roofs on Assam-type houses.
  - **South:** more white, plus orange, on painted RCC houses.

## 0.31.0 — 2026-12-27

- Photo check of the China regional packs (owner-approved, hub #41, 26 December): 40 Commons photos per region, 280 in all, with no refusals (`docs/reference/building-styles/photos/CHN-<REGION>.md`).
- Cell-grid readings went in at half share; eye counts and single-photo readings were not applied. Six packs change (0.1.2):
  - **North-east:** the seven-storey brick slab gains mauve-brown brick, and painted walk-ups a peach.
  - **North-west:** measured earth tones for the adobe courtyard house and the flat-roof row.
  - **Yangtze:** a weathered whitewash and lighter grey tile for the white-walled house and terrace.
  - **South coast:** neutral to warm grey brick for the Lingnan house (the draft was green-grey).
  - **South-west:** weathered grey-brown fir for the stilt and timber row houses, under mid-grey rather than near-black tile.
  - **Tibet:** weathered whitewash, grey granite facing on the newer Lhasa rows, and greyer earth.
- `chn-north` is unchanged: all three of its readings were single-photo or eye counts.

## 0.30.0 — 2026-12-27

- Every pack gains a `no_lidar` entry for `outbuilding` (sheds, garages, stores), so that the templates of ADR 0115 step 3 also cover unobserved outbuildings when a style names a pack. Until now such a footprint kept today's flat block, as did the one unobserved footprint of the Kaiapoi fixture.
- The entry is judgement and is the same rule in every pack: one storey (a tenth two) of 2.6 m, with the roof forms and pitch of the pack's `farm_building` entry (else `detached_house`), and its hip share counted as gable. Each pack's evidence note says so.
- Every pack takes a patch bump. Products are unchanged unless a style names a pack.

## 0.29.0 — 2026-12-27

- Eight regional packs for India (the owner approved regional packs for China and India only, hub #41, 26 December): `ind-himalaya`, `ind-north`, `ind-gangetic`, `ind-east`, `ind-north-east`, `ind-west`, `ind-central` and `ind-south`, from the regional survey `docs/reference/building-styles/IND-REGIONAL.md`.
- Each is derived from `ind-country` 0.3.0.
  - Weights move only on the census 2011 state shares of roof and wall materials and the 2008-09 dwelling shares (for example stone walls in Rajasthan, tiled roofs in Chhattisgarh and Madhya Pradesh, light walls in the north-east, 'other' dwellings in Maharashtra and Uttar Pradesh). Everything else keeps the country's weights.
  - The `no_lidar` storeys are the country's. The roof-form shares of the house and farm classes are summed from each pack's own looks (judgement).
  - Every pack's confidence is low.
- Regional looks added:
  - Himalaya: slate-roofed house, hill sheet-roof house and stone farmhouse.
  - North: Rajasthan sandstone house.
  - Ganges plain: brick house under country tile.
  - East: Bengal mud house and Kolkata townhouse.
  - North-east: Assam-type house and farmhouse.
  - West: Mumbai residential tower.
  - Centre: mud house under country tile.
  - South: laterite tile house and painted concrete house.
- Not expressible yet: earth roofs, bamboo walls, laterite (tinted stone stands in), curved chala roofs, stilts.

## 0.28.0 — 2026-12-27

- Seven regional packs for China (the owner approved regional packs for China and India only, hub #41, 26 December): `chn-north-east`, `chn-north`, `chn-north-west`, `chn-yangtze`, `chn-south-coast`, `chn-south-west` and `chn-tibet`, from the regional survey `docs/reference/building-styles/CHN-REGIONAL.md`.
- Each is derived from `chn-country` 0.3.0. House storeys, structure (earth, brick, concrete) and the old-house share move with the 2010 census by province; apartment heights move with each region's storey bands. Shops, offices, towers, industry and every colour carried over are kept from the country pack, including its photo-checked colours.
- Regional looks added: north-east coated-steel-roof brick house and row and a seven-storey slab; Beijing hutong row; north-west adobe courtyard house and flat-roof row; Yangtze white-walled house and terrace; south-coast Lingnan brick house, New Territories village house and Hong Kong public-housing tower; south-west timber stilt house and timber row; Tibetan stone, sloping-roof, earth and trader houses, row and farmhouse. Looks that do not occur in a region are dropped, and each pack note says so.
- `chn-country` stays. All regional packs are opt-in and draft. Not expressible yet: stepped and wok-ear gables, battered walls, stilts, cave dwellings.

## 0.27.0 — 2026-12-27

- First use of the balcony fields (0.26.0), owner's option (c): Malta's closed timber balconies (gallariji) on `mlt-old-town-house`, `mlt-valletta-tenement` and `mlt-old-shopfront` are `form: enclosed` with a measured `balcony.palette` (26 samples on 10 of the photographs already taken: dark bottle green #3a3c30 .27, blue #546987 .24, cream #baa78a .23, off-white #c0b3a7 .17, maroon #753e3e .09; mostly overcast, so darker than the painted timber; `photos/MLT-balconies.md`). Other Maltese balconies stay open (14 of 26 photos with balconies show only open stone or iron ones).
- Yemen: the facade mean of Sana'a tower houses with their white gypsum tracery, #b09a86, added at 0.10 (half share, cell-grid readings on 3 photos) to `yem-sanaani-tower-house` and `yem-brick-apartment-building`, because the facade renderer will not draw the tracery (procgen, 26 December).
- Products unchanged: nothing draws balconies yet, and the Yemen change reaches a product only through a style that names the pack.

## 0.26.0 — 2026-12-27

- `balcony.form` (`open` or `enclosed`, default `open`) and `balcony.palette` (1 to 6 colours, weights summing to 1) in the look schemas (packs, shared and national looks), for the balcony renderer to come (workstream H step 4). Evidence: Malta's closed timber balconies, seen in green, maroon, blue and brown (eye counts from photographs, not yet measured colours). `kind` stays free text. No look uses them yet and nothing draws balconies yet, so products are unchanged.

## 0.25.0 — 2026-12-27

- Two new looks the photo notes asked for (owner's option (a), hub #41, 26 December): `mdg-trano-gasy-rendered`, the Merina highland house in white lime render with a dark timber veranda, beside the brick `mdg-trano-gasy` (white render seen on 2 of 3 trano gasy photos; it takes about a third of that look's weight); and `blr-brick-tower`, the Minsk brick residential point block, from the measured brick colours (0.15 of the tower class, judgement: the survey gives no brick share for tower blocks). Madagascar's detached class was at its 7-look cap, so `mdg-villa` (0.06) was folded into the closest look, `mdg-highland-house-l` (plastered, two storeys, L plan). And `kgz-dry-stone-winter-station`, the Kyrgyz shepherds' winter station in dry stone (option (b)): the existing `stone_rubble` wall material carries it, so no new material or schema change was needed; #6f685a measured on one Alai photograph, half of the winter station's weight. The three packs become 0.3.1.

## 0.24.0 — 2026-12-27

- Second photo pass, batch 2: Fiji, Papua New Guinea, Solomon Islands, Vanuatu, Samoa, Tonga, Burkina Faso, Mali, Sudan, and Northland, Gisborne, Hawke's Bay and Southland for the New Zealand packs. 446 more Wikimedia Commons photographs, 88 sampled, no refusal. Changed packs become 0.3.1 (Tonga is unchanged: its one reading was overcast; Gisborne gave nothing to change). Single-photo and cell-grid changes went in at half share; eye-only rows were not applied. Examples: more silver, blue and turquoise roofs in Fiji; weathered grey-brown bush-material walls in Papua New Guinea, Solomon Islands and Vanuatu; pink-brown rust on Burkina Faso's sheet roofs; darker jalous walls in Sudan; lighter red and blue-grey roofs in Northland; Napier's art-deco shops in warmer cream with mint; blue steel roofs and orange-brown brick units in Southland. Dark-clad New Zealand houses are still not settled after both passes, so no dark share was reduced.

## 0.23.0 — 2026-12-27

- Second photo pass for nine thin countries (Côte d'Ivoire, Kuwait, Ethiopia, Zimbabwe, Lebanon, Oman, Tajikistan, Afghanistan, Malawi): 352 more Wikimedia Commons photographs from categories not used before, 113 sampled, no refusal; those packs become 0.3.1. Almost every reading is a cell-grid mean, so every change went in at half share; eye-only rows were not applied. Examples: the first measurements of Malawi's burnt brick (browner; read on government buildings, so half share), a tan stone share for Kuwait's stone-clad looks, greyer and pinker Afghan mud walls (mainly Herat), measured thatch in Côte d'Ivoire, Ethiopia and Zimbabwe, less saturated old stone in Lebanon, warmer sand on older Omani houses. Kuwait's villas are still unmeasured.

## 0.22.0 — 2026-12-27

- First use of `base.palette` (0.21.0): measured painted plinth bands on photographs give two-colour base palettes to the town and colonial looks of Guatemala (red-brown #704e4a, teal #72c7bc), the Dominican Republic (green #345e5c, red #996f69) and El Salvador (dark red #3b2426, yellow #a88647); those packs become 0.3.1. Uruguay (#235e2e), Nicaragua (#dd7446), Cuba (#2f5d67) and Costa Rica (#815343) have one measured colour each, which would give every house on a street the same band, so they keep their darker-than-wall `lightness`; Honduras's bands were judged by eye only. Nothing draws `base` yet, so products are unchanged.

## 0.21.0 — 2026-12-26

- `base.palette` in the look schemas (packs, shared and national looks): colours that vary from building to building, as painted plinth bands do along a street (photo notes for eight Latin American packs). Same shape as `wall.palette`, at most six colours, weights summing to 1. Precedence `colour` > `palette` > `lightness`; `colour` and `palette` together are refused. No look uses it yet, and nothing draws `base` yet, so products are unchanged.

## 0.20.0 — 2026-12-26

- New Zealand regional packs Auckland, Wellington, Otago-Southland, West Coast and provincial North Island revised from the New Zealand survey (docs/reference/building-styles/NZL.md); all six regional packs are now 0.3.0 (surveyed and photo-checked). Only weights between looks changed: no colour, look or id. Examples: Auckland more brick-veneer two-storey houses and dark townhouses, fewer villas, the 1988–2004 plaster-clad house kept; Wellington more two-storey timber on steep sites, less plaster; Dunedin more brick villas; West Coast more fibre-cement. No dark share went down. Outside the national pattern, material shares are the survey's judgement, as each pack's catalogue says. Auckland's confidence rises to medium, as the survey's region table gives.

## 0.19.0 — 2026-12-26

- New Zealand regional packs (Auckland, Wellington, Canterbury, Otago-Southland, West Coast, provincial North Island): wall and roof colours checked against 76 sampled Wikimedia Commons photographs. Canterbury (surveyed) becomes 0.3.0; the five drafts become 0.1.1. Examples: red roofs in Wellington's inner suburbs; grey-green and green villa roofs in Auckland and Canterbury; paler, more orange terracotta in Otago-Southland; strong render colours on West Coast shops. Commons leans towards heritage villas, so no dark or black share was reduced (black houses are common in New Zealand), and the brick share is not settled.

## 0.18.0 — 2026-12-26

- Shared looks: the measured mid-grey of Chișinău precast panels (#878f96) added at 0.10 to `intl-precast-slab-block` and `intl-precast-residential-tower`, the other colours scaled. Evidence: two photographs (docs/reference/building-styles/photos/MDA.md); one city, so a tenth share only. Packs that override these palettes (Poland, Czechia, Slovakia and others) are unchanged.

## 0.17.0 — 2026-12-26

- Fiji, Papua New Guinea, Solomon Islands, Vanuatu, Samoa, Tonga, Burkina Faso, DR Congo, Libya, Mali, Sudan, Yemen, the United Arab Emirates and Belarus (pack version 0.3.0): wall and roof colours of the commoner looks checked against 155 sampled Wikimedia Commons photographs, and the corrections extended to 19 more looks sharing a corrected palette. All 128 country packs are now photo-checked. Examples: weathered iron and painted timber in Fiji and Samoa; darker banco and greyer thatch in Burkina Faso; browner village brick in DR Congo; warm sand render in Libya; salmon blocks in Bamako; buff brick in Sudan; Sana'a bare brick; pale grey fibre-cement village roofs and browner red metal in Belarus. The Pacific and Sahel samples are thin (4 to 12 photos) and largely eye judgement, which is not applied; their changes are at half share. Sahel readings are grid readings only.

## 0.16.0 — 2026-12-26

- Taiwan, Singapore, Myanmar, Mongolia, Uzbekistan, Kyrgyzstan, Iceland, Cyprus, Malta, Moldova, Tajikistan and Afghanistan (pack version 0.3.0): wall and roof colours of the commoner looks checked against 145 sampled Wikimedia Commons photographs, and the corrections extended to 13 more looks sharing a corrected palette. Examples: more varied sheet roofs and weathered tile walls in Taiwan; rust, pink-red and teal corrugated roofs and greyer timber in Myanmar; browner brick and muted red roofs in Mongolia; paler, greyer yellow brick in Uzbekistan (half share, one sunlit wall); grey-painted corrugated iron and crimson-to-maroon roofs in Iceland; sandstone and ochre old-town rows in Cyprus; weathered limestone in Malta; greyer dried mud in Afghanistan. Evidence is thin for Singapore, Uzbekistan and Kyrgyzstan (9 photos each), Tajikistan (8) and Afghanistan (7); every change in Tajikistan and Afghanistan is at half share. A Kyrgyz dry-stone house would need a new wall material and is deferred.

## 0.15.0 — 2026-12-26

- Costa Rica, Panama, Honduras, El Salvador, Nicaragua, Cuba, Paraguay, Jamaica, Haiti, Nepal, Cambodia and Laos (pack version 0.3.0): wall and roof colours of the commoner looks checked against 184 sampled Wikimedia Commons photographs, and the corrections extended to 17 more looks sharing a corrected palette. Examples: old clay tile much browner and greyer across Central America and Paraguay; faded, pinker red sheet roofs in Costa Rica; strong turquoise and blue on Panamanian timber houses; darker, weathered Havana fronts and stronger blues on Cuban placa houses; a wider zinc-roof mix in Jamaica; rust-heavy sheet roofs and a softer pink in Haiti; red-ochre hill houses with slate roofs in Nepal; silver-grey weathered timber on Cambodian stilt houses; darker timber houses in Laos. Painted plinth bands (Central America) are left to the facade renderer, not the palettes.

## 0.14.0 — 2026-12-26

- Angola, Namibia, Botswana, Rwanda, Malawi, Madagascar, Jordan, Lebanon, Iraq, Kuwait, Qatar and Oman (pack version 0.3.0): wall and roof colours of the commoner looks checked against 136 sampled Wikimedia Commons photographs, and the corrections extended to 2 more looks sharing a corrected palette. Examples: weathered brown and grey colonial tile in Angola; yellow German-era shops and grey zinc shacks in Namibia; earth-brown rondavels and grey thatch in Botswana; browner adobe in Rwanda; lighter, more orange red-earth walls and grey thatch in Madagascar; warmer, pinker limestone in Jordan; grey village stone in Lebanon; weathered yellow brick in Iraq; warm render shares in Qatar and Oman. Evidence is thin for Lebanon (7 photos), Kuwait (4, no change) and Oman (4); every change in Lebanon and Oman is at half share. A white-rendered Madagascan trano gasy would need a new look and is deferred.

## 0.13.0 — 2026-12-26

- Israel, Tunisia, Ghana, Tanzania, Uganda, Ethiopia, Senegal, Côte d'Ivoire, Cameroon, Mozambique, Zambia and Zimbabwe (pack version 0.3.0): wall and roof colours of the commoner looks checked against 166 sampled Wikimedia Commons photographs, and the corrections extended to 8 more looks sharing a corrected palette. Examples: greyer weathered stone and walk-up blocks in Israel; southern ochre in Tunisia; much darker, browner mud walls in Ghana and Uganda; rusted and red-painted sheet roofs in Tanzania; grey old thatch in Ghana, Cameroon and Mozambique; sand-coloured render, block and slab roofs in Senegal; mauve-brown rust in Cameroon. Evidence is thin for Tunisia (9 photos), Ethiopia (7, every change at half share), Zambia (10), Zimbabwe (9, grid readings only, half share) and Côte d'Ivoire (12, no change).

## 0.12.0 — 2026-12-26

- Estonia, Latvia, Lithuania, Slovenia, Bosnia and Herzegovina, Albania, Georgia, Armenia, Azerbaijan, Kazakhstan, North Macedonia and Montenegro (pack version 0.3.0): wall and roof colours of the commoner looks corrected against 198 sampled Wikimedia Commons photographs, and the corrections extended to 11 more looks sharing a corrected palette. Examples: greyer, darker and green-painted Baltic boarded houses and red village roofs; less bright Slovenian farmhouses; paler tan brick and stronger render in Albania (at half share, since Commons favours colourful houses); more orange Yerevan tuff and browner Gyumri black tuff; darker Absheron limestone; bright red metal tile on new Kazakh houses; weathered tile in North Macedonia; brown and red metal roofs on Montenegrin mountain houses. Changes resting on one photo or on grid readings only are at half share; colours judged by eye only are not applied. Bosnia (10 photos) mostly confirms the pack.

## 0.11.0 — 2026-12-26

- Venezuela, Ecuador, Bolivia, Uruguay, Guatemala, the Dominican Republic, Ireland, Denmark, Slovakia, Croatia, Serbia and Bulgaria (pack version 0.3.0): wall and roof colours of the commoner looks corrected against 256 sampled Wikimedia Commons photographs, and the corrections extended to 6 more looks sharing a corrected palette. Examples: browner or greyer clay tile across Latin America, inland Croatia and old Serbian villages; ochre render in Venezuela and Bolivia; duller colonial colours in Guatemala; weathered boards in the Dominican Republic; lighter, greyer Irish slate and bolder painted terraces; lighter, more orange Danish tile and darker thatch; re-clad Slovak panel blocks (in the pack's own override of the shared panel looks). Bulgaria's evidence is thin (16 photos), so its roof change is applied at half share.

## 0.10.0 — 2026-12-26

- Argentina, Chile, Colombia, Peru, South Africa, Kenya, Morocco, Algeria, Iran, Saudi Arabia, Malaysia and Sri Lanka (pack version 0.3.0): wall and roof colours of the commoner looks corrected against 185 sampled Wikimedia Commons photographs, and the corrections extended to 3 more looks sharing a corrected palette. Examples: duller, browner brick and weathered tile in Argentina, Colombia and Peru; red adobe and grey or purple weatherboard in Chile; browner South African face brick; duller Kenyan mud walls and weathered thatch; redder, darker Moroccan earth walls; salmon old shophouses in Malaysia. Evidence is thin for Iran, Saudi Arabia and Sri Lanka (5 to 8 photos), so their changes are small.

## 0.9.0 — 2026-12-26

- Russia, Ukraine, Romania, Czechia, Greece, Portugal, Austria, Belgium, Sweden, Norway, Finland and Hungary (pack version 0.3.0): wall and roof colours of the commoner looks corrected against 322 sampled Wikimedia Commons photographs. Examples: weathered brown clay tile instead of bright red in Czechia, Greece, Portugal, Austria and Hungary; maroon and green metal roofs in Russia and Ukraine; stronger village colours in Romania; coloured town houses in Lisbon and Porto; saturated yellow render in Austria; browner Belgian brick; lighter, more orange Falu red in Sweden.
- Corrections extended to 28 more looks with an identical original palette in the same class, in 12 packs (France, Japan, Italy, India, Indonesia, Egypt, Nigeria, the Philippines, Czechia, Greece, Portugal, Finland).

## 0.8.0 — 2026-12-26

- Italy, Poland, the Netherlands, India, China, Indonesia, Türkiye, Egypt, Nigeria, Viet Nam, Thailand, the Philippines, Pakistan, Bangladesh and South Korea (pack version 0.3.0): wall and roof colours of the commoner looks corrected against 295 sampled Wikimedia Commons photographs. Examples: weathered brown-red Italian roofs and grey render; dark grey Polish timber houses and buff clinker; browner Dutch brick and dark grey roof tile; grey cement render and ochre limewash in India; white and pale grey Chinese towers; rust-streaked zinc in Indonesia; the coloured old houses of Istanbul; dustier Egyptian brick; darker, greyer Nigerian mud walls; darker, browner Vietnamese tile; rust-streaked tin instead of painted tin in Bangladesh; cool white Korean apartment towers with accent panels and browner brick. A change resting on a single photo is applied at half strength.

## 0.7.0 — 2026-12-26

- France, Mexico and Japan (pack version 0.3.0): wall and roof colours of the commoner looks corrected against 97 Wikimedia Commons photographs (`docs/reference/building-styles/photos/`). Changes include lighter, browner northern French brick and weathered roofs; dustier, more varied Mexican colonia colours; and dark sidings on Japanese houses.

## 0.6.0 — 2026-12-26

- The last 38 country-wide packs revised from their country surveys (pack version 0.2.0), so all 128 rest on a survey. 25 packs in all are at medium confidence and 103 at low.

## 0.5.0 — 2026-12-25

- 90 country-wide packs revised from their country surveys (pack version 0.2.0): weights between looks now follow census and register figures where they exist, some looks were added or dropped, and each look's catalogue entry names its evidence. 22 packs are at medium confidence and 68 at low; colours and windows are judgement in all of them, because no photograph could be viewed.

## 0.4.0 — 2026-12-25

- Country-wide packs `<iso3>-country` for 128 countries the survey does not cover yet (Europe, Asia, the Pacific, Latin America and the Caribbean, Africa and the Middle East; 6,028 looks). They are first drafts from general knowledge, with no sources consulted: confidence is low, and each pack's note says which regions would need their own pack.
- The catalogue entries of the packs moved from `catalogue.json` to one file per pack, `catalogue/<pack_id>.json` (the single file had passed the repository's 2 MB limit). `packs.load_catalogue()` reads both.

## 0.3.0 — 2026-12-24

- A pack for every region of the survey: 71 packs, 3,425 looks.
- National looks: `national/<iso3>.json`, one file per country, for looks used in more than one of its regions (321 looks). Packs take them with `use`, as they take shared looks, and may now override `roof` as well as `typical` and `wall_palette`.
- Materials: log wall, timber wall shingle, pebbledash (22 wall and 17 roof materials).

## 0.2.0 — 2026-12-24

- After the owner's look at the first pack (hub #41, 2026-12-23): 5 to 7 looks per class (the schema allows 7), dark buildings as looks of their own, houses that are not rectangles, and clearer doors.
- Pack schema, all optional: `typical.plan` (`rect`, `L`, `T`, `U`) and `typical.wing_m`; `porch` (stoop, porch, veranda, recessed, canopy, arcade); `door.kind`, `door.width_m`, `door.height_m`; four more roof forms for a look's typical building (`half_hip`, `gambrel`, `mansard`, `sawtooth`). `no_lidar.roof_forms` is unchanged.
- Materials: 7 more wall materials (vertical timber boards, hung tile or slate, flint, flat metal panel, adobe, bare hollow clay block, ceramic tile) and 5 more roof materials (plain clay tile, timber shingle, thatch, stone slab, green roof). 19 wall and 17 roof materials in all.
- Packs: `nzl-canterbury` 0.2.0, and a first pack for each of the other nine pilot countries.

## 0.1.0 — 2026-12-23

- The first library: 12 wall and 12 roof materials, the pack and materials schemas, and the first New Zealand packs. Nothing in a build reads it yet (ADR 0115).
