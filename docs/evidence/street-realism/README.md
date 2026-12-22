# Street-level realism: evidence (workstream H, ADR 0109)

Fixed ground-level views, rendered the same way before and after each change.

- **Views:** `viewpoints.json`. Four per site, each standing on a road and looking along it, at two eye heights: 1.7 m looking level, and 20 m looking 15° down.
- **Script:** `scripts/evaluate/street_views.py` (run it under `3dgeo-heavy`).
- **Settings:** the viewer's fixed sun (March equinox, 11:00 local solar time), no HDR, no shadows, 1280 × 800, headless Chromium with SwiftShader.
- **Frame times** in `report.json` are from software rendering. Compare them only between runs on the same machine.

## Before (0.56.0, default style, 23 December 2026)

| Site | AOI | Product | Size | Median frame time, 8 renders |
|---|---|---|---|---|
| Porirua | `aois/porirua.geojson` | `c44ed4736bdc0bf6` | 115.9 MB | 467–1,117 ms |
| Christchurch (500 m sub-area) | `aois/christchurch-square.geojson` | `f0e07bf33b66d797` | 6.3 MB | 217–367 ms |
| Kaiapoi | `aoi.geojson` | `6533ca03fe0c6691` | 158.9 MB | 1,133–1,466 ms |

All three builds passed QA. Sheets: `before/porirua-sheet.jpg`, `before/christchurch-sheet.jpg`, `before/kaiapoi-sheet.jpg` (left 1.7 m, right 20 m). The 24 full-size renders are kept on the development workstation, in `$THREEDGEO_DATA_DIR/street-views/before/`.

**What the renders show:**
- **Ground:** flat, soft colour with no grain. Asphalt, footpath, verge and bare ground differ only in tint. At 1.7 m the nearest 10 m of road is a plain grey ramp. Road markings and car-park bays are the only crisp detail.
- **Blotches:** open ground shows soft blotches a few metres wide from 20 m (Porirua, Kahika Grove: dark patches on the reserve; Christchurch, Cathedral Square and Gloucester Street: mottled bare sites).
- **No contact shadow:** buildings, fences and tree trunks meet the ground along a clean line, and look placed on it.
- **No kerb:** roads, footpaths and verges are one surface. Only colour separates them.
- **Empty streets:** no lamp posts, signs, shelters or benches in any view.
- **Water:** the Porirua stream and the Kaiapoi and Avon rivers have a faint ripple pattern and no reflection.
- **Trees close up:** in Porirua's Huanui Street view the 1.7 m camera stands under a crown, and the crown's flat underside fills the top of the frame. The view stays, as a test of ground under trees.
- **Christchurch:** the 500 m sub-area ends within sight, so the far distance is the globe's base imagery.
