# Photo colour check: Myanmar (mmr-country 0.2.0), second attempt (26 Dec 2026, from 05:35 UTC)

## What was fetched
- Wikimedia Commons only. Category names checked with the shared `categoryinfo` call (see
  `twn/api/cats_00.json`). 4 generator calls: Houses in Myanmar (28 files), Streets in Yangon (50
  of 139), Buildings in Yangon (50 of 246), Houses in Yangon (3). 40 thumbnails (800 px). No
  refusal, no STOP.
- **20 accepted samples from 16 of the 40 photos** (`sheets/spec.txt`, `sheets/samples.txt`,
  `sheets/accepted.txt`; boxes `sheets/b/`, `sheets/bx0.jpg`, `bx1.jpg`). Boxes placed with the
  cell grid (`cells.py`) on eight photos and by eye on the rest; 13 rejected by the rule (ornate
  colonial fronts, thatch texture, small far roofs), 6 dropped on inspection (boxes on shaded
  walls, balconies or a tree in Yangon wards 2, 6 and 8, Lanmadaw St and 26th St; a blue roof in
  deep shade near Kyaiktiyo).
- Not sampled: crowd and traffic scenes (Downtown 14, Bo Aung Kyaw St, 9th and 4th Ward, 1st St,
  30th St, busy back-streets), a temple (1st St), plastic-sheet shelters (Living on the Irrawaddy,
  Amarapura), a road (Strand), an HDR-processed photo (Ayesha Khalil hut; also rejected by the rule).
- Mix (40): 13 rural and small-town houses (Bhamo, Pyin Oo Lwin, Thandwe, Kyaiktiyo, Inle, Lay Kay
  Kaw, Mingun), 24 Yangon streets and buildings (mostly downtown colonial blocks), 3 Yangon
  informal houses.

## By class (measured)
- **Timber houses (5 photos, 5 samples)**: weathered grey-brown boards #716462, #6f6961; ochre
  timber villa #7f6d5b; new raw boards #a97a4c (Yangon); red-brown painted timber #a27b72 (Inle).
  By eye on 9 timber houses: weathered grey-brown 5, red-brown oiled or painted 3 (Inle), new
  yellow-brown 1. Only the new house is as warm as the pack's browns.
- **Bamboo-mat walls (2 photos, 2 samples)**: sunlit woven mat pale grey #bdbeb6; overcast
  #52473e. Both greyer than the pack's straw yellow #c9b07a.
- **Town and downtown blocks (6 photos, 7 samples)**: weathered grey render #878580, #6e6b5e;
  mint green #547d82 (Lanmadaw); pink #856e62 and green-yellow #8c8b82 (Maha Bandula, with
  windows); salmon render #8c7e73; new rural house render #9b9081. By eye on 12 downtown photos:
  grey or black-streaked render 7, pastel yellow, green, pink or blue 5.
- **Roofs (7 photos, 7 samples)**: zinc grey #b3afaf (village from above), sunlit zinc #ebecef;
  red sheet #c87582 (market); rusty red #664a46 (villa); teal sheet #35505f (Kyaiktiyo, morning
  shade); weathered thatch grey #b3a7a8 (Bhamo). By eye: blue sheet on 2 houses, rust on about a
  third of the zinc roofs in the village view.

## Looks: current palette, photos, proposal
| look id | current | photos show | proposed (hex:weight) | why |
|---|---|---|---|---|
| mmr-timber-stilt-house, mmr-timber-row-house, mmr-farm-timber-house (wall) | #5e4634:.33 #4a3a2e:.25 #7a5a40:.25 #8f7658:.08 #3f7a6a:.08 | #716462 #6f6961 #7f6d5b #a97a4c; red-brown #a27b72 | #5e4634:.25 #6e6460:.25 #7a5a40:.15 #4a3a2e:.10 #9a6e4c:.08 #8f5a4e:.10 #3f7a6a:.07 | weathered timber greyer; red-brown painted timber missing; **5 photos**, shares **by eye** |
| mmr-bamboo-mat-house, mmr-farm-bamboo-house, mmr-field-hut (wall) | #c9b07a:.50 #b59a66:.30 #9a8660:.20 | woven mat #bdbeb6 sunlit, #52473e overcast | #c9b07a:.30 #b8b4a4:.30 #b59a66:.20 #8a8070:.20 | aged mat is grey, not straw; **2 photos** |
| thatch roofs (mmr-bamboo-mat-house, farm-bamboo-house, cattle-shed, field-hut) | #9a8660:.40-.60 #7d6c4c:.40 ... | weathered thatch #b3a7a8 | add #a89c94:.25 (from #9a8660) | old thatch greys; **single photo** (Bhamo, distant) |
| corrugated roofs (stilt, row, shophouse, market looks) | #b9bdc1:.30 #8f969c:.20 #7a5a4a:.20 #2f5f9a:.10 #a03a30:.10 #3a7a4a:.10 | grey zinc #b3afaf; rust #664a46; red #c87582; teal #35505f | #b9bdc1:.30 #8f969c:.20 #6a4c44:.20 #2f5f9a:.10 #c0707a:.10 #35505f:.10 | rust darker and redder; red lighter and pinker; green is teal; **4 photos** |
| mmr-colonial-downtown-block, mmr-colonial-arcaded-shop (wall) | #d9d0b8:.30-.40 #c9c2b0:.20-.30 #a9c8dc ... | weathered grey #878580 #6e6b5e; mint #547d82 | #d9d0b8:.25 #c9c2b0:.20 #8a8780:.20 #a9c8dc:.10 #7fa0a0:.10 #ecd9a0:.10 #b9d6b0:.05 | grey weathering dominates by eye (7 of 12); **2 measured photos**; rest **eye judgement** |
| mmr-narrow-walkup-flats, mmr-shophouse-shop (wall) | pastel set (#e8e2d2 #b9d6b0 #a9c8dc #ecd9a0 #e6b8c0 #c9c2b0) | pink #856e62, green-yellow #8c8b82, salmon #8c7e73 | no change in hues; add #8a8780:.10 grey weathering | pastels confirmed; **cell readings mixed with windows** |
| mmr-two-storey-rc-house, mmr-single-storey-brick-house (wall) | render pastel set | new house #9b9081 (cream, partly shaded) | no change | **single photo** |
| towers, offices, industrial, market hall | as current | 0 usable photos | no change | not settled |

## What the photos cannot settle
- Brick-nogging and modern villas, condominiums, garment factories, rice mills: no photos.
- Rural regional spread: the sample is Yangon-heavy; Shan, Chin and Rakhine houses absent apart
  from Inle and Thandwe.
- Roof shares: one aerial-like view only (Yangon village quarter).
- Lightness: strong tropical sun with deep shade in most photos; values are relative.
- Provenance: `provenance.csv` (40 rows).
