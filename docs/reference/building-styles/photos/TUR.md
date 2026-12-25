# Photo colour check: Türkiye (tur-country 0.2.0), second attempt (25 Dec 19:00 UTC)

## What was fetched
- 5 generator calls: Houses in Turkey, Apartment buildings in Turkey, Houses in Istanbul,
  Residential buildings in Turkey (4 files), Streets in Turkey. 40 thumbnails (800 px) downloaded
  (`provenance.csv`). No refusal.
- Usable for colour: about 26. Dropped: evening and backlit shots, a ruined Kurdish house
  interior, a carved Assyrian facade (landmark-like), photos through a car window, distant
  hillsides.
- Mix: 13 houses (Aegean and Mediterranean coast 4, Black Sea 2, Anatolian villages 4,
  Eskişehir, Tur Abdin), 9 apartment blocks (Van, Doğubeyazıt, Adana, Kahramanmaraş, Manavgat,
  Istanbul suburbs), 10 Istanbul houses and streets (Balat, Fatih, islands, Bosphorus, Beylikdüzü).
- Sheets: `sheets/g0.jpg`, `g12.jpg`, `g24.jpg`, `g26.jpg`; boxes `sheets/c1.jpg`; specs
  `sheets/spec.txt`, `spec2.txt` (30 boxes, 20 kept). Treat lightness as +-15%.

## By class (measured)
- **Apartments (9)**: beige or sand 3 (#bab4a3, beige siding #9d958a, distant blocks #9e8e83),
  white with red or pink bands 2 (TOKİ Van: pink band #d9bebd, red panels; Adana), yellow-orange
  tower with orange balconies 1 (#debe77 incl balconies), grey-white with red-brown accents 1
  (#909291), red-brown and blue 1 (Doğubeyazıt, shaded), yellow 1 (Manavgat). Roofs: red tile on
  most blocks, seen from below only.
- **Houses, coast and village (13)**: white limewash 2 (#f2f1ec), grey lime render on timber
  frame 1 (#cdcec9), unpainted cement render 1 (#a4a6ab, Black Sea), cream render 3, pink-cream
  terrace 1, rubble stone 2 (#9a8588 pink-grey, Bodrum; Tur Abdin limestone), dark timber 1
  (Black Sea). Roofs: red clay tile in 8 of 9 visible, sunlit new tile pale (#cbaf9d, #ae8678).
- **Istanbul houses (10)**: strongly coloured: yellow with ornament (#ac9c91 mixed), red 3,
  mauve-pink (#736363 shaded), turquoise (#93bfc4), raspberry (#c9898e incl windows), grey-green
  (#a59e97), white with red shutters (islands), white timber yalı on the Bosphorus with red roofs.
- Shops, offices, industrial, farm sheds: no close photo (one market ground floor).

## Looks: current palette, photos, proposal
| look id | current | photos show | proposed (hex:weight) | why |
|---|---|---|---|---|
| tur-toki-blok (wall) | #e8dcc0:.3 #e6cf8a:.2 #e3b9a5:.15 #f2efe6:.15 #c5d4b0:.1 #d9a860:.1 | white with red or pink bands | #f2efe6:.35 #e3b9a5:.2 #c9706a:.15 #e8dcc0:.15 #e6cf8a:.1 #c5d4b0:.05 | TOKİ blocks are white with red-pink banding |
| tur-apartman, tur-konut-kulesi (wall) | #e8dcc0:.25 #f2efe6:.25 #e6cf8a:.12 #e3b9a5:.1 #d9a860:.08 #c5d4b0:.08 #b8cbd6:.06 #d5d2c8:.06 | beige/sand 3 of 9, yellow-orange, grey, white | #e8dcc0:.25 #f2efe6:.2 #d9c9a8:.12 #e6cf8a:.1 #d9a860:.1 #e3b9a5:.08 #b8b6b0:.08 #c5d4b0:.04 #b8cbd6:.03 | sand-beige siding and grey blocks common; green and blue rare |
| tur-konut-kulesi (accent) | #c98a5a:.05 | orange-red balcony fronts | #d9784a:.05 replaces #c98a5a | stronger orange accents seen |
| tur-eski-sira-ev (wall) | #f2efe6:.6 #e8dcc0:.2 #e6cf8a:.1 #c98a5a:.1 | Istanbul old houses: red, yellow, mauve, turquoise, grey-green, white | #f2efe6:.3 #e8dcc0:.12 #e6cf8a:.15 #b04a44:.13 #c9a0a0:.1 #93bfc4:.07 #a8b0a0:.08 #c98a5a:.05 | old town houses are much more colourful than the pack |
| tur-bitisik-aile-evi (wall) | as tur-apartman | Istanbul and town houses cream, pink, red | add #b04a44:.06 and #c9898e:.04 (from #f2efe6) | red and raspberry houses seen in 4 of 10 Istanbul photos |
| tur-tas-koy-evi, tur-tas-sira-ev (wall) | #b0a898:.4 #c9b99a:.3 #9a9a94:.2 #d9c9a0:.1 | Aegean rubble pink-grey #9a8588 | #b0a898:.35 #c9b99a:.25 #9a9a94:.15 #a8908a:.15 #d9c9a0:.1 | Aegean stone has a pink cast |
| tur-yazlik-apartman, tur-site-villa | white and cream | white and cream on the coast | no change | photos agree |
| tile roofs (all) | #b5683c:.45 #c98a5a:.25 #9c4a34:.2 ... | red tile on most; new tile pale in sun | no change | roof views are from below and sunlit |
| shops, offices, industrial, farm | as current | 0 close photos | no change | not settled |

## What the photos cannot settle
- Roof colours of apartment blocks (mostly hidden from the street).
- Central and eastern Anatolian towns (Konya, Kayseri, Erzurum): absent or one photo.
- Gecekondu, shops, iş hanı, industrial zones and farm sheds: no usable photo.
- Istanbul's colourful houses are over-represented in the categories; weight them modestly.
