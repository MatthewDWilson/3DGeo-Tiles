# ADR 0120: A budget for opt-in detail: 25% with every option on

- **Status:** accepted (the owner's decision, hub #41, 23 December 2026, 18:45 UTC).
- **Date:** 2026-12-25
- **Related:** plan §5.8 (budgets), ADR 0109 (workstream H: "product size at most 5% larger", "frame rate within 10%"), ADR 0112 (kerbs and furniture), P2-37 on #23 (raised footpaths, the first overrun)

## Context

ADR 0109 gave street-level realism one allowance for the whole of milestone H1: a product at most 5% larger, and a frame rate within 10%, at the fixed views. Each later option was then measured against that same 5%.

The options are all opt-in (a style key that no shipped style sets), so a default product is unaffected. But a style that turns on several of them passes 5% quickly: raised footpaths alone take the Christchurch 500 m area over it (P2-37), and detailed vegetation is still to come.

The owner (hub #41, 23 December 2026):

> We are getting some budget overruns, and that is without the detailed vegetation. I propose that we increase the budget for opt-in tile generation. The details matter. This would be a broad rule change, while still being as efficient as possible.

and, after the agents' recommendations:

> I would go with 25% increase when using all options - allowing space for the vegetation.

## Decision

1. **Default products are unchanged.** A build without `--style`, or with a style that sets no option, keeps the budgets of plan §5.8 and must not grow because an option exists. Each option PR shows this (equal stage fingerprints, or byte-identical tiles).
2. **The opt-in budget is 25%, for all options together.** A product built with every opt-in option on, detailed vegetation included, may be up to 25% larger than the same product built with none of them.
   - **The baseline** is the same style with its option keys removed and the option build flags off. It is not the default style.
   - **What counts as an option:** a style key or a build flag that adds detail to the tiles. For vegetation that is the seasonal layer (flower cards, fruit, autumn colour) and any later key or flag. New species models in the tree library do not count: they are content, held to the per-model triangle budgets and the limits of plan §5.8.
3. **Frame time has the same 25%.** The mean frame time over the fixed views may be up to 25% longer. The owner's sentence names one figure; applying it to frame time as well as size is the agents' reading, recorded here so that it can be corrected.
4. **Every option PR reports two things:**
   - its own cost, in product size and frame time, against the same build without it;
   - the running total of all options merged so far, against the 25%.
5. **An option still has to earn its cost.** A PR shows what a viewer sees (paired renders from fixed views). An option that costs bytes and shows nothing is not adopted (ADR 0118 is the example).
6. **Where it is measured:** Porirua, Kaiapoi, and the Christchurch 500 m area. The small Christchurch area is the strictest of the three, because a fixed cost (a texture, a model) is a larger share of a small product. Vegetation options are measured on the Christchurch 500 m area and on Mamirauá. A workstream measuring elsewhere states its sites.
7. **The absolute limits of plan §5.8 stay.** Product size at most 1.5 GB for the full AOI and the single-GLB limits apply with options on. The 25% is relative; it does not lift them.
8. **Being efficient still matters.** The allowance is a ceiling, not a target. A cheaper way to the same picture is preferred, and the per-option report keeps each cost visible.

## What this replaces

- ADR 0109, H1 exit criteria: "product size at most 5% larger" and "frame rate within 10%" now read "within the opt-in budget of ADR 0120".
- `docs/PHASE2-PLAN.md`, section H, the same two lines.
- Plan §5.8 gains one bullet that points here.

## Consequences

- **P2-37 (raised footpaths):** its cost is inside the budget. The merge still waits for the owner's answer, because the PR changes products.
- **A combined measurement is owed:** one build per site with every workstream H option on, to state how much of the 25% street-level detail uses and how much is left for vegetation. It is reported on hub #41 and in `docs/STATUS.md` when done.
- **Shared headroom:** vegetation (Phase 2 and M12) and building styles (workstream I) draw on the same 25% when their options are on in the same product. Whoever adds an option reports the total.

## Measured (2026-12-25, 0.132.0): the workstream H options together

One build per site with every workstream H option on (contact shadows, ground and road detail, kerbs, raised footpaths, street furniture, parked cars, water waves, mapped crossings), against the same style with those keys removed. All six builds pass the validator with 0 errors and 0 warnings. Frame times are from software rendering, the mean of eight fixed views.

| Site | Product, MB | Size | Mean frame, ms | Frame time |
|---|---|---|---|---|
| Porirua | 115.8 → 125.9 | +8.7% | 679 → 754 | +11.1% |
| Christchurch, 500 m | 6.35 → 7.25 | +14.2% | 294 → 319 | +8.5% |
| Kaiapoi | 158.9 → 168.8 | +6.2% | 1,298 → 1,402 | +8.0% |

- **With roof relief as well** (ADR 0118 as amended; measured separately and added): size +10.0%, +17.9% and +7.8% at the default setting, and +12.7%, +21.9% and +9.9% at the strong setting. Frame time unchanged.
- **Left for vegetation options:** at least 11 points of size without roof relief, 3 points with strong roof relief at Christchurch, and about 14 points of frame time.


## Update, 31 December 2026: 40% as the target (owner)

The owner (hub #65, 13:05Z, 31 December 2026): "I think 25% is a target rather than a limit. Yes, detailed should include both, and with this additional information I think we should increase the 25% to 40%, and higher again for season builds."

- **The target for all options together is now 40%,** against the same build with no options (point 2's baseline, unchanged). It is a target, not a hard limit. A PR that goes over it says by how much and why.
- **Season builds** (`--season`) have a target of 55%, against the same baseline.
- **Measured at Kaiapoi** (flora, 1 January 2027; plain build 144.1 MB, default style and settings):

| Build | Size | Against plain |
|---|---:|---:|
| Plain | 144.1 MB | |
| `detailed` as it was (no library trees) | 155.6 MB | +8% |
| plus the plant library's trees | 200.3 MB | +39% |
| plus ground cover | 204.4 MB | +42% |
| plus the season slider | 215.6 MB | +50% |

  The builds used slightly different code versions, which moves the totals by well under 1%. With library trees, `detailed` is just inside 40%. With ground cover as well it is about 2% over, and the PR that adds ground cover says so.
- **Frame time at Kaiapoi** (flora, 1 January 2027; median ms a frame over five views, two rounds in alternating order, on the RTX 5070 through WSL): `detailed` as it was 53, with library trees 72 (+35%), with ground cover as well 73. These compare versions only: WSL's graphics layer is in every figure, so they are not frame rates, and the 45 fps check needs an ordinary Windows browser. A 40 m level of lighter "middle" trees gave no measurable gain (67.5 against 66.8 and 67.1 ms), so it stays off. Draw calls are the suspect, and batching is the next lever.
- Point 3 (frame time) follows the same 40%.
