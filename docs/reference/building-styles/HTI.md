# Haiti (HTI): ordinary building styles

Haiti builds low, in concrete block. Figures from the statistics institute, quoted by the earthquake reconnaissance of 2010, put one-storey buildings at 73% of the stock; 82% of one-storey houses had sheet-metal roofs and 71% of multi-storey houses and flats had concrete roofs (hti-2). The 2003 census counted 2,016,247 buildings, of which more than 72% were low single-storey houses and 20.3% shacks and ajoupas (hti-3). The common urban type is hollow concrete block between lightly reinforced concrete columns under concrete slabs (hti-2, hti-6). In the countryside the house is small, with a front gallery, a timber frame filled with stone or wattle and a sheet roof (hti-7). No wall-material table could be opened, so wall shares, every colour and every form are the compiler's estimates; roof shares rest on cited statistics.

**Status:** desk research by a software agent, 26 December 2026. Not checked by a person. See the [method](README.md).

Data: [`tables/HTI-regions.csv`](tables/HTI-regions.csv), [`tables/HTI-classes.csv`](tables/HTI-classes.csv), [`tables/HTI-sources.csv`](tables/HTI-sources.csv). Source ids such as `hti-1` refer to the last file and to the [sources](#sources) table.

## Region

This survey is at country level: one region, `hti-country`, the whole country. The parts that differ most from the national row:

- **The Port-au-Prince area.** Block and slab; concrete roofs on 41% of buildings (hti-3); dense quarters on the hillsides and Cité Soleil (hti-11); more than 400,000 structures were assessed after 2010 (hti-6). Almost all flats and offices. Climate Aw (hti-11).
- **The countryside.** Half of rural households have earth floors against 9% in town (hti-1). Timber-frame, wattle-and-mud and stone houses with galleries; thatch giving way to sheet (hti-7, hti-8); shacks and ajoupas, mostly of earth and wood, are a rural type (hti-3).
- **The old ports.** Jacmel's 593 inventoried houses are two thirds single-storey and 95% have an open street gallery (hti-8); Cap-Haïtien has three- and four-storey buildings with balconies over a grid of narrow streets (hti-12). Gingerbread houses of about 1881-1925 stand in Bois Verna, Pacot and Turgeau (hti-9, hti-10).

Separate packs for the capital, the countryside and the old ports would be the next step.

## National statistics

| Figure | Value | Source |
|---|---:|---|
| Buildings, 2003 census | 2,016,247 | hti-3 |
| Low single-storey houses, 2003 | over 72% | hti-3 |
| Shacks and ajoupas, 2003 | 20.3% | hti-3 |
| One-storey buildings | 73% | hti-2, citing the statistics institute |
| One-storey houses under sheet metal | 82% (68.4% in 2003, hti-3) | hti-2 |
| Multi-storey houses and flats under concrete | 71% | hti-2 |
| Concrete roofs, metropolitan area | 41% | hti-3 |
| Roofs in a Cap-Haïtien sample of 588 (2018) | concrete 53.2%, sheet 45.6%, straw 0.7% | hti-4 |
| Floors, 13,405 households (2016-17) | cement 57.0%, earth 33.8%, ceramic 7.9% | hti-1 |
| Earth floors: rural, urban | 50.3%, 9.2% | hti-1 |

- **Dwelling categories** used by the statistics institute: kay atè, shack or ajoupa, ordinary one-storey house, house with upper floors or flat (hti-5).
- **Not found:** the census or survey tables of wall material, storeys by area and building age. The 2003 census building volumes and the 2001 living-conditions survey tables were refused (403) or not shown.
- **Use in the tables:** the house roof mix combines the 73% one-storey share with the 82% and 71% figures; walls are estimates.

## `detached_house`

- **Block house under sheet.** One storey of block, bare or rendered, under corrugated sheet; the commonest house by the roof figures (hti-2, hti-3).
- **Block house under slab.** One storey or more, the slab roof often with bars left standing for a floor to come; the usual town house of the capital (hti-2, hti-6).
- **Rural house with a gallery.** About 45 m2, or a 24 m2 core; timber frame braced with small stone panels, a four-sided sheet roof, a front gallery about 9% of the area, painted in strong colours (hti-7).
- **Gingerbread houses.** About 200 remain; timber frames often lined with brick, steep metal roofs, some turrets, wide porches and balconies (hti-9, hti-20).
- **Not known:** how much block is rendered and painted; colours; window sizes.

## `terrace_row`

- No source counts row houses. The dense self-built quarters of the capital are rows of block houses of one to three storeys (hti-2, hti-19).
- Jacmel: two thirds of houses single-storey, 95% with a street gallery, often under an extended roof; cast-iron gallery columns; sheet replaced thatch; old plots rebuilt in concrete of two or three storeys with shops below (hti-8).

## `apartment`

- Flats are a census category (hti-5) but no count was found. Multi-storey houses and flats are mostly under concrete (hti-2). Small rental blocks of two or three storeys in Jacmel (hti-8), three- and four-storey buildings in Cap-Haïtien (hti-12).

## `shop_commercial`

- Ground floors of old and new town houses given over to shops; brick and rubble warehouses of before 1915 with flat roofs once used to dry coffee (hti-8). The row is otherwise judgement.

## `office`

- The tallest building found is an office building of 13 floors and 49 m (2008, hti-13). Most of the historic centre of the capital was destroyed in 2010 (hti-11).

## `industrial`

- The Caracol industrial park, opened 2012 on 252 ha, about 13,000 workers in 2019 (hti-14). The halls are not described.

## `rural_farm`

- The rural house as above (hti-7); shacks and ajoupas with earth (61%) and wood (19%) walls in 1999-2000 (hti-3). Barns and sheds are not described by any source.

## Sources

Opened on 25 and 26 December 2026. Kinds: statistics (S), literature (L), dataset (D), photograph (Ph). Full titles, URLs and licences are in `tables/HTI-sources.csv`.

| Id | Kind | Source | Used for |
|---|---|---|---|
| hti-1 | S | EMMUS-VI 2016-2017 report | Floors, urban share |
| hti-2 | L | EERI report on the 2010 earthquake, citing the statistics institute | Storeys and roofs |
| hti-3 | L | Thesis citing the 2003 census and the 1999-2000 budget survey | Buildings, types, roofs |
| hti-4, hti-5 | D | Cap-Haïtien survey 2018; ECVH 2001 categories | Roofs; dwelling types |
| hti-6 | L | Miyamoto and Gilani, 15WCEE | Urban construction |
| hti-7 | L | Habitat for Humanity, TECLA assessment | Rural house |
| hti-8 | L | Davoigneau and Duhau, Jacmel inventory | Town houses |
| hti-9, hti-10 | L | Bradt Guides; Wikipedia, Bois Verna | Gingerbread houses |
| hti-11 to hti-14 | L | Wikipedia: Port-au-Prince, Cap-Haïtien, Caracol; Skyscraper Center | Setting, towers, industry |
| hti-15 to hti-21 | Ph | Two Commons categories and five file pages | Reference; images not viewed |

Photographs: five file pages were read for author, licence and caption (Xapitoun, CC BY-SA 3.0; Andrew Wiseman, CC BY-SA 3.0; Yoni Rubin, CC BY 3.0; Cristian Borquez, CC BY 2.0). The images were not viewed, so no colour rests on a photograph. Nothing is copied.

## Gaps

- **No wall-material statistics.** The census building volumes on social-protection.org (403), the DHS final report and wealth-index files (403), the IHSI/DIAL study of 2007-2012 (behind a VPN) and the microdata pages (no frequencies) all failed.
- **The roof figures are second-hand**, quoted by an engineering report and a thesis, not read in IHSI tables.
- **No statistics on building age or storeys by area;** `stock_share` and `eras` are empty.
- **Colours, roof forms, windows and eaves** are judgement throughout.
- **Shops, offices, industry and farm buildings** have almost no evidence; flats are not counted.
- **Fetches that failed** (not cited): UNESCO's Jacmel tentative-list page (403); a World Monuments Fund page (404); a 2008 thesis on housing (too large); the IFRC shelter report (unreadable); the IDB page on Caracol (403); the ACSA page (connection dropped).
