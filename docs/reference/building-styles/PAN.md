# Panama (PAN): ordinary building styles

Panama lives in block houses under metal sheet. The 2023 census counted 1.2 million occupied dwellings: 86.3% individual houses and 12.1% apartments (pan-1). Walls are block, brick or concrete in 88.4% of them and timber in 7.4%; roofs are metal sheet in 82.3%, a concrete slab in 7.5%, tile-profile sheet in 6.6% and tile in only 2.25% (pan-2). Nearly half the country lives in and around the capital (pan-17), which is also where almost every slab roof and every tower is: fifty towers of 30 to 74 floors, nine in ten of them built since 2000 (pan-13). The countryside is still one fifth timber, and the indigenous comarcas keep palm and cane. Colours, roof forms, windows and all non-residential classes are without evidence here.

**Status:** desk research by a software agent, 25 December 2026. Not checked by a person. See the [method](README.md).

Data: [`tables/PAN-regions.csv`](tables/PAN-regions.csv), [`tables/PAN-classes.csv`](tables/PAN-classes.csv), [`tables/PAN-sources.csv`](tables/PAN-sources.csv). Source ids such as `pan-2` refer to the last file and to the [sources](#sources) table.

## Region

This survey is at country level: one region, `pan-country`, the whole country. The census table gives materials by province (pan-2); the province blocks carry no name in the extracted text, so the names below are read from the table's standard order and from the totals. The parts that differ most:

- **The province of Panamá** (448,402 dwellings). Block walls on 96%; a concrete slab over 18.5% of dwellings, which is 92% of all slab roofs in the country. The towers (pan-13), the public housing blocks (pan-11), the old quarter of about 800 buildings (pan-14) and the informal hills of San Miguelito (pan-20) are here.
- **Panamá Oeste** (199,081). Estate country: tile-profile sheet on 14% of dwellings and tile on 5%, the highest shares anywhere.
- **Bocas del Toro and Darién.** Timber walls on about half of dwellings (16,310 against 17,214 of block in the first; 8,046 of 14,963 in the second). Houses on posts are photographed in both (pan-23).
- **The indigenous comarcas.** Palm roofs and walls of cane, poles or timber; the 2013 household file, which over-samples them, has palm on 11% of roofs (pan-5).
- **The central provinces** (Los Santos, Herrera, Coclé, Veraguas). The home of quincha and tile, now small: in Los Santos 2.9% of dwellings are quincha or adobe and 4.8% are tiled.
- **Colón.** A wet Caribbean port (pan-15) rebuilt after fires, with the free zone beside it.

## National statistics

Occupied private dwellings, census 2023 (pan-2):

| Walls | All | Urban | Rural |
|---|---:|---:|---:|
| Block, brick, stone, concrete | 88.4% | 97.1% | 69.0% |
| Timber | 7.4% | 1.6% | 20.3% |
| Metal sheet | 1.8% | 0.9% | 3.7% |
| Palm, cane, poles | 1.1% | 0.1% | 3.5% |
| Quincha or adobe | 0.65% | 0.1% | 1.9% |
| Dwellings | 1,201,809 | 827,678 | 374,131 |

| Roof | All | Urban | Rural |
|---|---:|---:|---:|
| Metal (zinc, aluminium) | 82.3% | 77.7% | 92.4% |
| Concrete slab | 7.5% | 10.8% | 0.3% |
| Tile-profile sheet (tejalit, panalit, techolit) | 6.6% | 8.4% | 2.5% |
| Tile | 2.25% | 2.9% | 0.8% |
| Palm | 1.2% | 0.0% | 3.7% |

- **Dwelling type** (pan-1): individual houses 86.3%, apartments 12.1%, rooms in tenement houses 0.8%. A quarter of all dwellings counted were unoccupied.
- **Tenure tells the estates apart.** Of dwellings under tile-profile sheet, 66% are mortgaged; of tiled ones 56%; of metal-roofed ones 12% (pan-2). The first two are the roofs of developer housing.
- **What is built now** in the capital district (pan-3, first half of 2025): 328 residential buildings and 2,473 dwellings; 85% of the dwellings are in 20 apartment buildings of 105 dwellings each; 285 single houses, nine in ten of three or four rooms; 15 duplexes; 8 rows.
- **Floors** (pan-2): tile or similar 56.6%, concrete 34.9%, earth 5.4%, timber 2.9%.
- **The 2013 household file** (pan-4, pan-5) has block on 61.7% of walls and timber on 23.1%, because its sample is weighted towards the comarcas; its metal-roof share, 83.1%, matches the census.

## Classes

### Detached houses

- **Block and metal sheet.** The census leaves little else: outside flats, about 0.87 of houses are under metal (the compiler's arithmetic, pan-2). Small houses of unreinforced block without corner columns are described as the usual cheap house (pan-6).
- **Estate houses.** Tile-profile sheet and tile go with mortgages (pan-2). What tejalit and its like are made of is not said in any source read; the table files them under fibre cement.
- **Timber.** 88,847 dwellings, 85% of them rural (pan-2). The canal brought prefabricated timber-frame houses with verandas (pan-12); canal-company quarters were pine clapboard under corrugated iron, grey with white trim, with screened verandas (pan-16).
- **Quincha.** Earth on a frame of timber and cane; 7,811 quincha or adobe houses were lived in in 2023 (pan-2, pan-9). In Veraguas most were built between 1860 and 1945 (pan-7).
- **Render against bare block** is not recorded; the 0.72 and 0.15 in the table are judgement.

### Houses in rows

- Not counted by the census. Duplexes and rows are 23 of 328 buildings permitted in the capital district (pan-3).
- The old quarter: houses of the late 18th to early 20th centuries in colonial, neoclassical, Caribbean and Art Deco dress (pan-14, pan-18).
- Timber tenements of the canal years, with fretwork balconies, in Calidonia and El Chorrillo: most have gone (pan-10). Rooms in tenement houses are still 0.8% of dwellings (pan-1).

### Apartment blocks

- 12.1% of occupied dwellings (pan-1). Slab roofs, 7.5% of dwellings, are the trace of them in the material table (pan-2).
- Public blocks: slab towers of 10 and 13 floors in open ground from the mid-century, ten of them at Barraza, and lower blocks after 1989 (pan-11).
- Private building is tall: 105 dwellings per apartment building in the 2025 permits (pan-3); residential towers to 74 floors (pan-13).

### Shops, industry

- No evidence beyond the existence of the Colón free zone (pan-15). The rows are empty.

### Offices

- Only towers are described: 50 of 152 to 284 m, 23 over 200 m, a median of about 55 floors; 8% from the 1990s, 34% from the 2000s, 58% from the 2010s (pan-13). The list mixes flats, hotels and offices and names the use of two.

### Farm buildings

- The rural columns of the tables above are rural homes: block 69%, timber 20%, metal roofs 92%, palm 3.7% (pan-2).
- Traditional houses of palm, cane and boards, and of quincha, have been replaced by block, concrete frames and zinc (pan-7). Nothing on sheds, dairies or packing houses.

## Sources

Opened on 25 December 2026. Kinds: statistics (S), literature (L), photograph (Ph). Full titles, URLs and licences are in [`tables/PAN-sources.csv`](tables/PAN-sources.csv).

| Id | Kind | Source | Used for |
|---|---|---|---|
| pan-1 | S | INEC, census 2023, housing commentary | Dwelling types |
| pan-2 | S | INEC, census 2023, table 23 | Walls, roofs, floors by area and province |
| pan-3 | S | INEC, building permits, capital district, 2025 | What is built now |
| pan-4, pan-5 | S | MICS 2013, variables in the World Bank catalogue | Walls and roof in 2013 |
| pan-6 | L | World Bank blog, 2013 | Unreinforced block houses |
| pan-7, pan-8 | L | Aponte 2025 (Veraguas); Arroyo Duarte 2023 (Azuero, abstract) | Traditional houses |
| pan-9 to pan-11 | L | La Estrella de Panamá, three articles | Quincha, Caribbean timber, public housing |
| pan-12 | L | Cerón 2022, Universidad de Panamá | Prefabricated timber houses |
| pan-13 to pan-17 | L | Wikipedia: tallest buildings, Panama City, Colón, Canal Zone, Panama | Towers, districts, climate |
| pan-18 to pan-21 | L | Wikipedia (es): Casco Antiguo, Quincha, San Miguelito, Palafito | Old quarter, terms |
| pan-22, pan-23 | Ph | Commons categories: houses, stilt houses | What is photographed |
| pan-24 to pan-26 | Ph | Quincha house (Jopcu3251, CC BY-SA 4.0); Bocas del Toro house (public domain); Gatún house (Cz ferenc, CC BY-SA 3.0) | Page text only |

- **Photographs:** none was viewed. The tool returns a page's text, so only names, descriptions, authors and licences were read. Nothing is copied.
- **Texts:** all summarised in the compiler's words. PDFs were read with a text extractor and not kept.

## Gaps

- **Detached against joined houses** is not in the census, and no source counts storeys.
- **Render against bare block,** and corrugated against ribbed sheet, are not recorded. **Tile-profile sheet** is named by brand only.
- **No colour evidence.** Every colour cell is empty. Roof forms, pitches, eaves, windows and balconies: no source.
- **Province names** in the census table are inferred from its order; the figures by province should be checked against the published table.
- **Shops, mid-rise offices, industry and farm sheds** are undescribed, and so is the ordinary private apartment building. The tower list does not give uses.
- **Canal Zone houses and timber tenements** are described but not counted.
- **Requests that failed** (not cited): the country risk profile at the disaster-risk facility (403); the regional exposure-model documentation (404); a paper on Veraguas at one journal host (no answer; the same study was read elsewhere, pan-7); the archive link of the Azuero paper redirected to an abstract page, and its full text was not read (pan-8).
