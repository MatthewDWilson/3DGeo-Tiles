# Workstream I, regional building styles: findings and limitations

Written on 27 December 2026 at the owner's request, so that what the work found, what it cannot claim and what is left for review are in one place. Sources: `docs/history/status-log.md` (workstream I section), ADR 0114, ADR 0115 and its amendments, this folder's README, `measured.md`, `packs/` and `photos/` notes, and the library's `CHANGELOG.md`. Every figure below comes from those files or from counting the library files at version 0.22.0.

## 1. What was built

### Survey
- **138 country pages:** 10 pilot countries split into 71 regions (497 region-and-class rows, 521 sources), and 128 countries surveyed as one region each, `<iso3>-country` (896 rows, 3,001 sources, 658 of them statistics). The join script reports `138 countries, 0 problems`.
- **Confidence:** no row is high. Pilot: 111 rows medium, 386 low. Country-wide: 167 medium, 729 low.
- **What the pilot rows rest on:** literature 173, statistics 168, judgement 143, photographs 8, measured 5.
- **`measured.md`:** counts, heights, footprints, roofer roof forms and orthophoto roof colours per archetype, from 12 of our own products (Kaiapoi, Christchurch, Auckland and others).

### Style library (`packages/core/src/three_dgeo_tiles/buildings/library/`, version 0.30.0)
- **199 packs:** 71 regional and 128 country-wide. 30 packs are medium confidence (25 country-wide, plus Canterbury, New South Wales, Ontario, provincial North Island and Auckland). The other 169 are low.
- **9,471 looks** in the packs (counted at 0.22.0). They draw on 27 shared looks (`shared.json`, the same building in many countries) and 321 national looks (`national/<iso3>.json`, for the 10 pilot countries). Each class has 5 to 7 looks, raised from the drafted 3 to 5 after the owner looked at the first pack.
- **39 materials:** 22 wall, 17 roof. All are generated from parameters, with no image files.
- **Pack history:**
  - 0.1.0 to 0.3.0 (23 to 24 December): the regional packs.
  - 0.4.0: the country-wide drafts, written from general knowledge.
  - 0.5.0 and 0.6.0: those drafts revised from the surveys.
  - 0.7.0 to 0.17.0: the photo checks.
  - 0.18.0: a shared panel grey.
  - 0.19.0 and 0.20.0: New Zealand.
  - 0.21.0 and 0.22.0: the base palette.
- **Building gallery** (`scripts/catalogue/building_gallery.py`): a flat preview (ADR 0115 section 8). Contact sheets are in `docs/evidence/building-gallery/`.

### Photo colour check (`photos/`)
- **Coverage:** all 128 country packs and the 6 New Zealand regional packs, from Wikimedia Commons only.
- **Downloaded:** 5,326 photos, listed in the 134 provenance files. These were 800 px thumbnails, at most 40 per country, and are kept outside the repository.
- **Sampled:** about 2,100 photos for the country packs (97 in the pilot, then batches of 295, 322, 185, 256, 198, 166, 136, 184, 145 and 155) and 76 for New Zealand.
- **Refusals:**
  - The first fetch got a 429 after 11 calls (25 December, 14:50 UTC).
  - A single retry used Wikimedia's User-Agent rules and batched calls at one request per 5 s. It made 126 requests with no refusal.
  - No later batch was refused (about 700 requests for the second batch alone).
- **Spread of corrections:** a correction made to one look was copied to other looks in the same class that had the same original palette: 28 looks in 0.9.0, and 3 to 19 per later batch.

## 2. Main findings

### The surveys corrected the drafts
The country-wide drafts, written from general knowledge, gave too much weight to recent houses, two-storey houses and large panel blocks. The surveys mostly moved weights between looks:
- **Poland:** houses by period are 17% before 1945, 45% from 1945 to 1988 and 38% since. The draft had 18%, 24% and 58%.
- **Hungary:** 26%, 43%, 22% and under 10% across four periods. The draft had 19%, 34%, 20% and 27%.
- **Czechia:** panel blocks were cut from 0.44 to 0.32 of apartments, because 32% of apartment houses have panel walls. The draft had used their share of dwellings.
- **India:** flat-roofed looks were cut from 0.84 to 0.57 of houses. The 2011 census gives tile on 22% of roofs.
- **Guatemala:** metal sheet covers 68.1% of dwellings (2018 census). House slab roofs went from about 0.42 to about 0.24.
- **Colombia:** metal sheet 38%, asbestos cement 29%, slab 22%, clay tile 8%. The draft had tile on about 23% of houses.
- **Côte d'Ivoire:** plant-fibre roofs are 16.7% of households and earth walls 37 to 41%. The draft had 4% thatch.
- **Looks the drafts lacked:**
  - Afghan stone-in-mud houses: 17.7% of households.
  - Cambodian sheet-clad houses: 17.0% of dwellings.
  - Honduran fired brick: 13.0%.
  - Austrian houses from before 1919: 12% of houses.

### The photos corrected the colours
- **Old roofs:** weathered clay tile is browner and greyer than the drafts' bright red. This held in Czechia, Greece, Portugal, Austria, Hungary, inland Croatia, Serbia, Central America and Paraguay.
- **France:**
  - All 7 northern brick samples (for example #ac8354 and #a78267) were lighter and less red than the pack's #9c4a36.
  - 8 of 9 northern row houses were brick.
  - The pack's red tile #a5492f was not seen on any old Nord roof.
- **Earth walls:** much darker and browner in Ghana and Uganda, and darker and greyer in Nigeria.
- **Yemen:** the facade averages of Sana'a tower houses, #b6998c to #b8a793, are well above the pack's #a87050, because of the white gypsum tracery.
- **Chișinău panels** measured mid-grey (#878f96). This colour was added at 0.10 to two shared panel looks.
- **Plinth bands:** painted bands on town houses appeared in 8 Latin American packs and were measured in 7. They led to the `base.palette` amendment.

### New Zealand
- **Canterbury:**
  - Green roofs: 3 of 17 visible roofs, though the palette had no green. A green at 0.12 was added.
  - Brick: none photographed, though the BRANZ-based pack gives brick to about half of the houses.
- **Wellington inner suburbs:** red corrugated roofs on 5 of 16. The palette had only greys, from the post-war Porirua product.
- **Otago-Southland:** terracotta on 7 of about 20 roofs. It measured paler and more orange (#a06347) than the pack's #8a4a38.
- **West Coast:** strong render colours on 5 of 19 shop fronts.
- **Dark-clad houses:**
  - Provincial North: 0 of 16 houses.
  - Wellington: 0 of about 20.
  - Auckland: 0 of 13 villas.
  - Canterbury: 1 dark cottage among 16 villas, plus 2 modern houses among 40 photos.
- **Survey revision (0.20.0):** weights only. Auckland got more brick-veneer two-storey houses and dark townhouses, Wellington more two-storey timber, Dunedin more brick villas and the West Coast more fibre cement.

## 3. Limitations of the evidence

### Survey statistics
- **Statistics and judgement:**
  - Statistics give dwelling type, storeys and building age, where a census has them.
  - Statistics also give house wall and roof material in the United States, Brazil and Christchurch, and nationally in England, New Zealand and Australia.
  - Judgement covers almost everywhere: roof-form shares, the split between roof materials, every colour, windows, eaves, and the shop, office, industrial and farm classes. Most shop, office and industrial rows are empty.
- **One evidence value per row:** a row's `evidence` takes its strongest kind, but most rows mix statistics (storeys, eras) with judgement (forms, colours). This is method question 2 in the README.
- **Rows with no statistic:** in six countries no row rests on statistics (Haiti, Libya, North Macedonia, Russia, Taiwan, Yemen). Libya has no statistics source at all.
- **Fewer than 15 sources:** Burkina Faso (13), DR Congo (13), Cameroon, Madagascar, Malawi, Sudan and Moldova (14 each).
- **Second-hand readings:**
  - Where a statistics office refused the request, the figures come from a press report or a secondary paper.
  - Some tables are unweighted sample counts from survey catalogues.
  - Each such row says so.
- **Confidence lowered from medium to low when staged** (`packs/<iso3>-country.md`):
  - Denmark: weights rest on building periods only, and no wall or roof statistic was reached.
  - Chile: the split between detached, paired and row houses comes from a table for people aged 60 and over.
  - Philippines: the census was read at second hand, in a news report.
  - Türkiye: the census is from 2000 and was read at second hand.
  - Moldova: the census wall-material labels were read from a scrambled text layout, and their split between houses and flats is the compiler's own.
  - Algeria: the census and housing-programme figures were read at second hand, and their items do not sum to the stated total.
- **Sources read by script:** in China, Taiwan, India, Bangladesh, Indonesia, Malaysia, Singapore, Nepal, Japan and South Korea, some sources were read by a script, outside the method, while the web tools were at their limit. The owner kept them, with a note at the end of each page (hub #41, 25 December). Weak points:
  - China: the village census table (chn-4) could not be re-confirmed. A later read returned garbled text.
  - Japan and South Korea did not record which sources were read this way.
  - Japan also repeated one Wikimedia request after a rate-limit answer.
  - India: ind-8 was re-read through the page reader and matches.
- **Coarse regions:** country-wide packs treat a whole country as one region, against the region rule. China, Russia and India are far too coarse. Each pack note lists the regions it would need.
- **Open method questions:** the README lists eight (denominator of `stock_share`, low blocks of flats, missing vocabulary, era bins and others). None is answered yet.

### Photo check
- **Bias in Commons:** it favours heritage, tourist and colonial-centre buildings. Ordinary suburbs, barrios, villas, offices and industry are thinly photographed. Offices, industry and shops were mostly left unchanged.
- **Accuracy:** lightness is uncertain by about ±10% because of exposure and sky light. Many readings are cell-grid means, not hand-placed boxes. All of Yemen, Zimbabwe and the Sahel are grid readings only.
- **New Zealand villa bias:**
  - Commons' New Zealand house photos are mostly heritage timber villas.
  - Street views hide houses behind fences and trees.
  - Black and dark-clad houses are common in New Zealand but are modern and rarely photographed.
  - So no dark or black share was reduced, although the Canterbury, Auckland, Wellington and provincial North proposals would have lowered them. The brick share is also unsettled.
  - Northland, Gisborne, Hawke's Bay (no Napier files) and Southland houses are barely photographed.
- **Thin countries:**
  - Unchanged: Côte d'Ivoire (12 photos, nothing usable for houses or roofs) and Kuwait (4 samples, villas all backlit).
  - Every change at half share: Ethiopia (7), Zimbabwe (9), Lebanon (7), Oman (4), Tajikistan (8) and Afghanistan (7).
  - Changes at half share: the Pacific and Sahel packs (4 to 12 photos each), Albania (colourful houses over-represented), Bulgaria's roofs (16 photos) and Uzbek brick (one sunlit wall).
  - Thin with small changes: Bosnia (10), Tunisia (9), Zambia (10), Singapore, Uzbekistan and Kyrgyzstan (9 each), and Iran, Saudi Arabia and Sri Lanka (5 to 8).
  - Malawi's burnt brick, the pack's main wall, could not be measured.
- **Weak readings:**
  - A change resting on one photo went in at half strength.
  - From 0.12.0 on, colours judged by eye alone were not applied. This covers white colonial towns, rust counts and Aden's coloured balcony fronts.
- **Processed photo series:**
  - 9 of Auckland's 13 villa photos are one author's strongly processed series, so their walls read bluer than they are.
  - The provincial North grey-green roofs rest on 3 photos of one processed series.
  - Processed and colour-cast photos were dropped in Yemen and elsewhere.
- **What has not been checked:**
  - No pack has been applied to a built site and compared with it.
  - The only measured inputs are a few New Zealand roof palettes taken from our products' orthophoto colours (Auckland, Porirua, Franz Josef, Northland), one site each. Those colours are sunlit, seen from above, and paler than from the street. The Christchurch product also has a green cast.
  - No person has checked any survey page or pack. ADR 0114 and every page say shares are estimates until someone does.

## 4. Limitations of what renders today
- **Products are unchanged until a style names a pack:**
  - ADR 0115 step 2 (`building.pack`, pack resolution, `style_choices`) is PR #202 and is waiting for the owner.
  - No shipped style names a pack, and packs are opt-in only through `--style` (ADR 0079).
- **What a pack changes, once named (step 2):** the facade colour, the door colour and the unobserved roof colour. The window texture, facade variant and roof pattern stay the style's.
- **Facade cells are not look-specific yet.** `wall_material` is recorded, but no material is drawn until `procgen`'s cell renderer and normal maps (step 4).
- **Not drawn yet:** `base`, `balcony` and `eaves_m` are in the format, and the gallery shows eaves, porches and balconies, but no product draws them. `base` waits for the `ground` step, and balconies and eaves are geometry.
- **Roof material:**
  - `roof_material` is not recorded, because `appearance()` chooses no roof material yet.
  - `material_by_colour` is deferred, so `REDDISH_TILE_BOOST` still runs when a pack is named.
  - Both wait for the step that chooses the roof material from the look (ADR 0115, step-2 amendment).
- **Plinth palettes:**
  - Only Guatemala, the Dominican Republic and El Salvador, where two plinth colours were measured, have a two-colour `base.palette`.
  - Uruguay, Nicaragua, Cuba and Costa Rica had one measured colour each, so they keep a darker `lightness`.
  - Honduras was judged by eye only and has no palette.
- **Sites without LiDAR:** STATUS records no PR yet for step 3 (`buildings/templates.py` and the `no_lidar` wiring), so `no_lidar` and `typical` are unused in builds.
- **Not expressible in a pack:** two wall materials on one building, dormers, bay windows, parapets in front of pitched roofs, open under-storeys and piles, barrel roofs, and an empty class.

## 5. Open items for the end-of-work review
Street-level and facade-rendering findings are in [`docs/STREET-REALISM-FINDINGS.md`](../../STREET-REALISM-FINDINGS.md) (workstream H); several items below are procgen's.

Who acts: **styles** (packs, survey, materials list), **Phase 2** (style and pack schema owner), **procgen** (facade renderer and material generators), **owner** (decisions).

### From the facade notes
1. **Plinth and lower-wall bands** (Uruguay, Guatemala, Dominican Republic, Honduras, El Salvador, Nicaragua, Cuba, Costa Rica):
   - The format holds them: `base.palette`, filled for Guatemala, the Dominican Republic and El Salvador.
   - procgen: draw `base` in the `ground` step and carry the seed test.
   - styles: decide whether the four single-colour countries need a second photo pass.
2. **Malta's closed timber balconies:** done in library 0.27.0. `balcony.form` and `balcony.palette` (0.26.0) carry them, measured on 10 photos (`photos/MLT-balconies.md`). procgen draws balconies in step 4.
3. **Moldova's precast-panel grey:** added to the shared panel looks at 0.10 (0.18.0), from one city.
   - styles and Phase 2: confirm or revise it with photos from other cities.
4. **Afghanistan:** brown and orange-brown commercial cladding, and red-orange tiled towers. Noted, not applied.
   - styles: palette.
   - procgen: cladding pattern.
5. **Kyrgyzstan's dry-stone house** (#6f685a): done in library 0.25.0 as `kgz-dry-stone-winter-station`, on the existing `stone_rubble` wall material (no new material needed), at half share because it rests on one photo.
6. **Madagascar's white-rendered trano gasy:** done in library 0.25.0 as `mdg-trano-gasy-rendered`. `mdg-villa` was folded into `mdg-highland-house-l` because of the 7-look cap. A Minsk brick tower (`blr-brick-tower`) was added in the same version.
7. **Sana'a tracery** (Yemen): the step-4 renderer will not model tracery (procgen, 26 December), so the facade mean #b09a86 was added at 0.10 to the tower house and brick apartment palettes (library 0.27.0). A painted window surround in white gypsum over brick is a possible later procgen item. Its colour is not measured (the tracery is a few pixels wide on the photographs), and its width is judgement: about 0.2–0.4 m around each window and in bands between floors.

### Other open items
8. **Second photo pass for thin countries:** done in library 0.23.0 and 0.24.0 (owner's option (d)). 22 areas, 798 photos, 201 sampled (`photos/<ISO3>-2.md`). NZ dark-clad and brick shares are still unsettled (item 9).
9. **New Zealand dark-clad and brick shares:** both kept from the survey because the photos cannot settle them.
   - owner, or a person who knows the stock: check them.
10. **Looks the pack notes propose but nobody has written** (national looks proposed in the pack notes). styles.
11. **Regions that country-wide packs would need** (each pack note lists them):
    - **China and India:** done, at the owner's request (hub #41, 26 December). China has seven regional packs (library 0.28.0, `CHN-REGIONAL.md`) and India eight (0.29.0, `IND-REGIONAL.md`). They were drafted without photographs, and India's survey found no new state tables (52 of 56 rows low confidence).
    - **Every other country:** stays at country level, as the owner asked. styles.
12. **Format gaps from section 4** (two wall materials, dormers, bay windows, parapets, piles, barrel roofs, an empty class):
    - Phase 2: schema.
    - procgen: rendering.
13. **Survey method questions 1 to 8:** answered in ADR 0130 (three new columns, class rules, vocabulary). The new columns are filled from each row's note: of 1,498 rows, 1,170 have `evidence_detail`, 296 `stock_basis` and 171 `wall_basis`; a silent note leaves the cell empty. styles.
14. **Survey vocabulary gaps:** an earth roof has no `roof_materials` term (Afghanistan, Tajikistan). There are also the missing terms in method question 5. styles.
15. **The owner's window rules** from the look at the ten packs: no window above the line where the roof slope begins unless it is whole, and no window against the front door. They are in the gallery preview and were passed to procgen; the cell renderer must keep them. procgen.
16. **ADR 0115 steps:**
    - Step 2: done (#202, 0.160.0).
    - Step 3, sites without LiDAR: done. The functions are #217 (styles), the wiring #219 (Phase 2, P2-48), and every pack covers outbuildings (#221, library 0.30.0).
    - Step 4, the cell renderer and normal maps (procgen, then a P2 item for plan §5.4).
    - The deferred `roof_material` and `material_by_colour` (Phase 2).
17. **Contact sheets of all 214 packs** in the gallery. They are listed as next in STATUS. styles, under the heavy-job lock.
18. **Landmark policy** (`docs/reference/landmark-policy.md`): a draft with ten open questions at its end. The owner has to accept it before any landmark stage is built.
19. **A person's check of the survey and packs:** the largest gap in the evidence. Corrections can be opened as `Building styles: <ISO3>` issues. owner.
