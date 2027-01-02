# ADR 0122: Traffic signals, with the model chosen by country (H3)

- **Status:** accepted (the owner on hub #41, 26 December 2026, answering P2-42: "all look good and are approved").
- **Date:** 2026-12-26
- **Related:** ADR 0121 (signs, whose placement rule this reuses), ADR 0119 (crossings), ADR 0112 (street furniture), ADR 0120 (opt-in budget)

## Context

The owner approved the signs and asked for signals next (hub #41, 25 December 2026, 21:12 UTC): "signals for the USA and France are quite distinctive. Being generic initially is ok, but having flexibility for alternate signal styles is important."

ADR 0121 left signals out because it assumed a mapped signal sits at the middle of its junction. The data says otherwise. Of 1,935 mapped signal points in the areas cached on the workstation (New Zealand, and the overseas test areas):

- **82% carry a direction** (`traffic_signals:direction`, `forward` or `backward` along the mapped line). These points are on one approach, at its stop line, exactly as give-way and stop points are.
- **1% say `both`.**
- **17% carry no direction.** These are the junction itself, or a signal crossing in the middle of a street.

## Decision

### Placement: `furniture.signals`

```json
"furniture": {
  "signals": {"setback_m": 0.5}
}
```

A signal is one pole beside the road, `setback_m` beyond its modelled edge, on the side drivers keep to (the region's `traffic_side`), facing the drivers it is for.

- **A point with a direction:** one pole there, for the drivers the tag names. `both` gives one pole for each way.
- **A point with no direction, where street parts end** (a junction): one pole on every street part that ends within 3 m of the point, for the drivers arriving. It stands `stop_back_m` (default 2 m) before the edge of the widest other street.
- **A point with no direction, in the middle of a street** (a signal crossing): one pole for each way.
- **Left out:** a point more than 2 m from every public at-grade street, and a pole whose place is outside the AOI. Footways, cycleways and service roads are not streets here, so they get no pole.

### The model follows the country

- **`furniture/library/signals.json`** names the model: a `default` and a `by_country` map keyed by ISO 3166-1 alpha-2 code.
- **The country is the region's** (`config/regions/*.yml`, `country`), not a style key. Styles are opt-in and are not tied to a region, so a style could not know it (the same reasoning as the sign side in ADR 0121; agreed with the Phase 2 agent).
- **A style may override it** with `furniture.signals.model`, a library model name. An unknown name fails the build.
- **Adding a country** is one model in `furniture/models.py` and one line in `signals.json`.
- **A shape that depends on the side of the road** has a mirror image, named under `keep_left` in the same file. Where the region keeps left, the mirror image is used, so the US mast arm reaches over the road in either kind of region.

### Models (furniture library 0.4.0)

| Model | For | What it is | Triangles |
|---|---|---|---|
| `traffic_signal` | default | a 3.4 m dark post with one three-lens head | 52 |
| `traffic_signal_us` | US | a 6 m pole with a 7 m mast arm over the road and two yellow heads | 94 |
| `traffic_signal_us_left` | the US model where traffic keeps left | the same, mirrored | 94 |
| `traffic_signal_fr` | FR | a 3.4 m post, the main head on a black backboard with a white edge, and a small repeater head at eye height | 106 |

All are generated, untextured, and carry the library's licence (CC BY 4.0). The lenses are unlit colours: no signal shows a phase. The 42 earlier models are byte-identical.

### Off by default

- No shipped style sets `furniture.signals`. A test checks it.
- With the key set, the furniture fingerprint gains the rule's version and the resolved model, so a change to the country map rebuilds.
- Plan §5.4 is unchanged: signals are furniture features like the others.

## Results (2026-12-26)

Three sites built without and with `"signals": {"setback_m": 0.5}`, on the style with every other H option on (signs and bicycle stands included). All six builds passed QA and the validator (0 errors, 0 warnings).

| Site | Mapped points → poles | Furniture layer | Product | Mean frame time, 8 renders |
|---|---|---|---|---|
| Porirua | 6 → 6 | 4.148 → 4.158 MB (+0.2%) | 126.29 → 126.32 MB (+0.03%) | 810 → 785 ms |
| Christchurch (500 m) | 11 → 18 | 0.384 → 0.415 MB (+8.0%) | 7.336 → 7.383 MB (+0.6%) | 329 → 344 ms |
| Kaiapoi | 10 → 17 | 2.470 → 2.496 MB (+1.1%) | 169.26 → 169.30 MB (+0.02%) | 1,408 → 1,498 ms |

- **Size:** 32 to 46 KB a product. Most of it is the model's JSON in each tile that has a signal, not geometry.
- **Frame time:** software rendering; the three sites moved −3%, +5% and +6%, which is the size of the run-to-run spread seen in earlier sets (the same baseline style measured 754, 319 and 1,402 ms the day before). A few dozen poles of 52 triangles cannot be measured this way.
- **Seen** (`docs/evidence/street-realism/signals/pairs.jpg`): each pole stands at the kerb on the left of its approach and faces the driver, with the red lens on top. At a junction mapped as one point, every arm has its pole. Signals for other approaches show their dark backs.
- **Other models** (`signals/models.jpg`): central Christchurch rebuilt with `"model": "traffic_signal_fr"` and with `"model": "traffic_signal_us"`. The French backboard and repeater head read clearly from 21 m. The US mast arm reaches over the lane with two yellow heads; New Zealand keeps left, so the build used the mirror image.
- **Running total (ADR 0120):** with every workstream H option but roof relief, size +9.1% (Porirua), +16.3% (Christchurch 500 m) and +6.5% (Kaiapoi) against the 25% budget.

## Limits

- **One-way streets are not known.** The pipeline does not carry the map's one-way tag, so at a junction mapped as one point, a one-way street leading away still gets a pole. Tagged points (82%) are not affected.
- **One pole per approach.** Real junctions often have a second head on the far side or on a median. Pedestrian signals and push buttons are not drawn.
- **One head height and one housing colour per country.** The United States alone has several regional kinds (mast arm, span wire, horizontal heads). The map can take more models when wanted.
- **Width is the road's modelled width,** as for the signs.

## Alternatives considered

- **The model as a style key only:** rejected for the reason above; it would also need every style to be copied per country.
- **A country field in the style:** the style profiles do carry a `country`, but a build may use any style in any region, so the region is the reliable source.
- **Poles at every arm of every signalled junction, ignoring the direction tags:** would double up where each approach is already mapped.

**Note, 29 December 2026:** the rule that keeps signals out of the wrong place (PR #307) is recorded in ADR 0112, amendment of 29 December 2026.
