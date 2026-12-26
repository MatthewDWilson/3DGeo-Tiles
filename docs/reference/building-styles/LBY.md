# Libya (LBY): ordinary building styles

Libya's ordinary buildings are flat-roofed houses of concrete, brick and block on the Mediterranean coast, where about 85% of people live in towns (lby-3). A small questionnaire of 109 home owners in the north found seven in ten in single-family houses, a quarter in multi-family houses and few in flats; the houses are cubic, two or three floors, 100 to 250 m2, standing 3 m from every boundary inside a wall (lby-1). The state built about 227,500 dwellings between 1975 and 1986, many of them apartment blocks round Tripoli and Benghazi (lby-2); large projects started in the 2000s stopped unfinished in 2011 (lby-4). Old medinas, Italian-period town centres and the earth and stone settlements of the oases and the Nafusa hills are small parts of the stock, many of them empty or damaged. No official table was found; every share below is an estimate.

**Status:** desk research by a software agent, 25 December 2026. Not checked by a person. See the [method](README.md). The survey is at country level: one region, `lby-country`.

Data: [`tables/LBY-regions.csv`](tables/LBY-regions.csv), [`tables/LBY-classes.csv`](tables/LBY-classes.csv), [`tables/LBY-sources.csv`](tables/LBY-sources.csv). Source ids such as `lby-3` refer to the last file and to the [sources](#sources) table.

## Where the country differs most

The country is surveyed as one region. A later split would start from these differences:

- **Tripoli and the west coast:** the medina of courtyard houses of several floors (lby-5), Italian-period streets, and most of the population. Climate BSh.
- **Misrata:** an old core of small stone houses and an Italian grid town (lby-7); the main street was destroyed in 2011.
- **Benghazi, Bayda and the Jebel Akhdar:** the Italian quarter of Benghazi, part of it razed in 2023 (lby-6); most of the 27 Italian farm villages of 1938 (lby-9); the wettest farmland (lby-13). Derna lost much of the city to the 2023 flood (lby-12).
- **Nafusa hills:** stone granaries and cave houses, mostly abandoned since the 1950s (lby-11).
- **Fezzan and the oases:** earth towns such as Ghadames, emptied in the 1990s for new houses built from the 1970s (lby-10); climate BWh (lby-8).

## Statistics

- **No official housing table was reached.** The 2006 census is the last whose results are known; the UN compendium of human settlements statistics opened during the search has no Libyan rows.
- **Questionnaire (lby-1):** of 109 owners in Tripoli, Al Khums and Sirte, 76 live in single-family houses, 25 in multi-family houses and 8 in apartments. Not a national sample.
- **State building (lby-2):** 386,000 units planned 1970-1985 and 227,500 built 1975-1986; public housing is now under 1% of new building each year.
- **Urban share (lby-3):** 49% in 1970, 79% in 2016, about 85% now.
- **Not counted anywhere opened:** wall or roof material, storeys, age, non-residential buildings.

## Building classes

- **`detached_house`**
  - **The walled house:** two or three floors, flat concrete roof, brick or block walls, inside a square plot wall with 3 m all round (lby-1). Render against bare block, and colours, are judgement.
  - **Oasis earth houses:** mud, lime and palm trunks, whitewashed (lby-10, lby-11); emptied for new concrete houses.
- **`terrace_row`**
  - Multi-family houses (lby-1); medina courtyard houses (lby-5); small stone houses of old Misrata (lby-7).
- **`apartment`**
  - The state blocks of the 1970s and 1980s (lby-2); New Benghazi's unfinished four-floor buildings (lby-4).
- **`shop_commercial`**, **`office`**
  - Benghazi's business district of the 1960s and 1970s (lby-6). Ordinary shops not described.
- **`industrial`**
  - Steel works and dairy at Misrata (lby-7); no building described.
- **`rural_farm`**
  - Italian farm villages in Cyrenaica (lby-9); farms redistributed after 1969 and state farms (lby-13). No building described.

## Sources

Opened on 25 December 2026. Kinds: literature (L), photograph (Ph). Full titles, URLs and licences are in [`tables/LBY-sources.csv`](tables/LBY-sources.csv).

| Id | Kind | Source | Used for |
|---|---|---|---|
| lby-1 | L | M. A. A. Dagdag, Y. Zaika and A. Pujiraharjo, IOSR Journal of Mechanical and Civil Engineering 12(3), Comparison of House Characteristics and Facilities in Libya and Indonesia (2015) | Questionnaire of 109 home owners in northern Libya (Tripoli, Al Khums, Sirte): 76 single-family houses, 25 multi-family houses, 8 apartments |
| lby-2 | L | Acta Technica Corviniensis, Bulletin of Engineering XI(1), Housing delivery in Libya (2018) | State housing: 386,000 units planned for 1970-1985 |
| lby-3 | L | UN-Habitat, Libya (2026) | Urban share 49% in 1970 and 79% in 2016, about 85% now |
| lby-4 | L | AFP, carried by Energy Daily, Chinese exodus leaves behind Libya ghost town (2011) | New Benghazi: 20,000 units in more than 200 four-floor buildings, stopped unfinished in February 2011 |
| lby-5 | L | Wikipedia, Tripoli, Libya (2026) | Medina houses of several floors round courtyards |
| lby-6 | L | Wikipedia, Benghazi (2026) | Italian quarter, part razed in 2023 |
| lby-7 | L | Wikipedia, Misrata (2026) | Old core of small stone houses |
| lby-8 | L | Wikipedia, Sabha, Libya (2026) | Fezzan city, climate BWh |
| lby-9 | L | Wikipedia, Italian Libya (2026) | Up to about 110,000 to 120,000 settlers by 1939 |
| lby-10 | L | Wikipedia, Ghadames (2026) | Old town of mud, lime and palm-trunk houses, emptied in the 1990s |
| lby-11 | L | Libyan Heritage House, Amazigh architecture in Libya (2026) | Ghadames whitewashed walls |
| lby-12 | L | Wikipedia, 2023 Derna dam collapse (2026) | More than 2,200 buildings flooded in Derna |
| lby-13 | L | Wikipedia, Agriculture in Libya (2026) | About 1% of land arable, mostly in the Jebel Akhdar and the Jifara plain |
| lby-14 | Ph | Wikimedia Commons, various authors, Category (2026) | No files, only Roman houses: no ordinary house photographs found |
| lby-15 | Ph | Wikimedia Commons, various authors, Category (2026) | Where Benghazi building photographs are (24 files, 13 subcategories including Italian architecture and towers), listed by name only |

- **Photographs:** none could be viewed. Commons has no category of ordinary Libyan houses (lby-14).
- **Texts:** all are summarised in the compiler's words. lby-1 and lby-2 were read from their PDFs.

## Gaps

- **No statistics at all.** Libya publishes almost nothing on housing that could be reached; even the house-type split rests on 109 questionnaires.
- **Bare block against render**, the share of unfinished buildings, and every colour are judgement.
- **Italian-period stock:** how much is left after the 2023 demolitions in Benghazi is unknown.
- **War and flood damage** since 2011 is known only for Derna.
- **Fetches that failed** (not cited): a Cardiff thesis on Benghazi housing that gives 2006 census shares of house types (403); Housing Finance Africa (403); a 2025 Springer study of Libyan houses (503); a Sheffield Hallam thesis on Tripoli homes (bot check); a Newcastle thesis (no answer); a Salford thesis on public housing (403); UN-Habitat's urban statistics page (404) and country package (no housing text); a Libya Herald report (404).
