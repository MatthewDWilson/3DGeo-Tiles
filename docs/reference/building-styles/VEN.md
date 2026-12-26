# Venezuela (VEN): ordinary building styles

Venezuela is a very urban country (88% of people, ven-3, ven-21) that lives mostly in houses its people built themselves: in the 2015 living-conditions survey 64% of dwellings were self-built, 20% built by private firms and 16% by the state (ven-3). The 2011 census counted 8.2 million family dwellings: 71.5% plain houses (casas), 5.2% suburban quintas, 13.8% apartments and 9.1% ranchos, by which the census means dwellings of waste materials (ven-1). The only table of materials reached is old and unweighted: in a household file of 2000, walls were rendered block or brick in 75% of households and bare block or brick in 10%; roofs were metal sheet in 53%, a flat concrete slab (platabanda) in 38%, asbestos cement in 5% and tile in 3% (ven-5, ven-6). Everything about colour, windows, roof form and every non-residential class is without evidence here.

**Status:** desk research by a software agent, 25 December 2026. Not checked by a person. See the [method](README.md).

Data: [`tables/VEN-regions.csv`](tables/VEN-regions.csv), [`tables/VEN-classes.csv`](tables/VEN-classes.csv), [`tables/VEN-sources.csv`](tables/VEN-sources.csv). Source ids such as `ven-5` refer to the last file and to the [sources](#sources) table.

## Region

This survey is at country level: one region, `ven-country`, the whole country. The census table by state (ven-1) shows where the national row fits least:

- **Caracas, Miranda and La Guaira.** Flats are 40.6% of dwellings in the Capital District, 32.3% in Miranda and 27.5% in La Guaira (Vargas in the table); the three hold 49% of the country's apartments. About 45% of the people of Caracas live in hillside barrios that cover a quarter of the urban area (ven-16). All but one of the twenty tallest buildings are in Caracas (ven-15).
- **Zulia and the hot west.** The most ranchos of any state (106,971, 10.8% of its dwellings) and few flats (7.4%). Maracaibo is hot and semi-arid (ven-18). Stilt houses stand on the lake and the Sinamaica lagoon (ven-23).
- **The Andes (Mérida, Táchira, Trujillo).** Few ranchos (2.6% in Mérida). Owner-built town houses of two or three storeys in a concrete frame with clay block make up about 40% of the buildings of Mérida (ven-8).
- **The plains and the delta.** Ranchos are 15% to 17% of dwellings in Guárico, Apure, Cojedes and Delta Amacuro; indigenous dwellings are counted in Amazonas, Delta Amacuro and Bolívar (ven-1).
- **The dry north-west.** Coro keeps over 600 listed buildings of adobe and bahareque (ven-19).
- **Ciudad Guayana.** A city planned from 1961, with subdivisions of uniform houses (ven-20).

## National statistics

Dwelling type:

| Type | Census 2011, dwellings (ven-1) | ENCOVI 2015, households (ven-3) | MICS 2000 file, unweighted (ven-4) |
|---|---:|---:|---:|
| Casa | 71.5% | 78.6% with quintas | 68.1% |
| Quinta or casa-quinta | 5.2% | (26.3% of the casas) | 5.9% |
| Apartment | 13.8% | 10.3% | 17.3% |
| Rancho | 9.1% | 9.7% | 8.0% with rural ranchos |
| Indigenous, tenement, other | 0.4% | 1.2% (annexe, rural) | 0.6% |

Materials, MICS 2000 household file, 4,271 households, unweighted (ven-5, ven-6, ven-7):

| Walls | Share | Roof | Share | Floor | Share |
|---|---:|---|---:|---|---:|
| Block or brick, rendered | 75.4% | Metal sheets | 53.4% | Cement | 63.1% |
| Block or brick, not rendered | 10.1% | Platabanda (flat slab) | 37.7% | Tile, terrazzo, vinyl, parquet | 34.6% |
| Concrete | 5.3% | Asbestos cement | 5.1% | Earth | 2.3% |
| Earth (adobe, rammed earth, bahareque), rendered | 3.9% | Tile | 3.4% | | |
| Earth, not rendered | 1.2% | Other | 0.4% | | |
| Sawn timber and other | 4.0% | | | | |

- **Read with care.** The material table is 26 years old and is a count of cases in a survey file, not a weighted estimate. The 2011 census asked the same questions, but its tables could not be reached (see Gaps).
- **Who built the stock** (ven-3): self-built over ten years old 47.0%, self-built newer 17.3%; public 12.7% and 3.1%; private 14.6% and 5.3%.
- **Growth.** 5.19 million occupied dwellings in 2001 and 6.95 million in 2011 (ven-1); 27% of occupied houses were reported as built after 2001, a figure the source itself doubts (ven-2).
- **What a rancho is.** In the census, a dwelling of waste materials such as board, sheet metal or cane (ven-1, ven-22). A barrio house of block is a casa. So the 9% of ranchos and the roughly half of townspeople who live in barrios (ven-9) are different counts.

## Classes

### Detached houses

- **Rendered block** is the wall of three households in four, and bare block or brick of one in ten (ven-5). The picture of barrios as bare red block is therefore the look of a minority of houses, or of side and rear walls the question does not ask about.
- **Roofs.** Taking flats out of the household file leaves houses at about 0.65 metal sheet, 0.25 flat slab, 0.06 asbestos cement and 0.04 tile; this is the compiler's arithmetic (ven-4, ven-6). Tile is rare.
- **Quintas** are 5.2% of dwellings, about one house in fifteen (ven-1). The ENCOVI figure of 26% casa-quintas uses a wider meaning (ven-3).
- **Ranchos** of board and sheet are 9% of dwellings, most in Zulia, Carabobo, Miranda, Lara and Aragua (ven-1, ven-2).

### Houses in rows

- **Andean town house** (ven-8): two or three storeys, 3 to 5 m wide and 12 to 15 m deep, storeys of 2.8 m, 3 to 5 cm from its neighbours; a concrete frame with hollow clay block; a light sheet roof on steel beams, or a roof terrace behind a parapet 1 m high. Built by its owners for 25 to 60 years.
- **Caracas barrios** (ven-9): clay block, cement and sheet roofs; houses grow from one storey to three or more; joined groups cover 74% of the barrio land studied and buildings of more than two storeys stand in 71% of the zones.
- No source counts joined houses, old town-centre rows or developer town houses.

### Apartment blocks

- 13.8% of dwellings, half of them in and around Caracas (ven-1).
- Named types: the superblocks of the 23 de Enero estate, opened in 1956 (ven-12, ven-13); the eight 44-storey towers of Parque Central, 317 flats each, 1972 (ven-14); the blocks of the housing mission since 2011, some built by Russian, Chinese and Belarusian firms (ven-11). The mission's totals are disputed and include rebuilt barrio houses (ven-11).
- No source describes the ordinary private apartment building of 1950 to 1990, which is probably the commonest.

### Shops, industry

- No evidence. The rows are empty.

### Offices

- The twenty tallest buildings have 26 to 62 floors; nine date from the 1970s, five from the 1980s, six from the 1990s and none from this century (ven-15). Eight of the nine oldest are residential (ven-14).

### Farm buildings

- Rural houses by the main roads: small rectangular volumes under two-pitch roofs around a yard (ven-10). A house of the plains: poles and mud under corrugated sheet (ven-26). Earth walls are 5% of households and rural ranchos 1.4% in the 2000 file (ven-4, ven-5).
- Nothing on farm sheds, and no rural table of materials.

## Sources

Opened on 25 December 2026. Kinds: statistics (S), literature (L), photograph (Ph). Full titles, URLs and licences are in [`tables/VEN-sources.csv`](tables/VEN-sources.csv).

| Id | Kind | Source | Used for |
|---|---|---|---|
| ven-1 | S | Cámara Venezolana de la Construcción, housing deficit 2016 | Census 2011 dwellings by type and state |
| ven-2, ven-3 | S | Provea, annual reports 2012 and 2017, housing chapters | Census shares; ENCOVI 2015 types and builders |
| ven-4 to ven-7 | S | MICS 2000, variables in the World Bank catalogue | Type, walls, roof, floor |
| ven-8 | L | World Housing Encyclopedia, report 67 | Owner-built Andean town house |
| ven-9 | L | Bolívar, Tribuna del Investigador, 1994 | Caracas barrios |
| ven-10 | L | Guatarasma and others, Universidad de Los Andes | Rural house form |
| ven-11 to ven-15 | L | Wikipedia: housing mission, 23 de Enero (es, en), Parque Central, tallest buildings | Apartment types, towers |
| ven-16 to ven-21 | L | Wikipedia: Caracas, Petare, Maracaibo, Coro, Ciudad Guayana, Venezuela | Regions, climate, barrios |
| ven-22, ven-23 | L | Wikipedia (es): Rancho, Palafito | Terms; stilt houses |
| ven-24, ven-25 | Ph | Commons categories: houses, slums | What is photographed |
| ven-26 | Ph | Bahareque house of the plains; Wilfredor; CC0 | Rural earth house (page text) |

- **Photographs:** none was viewed. The tool returns a page's text, so only names, descriptions, authors and licences were read. Nothing is copied.
- **Texts:** all summarised in the compiler's words. PDFs were read with a text extractor and not kept. One article (ven-9) is a scan whose recognised text has errors.

## Gaps

- **No census table of wall or roof material.** The statistics office's site did not answer (three documents, including its 2011 basic results and a housing file). The materials rest on one unweighted file of 2000.
- **Nothing after 2015.** Emigration, the collapse of private building and the housing mission have changed the stock since; the mission's numbers are disputed (ven-11).
- **Barrio houses are not a statistical category.** How many houses are bare block, how many storeys they have and how many are joined is known only from two studies of Caracas and the Andes.
- **No colour evidence.** Every colour cell is empty. Roof forms, pitches, eaves, windows and balconies: no source.
- **Shops, mid-rise offices, industry and farm sheds** are undescribed. **The ordinary private apartment building** is undescribed.
- **Köppen classes** come from four city pages; the rest are the compiler's.
- **Requests that failed** (not cited): the statistics office (no answer, three files); the 2001 census sample variables in the World Bank catalogue (404, three pages); the national seismic-risk profile page (403); a conference paper on the South American exposure model (TLS failure); two journal downloads at one host (no answer); a news article on the replacement of bahareque houses (403); two Wikipedia titles and one Commons category that do not exist.
