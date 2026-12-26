# Photo colour check: the Philippines (phl-country 0.2.0), second attempt (25 Dec 19:50 UTC)

## What was fetched
- 6 generator calls: Houses in the Philippines (50 files), Streets in Manila (49), Residential
  buildings in the Philippines (5), Streets in Quezon City (24), Houses in Cebu (0 files), Houses in
  Metro Manila (0 files). 40 thumbnails downloaded (960 px served for the 800 px request).
  No refusal. Provenance: `provenance.csv`.
- **Photos sampled: 12** (18 kept samples from 29 boxes). The Manila and Quezon City street
  categories turned out to be mostly close-ups of street-name signs, poles and traffic: 20 of the
  40 downloads show no usable facade. Others: black and white, rice field, sky.
- Mix of the 12: 8 houses (Camiguin, Kalinga, Dumaguete, Cebu, Bulacan estate, Nueva Ecija,
  Batangas, Leyte), 1 estate aerial, 3 Manila fronts. Also viewed: a second estate unit (peach),
  a Bohol farmhouse, a white house with blue roof trim (Andy's Place).
- Sheets: `sheets/g0.jpg` to `g36.jpg`; boxes `sheets/c1.jpg`, `c2.jpg`, `sheets/bx/`; specs
  `sheets/spec.txt`, `spec2.txt`. Several photos overcast; lightness +-10%.

## By class (measured)
- **Rendered houses (6 photos)**: white or cream 3 (#b9b8b6, cream #afa794, weathered #a19090);
  peach-salmon 2 estate units (#b2927c overcast; the other not cleanly measured); strong green 1
  (#79bd91); turquoise-blue painted 1 (#879da9); grey weathered render 1 (#7c7370).
- **Light-material houses (3)**: weathered grey timber and bamboo #ababa3, #92847e; light-blue
  painted timber in Tondo #889ca7.
- **Bare hollow block (1)**: #81817d.
- **Metal roofs (8 views)**: galvanised or white-painted 3 (#cfd1c9, estate rows #9aa9ba, white
  sheet wall #c5c5c4); rust-brown 2 (#958c8a, #5b4f52 Leyte); blue 2 (#97c3ef with sky mix,
  Andy's Place trim); red 1 (Balayan heritage house). No green roof seen.
- **Mid-rise (1)**: grey stained concrete #7e796f (San Nicolas, Manila).
- Apartments, offices, towers, industrial and farm sheds: no usable photo.

## Looks: current palette, photos, proposal
| look id | current | photos show | proposed (hex:weight) | why |
|---|---|---|---|---|
| phl-concrete-block-bungalow, phl-two-storey-concrete-house, phl-single-storey-rowhouse, phl-duplex-pair, phl-roadside-store-row, phl-boarding-house, phl-farm-block-house (wall) | #f2ead6:.24 #f4f1e8:.20 #f0cfa8:.14 #bfe0c8:.12 #f0dd8a:.10 #c9dbe6:.10 #e9c9c0:.10 | white/cream 3, peach 2, strong green 1, turquoise 1, grey weathered 1 | #f2ead6:.24 #f4f1e8:.15 #f0cfa8:.14 #bfe0c8:.12 #f0dd8a:.10 #c9dbe6:.10 #e9c9c0:.04 #8fcf9f:.05 #b0aea6:.06 | strong green and weathered grey seen; pink not seen |
| phl-subdivision-house, phl-two-storey-townhouse (wall) | #f4f1e8:.35 #f2ead6:.30 #d9c8a8:.15 #b8b6b0:.12 #c98a5a:.08 | developer units peach-salmon 2 of 3 | #f4f1e8:.30 #f2ead6:.25 #e8b090:.15 #d9c8a8:.10 #b8b6b0:.12 #c98a5a:.08 | peach estate render missing from the pack |
| metal-roof looks with the painted palette (bungalow, rowhouse, duplex, townhouse, store row, market, farm block house) (roof) | #a83a32:.30 #3d7a4f:.22 #35629b:.15 #b5b7b6:.18 #8a5a44:.15 | plain or white 3, rust 2, blue 2, red 1, green 0 of 8 | #a83a32:.22 #3d7a4f:.12 #35629b:.18 #b5b7b6:.26 #8a5a44:.17 #c8cdd2:.05 | plain sheet commoner, green rarer than the pack has |
| phl-light-material-house, phl-farm-light-material-house (wall) | #8a6b4a:.30 #a08a6a:.25 #7f8078:.20 #9fbf9a:.13 #7fa3b8:.12 | weathered grey timber #ababa3 #92847e; light-blue paint | #8a6b4a:.20 #a08a6a:.25 #9a948a:.20 #7f8078:.15 #9fbf9a:.08 #7fa3b8:.12 | old timber and bamboo weather grey |
| phl-unplastered-block-house, phl-informal-row-house (wall) | #9c9c98:.50 #8a8a86:.30 #b0aea6:.20 | bare block #81817d | no change | agrees |
| apartments, condominiums, towers, offices, industrial, farm sheds, nipa hut | as current | 0 to 1 photos | no change | not settled |

## What the photos cannot settle
- Metro Manila streetscapes: the street categories hold signs, not facades; urban fronts are
  under-sampled (3 photos).
- Roof colour shares: 8 roof views, several from one estate aerial.
- Condominium towers, apartments, offices, warehouses and farm sheds: no usable photos.
- Absolute lightness: overcast and tropical glare mixed.
