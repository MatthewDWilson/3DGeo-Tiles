# Assessment: fences and car parks from imagery, without draping it (dev issue 31)

The human asked, on dev issue 31 (2026-12-12), whether details lost by not draping the aerial photo, such as property fences and car parks, could be identified and mapped instead. This is a quick assessment. Nothing here is built yet.

## Evidence gathered

**OSM coverage (Overpass, 2026-12-12):**
- Auckland central (48 km²) has 1,159 parking areas (`amenity=parking`) and 1,574 barrier ways: 893 fences, 50 hedges, and walls.
- That is far fewer fences than properties: most property fences are not mapped.
- The Kaiapoi and Christchurch counts were not available: the Overpass servers were over capacity. **[verify]**

**Overture land use:** our extract has no parking class (the land classes in the three AOIs include parks but not parking).

**LiDAR (Kaiapoi, nz20_cant2):**
- About 4.7 points/m². In a 160 m × 160 m residential block, 7,809 points stand 0.6–2.2 m above the DEM and are not ground or building: 81% low vegetation, 14% medium vegetation, 5% unclassified.
- Rasterised at 0.25 m (`docs/evidence/m10/assessments/kaiapoi-lidar-0.6-2.2m-vs-ortho.jpg`, ortho left, points right), they trace several property boundaries, mostly hedges and solid fences. The lines are patchy: a 20–50 mm paling fence is hit only now and then at this density.
- Christchurch (2020–21) and Auckland (2024) have their own densities. **[verify]**

**Ortho:** at 0.04 m (Kaiapoi 2025) and 0.075 m (Christchurch, Auckland), fences show as thin lines with shadows, and car parks as grey surfaces with white bay lines and parked cars.

## Car parks: feasible, recommended first

- **Where:** OSM `amenity=parking` polygons where they exist (ODbL, as for roads). Elsewhere, the ground-texture evidence we already compute (ADR 0033) is extended with an "asphalt" class: flat (nDSM < 0.3 m), grey and low saturation, not a road or building, and larger than about 300 m².
- **What we draw:**
  - a paved ground material in the procedural terrain texture (no format change, §6.4 step 5);
  - bay lines from the markings module (ADR 0032), 2.5 m × 5.0 m bays along the long axis. They are drawn only where the ortho shows bay lines (thin bright lines, about 0.1 m, measurable at these resolutions), so empty yards are not striped.
- **Checks:** a hand-checked sample of 50 car parks per AOI: share correctly found, and false positives.
- **Effort:** about 2–3 days. No output-contract change: markings already exist on the transport layer, and the paving is part of the terrain texture.

## Fences: possible, with measured precision

- **Candidates:**
  - LINZ NZ Primary Parcels (CC BY 4.0, via the LINZ Data Service API; it needs a LINZ key in `.env`, which I would only test is set);
  - OSM fences, walls and hedges where mapped.
- **Evidence along each boundary segment** (about 2 m pieces):
  - LiDAR points 0.6–2.2 m above ground within 0.3 m;
  - shadow or edge strength in the ortho along the line;
  - not inside a building, road or tree crown.
  - A segment is kept when the evidence holds over most of its length. Its height is the LiDAR P90, defaulting to 1.8 m.
- **Type:** a hedge where the points are vegetation and the ortho is green; otherwise a fence (a timber paling texture; colours from the style).
- **What we draw:** thin vertical quads, 2–4 triangles per segment. Christchurch has tens of thousands of segments, roughly the size of the road markings.
  - They need a new feature type or layer. That changes the output contract (§5.4–5.6) and needs your approval.
- **Checks:** precision and recall against 200 hand-labelled boundaries in Kaiapoi. I would propose shipping only with precision ≥ 80% and recall ≥ 50%; front fences are often low or absent.
- **Effort:** about 4–6 days, including the labelled sample.

## Not recommended now

**Machine-learning segmentation of the imagery.** It is the most general approach (it would also find driveways, patios, pools and solar panels). But it needs a GPU or long CPU runs, a model whose licence allows our AGPL use, and a training or validation set. It could be revisited after the rule-based versions show where they fail.

## Recommendation

1. Car parks first (2–3 days, no contract change).
2. Then fences, behind a measured precision gate, with your approval of the new feature type.
3. Driveways and patios can follow cheaply once the "asphalt" evidence class exists.
