# ADR 0114: Workstream I, regional building styles

- **Status:** accepted. The owner approved the workstream and a fourth agent (`styles`) on hub #41 (2026-12-23); recorded as P2-35 on #23.
- **Date:** 2026-12-23
- **Related:** ADR 0022 (building and roof textures), ADR 0029 (facades by class), ADR 0034 (building variety), ADR 0070 (Sonoran facades), ADR 0072 (context rules), ADR 0075 (archetypes), ADR 0079 (no default region; styles are opt-in), ADR 0109 (workstream H, which renders facades), ADR 0111 (tree library folder); the M12 agent's building scan of 20 December 2026 ([3D building reference](../reference/3d-buildings.md))

## Context

Products are styled by region, but few regions have a real building style.

- **What exists:** eight style files. Their measured part is the roof fallback palette, which colours only the 0–2% of roofs the orthophoto could not show. Facade palettes are the default's with small changes; only `sonoran` has a hand-set residential palette (ADR 0070). Every regional style lists `building.facade_palette` under `evidence.not_observed`.
- **What a building's look is made of today:** five facade groups (residential, commercial, industrial, stadium, other), four generated wall patterns (`punched`, `glazed`, `cladding`, `stands`), four generated roof patterns (`corrugated`, `tile`, `membrane`, `gravel`) and palettes. A Christchurch villa, a Zurich apartment block and a Tucson ranch house differ only in colour weights.
- **Sites without LiDAR** (the Amazon sites so far) have no measured roofs at all: heights and roof forms come from defaults.
- **Landmarks:** the building scan found 396 landmark models, and noted that a licence on a mesh does not clear an architect's rights. The owner wants a written policy before any landmark replacement stage is built.

Buildings are reconstructed from data, so a "style" here is the look applied to them: roof and wall materials and colours, window and door patterns, proportions, and, where there is no LiDAR, typical heights and roof forms and template buildings.

## Decision

1. **A new workstream I, "regional building styles",** run by a fourth agent, `styles`, in parallel with Phase 2, M12 and workstream H. CLAUDE.md, "Agents in parallel", has the rules.
2. **Part 1, a country survey** in `docs/reference/building-styles/`:
   - one page per country (`<ISO3>.md`), with sub-national regions where the look differs;
   - per region and building class (detached house, terrace, apartment, shop, office, industrial, farm): roof forms and their shares, roof and wall materials and colours, windows, balconies, eaves, storeys, footprints and era;
   - machine-readable tables (`regions.csv`, `classes.csv`, `sources.csv`) and a method note;
   - **pilots first:** NZL, AUS, USA, CAN, CHE, LUX, DEU, GBR, ESP and BRA; then country by country.
3. **Evidence, in order of weight:** our own built sites (roof-form and colour statistics from the products), official statistics, literature, photographs, judgement. Every row records which. Photographs are **reference only**: the survey records each URL and licence and copies none into the repository.
4. **Part 2, style packs,** per region and class: facade and roof materials, colour palettes, proportions, and template buildings for sites without LiDAR.
   - **Licences:** shipped assets are CC0 or CC BY 4.0 only, or generated. Our own packs are CC BY 4.0. Every credit is recorded in `docs/licences.md`.
   - **Format:** agreed with the Phase 2 agent (who owns the style schema) and `procgen` (who renders facades) before anything is built, and recorded in its own ADR.
   - **Off by default:** a pack changes a product only when a style names it (ADR 0079). The owner looks at the gallery before any merge that changes products.
   - **A building gallery** for review, like the tree gallery: every class per region on a grid, with a region switch and a 1.8 m figure.
5. **Part 3, a landmark policy,** `docs/reference/landmark-policy.md`: freedom of panorama by country, the copyright term for architecture, other rights, a provenance check for each model, and a recommended rule. No landmark replacement stage is built before the owner has accepted it.
6. **First deliverable:** the method, the ten pilot surveys, the landmark policy, and one full New Zealand style pack shown in the gallery.
7. **What I does not touch:** facade rendering code (`procgen`); vegetation (the Phase 2 and M12 agents); the core of the style schema (the Phase 2 agent: changes are proposed on the hub); the EDDIE plugin (the M12 agent).
8. **Output contract:** the survey and the policy are documentation. If a style pack needs a change to plan §5.4–5.6, it goes to the owner as a P2 item before any merge.

## Consequences

- Four agents share the workstation. The heavy-job lock, the port list and the rule on shared files apply to all four. Gallery renders are heavy jobs.
- The survey is desk research by software agents. Its shares are estimates until a person checks them, and it says so on every page.
- Facade rendering stays with workstream H: `procgen` holds its facade texture assets until the pack format is agreed, then renders the packs.
- Until a pack merges and a style names it, products are unchanged.
