# Photo colour check: Mali (mli-country 0.3.0), second pass for a thin country (26 Dec 2026)

## What was fetched
- **First pass** (`../mli/`): 40 photos from Streets in Bamako, Buildings in Bamako, Streets in
  Mali, Buildings in Mali, Villages in Mali; 12 readings from 11 photos, all cell-grid only.
- **Second pass** (this folder): Wikimedia Commons only. Category names checked in the shared
  `categoryinfo` calls (`../any/api/cats_09.json` to `cats_12.json`); 5 generator calls: Ségou (50
  listed), Mopti (50), Buildings in Djenné (32), Sikasso (47), Bandiagara (40). No first-pass
  category reused; titles and sha1 checked against `../mli/provenance.csv`. 40 thumbnails
  (800 px). Every request returned 200; no refusal, no STOP.
- Mix (40): 12 Djenné (old town houses and streets, 3 of them 1970s slides with a red cast, 1 black
  and white), 13 Mopti (port, markets, pottery, one two-storey building, one house group), 9
  Bandiagara and Dogon country (market street, granaries, cliff villages, flooded fields), 3 Sikasso
  area, 2 Ségou river banks, 1 Lougourougoumbou village (blue cast). Ségou listing was mostly
  people and river; Sikasso mostly rice fields and maps.
- **6 box readings from 6 photos** (`sheets/spec.txt`, `samples.txt`, `accepted.txt`; boxes in
  `sheets/b/`); 13 boxes dropped (shade, a grey colour cast, backlight). Sheets
  `sheets/g0..g36.jpg`. Lightness +-10%.
- **Caution:** Djenné is a listed heritage town re-plastered with grey river clay; its colour is
  not the national banco colour. Many old slides and scans carry casts.
- **Combined: 80 photos, 18 readings from 17 photos** (first pass all cell-grid; second pass boxes).

## By class (measured; [2] = added by the second pass)
- **Banco, Djenné** [2]: sunlit mud facade #d4b88e (1 photo); flat earth roof terrace from above
  #b9ae95 (1 photo); pale grey-beige town view #a6a195 (slide); overcast facade #77756e. By eye
  all Djenné houses are one grey-beige clay colour.
- **Banco elsewhere** [2]: Dogon granaries and Bandiagara shops red-brown to tan by eye (boxes in
  shade). First pass (cells): Bandiagara #9c7557 #ad8462, Bamako pale #dbb79e, grey-tan #c5b19d.
- **Town renders** [2]: Mopti two-storey building ochre #b3794f (low sun); Sikasso salmon-ochre
  wall #f2c89d (hard sun, near clipping). First pass: Bamako salmon #d0a896 #cca591, ochre #a98058.
- **Thatch** [2]: Dogon granary caps grey-brown by eye (boxes rejected).
- **Sheet roofs** [2]: Nioro-Sikasso roadside, bare grey by eye (hazy).

## Looks: current palette, photos, proposal
| look id | current | photos show (both passes) | proposed (hex:weight) | why |
|---|---|---|---|---|
| mli-sudanese-town-house, mli-banco-flat-roof-house, mli-banco-street-row (wall) | #b89468:.35 #a88458:.28 #c8a678:.17 #987650:.07 #9c7658:.08 #d4b8a0:.05 | first pass red-brown to pale, cells; **[2]** Djenné #d4b88e (sun) #a6a195 | #b89468:.30 #a88458:.25 #c8a678:.17 #987650:.07 #9c7658:.08 #d4b8a0:.07 #b4aa98:.06 | **[2]** adds the grey-beige Djenné clay; **single photo** for the sunlit reading; heritage town |
| banco flat-roof looks (concrete_slab fallback, earth roof) | #b09672:.50 #a08662:.30 #c0a682:.20 | **[2]** Djenné roof terrace #b9ae95 | #b09672:.40 #a08662:.25 #c0a682:.20 #b8ad96:.15 | **single photo**, the only roof seen from above in either pass |
| mli-owner-immeuble, mli-flats-over-shops, mli-shop-with-floor, mli-frame-midrise (wall) | #e8d8b0:.26 #dcc8a0:.27 #ebe4d0:.16 #c9b08a:.17 #d0a896:.08 #cdaea4:.03 #a98058:.03 | first pass salmon 3 of 5 Bamako photos; **[2]** Mopti ochre #b3794f, Sikasso salmon-ochre #f2c89d | no change | **[2]** two more towns show salmon and ochre, so the 0.3.0 shares (from the first pass) are supported; one photo each |
| other looks (granary, round hut, sheet roofs, stores) | as current | nothing measurable | no change | not settled |

## What the photos cannot settle
- Bamako rented-room rows and compounds: still not seen close up.
- Banco outside Djenné: second-pass boxes fell in shade; Dogon stone houses have no look in the pack.
- Sheet-roof and thatch colours: by eye only.
- Provenance: `provenance.csv` (40 rows).
