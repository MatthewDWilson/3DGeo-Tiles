# Photo colour check: generic landmark look `mosque` (landmarks.json), 28 Dec 2026

## What was fetched
- Wikimedia Commons only. 6 generator calls: Mosques in Turkey, Mosques in Indonesia, Mosques in
  Nigeria, Mosques in Egypt, Mosques in Pakistan, Mosques in Morocco (all hold many direct files;
  `../any/api/cats_18.json`).
- 40 thumbnails (800 px, upload.wikimedia.org), all 200; no refusal, no STOP. `provenance.csv`.
- Mix: Turkey 7, Indonesia 7, Nigeria 7, Egypt 7, Pakistan 6, Morocco 6. Unused (9): 2 night shots
  (Turkey), 2 silhouettes (Lombok, Badr), a backlit shot (Sidi Salem), an Indonesian interior close-up
  (Lasem), a motion-blurred shot (Wah), a hilltop view where the mosque is tiny (Chefchaouen), a
  saturation-edited photo (Pakistan; eye only).
- Readings: **cell-grid** (`cellsel.py`, 10x10 cells, linear-light mean), lit cells only.
  **eye** = counted on the contact sheets (`sheets/g0..g36.jpg`).

## Samples (cell-grid)
- **White and pale grey render**: Auchi (NG) #dad5d2 #eae7e5 #e6e4e0; Kafanchan (NG) #b8c6be (overcast);
  Awe (NG) #b6c1c8 #c0cdd5 (overcast); Beautiful Mosque 2 (PK) #cecccb #d2d3d3; Sragen (ID) #c1c4c7;
  Omar bin Abdul Aziz (MA) #909092 (white in shade; not used for value).
- **Cream, sand and buff stone**: Saryburnu (TR) cut stone #d9c2a3 #cdb58f #c6ac86; Bida (NG) #b6ab97
  #b9a696; Buk (NG) #b5a994 #bcb199; Islamic Center (ID) #ada892 #beb99f; Afekfak (MA) #b5ada5 #a48a62;
  Dahab (EG) buff stone in part shade #867664; Aswan (EG) #88755c (distant, evening).
- **Mud brick and earth**: Dakhla (EG) #a7906f #b9a27e. **Ochre render**: Gozede (TR) #957b56 #9c8159.
- **Strong colours**: Ibadan (NG) red-brown #8d7364 with grey #a8acaf; Kubah Merah (ID) bright red
  (read dark under a storm sky, #462e34); Edfu (EG) turquoise #50a09d; Omupo (NG) base #8b6355.
- **Domes and roofs**: lead grey Koy camii (TR) #787e85, Gozede #736d62, Dahab #8b8883, Islamic Center
  #958d7c; teal and green Buk #729288 (cells), Bilal (PK) green, Kotorajo (ID) green, Afekfak (MA) green
  tile band #88847e (sheen); Indonesian tiered tile roof Marabahan #4e4549; white domes Omupo #beaca2,
  Edfu #a1bbc2; Ibadan rusty metal #7b6a5f.
- **eye** walls (31 usable): white or pale grey 12, cream or sand or buff stone 10, ochre or yellow 2,
  mud brick 1, red or red-brown 3, turquoise or green paint 2, white with coloured stripes 1.
  Domes and pitched roofs (24 seen): lead or grey 7, white or cream 6, green or teal 6, dark tile 2,
  red 1, metal sheet 2.

## Proposal
| part | current | photos show | proposed (hex:weight) | why |
|---|---|---|---|---|
| wall | #f1ede2:.40 #e3d6bb:.25 #d4c3a0:.15 #c9cfd0:.10 #b9a27c:.10 | white 12, cream/sand/stone 10, colour 5, ochre/earth 3 of 31 | #f1ede2:.35 #e3d6bb:.18 #cdb58f:.14 #c9cfd0:.08 #a7906f:.07 #b9a27c:.06 #8d4a3c:.06 #5fa09a:.06 | current palette is close; a mud/earth share (Sahel, oases) and a strong-colour share (red, turquoise, green paint in West Africa, Indonesia, Egypt) are missing; **cell-grid 20 photos + eye 31** |
| roof (domes and flat) | #d9d4c8:.40 #3f7a5c:.30 #9aa0a4:.30 | lead grey 7, white 6, green/teal 6, dark tile 2 | #d9d4c8:.30 #787e84:.20 #9aa0a4:.10 #3f7a5c:.15 #5f9e94:.10 #4e4549:.10 #9a3a32:.05 | Ottoman lead domes are a large grey share; teal is as common as deep green; Indonesian tiered tile roofs are dark; **cell-grid 9 + eye 24** |

## Split by region
- Strong for roofs, moderate for walls. Turkey and the Balkans: lead-grey domes, cut stone. Gulf, Egypt,
  Pakistan: white or cream render, white or green domes. Indonesia and Malaysia: tiered dark tile roofs
  (tajug) or coloured domes. Sahel: mud brick with no dome. Helpful split: "Ottoman" (grey dome, stone),
  "tajug" (tiered tile roof, South-East Asia), "Sahel earth" (mud), and the rest as now.

## What the photos cannot settle
- Iran and Central Asia (blue tile domes), the Gulf, Malaysia and the Sahel proper: not fetched.
  Several Nigerian readings are overcast; whites are taken from the lit Auchi and Pakistani cells.
