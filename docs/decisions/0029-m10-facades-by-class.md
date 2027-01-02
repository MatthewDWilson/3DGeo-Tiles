# ADR 0029: Facade textures by building class

- **Status:** accepted. The human asked for it on dev PR 20 ("The per-class facade would be a good addition - please implement").
- **Date:** 2026-12-11
- **Context:** ADR 0022 gave every building the same procedural facade: punched windows on a 3 m bay and a 3 m storey. Shops, offices and sheds all looked like houses.

## Decisions

1. **Three patterns** (`textures.facade(..., pattern=...)`):
   - **punched:** the ADR 0022 texture, byte for byte. It is used for houses and as the fallback.
   - **glazed** (commercial): a continuous band of glazing, `window` of the storey high, between spandrels, with mullions at the bay edges and mid-bay and a transom line. The glass is cool and dark.
   - **cladding** (industrial): ribbed sheet metal with a strip of high windows.
2. **Chosen by facade group.** The group is the one the facade colour already uses (§5.10): Overture `subtype` or `class` mapped to residential, commercial, industrial or other. It is in the companion's `style_choices`.
3. **Style key:** `building.facade_texture.by_group` maps a group to its own texture keys (`pattern`, `bay_m`, `storey_m`, `window`, `contrast`, `seed`), replacing the base keys it names. Groups not listed use the base texture. `default@1.4.0` sets commercial to glazed (3.6 m bay and storey) and industrial to cladding (6 m).
4. **One material per group used in a tile** (`buildings-walls-commercial`, `buildings-walls-industrial`, next to `buildings-walls`). Each is a primitive with its own texture in the same GLB and feature table. Tiles without such buildings are unchanged.
5. **Unchanged:** feature IDs, the companion columns, COLOR_0 as the fallback and `synthetic_appearance = 1` for walls.

## Evidence (Kaiapoi POC)

| | Before (`by_group` removed) | After (`default@1.4.0`) |
|---|---|---|
| Buildings by group | – | other 4,639, residential 6, commercial 2, industrial 0 |
| Buildings GLBs | 74.85 MB (max 4.88 MB) | 74.87 MB (max 4.88 MB) |
| Validator / QA | 0 errors / pass | 0 errors / pass |

**Screenshot:** `docs/evidence/m10/facades/before-after.jpg`, inspected. The commercial building on the riverbank, which had the house pattern before, now shows horizontal bands of dark glazing with mullions. Its neighbours, with no class, keep the punched pattern.

## Limitations

- **Overture classifies few buildings.** In Kaiapoi only 8 of 4,647 have a class that maps to a group, so the change is almost invisible there. Christchurch central (dev PR 27) will be the first real test, including industrial cladding. Classifying unclassed buildings, for example from LINZ or district-plan zoning, is a separate step and is not done here.
- The patterns are generic. They do not show the real facade of a building.
