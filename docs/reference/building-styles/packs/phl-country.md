# phl-country 0.2.0: revised from the survey

- **Looks:** 49 (28 own, 21 shared `intl-` uses). One look dropped (`phl-two-level-block-and-timber-house`) and one added (`phl-half-block-half-timber-house`); all other ids kept.
- **Houses made lower and smaller:** 79.4% of occupied units are in one-storey buildings and 65% have under 50 m² (phl-1). The two-storey concrete house goes from .22 to .11 and the subdivision house from .14 to .04; footprints fall from 70-90 m² to 20-56 m²; `no_lidar` storeys are now 82% one-storey.
- **Wall mix follows the census:** concrete 60.4%, wood 14.5%, half concrete and half wood 11.5%, bamboo and the like 11.1% (phl-1). Block bungalow .30 to .36, wooden house .12 to .16, bamboo house .05 to .11, and a new single-storey half-block, half-timber house at .12.
- **Roofs:** the bamboo house is now mostly under iron, because thatch is only 4.7% of roofs against 85.9% galvanized iron (phl-1).
- **Attached houses:** single-storey rowhouse .30 to .36, duplex .10 to .18 and drawn single-storey, three-storey townhouse .12 to .04, informal row .08 to .12 (phl-1, phl-10).
- **Apartments:** low rendered buildings .25 to .36 and boarding houses .08 to .14, both at three storeys; condominium .20 to .14. Only 1.5% of units are in buildings above three storeys (phl-1). The painted tower is drawn at 28 storeys, not 36 (phl-2, phl-19).
- **Strongest source:** the 2020 census (phl-1), read at second hand in a news report because the statistics office refused the fetch. Then the Metro Manila building counts of 2000 (phl-2) and a study of rural houses (phl-5).
- **Confidence: medium,** on the house and apartment weights only. It should be checked against the office's own tables.
- **Still judgement:** every colour, roof form, window figure and exact size; the plastered against bare split of block houses; that the half-and-half house is mostly single-storey; all shop, office, tower, industrial and farm-building weights.
- **Regions that need their own pack:** Metro Manila with Calabarzon and Central Luzon; rural Visayas and Mindanao; the Cordillera; Batanes (stone houses with cogon roofs); the Muslim south (houses over water); old town centres with masonry-and-timber houses.
- **Missing materials (carried over):** woven split bamboo (sawali) and nipa walling, drawn as `timber_board_vertical`; plywood and scrap sheet, drawn as `weatherboard_painted`. Nipa and cogon roofs use `thatch`.
- **Not expressible (carried over):** masonry or block lower wall with a timber upper wall (the base is a stand-in); jalousies and window grilles; garages and carports; parapets hiding metal roofs (drawn flat); open access corridors; houses raised on posts.
- **Confidence set to low when the pack was staged: the census was read at second hand, in a news report.** Read "medium" above as the compiler's first setting.
