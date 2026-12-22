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

## Contact shadows (ADR 0110; `ground.contact_shadow: {"strength": 0.4}`; 23 December 2026)

The default style with contact shadows switched on, against the before set. Code as in PR #93; the pipeline is otherwise 0.59.0.

| Site | Product | Size | Mean frame time, 8 renders | QA / validator |
|---|---|---|---|---|
| Porirua | `d20cc59a1df6b299` | 115.5 MB (−0.3%) | 662 → 677 ms (+2.2%) | pass / 0 errors, 0 warnings |
| Christchurch (500 m sub-area) | `e5f46d5118c87a87` | 6.40 MB (+1.3%) | 285 → 285 ms (0%) | pass / 0 errors, 0 warnings |
| Kaiapoi | `c343949295f95c83` | 160.4 MB (+0.9%) | 1,290 → 1,302 ms (+1.0%) | pass / 0 errors, 0 warnings |

`contact-shadow/before-after-crops.jpg` shows four of the fixed views at full size, before on the left.

**What the renders show:**
- **At walls:** a soft dark band along the foot of buildings (Kaiapoi, Hills Street: along the house; Christchurch, Gloucester Street: along the tower). The buildings sit on the ground instead of on top of it.
- **Under trees:** the ground under a crown is darker (Christchurch, Colombo Street: the planted bed under the street tree; Porirua, Parumoana Street: under the row of trees).
- **Car parks stay clean.** A first run with things from 1 m up casting shade put a dark blob under every parked car, because the surface model shows the cars and the product does not. The default now ignores anything under 2.5 m. One small dark patch remains at the Porirua car park's far corner, where something taller stands in the surface model.
- **Roads are not shaded.** They are a separate layer above the terrain, so the shade stops at the road edge (Colombo Street). Shading the road layer is a follow-up.
- **The effect is modest** at 1.7 m in open streets, where little ground lies near a wall or under a crown.
