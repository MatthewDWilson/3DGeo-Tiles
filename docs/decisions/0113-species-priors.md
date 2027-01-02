# ADR 0113: Species priors from open city tree inventories

- **Status:** accepted
- **Date:** 2026-12-23
- **Context:** the owner's backlog (hub #41, "Plan OK", 23 December 2026), item "species
  priors into the pipeline". The M12 agent compiled open per-city genus and species shares
  (`docs/reference/species-priors/`, hub #22). Until now, a site without its own tree data
  got species only from a style's `species_weights` or from GUTI (CC BY-NC, ADR 0105).
  The tree library now has genus and species models (library 1.6.0 on, hub #47), which a
  species mix can reach.

## Decision

1. **A command writes priors as species areas.**
   `3dgeo-tiles species-priors --aoi A --out F [--layer inventory|gbif] [--city C] [--max-km 50]`
   writes a species-area file (ADR 0104) covering the AOI with the nearest city's weights.
   It prints the `vegetation.species_areas` block, with `licence` and `attribution` filled
   in. The build reads the file through the existing input, so this adds no new stage, no
   new config key and no output-contract change. It is opt-in, like every species input,
   and never a regional default (the owner's rule on styles).
2. **Layers stay apart, and each file comes from one layer.**
   - **`inventory` (default):** open city inventories. Every included source has an
     attribution-only licence (CC BY, OGL, Etalab, DL-DE, CC0, PDDL), so the licence gate
     passes it without a prompt. The file's `attribution` names each source with its
     publisher, licence and URL, and it reaches the product's ATTRIBUTION.md as for any
     species-area source.
   - **Biased samples are left out:** notable-tree and arboretum sources (Boroondara,
     Honolulu, Waite Arboretum).
   - **`gbif`:** CC0 and CC BY 4.0 occurrences within 5 km of a city centre, credited to
     the GBIF derived dataset (doi:10.15468/dd.m3dvkv). These are biodiversity records,
     not street trees, so use the layer only where no inventory is near.
   - **Not offered:**
     - the OSM layer (ODbL). A separate database must not be merged into these files. It
       can be added as its own layer later, behind the licence gate.
     - TreeGOER, which gives the genera a climate allows, not shares.
3. **Weights come from tree counts.**
   - A species the taxa table resolves keeps its own count.
   - Its genus gets the remainder of the genus's trees: those identified to genus only,
     and species the table does not know.
   - Genera the table cannot resolve are left out, and the command reports their share.
   - Weights under 0.1% are dropped, and the rest renormalised.
   - The stage then draws each tree's taxon by these weights. A taxon with a genus or
     species model (or a size group) is drawn with it.
4. **The nearest city within 50 km.** Farther cities are refused unless named with
   `--city`, because a city 300 km away is not this site's planting.

## Results (the shipped tables, 23 December 2026)
- **Christchurch central (inventory, 0.6 km):** 149 taxa, 0% of trees in unknown
  genera. Top: *Prunus* 6%, *Quercus robur* 4%, *Fraxinus ornus* 4%, *Quercus palustris*
  4%, *Plagianthus regius* 3%, *Betula pendula* 3%.
- **Porirua:** no inventory within 50 km (Christchurch is 323 km away). GBIF (1.7 km): 75
  taxa, mostly native shrubs (*Coprosma*, *Melicytus*, *Pittosporum*).
- **Kaiapoi:** GBIF (0.5 km): willows lead (*Salix fragilis* 15%), then *Cordyline
  australis* and *Pinus radiata*.
- **Tapajós:** no inventory city within 50 km.

## Alternatives
- **A build-time option (`vegetation.species_priors: nearest_city`) that writes the areas
  itself:** more convenient, but it adds a config key and a fingerprint input, and it hides
  which city and licence were used. The command makes the choice visible and reviewable.
  An option can wrap it later.
- **Merging the layers:** rejected, because their licences and meanings differ.

## Consequences
- **Use:** a build in or near any of 74 inventory cities (Europe, North America,
  Australia, Christchurch) can draw its trees with that city's mix. GBIF covers 425 places
  more weakly.
- **Maintenance:** the tables live in `docs/reference/species-priors/` and are refreshed
  by the M12 agent. A refresh changes the written file, and so the fingerprint of builds
  that use it.
