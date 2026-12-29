# Photo colour check: generic landmark look `church` (landmarks.json), 28 Dec 2026

## What was fetched
- Wikimedia Commons only. Names checked with shared `categoryinfo` calls (`../any/api/cats_18..20.json`;
  "Parish churches in England" missing; "Churches in Poland" and "Churches in the United States" hold only
  sub-categories). 6 generator calls: Churches in England, Churches in Italy, Churches in Romania,
  Churches in Brazil, Churches in the Philippines, Churches in Ghana.
- 40 thumbnails (800 px, upload.wikimedia.org), all 200; no refusal, no STOP. `provenance.csv`.
- Mix: England 6, Italy 2, Romania 8, Brazil 8, Philippines 8, Ghana 8. Unused (8): a Rio church interior,
  a black-and-white photo, a sepia-toned photo, a glare shot, a blurred phone photo, an HDR-edited photo,
  a backlit Romanian church, a road view where the church is tiny; Assemblies of God (office building).
- Readings: **cell-grid** (`cellsel.py`, 10x10 cells, linear-light mean), lit cells only.
  **eye** = counted on the contact sheets (`sheets/g0..g36.jpg`). No usable photo from Poland, Russia,
  the USA, Ethiopia or Mexico (their categories hold only sub-categories or were not fetched).

## Samples (cell-grid)
- **White and cream render**: Maranta (RO) #d6d2c1 #dad5c6 lit, #a8a093 shade; Sao Luiz Gonzaga (BR) cream
  tile #c8bbad #c6b7a5; Ipituna (BR) #b4a8a2-#c3b6ac (white in haze); IFI Victorias (PH) cream #d7c4b0
  #ceb8a4; Holy Child (PH) #9d9d98 (white, overcast); Paraty (BR) lit white #dce7ef #ced9e2; Amlan (PH)
  #c2bcbe; Sibiel (RO) #bec0c3; Babiciu (RO) shaded side #585f6b (not used).
- **Grey and buff stone, coral**: Baclayon (PH) coral grey #a9a7ab #aea9ab; Pan-ay (PH) #b2a7a6 #c6b9b6;
  Loboc (PH) #a4a19d #c0bfbe; Prislop (RO) buff rubble #bbb19c #cdc2ac; Stratford (EN) #a39e97 #a69b90;
  St Barbara Gillingham (EN, overcast ragstone) #6b655b.
- **Brown and yellow sandstone**: Accra Anglican (GH) #bda396 (cells #9f6f40-#cab1a6); Aburi (GH) rubble
  #ac9795; Mampong (GH) #806a5d; Miag-ao (PH) #6b5a55 (cells to #887164); St Luke Chelsea (EN) Bath stone
  #bfb192 #c0a879; Exeter St Martin (EN) red sandstone #706762 #7e6a57.
- **Brick and coloured render**: White World (EN) brick #a97f72 (overcast); San Michele (IT) salmon
  render #957466; Tuna (GH) pink #6f5f52 (shade). Timber: Techirghiol (RO) dark wood #3a3d43.
- **Roofs**: terracotta San Michele #99705b; Sibiel red tile #673127 (cells); Mampong red #d2a9a8 and Aburi
  pink #b19a95 (sheen on metal); grey metal Tuna #aea496, Babiciu #a6a2a0; dark tile or slate Maranta
  #757069, White World grey tile #8f8f8d; Prislop green-grey shingle #6e735c, Techirghiol shingle #707380.
- **eye** walls (32 usable): white or cream render 15, grey or buff stone 7, brown or yellow sandstone 5,
  brick or red stone 3, coloured render 1, dark timber 1. Roofs (28 seen): red or terracotta tile or
  metal 12, grey metal 6, dark slate or tile 6, green shingle or copper 4.

## Proposal
| part | current | photos show | proposed (hex:weight) | why |
|---|---|---|---|---|
| wall | #b0a48e:.30 #8f8778:.20 #a0523c:.15 #e6e0d2:.20 #c9b48e:.15 | render 15, stone 7, sandstone 5, brick 3 of 32 | #ece6d8:.30 #d9cdb4:.12 #b0a48e:.18 #8f8778:.13 #9a7a62:.08 #c9b48e:.07 #a0523c:.08 #957466:.04 | white and cream render is the commonest wall outside north-west Europe (Latin America, Philippines, Romania, Africa); brick is rarer than .15; **cell-grid 26 photos + eye 32** |
| roof | #5c5e60:.50 #8a5540:.30 #6f7d74:.20 | red tile/metal 12, grey metal 6, slate 6, green 4 of 28 | #9a5a44:.35 #5c5e60:.25 #a7a49c:.20 #6f7d74:.12 #757069:.08 | red roofs lead; galvanised and painted grey metal is common in the tropics; slate is a north-west European share; **cell-grid 10 + eye 28** |

## Split by region
- Moderate. North-west Europe: grey stone, slate (current palette fits). Latin America, Philippines,
  southern and eastern Europe: white render, red tile. West Africa: brown stone or render, red or grey
  metal. One mixed look is acceptable; a split "stone church" (Europe) / "rendered church" (elsewhere)
  would help if per-region looks are ever wanted. Orthodox onion domes and wooden churches are not covered.

## What the photos cannot settle
- USA, Poland, Russia, Ethiopia, Mexico: none in the direct files. Many readings are overcast or hazy,
  so whites read greyer than they are; the proposed white #ece6d8 follows the lit Paraty and Maranta cells.
