# India (IND): regional building styles

**Status:** desk research by a software agent, 27 December 2026, refining the country-wide survey [`IND.md`](IND.md) of 25 December. A person has not checked it. Method and vocabulary: [README](README.md). Data: `IND-regions.csv`, `IND-classes.csv`, `IND-sources.csv`. Source ids in square brackets, such as [ind-1], refer to the sources file; ind-1 to ind-28 are the country survey's, ind-29 to ind-39 are new.

## Summary

The country survey describes India's ordinary building as a plastered brick box under a flat roof, with tiled, sheet and thatched roofs and mud and bamboo walls in a shrinking rural stock [ind-1][ind-4][ind-5]. That picture holds in the towns everywhere, but the rural and small-town stock differs between regions in ways that show from the street: **roof form and material** (flat slabs in the north-west and on the Gangetic plain; hand-made tiles in central India; Mangalore tiles on the west coast; corrugated sheet in the north-east and the hills; slate in the Himalaya), and **wall material** (bare and plastered brick on the plains, sandstone in Rajasthan, laterite on the west coast, mud in the centre and east, timber and bamboo in the north-east). Flats and tall blocks are a further difference, concentrated in Mumbai, Hyderabad, Chandigarh and the Delhi region [ind-1][ind-18].

The survey finds eight regions. State figures on materials come from the census of 2011 as read for the country survey from a ministry compendium [ind-1]; they exist for some states only (see Limits). Everything else, including every colour and every roof-form share, is judgement and is marked so.

## Regions

| Region | Units (ISO 3166-2) | Why it is distinct | Built sites | Confidence |
|---|---|---|---|---|
| `ind-himalaya` | IN-JK, IN-LA, IN-HP, IN-UK | Pitched slate, stone-slab and sheet roofs on stone, timber-laced and brick houses of two or three storeys on slopes; flat mud roofs in Ladakh. Brick or stone slab roofs 41–43%, stone walls 25–27% (HP, UK) | – | low |
| `ind-north` | IN-PB, IN-CH, IN-HR, IN-DL, IN-RJ | Flat roofs throughout: burnt brick (89–93% of walls in PB, DL, HR) under concrete or brick-on-beam slabs; sandstone walls (39%) under stone slab roofs (55%) in Rajasthan | – | medium |
| `ind-gangetic` | IN-UP, IN-BR | Dense brick villages and towns, much of it bare brick, under flat brick-on-beam and concrete roofs; brick walls 69% and brick or stone slab roofs 45% in UP | – | low |
| `ind-east` | IN-WB, IN-OD, IN-JH, IN-AN | Mud-walled village houses (54–57% in OD and JH) under tiled (50% in JH), thatched and curved roofs; the flat-roofed brick townhouses of Kolkata | – | low |
| `ind-north-east` | IN-AS, IN-AR, IN-MN, IN-ML, IN-MZ, IN-NL, IN-TR, IN-SK | Timber, bamboo and reed walls (71–84%) under steep corrugated-sheet roofs; houses on stilts on slopes; concrete rare | – | medium |
| `ind-west` | IN-GJ, IN-MH, IN-DH | Plastered houses under flat concrete roofs; the most shared and informal dwellings (30% 'other' dwellings in MH); Mumbai's towers and chawls; Mangalore tiles on the Konkan | – | low |
| `ind-central` | IN-MP, IN-CG | The most tiled roofs in India (65% in CG, 46% in MP) on single-storey mud (51–64%) and brick houses | – | medium |
| `ind-south` | IN-KA, IN-KL, IN-TN, IN-AP, IN-TS, IN-PY, IN-LD, IN-GA | Durable, brightly painted plastered houses under flat concrete roofs on the Deccan and in Tamil Nadu; steep hipped Mangalore-tile roofs over laterite on the coast (tiles 33–49%, stone walls 48–63% in KA, KL, GA); many flats | – | medium |

How the regions were decided:

- **Codes:** the current ISO 3166-2 list has 28 states and 8 union territories [ind-29]. The starting split used older or wrong codes: Odisha is IN-OD (IN-OR until 2023), Telangana IN-TS (IN-TG until 2023), Chhattisgarh IN-CG (not CT), Uttarakhand IN-UK (not UT). IN-DH is the union territory of Dadra and Nagar Haveli and Daman and Diu, merged in 2020. All 36 units are placed, each in one region.
- **Change 1, the Himalaya split from `ind-north`:** the starting `ind-north` joined the hill states to the plains. The hills have pitched roofs of slate, stone slab or sheet and stone or timber-laced walls [ind-1][ind-31][ind-38]; the plains have flat roofs. That is the largest visible difference in the north, so the hills are their own region. Ladakh's flat mud roofs [ind-37] differ from the rest of the region but its stock is tiny.
- **Change 2, Goa moved from `ind-west` to `ind-south`:** Goa's census houses had 49% tiled roofs and 63% mortared stone (laterite) walls [ind-1], the pattern of Kerala (37%, 48%), not of Gujarat or Maharashtra, whose houses are mostly plastered under flat concrete roofs [ind-8].
- **Kept from the starting split:** Jharkhand stays in `ind-east` though its figures (tiles 50%, light walls 57%) are close to Chhattisgarh's; Sikkim stays in `ind-north-east` though it is Himalayan, because no Sikkim figure was read; the Andaman and Nicobar Islands stay in `ind-east` without evidence of their own.
- **Boundaries that cut a unit:** Jammu and the plains of Uttarakhand (Dehradun valley, Haridwar, Udham Singh Nagar) look like the plains but stay with their hill units; western Uttar Pradesh near Delhi looks like `ind-north`; the Konkan coast of Maharashtra and coastal Karnataka belong to the tiled west-coast belt, which no unit boundary follows. Each unit stays in the region that holds most of its buildings, or as in the starting split.

## State figures used (census of 2011, census houses)

From ind-1, as recorded in the country survey. A census house is a unit with its own entrance, not a building.

| State | Tiled roof | Brick or stone slab roof | Light walls (mud, bamboo, grass, wood) | Mortared stone walls | Burnt brick, concrete or sheet walls |
|---|---:|---:|---:|---:|---:|
| Chhattisgarh | 65% | | 64% | | |
| Jharkhand | 50% | | 57% | | |
| Goa | 49% | | | 63% | |
| Madhya Pradesh | 46% | | 51% | | |
| Kerala | 37% | | | 48% | |
| Karnataka | 33% | | | | |
| Rajasthan | | 55% | | 39% | |
| Uttar Pradesh | | 45% | | | 69% |
| Uttarakhand | | 43% | | 27% | |
| Himachal Pradesh | | 41% | | 25% | |
| Haryana | | 37% | | | 89% |
| Delhi | | 28% | | | 92% |
| Punjab | | | | | 93% |
| Odisha | | | 54% | | |
| Manipur, Tripura, Nagaland, Arunachal Pradesh, Assam | | | 84%, 75%, 74%, 73%, 71% | | |

Empty cells were not recorded, not zero. Later figures: concrete was 18% of rural and 55% of urban durable roofs in 2011 and 41% and 73% in 2019–21 [ind-5]; Rajasthan and Arunachal Pradesh were the only states with over 30% non-durable roofs in 2019–21, and in five of the seven north-eastern states under a third of houses were fully durable [ind-4]; 43% of houses were pucca in Manipur, Arunachal Pradesh and Tripura in 2020–21 against 85% nationally [ind-30]. Dwelling type (2008–09, ind-1): over half of urban households in flats in Andhra Pradesh (then with Telangana) and Chandigarh; under 6% of all households in flats in Uttar Pradesh, Bihar, Gujarat and Rajasthan; 'other' dwellings 30% in Maharashtra and 26% in Uttar Pradesh. Slum or squatter households in 2020–21: Maharashtra 33.3%, Chhattisgarh 28.8%, Bihar 27.8% [ind-30].

The house rows in the classes file move these 2011 shares forward to about 2020 in the way the country table does (more concrete, fewer thatch and mud), and split each census group by judgement.

## ind-himalaya: Western Himalaya

Jammu and Kashmir, Ladakh, Himachal Pradesh, Uttarakhand.

- **Houses:** two storeys is common on slopes (judgement). Brick or stone slab roofs (slate and stone slabs) were 41% of census houses in Himachal Pradesh and 43% in Uttarakhand, and mortared stone walls 25% and 27% [ind-1]. The kath kuni house of Himachal has walls of alternating timber and dry stone, two or three storeys with cattle below and living above, under slate or wooden shingles; brick and concrete are replacing it [ind-31]. Corrugated sheet replacing slate is judgement.
- **Kashmir:** timber-laced masonry (taq) and timber frames with brick infill (dhajji dewari), small windows; new houses are concrete and steel with large windows [ind-38]. No Kashmir figure was read, and the share of sheet roofs there is judgement.
- **Ladakh:** thick walls of sun-dried mud brick under flat roofs of grass and mud on timber beams; heavier rain is pushing households to corrugated sheet and concrete slabs [ind-37]. An earth roof has no `roof_materials` term, so Ladakh is not in the shares.
- **Table:** forms flat 0.40, gable 0.32, hip 0.18; materials concrete 0.35, sheet 0.25, slate 0.20; walls render 0.40, stone 0.25. Colours greys and slate, red and green painted sheet (judgement).
- **Other classes:** stepped joined houses and bazaar rows in hill towns; concrete blocks of three to six storeys along hill roads, often with more floors below the road than above (judgement).

## ind-north: north-western plains and the Thar

Punjab, Chandigarh, Haryana, Delhi, Rajasthan.

- **Houses:** flat roofs almost everywhere. Walls are burnt brick, concrete or sheet on 93% of census houses in Punjab, 92% in Delhi and 89% in Haryana; brick or stone slab roofs are 55% in Rajasthan, 37% in Haryana and 28% in Delhi; mortared stone walls are 39% in Rajasthan [ind-1]. The single-storey brick house with a roof of brick or tiles on timber beams under mud is the older type of the northern plains [ind-7].
- **Rajasthan:** yellow sandstone in Jaisalmer and sandstone in Jodhpur, blue limewash in old Jodhpur, roof terraces used as living and sleeping space, inward-facing courtyard havelis, and houses built tall and close to shade the lanes [ind-34]. Round mud-and-thatch huts of the deep Thar are left out of the shares [ind-34]. Rajasthan still had over 30% non-durable roofs in 2019–21 [ind-4].
- **Table:** forms flat 0.90; materials concrete 0.58, stone slab 0.30 (brick and stone slabs on beams); walls render 0.45, brick 0.30, stone 0.18. Wall colours add sandstone pinks and buffs and a small Jodhpur blue (judgement).
- **Apartments:** over half of urban households in Chandigarh lived in flats in 2008–09 [ind-1]; the Delhi region is third for tall buildings [ind-18]. Gurugram and Noida towers; Delhi's builder floors of three or four storeys (judgement).

## ind-gangetic: middle Gangetic plain

Uttar Pradesh and Bihar.

- **Houses:** 69% of census houses in Uttar Pradesh had burnt brick, concrete or sheet walls and 45% brick or stone slab roofs [ind-1]. Bihar was not read. The flat-roofed single-storey brick house [ind-7] and the brick house under a tiled pitched roof [ind-9] are both typical; Assam-type houses occur on the plain too [ind-11].
- **Difference from the country pack:** more bare (unplastered) brick, more single-storey flat roofs of brick on beams, fewer flats (under 6% of households, ind-1). The bare-brick share of 0.40 is judgement.
- **Rows:** 26% of households in Uttar Pradesh lived in 'other' dwellings in 2008–09 [ind-1]; old-city lanes of Varanasi, Lucknow and Patna (judgement).

## ind-east: Bengal, Odisha and the Chota Nagpur plateau

West Bengal, Odisha, Jharkhand, Andaman and Nicobar Islands.

- **Houses:** tiled roofs were 50% of census houses in Jharkhand; mud, bamboo, grass or wood walls 57% in Jharkhand and 54% in Odisha [ind-1]. West Bengal was not read.
- **Rural Bengal:** mud walls on a raised earth plinth, curved two- and four-slope roofs of thatch on bamboo, deep eaves and a veranda [ind-35]. The curved roof has no `roof_forms` term and is counted as gable or hip.
- **Kolkata:** joined brick townhouses of two to four storeys with flat roofs, parapets and tall shuttered windows (judgement; no source opened describes them); Kolkata is fourth for tall buildings [ind-18].
- **Table:** forms flat 0.50, gable 0.25, hip 0.20; materials concrete 0.40, tile 0.25, thatch 0.12; walls render 0.38, mud 0.32, brick 0.22.

## ind-north-east: the north-east

Assam, Arunachal Pradesh, Manipur, Meghalaya, Mizoram, Nagaland, Tripura, Sikkim.

- **Houses:** light walls of mud, bamboo, grass or wood were 84% of census houses in Manipur, 75% in Tripura, 74% in Nagaland, 73% in Arunachal Pradesh and 71% in Assam [ind-1]; sheet roofs dominate and concrete is rare [ind-5]. By 2019–21 roofs were mostly durable but bamboo walls and mud floors common [ind-4]; 43% of houses were pucca in Manipur, Arunachal Pradesh and Tripura in 2020–21 [ind-30].
- **The Assam-type house:** a timber frame with reed or bamboo panels, plastered, single storey, under a steep corrugated-sheet roof with wide overhangs [ind-11][ind-16]. In the table this is `timber_frame_infill` (0.45), since bamboo has no wall term; eaves 0.6–1.2 m.
- **Hills:** houses on stilts on slopes, and concrete blocks stepping down hillsides in Aizawl, Shillong and Kohima (judgement). Piles cannot be expressed in a pack.
- **Colours:** unpainted grey, red, green and blue painted sheet (judgement).

## ind-west: Gujarat and Maharashtra

Gujarat, Maharashtra, Dadra and Nagar Haveli and Daman and Diu.

- **Houses:** no state material figure was read. The brick house under a concrete slab, one to four storeys, floors added over time, is about a fifth of housing units in Maharashtra [ind-8]. Machine-made Mangalore tiles lead on the Konkan coast [ind-5][ind-15]. Old courtyard wadas of brick and teak, about three storeys, under terracotta-tile roofs, steeper on the coast [ind-32].
- **Shared and informal dwellings:** 30% of households in Maharashtra lived in 'other' dwellings in 2008–09 [ind-1] and 33.3% in slums or squatter settlements in 2020–21 [ind-30]. Chawls of four or five storeys with galleries [ind-14]; Ahmedabad's pols, gated streets of joined houses with carved timber [ind-33]. The terrace_row row has more weight here than anywhere.
- **Apartments:** nearly 300 buildings of 150 m or more in the Mumbai region, most residential and since 2010 [ind-18]. Gujarat is different: under 6% of households in flats in 2008–09 [ind-1].
- **Table:** forms flat 0.75; materials concrete 0.65, tile 0.12; walls render 0.70.

## ind-central: central India

Madhya Pradesh and Chhattisgarh.

- **Houses:** tiled roofs on 65% of census houses in Chhattisgarh and 46% in Madhya Pradesh, the highest shares in India; light (mostly mud) walls 64% and 51% [ind-1]. Single-storey houses of brick or mud under hand-made country tiles [ind-9][ind-10].
- **Difference from the country pack:** pitched tiled roofs are the majority look (gable 0.40, hip 0.20 against flat 0.35), in darker hand-made tile reds; mud walls (0.38) plastered in earth colours (judgement).
- **Towns:** flat-roofed concrete houses and blocks in Bhopal, Indore and Raipur (judgement).

## ind-south: the south and the west coast

Karnataka, Kerala, Tamil Nadu, Andhra Pradesh, Telangana, Puducherry, Lakshadweep, Goa.

- **Houses:** tiled roofs on 49% of census houses in Goa, 37% in Kerala and 33% in Karnataka; mortared stone (laterite) walls 63% in Goa and 48% in Kerala [ind-1]. Tamil Nadu, Andhra Pradesh and Telangana were not read; over eight in ten houses were durable in Tamil Nadu, Andhra Pradesh and Kerala in 2019–21 [ind-4].
- **Two looks:** the flat-roofed plastered concrete house of the Deccan and Tamil Nadu; and on the coast, steep hipped Mangalore-tile roofs with deep eaves and verandas over laterite [ind-15][ind-17]. Tamil Nadu's older flat 'Madras terrace' roofs of brick and lime on timber joists, narrow deep agraharam row houses with a central court, and verandas with a raised thinnai by the door [ind-36].
- **Apartments:** over half of urban households in Andhra Pradesh (with Telangana) lived in flats in 2008–09 [ind-1]; Hyderabad is second for tall buildings [ind-18]; Tamil Nadu and Kerala are the most urbanised large states [ind-39].
- **Table:** forms flat 0.62, hip 0.20; materials concrete 0.58, tile 0.25; walls render 0.60, stone 0.18. Wall colours brighter, with pastel greens, blues and pinks (judgement).

## Limits

- **State tables were not re-read.** The compendium [ind-1] was opened again on 27 December, but the page reader returned its compressed binary, not text; the census office's own tables (censusindia.gov.in), the National Health Profile table and the SECC state reports did not answer from this network, and the statistics ministry's NSS report and press note are now archive notices. So the state figures are only those the country survey recorded on 25 December; states with empty cells (Bihar, West Bengal, Gujarat, Maharashtra, Tamil Nadu, Andhra Pradesh, Telangana, Jammu and Kashmir, Sikkim and others) rest on regional literature and judgement.
- **Census groups hide splits** that matter for looks: sheet against concrete roofs, hand-made against machine-made tiles, brick against stone slab roofs, brick against sheet walls, and plastered against bare brick.
- **Moving 2011 forward:** the house rows shift the 2011 state shares towards concrete by judgement, using national change only [ind-4][ind-5].
- **No colour, window or roof-form statistic.** No photograph was viewed.
- **Shop, office and industrial rows are empty** in every region, as in the country table; notes name what is known.
- **Vocabulary:** earth roofs (Ladakh), curved chala roofs (Bengal), bamboo walls (north-east), stilts and laterite have no terms; the rows use the nearest term and say so.
- **Literature quality:** three new sources (ind-34 to ind-36) are an architecture guide site, not peer reviewed; Wikipedia is used for types, not shares.

## Open questions

1. Should the tiled west coast (Konkan, coastal Karnataka, Goa, Kerala) be its own region? It differs clearly from the Deccan but cuts Maharashtra and Karnataka. Today it is a second look inside `ind-south` and `ind-west`.
2. Jharkhand fits `ind-central` on its figures; should it move?
3. Is Kashmir's roof mostly corrugated sheet, as assumed? A state figure for Jammu and Kashmir is needed.
4. Bihar, West Bengal, Gujarat, Maharashtra, Tamil Nadu, Andhra Pradesh and Telangana need their own census rows (table H-03 or HL-03) once the census site answers.
5. Should Sikkim join `ind-himalaya`?
