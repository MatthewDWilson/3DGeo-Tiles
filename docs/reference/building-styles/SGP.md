# Singapore (SGP): ordinary building styles

Singapore is one city, and its ordinary building is the public housing block. In 2025, 77.2% of resident households lived in flats of the Housing and Development Board, 17.9% in private condominiums and other apartments, and 4.7% in landed houses (sgp-1). The board's own register lists 10,817 residential blocks; three in four have 10 to 19 storeys and the commonest height is 12 (sgp-4). They are long painted concrete blocks with flat roofs and an open ground floor. Around them stand private condominium blocks and towers, a small stock of rendered two- and three-storey houses under tile or flat roofs, about 7,000 conserved buildings that are mostly shophouses with clay tile roofs (sgp-15), flatted factories and almost no farms. Counts of dwellings and of public blocks are statistics. Roof and wall materials, every colour and all windows are the compiler's judgement from descriptions: no register records them.

**Status:** desk research by a software agent, 25 December 2026. Not checked by a person. See the [method](README.md).

Data: [`tables/SGP-regions.csv`](tables/SGP-regions.csv), [`tables/SGP-classes.csv`](tables/SGP-classes.csv), [`tables/SGP-sources.csv`](tables/SGP-sources.csv). Source ids such as `sgp-3` refer to the last file and to the [sources](#sources) list.

## Region

| Region | Units | Why it is one region | Built sites | Confidence |
|---|---|---|---|---|
| `sgp-country`: Singapore | whole country | One city of about 744 km², built up almost everywhere, with one planning system and one public housing builder (sgp-24). | none | medium |

The survey is at country level. The parts that differ most:

- **Conservation areas** (Chinatown, Little India, Kampong Glam, Joo Chiat, Geylang, Emerald Hill, Tiong Bahru): two- and three-storey shophouses and terrace houses of the 1840s to 1960s (sgp-10, sgp-26, sgp-32), and the pre-war walk-up flats of Tiong Bahru (sgp-19).
- **Landed housing estates** of the centre and east: houses within a height envelope of 12 m or 15.5 m (sgp-11, sgp-12).
- **The industrial west** (Jurong, Tuas) and the farm plots of Lim Chu Kang and Sungei Tengah (sgp-22, sgp-23).
- **Climate:** tropical rainforest, `Af` (sgp-24).

## Statistics

Resident households by type of dwelling (sgp-1, sgp-2, sgp-7):

| Type | 2005 | 2020 | 2025 |
|---|---:|---:|---:|
| Public flats (HDB) | 865,053 | 1,080,088 (78.7%) | 77.2% |
| Condominiums and other apartments | 100,093 | 220,102 (16.0%) | 17.9% |
| Landed houses | 55,531 | 68,425 (5.0%) | 4.7% |
| of which bungalows | | 8,930 | |
| of which semi-detached | | 20,683 | |
| All | 1,024,458 | 1,372,559 | 100% |

- **Private stock:** in 2013, 10,638 detached houses, 21,538 semi-detached houses, 38,873 terrace houses, 73,950 apartments and 144,371 condominium units (sgp-6). In 2026, 73,920 landed and 354,152 non-landed dwellings (sgp-5). So of landed houses about 15% are detached, 30% semi-detached and 55% terraced.
- **Public stock:** 1,167,093 flats at 31 March 2026, of which 465,931 have four rooms (sgp-3).

Public housing blocks by storeys and year completed, tabulated from the block register (sgp-4; `sgp2_hdbstats.py`):

| Storeys | up to 1964 | 1965–79 | 1980–94 | 1995–2009 | 2010 on | All | Share |
|---|---:|---:|---:|---:|---:|---:|---:|
| 1–5 | 97 | 131 | 772 | 0 | 0 | 1,000 | 9.2% |
| 6–9 | 14 | 15 | 267 | 17 | 9 | 322 | 3.0% |
| 10–13 | 103 | 737 | 2,702 | 474 | 365 | 4,381 | 40.5% |
| 14–19 | 4 | 322 | 570 | 1,504 | 1,371 | 3,771 | 34.9% |
| 20–29 | 1 | 226 | 162 | 309 | 301 | 999 | 9.2% |
| 30 and more | 0 | 0 | 0 | 119 | 225 | 344 | 3.2% |

- **What it says:** the 12-storey block of 1980–1994 is the commonest building. Since 1995 the usual block has 14 to 19 storeys. Low blocks of four storeys are mostly of the 1980s, not pre-war. Blocks of 20 to 25 storeys existed from the 1970s; blocks of 30 storeys and more only since 1995.
- **Size:** a block holds 109 flats on average; a low block about 24.
- **Other uses in the register:** 1,930 residential blocks have shops, 595 blocks are commercial without flats (327 of them of one or two storeys), and 107 hold a market or hawker centre.

## Classes

- **`detached_house`** (bungalows and semi-detached pairs)
  - About 30,000 households (sgp-2). Two storeys, or two and an attic, inside the 12 m envelope; three in the 15.5 m areas. Flat concrete roofs are allowed for and car porches are regulated (sgp-11, sgp-12).
  - The black and white bungalow of 1903–1928: whitewashed walls, dark timber, a high pitched roof with broad eaves, verandas; about 600 remain (sgp-13).
  - The mix of older tile-roofed houses and rebuilt flat-roofed ones, and all colours, are judgement.
- **`terrace_row`**
  - About 39,000 houses (sgp-6). Same envelope as other landed houses (sgp-11).
  - Conserved terrace houses share the shophouse's form: party walls, clay tile roof, full-height shuttered windows above, a five-foot way (sgp-10, sgp-32).
- **`apartment`**
  - Public blocks as tabulated above. Early flats were basic slab blocks; estates were told apart by paint schemes from the 1970s; block heights varied and prefabricated parts came in the 1980s; later upgrading moved away from the plain modern look (sgp-14, sgp-21). The ground floor is open as a void deck, smaller in new blocks (sgp-20).
  - Pre-war flats at Tiong Bahru: four-storey walk-ups in a streamlined style, with shops below in the first block (sgp-19).
  - Private blocks: no count of buildings or heights was found, only dwellings (sgp-5, sgp-6).
- **`shop_commercial`**
  - The shophouse: two or three storeys, brick party walls standing 30 cm above a pitched roof of V-profile or flat interlocking clay tiles, upper windows with timber shutters, a five-foot way; six styles from the 1840s to the 1960s (sgp-10, sgp-16). Post-war ones are plain (sgp-16).
  - Neighbourhood shop blocks of the housing board (sgp-3, sgp-4) and 114 hawker centres (sgp-17), far fewer buildings than shophouses.
- **`office`**: concrete towers of the 1970s and 1980s, later glass towers, and business parks (sgp-15, sgp-22). No statistics by building.
- **`industrial`**: flatted factories and industrial estates of the state landlord (sgp-22); 53.9 million m² of industrial floor space in 2025 (sgp-25). Shares of building types are judgement.
- **`rural_farm`**: 153 land-based food farms in 2024 (sgp-23). A token class.

## Sources

Opened on 25 December 2026; full titles, URLs and licences are in `SGP-sources.csv`. 32 sources: 7 statistics (sgp-1 to sgp-3, sgp-5 to sgp-8), 2 datasets (sgp-4, sgp-9), 16 literature (sgp-10 to sgp-25) and 7 photograph pages (sgp-26 to sgp-32).

- **Strongest:** the block register (sgp-4), the household tables (sgp-1, sgp-2), the private stock by type (sgp-6) and the planning authority's shophouse and envelope rules (sgp-10 to sgp-12).
- **Photographs:** category lists and three file pages were read for author and licence. The images themselves could not be viewed, so no colour or form is read from a photograph. None is copied.
- **Texts** are summarised in the compiler's words.

## Gaps

- **No statistics on materials or colours.** Every roof and wall material share and every hex colour is judgement.
- **Private apartment blocks:** dwellings are counted, buildings and storeys are not. The split of the apartment and tower classes between public and private buildings is judgement.
- **Houses:** the mix of old and rebuilt houses is unknown; the number of good class bungalows was not found (the ministry's written answer opened without its text).
- **Non-residential buildings:** no stock by building type for shops, offices or industry; industrial floor space only as a total, from a secondary report.
- **Photographs not viewed**, as said above.
- **Refused or failed:** the statistics office's census release and yearbook pages (HTTP 404 to the fetch tool; one other page of the same site answered); the housing board's and two planning-authority pages (404); the Wikipedia page on good class bungalows (404, the title was a guess); the Commons category for housing board flats (404, a guess). None was retried by another route.

## How some sources were read

The block figures of the housing board's open dataset (sgp-4) were taken through the open-data service's interface by a script of the compiler's. This was outside the survey's method, which allows web search and page reading tools only; the rule was tightened on 2026-12-25. The requests went to public pages under a plain client name, no refused request was repeated, and nothing was saved. The owner chose to keep these sources with this note (hub #41, 2026-12-25).
