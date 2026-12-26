# Photo colour check: Latvia (lva-country 0.2.0), second attempt (26 Dec 2026)

## What was fetched
- Wikimedia Commons only, 5 generator calls: Houses in Latvia (33 files, mostly rural and Jūrmala),
  Streets in Riga (7, few facades), Apartment buildings in Latvia (19, small towns), Wooden houses
  in Riga (0 files; sub-categories only), Streets in Liepāja (4). 40 thumbnails requested, **38
  distinct images kept**: three Cyrillic titles ("Старый дом в Амбели", "Хутор у озера",
  "Амбели - panoramio") map to the same file name `panoramio.jpg` in `bin/pick.py`, so only the
  first (Старый дом в Амбели) is on disk. No refusal, no STOP. Provenance: `provenance.csv`
  (38 rows).
- Mix (38): **rural and village houses 17**, **Jūrmala villas and houses 4**, **Riga streets 3**
  (no usable facade), **apartment blocks 12**, **sunset views 2**.
- **35 accepted samples from 26 of the 38 photos** (`sheets/spec.txt`, `sheets/samples.txt`; raw
  `s1.txt`, `s2.txt`; boxes `sheets/b/`). Rule `bin/pickhex.py`; boxes re-placed twice. Dropped by
  eye: a shade-side render (A. Kalniņa 4), a white-sheen roof (Views of Latvia), a shaded end wall
  (alinco fan). Rejected by the rule: 6 boxes (pink roof, fieldstone base, two renders, two walls).

## By class (measured)
- **Boarded houses (9 photos, 9 samples)**: grey boards #9ea7a5 (Skaistkalne); white or pale grey
  #87877c, #84867d, #aeafaa (overcast or sky-lit); grey-brown #544f3d (winter); dark brown
  #2a2723 (Branti farmhouse), #383633 (Līgatne workers' houses); new dark grey #3a3c3b
  (Valmiera); red-brown barn boards #54312d. **No ochre or green boards seen.**
- **Rendered and brick houses (5 photos, 5 samples)**: cream render #ebcca9; white #fef8fe,
  #bac4cb (sky-lit gable); old red brick #c99880; weathered rubble render #988069.
- **House roofs (10 photos, 10 samples)**: grey fibre-cement or metal #969c9b, #8c858b, #a4acb1,
  #717980, #78787c, #7d7572; dark old roof #33302b; brown shingle #76583b (new house); red-brown
  tile #845d51 (farm, Zlēkas); blue metal #3e465d (Jūrmala villa). Pink-red metal on one house
  (A. Kalniņa 4) was seen but not measured.
- **Apartment blocks (9 photos, 11 samples)**: silicate white #dde0de; grey panel #7c7b82
  (overcast); grey-brown silicate #76726e (winter); ochre panel #c3a27c (Kuldīga); red brick
  #834632, #d19275 (sunlit); red-brown wall #bb6e51 (Liepupe); beige render #88795a (shade);
  yellow-brown brick #927865 (Valmiera); new orange render #a07c6b; dark roof #565355.
- No shop, office or industrial photograph; one farm house (Zlēkas) only.

## Looks: current palette, photos, proposal
| look id | current | photos show | proposed (hex:weight) | why |
|---|---|---|---|---|
| lva-old-boarded-house, lva-wooden-apartment-house (wall) | #c9a25a:.20 #7a8a5a:.18 #8a7a6a:.18 #6b4a3a:.14 #e8dcc0:.12 #5a7a8a:.10 #8e4a36:.08 | grey #9ea7a5, pale #aeafaa #87877c, dark brown #2a2723 #383633, grey-brown #544f3d | #9ea3a0:.20 #8a7a6a:.15 #4a4038:.15 #6b4a3a:.10 #e8dcc0:.12 #c9a25a:.10 #7a8a5a:.06 #5a7a8a:.06 #8e4a36:.06 | 8 board photos: grey, pale and dark brown dominate; none ochre or green |
| lva-farmstead-house (wall) | #9a938a:.25 #c9a25a:.20 #8a7a6a:.20 #6b4a3a:.15 #e8dcc0:.10 #7a8a5a:.10 | dark brown #2a2723; cream render #ebcca9 | #9a938a:.25 #8a7a6a:.20 #4a4038:.15 #6b4a3a:.15 #c9a25a:.10 #e8dcc0:.10 #7a8a5a:.05 | 2 farm photos only; same direction as the boarded house |
| lva-boarded-barn (wall) | #9a938a:.40 #8a7a6a:.30 #6b4a3a:.20 #8e4a36:.10 | red-brown boards #54312d | no change | **single photo** |
| lva-brick-walk-up, lva-two-storey-brick-block (wall) | #e4e2dc:.40 #d6d6d2:.20 #c9c4b8:.10 #8e4a36:.20 #a5553c:.10 | silicate #dde0de; red brick #834632 #d19275 #bb6e51; yellow-brown #927865 | #e4e2dc:.35 #d6d6d2:.15 #c9c4b8:.10 #8e4a36:.15 #b0654a:.15 #927865:.10 | 4 of 6 brick-block photos are red, orange-red or yellow-brown brick; sunlit brick is lighter and more orange than #8e4a36 |
| house roofs (`#8c8c88:.40-.45 #6f7072:.25-.30 #3d3f43:.15 ... #a5492f:.10`) | as left | 6 of 10 grey; 1 dark; 1 brown; 1 red-brown tile; 1 blue; 1 pink-red (unmeasured) | no change | the grey majority matches; colour roofs are single photos each |
| lva-new-render-house (roof) | #3d3f43:.60 #2f3033:.20 #6b4a3a:.10 #8c8c88:.10 | brown shingle #76583b | no change | **single photo** |
| lva-silicate-brick-house, lva-paired-house, lva-soviet-row-house | silicate whites | no clear photo | no change | not settled |
| Riga tenements, shops, offices, industrial looks | as current | no usable photo | no change | not settled |

## What the photos cannot settle
- Riga: the three street photos show no measurable facade; tenements and Art Nouveau streets need
  their own categories.
- Silicate-brick houses (weight .26) and Līvāni houses: none identified with confidence.
- Industrial halls, cowsheds, byres and granaries: no photo.
- The board shift rests on 8 photos (several overcast or winter); treat lightness as +-10%.
