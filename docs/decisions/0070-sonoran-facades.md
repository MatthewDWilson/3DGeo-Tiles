# ADR 0070: Sonoran facades: stucco, adobe and brick, set by hand

- **Status:** accepted (Phase 2 step 4, workstream C: desert facades). The style profile is provisional.

## Context
- **The default's facades:** `styles/sonoran.json` (ADR 0068) kept the default's facade palette. That palette is New Zealand weatherboard: white, dark greys and greens. The 0.7.0 screenshots of Menlo Park and Barrio Viejo show grey-blue and dark houses among desert yards.
- **Facades are not visible from above,** so `style-calibrate` cannot measure them from NAIP.
- **OSM is too sparse to measure from.** Of 4,442 Overture buildings in central Tucson, 30 have a `facade_material` (14 brick, 14 plaster, 1 metal, 1 stone) and 12 a `facade_color`. In the Catalina Foothills, none do. Neither is enough to fit a palette.
- **Precedent:** the Swiss profile set its plaster colours by hand and recorded them under `evidence.not_observed` (ADR 0040).

## Decisions
1. **Residential facade palette, set by hand:** 14 colours.
   - **Cream, sand, tan and off-white stucco:** 52%.
   - **Terracotta and adobe:** 21%.
   - **Dusty pink, grey-tan and mud adobe:** 17%.
   - **Burnt brick:** 4%.
   - **Painted adobe:** 6%, in salmon, blue and yellow, as on the row houses of Barrio Viejo.
   - **Commercial and other:** the same family with more greys.
   - **Industrial and stadium:** unchanged.
2. **Windows:** residential windows are fewer and smaller. The base window width is 0.45 of a bay (default 0.57), and the variants run from 0.30 to 0.55.
3. **Pitched roofs:** tile 0.6, corrugated 0.4 (default 0.35 / 0.65). Flat roofs are unchanged, and roof colours stay as measured (ADR 0068).
4. **Recorded as not measured:** both choices are listed under `evidence.not_observed`, with the OSM counts.
5. **Scope:** the profile's scope is now `["US", "US-AZ"]`. The scope check compares the region's bare country code (`US`). With `["US-AZ"]`, every US build logged "style scope excludes the AOI".
   - A test checks that each regional profile lists a two-letter country code.

## Results
Builds with `--style styles/sonoran.json` (19 December 2026). Both pass QA, with 0 validator errors and 0 warnings, and the viewer screenshots pass. The scope warning is gone.

| | Tucson | Catalina Foothills |
|---|---|---|
| Product | `c0d82c75b9a50916` | `f84479535727165d` |
| Facade groups | residential 2,221; other 1,618; commercial 133; industrial 4 | residential 1,602; other 324; commercial 37; stadium 3 |

- **Menlo Park** (`docs/evidence/sonoran-facades/`): tan, sand and terracotta walls with a few brick walls, among block walls and desert yards.
- **Barrio Viejo:** paler. Many of its buildings are `other`: 991 Tucson buildings have no class, plus 394 sheds and 66 carports, median 116 m². Their cream-and-sand palette reads grey-white under the viewer's lighting.
- **Catalina Foothills:** warm walls on the hillside houses.

## Consequences
- **A first guess, for review:** the palette should be judged at the US checkpoint. Street-level imagery would be the way to measure it, but none of the sources in plan §3 provides it.
- **A per-context palette** (for example adobe in Barrio Viejo, stucco in the foothills) would need a style that varies by context label. No style does that yet.

## Review (#40, 18 December 2026)
- **Facades:** "good enough for now" (MatthewDWilson). Barrio Viejo stays as it is.
- **Style selection:** opt-in. "As a general rule style should be opt-in and user configurable." A build without `--style` uses the default profile, and no region selects a style on its own.
  - **Later:** a location-based style catalogue will supply the default when no style is given. A country spanning several climate zones, such as the US, will need several styles. It is recorded in `docs/STATUS.md` as future work, not started.
