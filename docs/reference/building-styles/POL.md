# Poland (POL): ordinary building styles

Poland is a country of masonry houses under render. Nine in ten inhabited residential buildings are single-family houses, but six in ten dwellings are in blocks of flats, so towns and countryside look very different. Three generations of house stand side by side in almost every village and suburb: small gabled houses from before 1970, the flat-roofed two-storey "cube" (*kostka*) of the 1960s to 1980s, and the catalogue house built since 1990 with a steep roof of clay, concrete or pressed-metal tile. Towns add pre-war tenements, large-panel estates of five and eleven storeys, now insulated and painted, and many recent developer blocks. The census gives building type, size and age; nothing official records roof form, roof covering, wall finish or colour, so those shares are the compiler's estimates.

**Status:** desk research by a software agent, 25 December 2026. Not checked by a person. See the [method](README.md).

Data: [`tables/POL-regions.csv`](tables/POL-regions.csv), [`tables/POL-classes.csv`](tables/POL-classes.csv), [`tables/POL-sources.csv`](tables/POL-sources.csv). Source ids such as `pol-1` refer to the last file and to the [sources](#sources) list.

## Region

This pass describes the country as one region, `pol-country` (whole country), for the country-wide style pack. It is not uniform. The parts that differ most:

- **The formerly Prussian west and north.** In the Dolnośląskie, Lubuskie, Opolskie and Zachodniopomorskie voivodeships 35–40% of inhabited residential buildings date from before 1945, and in the countryside of Lubuskie 64% (pol-1). Bare red brick and tiled roofs are the expected look; this pass found no source that describes it.
- **The centre and east.** Under 12% of rural buildings are pre-war in Mazowieckie, Świętokrzyskie and Lubelskie (pol-1). Timber houses survive in Podlasie and the Lublin region; no figure was found.
- **Upper Silesia.** Rows of bare dark brick workers' blocks, the *familoki* (pol-9).
- **Warsaw.** 33 of the country's 46 buildings of 100 m or more (pol-19).
- **The Carpathian south** (Podhale log houses) was not researched.

## National statistics

Inhabited residential buildings, census of 31 March 2011 (pol-1):

| | Buildings | Share | Dwellings in them |
|---|---:|---:|---:|
| Single-family, one dwelling | 4,761,900 | 85.9% | |
| Single-family, two dwellings | 245,600 | 4.4% | |
| **Single-family, all** | 5,007,500 | 90.3% | 5,253,100 (40.5%) |
| Multi-dwelling, 3–4 dwellings | 141,300 | 2.5% | |
| Multi-dwelling, 5–9 | 157,800 | 2.8% | |
| Multi-dwelling, 10–19 | 139,000 | 2.5% | |
| Multi-dwelling, 20–49 | 68,900 | 1.2% | |
| Multi-dwelling, 50 and more | 28,100 | 0.5% | |
| **Multi-dwelling, all** | 535,100 | 9.7% | 7,707,400 (59.5%) |

- **Town and country:** single-family buildings are 80% of residential buildings in towns and 97% in the countryside. 72% of townspeople live in multi-dwelling buildings; 88% of country people live in single-family ones (pol-1).
- **Size:** a multi-dwelling building holds 14.4 dwellings on average, 16.2 in towns and 6.1 in the countryside (pol-1).
- **Age of all residential buildings (2011):** before 1918, 7.3%; 1918–1944, 14.6%; 1945–1970, 24.6%; 1971–1978, 11.8%; 1979–1988, 13.6%; 1989–2002, 12.1%; 2003–2011, 9.5%; not known, 6.0% (pol-1).
- **By type and period:** the TABULA typology counts, to 2010, 4.36 million one-dwelling houses (20% to 1944, 27% for 1945–1970, 42% for 1971–2002, 11% for 2002–2010) and 470,000 multi-dwelling buildings, of which 47% are pre-1945 by number but only 20% by dwellings (pol-5).
- **Since 2011:** the 2021 census found about 6.9 million buildings with dwellings, 6.3 million single-family (+16.1%) and 558,400 multi-dwelling (+4.2%); a dwelling in a single-family building averages 104 m², in a multi-dwelling one 51 m² (pol-4). About 1.7 million dwellings were built in 2011–2021 (pol-17).
- **New building, 2023:** 99,100 new residential buildings, 97.4% single-family; 63.1% with two storeys and 31.9% with one; 98.3% in masonry by the "improved traditional" method (pol-2).
- **People:** 51% live in detached houses, 6% in semi-detached, 9% in flats in buildings of under ten dwellings and 34% in larger blocks (Eurostat, as quoted in pol-7); the EU average is 52% in houses (pol-6).

## Building classes

### Detached house
- **Before 1945 (about 17%):** bare-brick or rendered village houses, timber in the east. Not described by any source read.
- **1945–1988 (about 45%):** the largest group. Popular memory equates it with the *kostka* (pol-12): a compact two-storey rendered box with a flat roof, the living floor over a basement that stands about a metre out of the ground, a garage, a balcony or terrace, up to 110 m² by the rules of the time, in towns and villages alike (pol-13). Houses of the 1960s and 1970s are of large ceramic blocks, rendered and painted (pol-7). The quarter built in 1945–1970 includes simpler gabled houses; the split between the two is judgement.
- **Since 1989 (about 38%):** two-storey houses, counting a lived-in attic, are two thirds of new building and single-storey ones a third (pol-2). Present catalogue designs are white render with grey frames and timber-clad parts (pol-14).
- **Roofs:** metal coverings are the largest roofing segment and are gaining on single-family houses; clay tile is third by value, cement and fibre cement fourth (pol-11). Pressed-metal tile needs a pitch of at least 9–12 degrees (pol-15). Shares in the table are judgement.

### Terrace and row
No statistic separates terraces. Two-dwelling houses are 4.4% of buildings (pol-1). Silesian *familoki* are two or three storeys of unrendered dark red or brown brick under low two-pitch roofs, with window surrounds painted red or green (pol-9). Recent suburban rows and flat-roofed rows of the 1970s are from the compiler's judgement.

### Apartment
- **Pre-war tenements and small houses of flats** are almost half the multi-dwelling buildings by number: in towns over 60% of buildings with 3–9 dwellings are older than 1945 (pol-1). The *kamienica* is a masonry house in a closed street row (pol-10).
- **Large-panel blocks** (1960s to early 1990s, peak in the 1970s): mostly 5 and 11 storeys, some 13 or 16; floor height 2.7–2.8 m; wall spans of 2.4 to 6.0 m; about 12 million residents. Insulation since the mid-1980s has covered the panels with render and pastel paint (pol-8).
- **Since 2002:** about 14% of multi-dwelling buildings. Buildings of three to five storeys hold 29% of new dwellings and taller ones 23% (pol-2).

### Shop and commercial
Retail and service buildings are 11.6% of new non-residential buildings (pol-2). No source describes their form.

### Office
497 new office buildings in 2023, 779,000 m²; Kraków, Katowice, Wrocław and Warsaw took 46% of it (pol-2). Towers are a Warsaw matter (pol-19).

### Industrial
Industrial and warehouse buildings are 15% of new non-residential buildings and 52% of their floor area (pol-2). About 36 million m² of warehouse space (pol-20).

### Rural and farm
1.317 million farms of 12.4 ha on average (pol-18): small family farms with a cowshed, a barn and outbuildings. Asbestos-cement sheet remains on farm roofs (pol-16). Shares are judgement.

## Sources

25 sources: 4 statistics (pol-1, pol-2, pol-3, pol-6), 16 literature, 5 photograph pages. The strongest are the 2011 census volume on inhabited buildings (pol-1), the 2023 construction volume (pol-2) and the TABULA counts by type and period (pol-5). Press reports (pol-4, pol-18) stand in for official 2021 and 2020 tables that were not read. Wikipedia articles (pol-7 to pol-10, pol-15, pol-16, pol-19) are used for descriptions and for figures they quote from others. The full list with URLs, licences and what each was used for is in [`tables/POL-sources.csv`](tables/POL-sources.csv).

## Gaps

- **No statistics on roof form, roof covering, wall finish or colour.** The 2011 and 2021 censuses did not ask. Every such share is judgement.
- **The 2021 census tables were not read** (pol-3 is the publication page only); 2021 figures come from a press report.
- **Photographs:** only file and category pages could be read, not the images, so no colour was checked against a photograph.
- **Regional looks** (west and north, east, mountains) have no source here; a regional survey should start with them.
- **The cube house has no count.** Its share of the 1945–1988 houses is judgement.
- **Timber houses:** the share is unknown. The 2002 census volumes that might give wall material were not found in readable form.
- **Terraces, shops, offices, sheds and farm buildings** rest on judgement apart from counts of new buildings.
- **Refused or unavailable:** culture.pl (403), the Eurostat data interface (400) and Statistics Explained (closed until 4 January); the TABULA scientific report exceeded the size limit.
