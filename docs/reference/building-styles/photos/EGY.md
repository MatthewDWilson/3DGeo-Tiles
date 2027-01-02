# Photo colour check: Egypt (egy-country 0.2.0), second attempt (25 Dec 19:00 UTC)

## What was fetched
- 5 generator calls: Houses in Egypt, Residential buildings in Egypt (1 file), Streets in Cairo,
  Apartment buildings in Egypt (2 files), Villages in Egypt. 37 thumbnails (800 px) downloaded
  (`provenance.csv`). No refusal.
- Usable for colour: about 25. Dropped: military vehicles filling street views, a desert plot
  with no building, distant Delta views, shaded alley interiors, a hazed overpass view.
- Mix: 13 rural or village scenes (Delta lakeside, Nile valley, Luxor, Aswan Nubian, Dakhla
  oasis), 9 Cairo streets (downtown belle époque, Islamic Cairo, Maadi, Nasr City), 2 apartment
  blocks, 1 suburban house.
- Sheets: `sheets/g0.jpg`, `g12.jpg`, `g24.jpg`; boxes `sheets/c1.jpg`; spec `sheets/spec.txt`
  (23 boxes, 18 kept). Dust haze lowers contrast; treat lightness as +-15%.

## By class (measured)
- **Village houses, Delta and Nile (8)**: bare red brick with concrete frame in 5 (#867163,
  #987c65, #735e61 in smoke haze) - browner and lighter than fresh brick; rendered beige or grey
  in 4 (#b39c81 sunlit, #938a83 overcast, white #e8e3c5 on Nubian houses); painted ochre-orange
  (#e4a14c) and green (#8da672) village fronts on the Nile; mud plaster grey-brown #aca599.
- **Upper Egypt mud render (4)**: warm brown #b08865, #996d4b, #836045 (Luxor); oasis mud brick
  #b29787 (Dakhla).
- **Cairo city blocks (7)**: buff limestone #b29d6c (Islamic Cairo); grey-beige render #96928a
  (downtown); terracotta render #7c583e (shaded, downtown); grey-brown stone #757069 (shaded);
  salmon-beige concrete blocks #9c796d (Nasr City, purple colour cast); yellow and brown
  towers seen in haze (not measurable).
- Roofs: flat everywhere; no roof surface visible except straw and clutter on village roofs.
- Shops (ground floors in Cairo) are signage-covered; offices, industrial, farm sheds: none.

## Looks: current palette, photos, proposal
| look id | current | photos show | proposed (hex:weight) | why |
|---|---|---|---|---|
| egy-red-brick-frame-house, egy-brick-infill-row-house, egy-red-brick-informal-block, egy-brick-farmhouse (wall) | #a8573c:.4 #9a4f38:.25 #b5644a:.2 #8c4a36:.15 | bare brick in 5 of 8 village scenes, dusty brown #867163 #987c65 | #a8573c:.25 #9a6a52:.25 #8c7060:.2 #b5644a:.15 #8c4a36:.15 | weathered, dusty brick reads browner and paler than fresh red |
| egy-rendered-village-house, egy-rendered-row-house (wall) | #c9b48a:.32 #e0d2b4:.28 #d9c8a8:.18 #f0ebe0:.12 #b89a72:.1 | beige render, white, painted ochre-orange and green fronts | #c9b48a:.28 #e0d2b4:.25 #d9c8a8:.15 #f0ebe0:.12 #b89a72:.08 #e4a14c:.06 #8da672:.03 #a8b8c0:.03 | painted village fronts in ochre and green (Nile, Nubia) not covered |
| egy-mud-brick-village-house, egy-mud-brick-row-house, egy-mud-brick-farm-store (wall) | #a88c66:.4 #9a7e5a:.3 #b89c76:.3 | Luxor mud render warmer and redder #b08865 #996d4b #836045; oasis #b29787 | #a88c66:.3 #b08865:.25 #9a7e5a:.2 #8a6448:.15 #b89c76:.1 | Upper Egypt mud is redder brown |
| egy-coastal-white-chalet | white | Nubian white lime #e8e3c5 | no change | consistent |
| egy-belle-epoque-block, egy-old-town-house (wall) | #cfc2a4:.4 #c4b596:.3 #d9ceb4:.2 #b0a488:.1 | buff stone #b29d6c, grey-beige #96928a, terracotta render | #cfc2a4:.3 #c4b596:.25 #b29d6c:.15 #b0a488:.1 #a8704e:.1 #a8a49c:.1 | terracotta and grey renders seen downtown |
| egy-public-housing-walkup, egy-rendered-frame-block | beige and sand renders | salmon-beige blocks (Nasr City) | add #c89a88:.1 (from #c9b48a) | salmon tint common in Cairo blocks |
| compound villas, towers, offices, industrial, farm sheds | as current | 0 usable photos | no change | not settled |

## What the photos cannot settle
- Roof colours (flat slabs, membranes, roof clutter): no roof-level photo.
- New cities and compounds (New Cairo, 6th of October): absent.
- Residential towers, offices, industrial buildings: no usable photo.
- Shares between bare brick and rendered blocks in Cairo's informal districts: no street-level
  photo from those districts.
