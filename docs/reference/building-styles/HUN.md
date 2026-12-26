# Hungary (HUN): ordinary building styles

Hungary is a country of single-storey rendered houses. Of 2.64 million residential buildings, 96% are houses of one to three dwellings, and 58% of occupied dwellings are in buildings that hold one dwelling. Three house types cover most of them: the long peasant house, often of adobe; the square "Kádár cube" with a tent (pyramid) roof, built in hundreds of thousands in the 1960s and 1970s; and the larger two-storey house of the 1980s and after. Towns add panel estates, which hold 13% of dwellings, and Budapest its courtyard tenements. The census records wall material, year of construction and building size, which few countries do; roof form, roof covering and colours are still the compiler's estimates.

**Status:** desk research by a software agent, 25 December 2026. Not checked by a person. See the [method](README.md).

Data: [`tables/HUN-regions.csv`](tables/HUN-regions.csv), [`tables/HUN-classes.csv`](tables/HUN-classes.csv), [`tables/HUN-sources.csv`](tables/HUN-sources.csv). Source ids such as `hun-1` refer to the last file and to the [sources](#sources) list.

## Region

This pass describes the country as one region, `hun-country` (whole country), for the country-wide style pack. The parts that differ most:

- **Budapest.** 68% of occupied dwellings are in brick and 24% in panel buildings; 15% are in one-dwelling buildings; three quarters are in buildings of more than four dwellings; a third are older than 1946, and over 90% in the inner districts V and VI (hun-1).
- **The Great Plain.** Adobe is about 40% of occupied dwellings in Jász-Nagykun-Szolnok and about 35% in Békés and Bács-Kiskun; under half are brick (hun-1). Isolated farmsteads (hun-16).
- **Western Transdanubia.** Brick is 77–83% in Vas, Zala and Győr-Moson-Sopron (hun-1); the cube house spread everywhere except the west (hun-10); the folk house there had log walls and hipped or half-hipped roofs (hun-15).
- **The industrial towns** (Tatabánya, Dunaújváros, Miskolc, Kazincbarcika) are largely panel (hun-1).

## National statistics

Occupied dwellings by wall material, census of 1 October 2011 (hun-1):

| Wall material | Hungary | Share | Budapest | Villages |
|---|---:|---:|---:|---:|
| Brick, stone, masonry unit | 2,484,007 | 63.5% | 68.1% | 64.5% |
| Block or cast concrete | 257,584 | 6.6% | 7.0% | 3.1% |
| Panel | 519,679 | 13.3% | 24.0% | 0.4% |
| Timber | 19,336 | 0.5% | 0.1% | 0.8% |
| Adobe, mud | 583,489 | 14.9% | 0.4% | 29.5% |
| Other | 48,334 | 1.2% | 0.4% | 1.7% |
| **All** | 3,912,429 | | | |

The second row's label did not survive text extraction; "block or cast concrete" is the compiler's reading from the chapter text.

- **Adobe over time:** nearly 70% of residential buildings in 1949, under 50% in 1980, under 30% in 2001 (hun-1); 13% of dwellings in 2022 (hun-7), over half a million, almost 300,000 of them on the Great Plain (hun-6). Over 70% of adobe dwellings are older than 1960 (hun-1).
- **Year of construction (occupied dwellings, 2011):** before 1946, 18.7%; 1946–1960, 11.7%; 1961–1970, 15.1%; 1971–1980, 22.4%; 1981–1990, 16.3%; 1991–2000, 6.6%; 2001–2011, 9.3% (hun-1).
- **Building size (occupied dwellings, 2011):** one dwelling, 57.9%; two or three, 4.2%; 4–10, 7.7%; 11–20, 14.9%; 21–50, 9.8%; over 50, 5.5% (hun-1; the column headings were partly lost in extraction and are read from the chapter text).
- **Buildings by type (KSH 2012 in hun-3):** 2,527,151 houses of one to three dwellings (26.5% to 1944, 44.4% for 1945–1979, 15.0% for 1980–1989, 7.9% for 1990–2001, 6.2% for 2001–2011); 50,266 buildings of 4–9 dwellings; 31,414 larger ones of traditional construction; 21,137 panel; 10,575 other industrialised.
- **2022:** 4.6 million dwellings, 4.3% more than in 2011; 13% unoccupied; 82 m² on average; more than a third built in 1960–1980, 16% before the Second World War, 14% since 2001; brick nearly two thirds (hun-2).
- **People:** in one bank's survey of adults aged 30–59, 56% lived in detached houses and 19% in estate flats (hun-22).

## Building classes

### Detached house
- **The long peasant house (before about 1950; a quarter of houses with the villas):** a single-storey range of solid brick, adobe or stone with a timber ceiling and an empty attic (hun-3). On the Great Plain earth walls and gable roofs, in the west and north hipped and half-hipped ones, with a veranda along the side from the 18th century on (hun-15). Adobe is about a fifth of all houses.
- **The Kádár cube (1957 to the early 1980s; about a third of houses):** a square plan of 8, 9 or 10 m, 60–100 m², one storey on a plinth of four or five steps over a cellar, two identical three-part windows to the street, a tent roof (hun-8, hun-9, hun-11). Walls of B30 block (hun-8). Fronts of scraped stone-dust render in two tones with geometric patterns (hun-10). 600,000 to a million were built (hun-10); over 800,000 in 1959–1980 and about 844,000 standing are the figures quoted in hun-8. Variants: an L plan; two-storey versions in towns; bare brick in south-west Transdanubia and grey slag block in northern Borsod (hun-8); older farmhouses given a street room and a tent roof in the north-east (hun-9).
- **The two-storey house (1980s and 1990s; about a fifth):** 100–200 m², for several generations (hun-9), with a lived-in attic (hun-3); "alpine" and "American" styles around 1990 (hun-12).
- **Since 2000 (under a tenth):** single-storey "Mediterranean" houses, then plain modern ones (hun-12).
- **Roofs:** clay and concrete tile are named as the commonest coverings, asbestos-cement slate as a remaining problem (hun-17, an advertisement). Shares are judgement.

### Terrace and row
No statistic and no description was found. Two- and three-dwelling buildings hold 4.2% of dwellings (hun-1).

### Apartment
- **By number of buildings,** small blocks of 4–9 dwellings are 44%, larger traditional ones 28%, panel 19% and other industrialised systems 9% (hun-3).
- **Tenements:** multi-storey blocks in the eclectic style are typical of Budapest and the main cities, from before 1900 to the 1950s (hun-3).
- **Estates of 1960–1990:** brick first, then medium block and cast concrete, then large panel (hun-3, hun-14); four or five storeys in the early 1960s, eight to ten from the 1970s (hun-13). The usual panel block has a basement, a ground floor and ten storeys under a flat roof (hun-3). 510,000 panel flats were built in 1967–1990 (hun-3); 788,000 is the figure quoted in hun-13.
- **Since 1990:** concrete frames with block infill (hun-3).

### Shop and commercial, office, industrial
No source describes the form of these buildings. Budapest has 4.43 million m² of modern offices (hun-18) and one office building over 100 m (hun-21). Modern industrial and logistics space is about 17.1 million m², 5.8 million of it for lease (hun-18, hun-19).

### Rural and farm
241,000 farms in 2020, 31% fewer than in 2010; livestock keepers fell from 250,000 to 117,000; organisations farm 39% of the land (hun-20). The farmstead has a house, stable, barn and granary (hun-16). Barns are the *pajta* of the west and the *csűr* of the east (hun-15).

## Sources

25 sources: 3 statistics (hun-1, hun-2, hun-5), 19 literature, 3 photograph pages. The strongest are the 2011 census housing volume (hun-1) and the TABULA brochure with KSH building counts (hun-3). Press reports (hun-6, hun-7, hun-20) stand in for 2022 census and 2020 agricultural census tables that were not read. The full list with URLs, licences and what each was used for is in [`tables/HUN-sources.csv`](tables/HUN-sources.csv).

## Gaps

- **No statistics on roof form, roof covering or colour.** The pyramid share follows from the count of cube houses; the rest is judgement.
- **The 2022 census housing tables were not read:** the final-results publication opened holds no dwelling tables, and the database was not queried.
- **Two table headings were lost in text extraction** (see above) and are read from the chapter text.
- **The count of cube houses** comes from press and Wikipedia (600,000 to a million), not from a statistic.
- **Photographs:** only file and category pages could be read, not the images.
- **Terraces, closed rows of town houses, shops, offices, sheds and collective-farm buildings** have no source.
- **Refused or unavailable:** dezeen.com and the New East Digital Archive (403), the Eurostat data interface (400), Statistics Explained (closed until 4 January).
