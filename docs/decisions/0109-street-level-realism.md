# ADR 0109: Workstream H, street-level realism

- **Status:** accepted. The owner approved the workstream and a third agent (`procgen`) on hub #41 (2026-12-23); recorded as P2-29 on #23.
- **Date:** 2026-12-23
- **Related:** ADR 0033 (generated ground texture), ADR 0021 (base-colour textures on lit layers), ADR 0082 (instanced detail trees), ADR 0101 (vegetation detail distance), ADR 0056 (CI is the merge gate); the M12 agent's assessment of 21 December 2026 (hub #32 part 4), summarised in `docs/PHASE2-PLAN.md` section H

## Context

The products read well from the air and from a few hundred metres. From a person's eye height (1.7 m) up to about 50 m they do not:

- **Ground:** the terrain texture is 12.5 cm per pixel at the finest level, generated from blurred colour evidence and noise (ADR 0033). Within 20 m it is blurry, and its finest noise octaves (0.12–0.15 m) are at or below one texel, so they alias into speckle.
- **Materials:** the glTF writer supports base-colour textures only. No surface has a normal map or an occlusion texture, so every surface looks flat under the sun.
- **Contact:** buildings and trees have no contact shadow, so they look pasted onto the ground.
- **Streets:** there are no lamp posts, shelters, benches, bollards or signs, and no kerb: the road is a drape 4 cm above the terrain.
- **Water:** flat vertex colour.

LiDAR, imagery and OpenStreetMap do not give this detail. It has to be generated, or come from open assets.

## Decision

1. **A new workstream H, "street-level realism",** run by a third agent, `procgen`, in parallel with Phase 2 and M12. CLAUDE.md, "Agents in parallel", has the rules.
2. **What H owns:**
   - the ground materials (`terrain/ground.py`, `terrain/texture.py`): detail textures and a baked ambient-occlusion term;
   - the glTF writer's material additions: normal and occlusion textures, and a second UV set or `KHR_texture_transform`;
   - a new `furniture/` stage: lamps, shelters, benches, bollards and signs;
   - kerbs and footpaths;
   - the look of the water surface;
   - facade detail, last.
3. **What H does not touch:** vegetation, seasons, regions and profiles, and the Amazon work (the Phase 2 agent); the EDDIE plugin and the catalogue (the M12 agent). `furniture/` reuses the tree-instancing code without changing it. Any change to shared instancing code or to the core of the glTF writer is agreed with the Phase 2 agent first.
4. **Milestones:**
   - **H1, the ground:** in this order, one PR each:
     1. this ADR, the plan entry and the evidence harness (docs and tests only);
     2. the glTF writer: normal and occlusion textures and a second UV set, with tests and no visual change;
     3. ground detail textures by material class (tiling, 1–2 m), and removal of the noise octaves below one texel;
     4. normal maps, generated first;
     5. ambient occlusion baked into the ground texture: contact shadows at walls, kerbs and under trees.
   - **H2:** street furniture and kerbs.
   - **H3:** water and facades.
5. **H1 exit criteria:**
   - before and after screenshots from the fixed viewpoints (below);
   - validator 0 errors, and the viewer suite green;
   - product size at most 5% larger (replaced by the opt-in budget of ADR 0120: 25% with every option on);
   - frame rate within 10% at the fixed views (replaced likewise);
   - every asset CC0 or generated, and recorded in `docs/licences.md`;
   - a style switch that turns the new look off.
6. **Output contract:** no change to plan §5.4–5.6 is expected. PR 2 will show whether the new material fields fit §5.4 as written. If they do not, the amendment goes to the owner as a P2 item before any merge, as ADR 0021 did.
7. **Assets:** CC0 only (Ambient CG, Poly Haven) or generated. Quixel Megascans is not redistributable and is not used.

## The evidence harness

`scripts/evaluate/street_views.py` renders the same ground-level views before and after each change.

- **Views:** `docs/evidence/street-realism/viewpoints.json` fixes, per site, each view's longitude, latitude, ground height (ellipsoidal) and heading. Every view is rendered at two eye heights: **1.7 m** looking level, and **20 m** looking 15° down.
- **Sites:** Porirua (`aois/porirua.geojson`), Christchurch and Kaiapoi (`aoi.geojson`).
  - **Christchurch uses a sub-area,** `aois/christchurch-square.geojson`: about 500 m × 500 m around Cathedral Square, built with the Christchurch profile. The whole central AOI needs about 177 GB of work files, and `procgen` has a 50 GB data cap. The views need only a few streets, and H1 rebuilds them many times.
- **Sun and time:** the viewer's fixed sun (March equinox, 11:00 local solar time), no HDR, 1280 × 800, headless Chromium with SwiftShader, as in the viewer tests and `scripts/evaluate/render_compare.py`.
- **Outputs:** one JPEG per view and eye height, one contact sheet per site, and `report.json` with the product fingerprint, version, size, tile counts and frame time for each view.
- **Frame time:** measured in software rendering (SwiftShader), so it is a relative measure only: it compares before with after on the same machine. Frame rates on a GPU are measured separately at the H1 exit.
- **Ground heights are fixed in the file,** not sampled at render time, so the camera does not move when kerbs or footpaths change the surface. `--sample-ground` prints them for a new view.

The "before" set, from products built at 0.56.0, is in `docs/evidence/street-realism/before/`.

## Consequences

- Three agents share the workstation. The heavy-job lock, the port list and the rule on shared files apply to all three.
- Until H1 merges its texture work, default products are unchanged.
- The Christchurch evidence does not cover the whole central AOI. The H1 exit also runs the validator and the viewer suite on one whole-site build.
