# che-prealps (Central and north-eastern Pre-Alps): batch 3 report

- **Looks:** 51 = 14 shared (`intl-`), 20 national (`che-ml-`, taken with `use`), 17 regional (`che-pa-`). Check: `OK che-prealps: 51 looks`. Per class: detached 7, attached 6, apartment 7, shop 7, midrise 6, tower 4, industrial 7, farm 7.
- **Distinct:** timber. Detached houses are 50% render, 28% boards, 12% log, 10% shingle (survey: 50, 22 + 4, 12, 12). Farm buildings are led by the log farmhouse (0.28), the separate boarded barn (0.22) and the Appenzell shingled farm with the barn at right angles (0.14, L plan).
- **Wall material `timber_log`** is used for every log look: `che-pa-log-house-klebdach`, `che-pa-timber-inn`, `che-pa-log-farmhouse`, `che-pa-log-hay-barn`. `timber_shingle_wall` is used for the three Appenzell looks.
- **National looks with overrides:** rendered gable house, L-plan house, row house, pair and post-war block take a roof mix with more fibre cement; the dark timber house takes an L plan.
- **Dark variants:** the sun-darkened log house (0.12) and the national dark timber house (0.08) in detached houses; dark log in the farm and inn looks; a quarter of the palette of the timber-clad block.
- **Non-rectangular houses:** `che-ml-new-gable-house-l-plan` (0.12) and `che-ml-dark-timber-house` with an L override (0.08).
- **Confidence: low.** The survey rates the region medium, but only storeys and eras are statistics; its wall, roof and colour columns are judgement, and shops, offices, industry and rows have no regional evidence. Hotel, textile mill, timber workshop, hay barn and alp hut are not in the survey.
- **Materials missing:** none. A painted panelled front (Täfer) is drawn as `timber_board_vertical` or as shingle.
- **Not expressible:** pent roofs over window rows (Klebdächer); the Appenzell panelled front with shingled sides, and the shingled house with a boarded barn (two wall materials); curved gables; a gable that faces the street on a narrow row house.
- **Proposals, national looks:** (1) a chalet on a rendered base (`che-pa-timber-clad-chalet` is close to `che-vs-chalet-on-rendered-base` and `che-gr-timber-clad-chalet`); (2) a hotel of around 1900 (`che-pa-lakeside-hotel`, `che-gr-grand-hotel`); (3) the street house named in the che-jura report. The Valais and Graubünden log looks still use `weatherboard_painted` and could move to `timber_log`.
- **Look at first:** the three Appenzell looks (one material for a two-material house) and the log house windows (1.4 m bays for the window rows).
