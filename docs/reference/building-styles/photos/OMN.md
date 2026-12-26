# Photo colour check: Oman (omn-country 0.2.0), second attempt (26 Dec 2026)

## What was fetched
- Wikimedia Commons only, 6 generator calls (the limit): Houses in Oman (11 files), Streets in
  Muscat (10), Buildings in Muscat (22), Streets in Oman (8), Buildings in Oman (37), Muttrah (50).
  40 thumbnails (800 px). No refusal, no STOP.
- **4 samples from 4 of the 40 photos** (`sheets/spec.txt`, `sheets/samples.txt`,
  `sheets/accepted.txt`; raw `s1.txt`, `s2.txt`; boxes `sheets/b/`, check sheet `chk1.jpg`).
  Rule `bin/pickhex.py`; 4 boxes rejected by the rule (windows, mixed faces); 7 dropped by eye on
  the check sheet: 2 on white villas photographed through tinted glass (green cast, #cee8d7
  #e7f5df), 5 on faces in shade (Rock and house, Jabal Shams, Nizwa ruin, two in Mutrah).
- **9 more readings from the cell grid only** (`bin/cells.py`): Al-Khuwair white blocks, hazy,
  #b5b6b8 #babcbd; Omani villa cream-beige (hazy) #a59889 #a29385; Qurm apartments beige (hazy,
  olive cast) #8f8c78; Duqm apartments beige #aa9b7f #a7987c; Nizwa old-town lime render
  #bcb6b3 #cec9c7 (mixed sun and shade).
- Not sampled: night and dusk photos of Mutrah corniche (4), a mosque interior, goats close-up,
  a cat close-up, highway and corniche views with no buildings near, distant mountain panoramas,
  Mutrah fort (landmark), the Shinas fort, a storm-dark Mutrah view (everything #5b5b56 to
  #6d6f6f).
- Mix (40): about 26 Muscat and Mutrah, 6 mountain villages (Jebel Akhdar, Jabal Shams, Misfah,
  Al Hamra), 2 Nizwa, 6 other towns or unplaced (Shinas, Taqah, Liwa, Duqm and two others).
  Lightness +-10%; much of Muscat is hazy.

## By class (measured)
- **White villas and blocks, Muscat (6 photos)**: white render reads light neutral grey in haze:
  #cccecf; cells #b5b6b8 #babcbd. By eye: Muscat and Mutrah are overwhelmingly white (5630,
  Mutrah 4, Mutrah 6, Al-Khuwair), with cream in older quarters.
- **Cream and beige houses and flats (4 photos)**: cream render #d4c1a5 (Muscat house);
  villa cream-beige #a59889 (cells, hazy); Duqm beige #aa9b7f (cells); Qurm beige #8f8c78 (cells).
- **Old mud-brick and plastered houses (3 photos)**: sunlit plastered mud #e7caa8 (Jebel Akhdar);
  Nizwa lime render #cec9c7 (cells); Nizwa ruins grey-brown (shade, by eye).
- **Mountain stone houses (2 photos)**: red-brown rubble #ba9077 (Al Bilad Sayt area); grey
  stone and render at Jabal Shams (shade, by eye).
- **Roofs**: flat; not visible. No industrial or farm photo was measurable.

## Looks: current palette, photos, proposal
| look id | current | photos show | proposed (hex:weight) | why |
|---|---|---|---|---|
| omn-white-villa, -modern-villa, -twin-villa, -row-villas, -flats-over-shops, -strip-shops, -white-office-block, -white-tall-block, -date-garden-house (wall) | #f4f2ec:.50 #ece8dc:.30 #e4dcc8:.20 | white, neutral: #cccecf; cells #b5b6b8 #babcbd | no change | hue fits; haze lowers lightness; white dominance confirmed by **eye** |
| omn-single-floor-house, -older-courtyard-house, -town-attached-house, -older-balcony-block (wall) | #e4dccc:.40 #d8ceb8:.30 #ccc0a8:.20 #ece8e0:.10 | cream #d4c1a5; beige #a59889 #aa9b7f (cells) | #e4dccc:.35 #d8ceb8:.25 #ccc0a8:.20 #ece8e0:.10 #d6c2a4:.10 | 1 sample plus **cells only**; a slightly warmer cream share |
| omn-mud-brick-house, -mud-brick-quarter-house, -mud-brick-farm-store (wall) | #b09468:.50 #9c8058:.30 #c0a478:.20 | plastered mud, sunlit #e7caa8 | #b09468:.40 #9c8058:.25 #c0a478:.15 #dcc09c:.20 | **single photo**; restored and plastered houses are much lighter than bare mud |
| omn-cream-arched-villa, -complex-townhouse, -rendered-apartment-building, -shops-with-flats (wall) | #ece4cc:.40 #e4d8b8:.30 #f2eee2:.20 #d8c8a4:.10 | villa cream-beige #a59889 (hazy) | no change | **cells only**, one hazy photo |
| omn-stone-trim-apartments, -stone-clad-office, -dark-modern-villa, workshop and farm looks | as current | no measurable photo | no change | not covered |

## What the photos cannot settle
- Mountain stone villages: red-brown rubble (#ba9077, single photo) has no look of its own in the
  pack; whether one is needed is a pack question.
- Batinah coast towns, Salalah and Sur: one photo each or none.
- Flat roofs: not visible.
- Absolute lightness: haze is strong in most Muscat photos.
- Provenance: `provenance.csv` (40 rows).
