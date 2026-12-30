# ADR 0154: building parts, parked for a later decision

- **Status:** parked (owner, hub #65, 30 December 2026: "Park for now and we will revisit - add to the issues list for a decision. It might be good to test for other sites, but not right now. Just as long as adding them after doesn't cause any issues."). Not accepted: this records the spike and the open question.
- **Date:** 30 December 2026
- **Workstream:** procedural (`procgen`); the features stage and the source adapters are the Phase 2 agent's, who reviews
- **Related:** ADR 0152 (route flags, V2 (a)), plan §5.5 (feature IDs), `docs/METHODS.md` ("Building parts unused")

## Context

Overture describes some buildings twice: once as an outline (`type=building`, with `has_parts` set), and again as a set of `building_part` records, each with its own footprint, height and roof. A tower on a podium is the usual case. We read only the outline, so such a building is drawn as one block at one height. The parts would be drawn in place of the outline, never both.

The v1.0 plan asked for a spike and then a decision (item V2 (b)).

## What the spike found

1. **The parts are not in our extracts.** Both cached releases hold only `type=building` (17 extract files, no `building_part` records). Reading parts needs a second source entry per site, with its own lock entry and cache file.
2. **Few buildings have parts, but they can be large.** Counted from the features tables of built sites, and for Musina from the 2026-12-16.0 release directly:

   | Site | Buildings with parts | Share of footprint area | Roofs come from |
   |---|---|---|---|
   | Christchurch, central 500 m | 18 of 221 | 33.9% | LiDAR |
   | Christchurch, whole site | 90 of 24,593 | 2.8% | LiDAR |
   | Auckland central | 154 of 54,847 | 3.3% | LiDAR |
   | Zurich | 65 | 7.8% | official model, LiDAR |
   | Tucson | 30 | 7.4% | LiDAR |
   | Basel tripoint | 14 | 2.7% | LiDAR (11 have a LiDAR roof; 3 lie just outside the site boundary and are not drawn) |
   | Emmendingen | 3 of 1,012 | 3.9% | no LiDAR |
   | Musina (7 km box) | 0 of 13,890 | 0% | no LiDAR |

   Across whole sites the share of buildings is up to 1.2%; some sites have none (Kaiapoi, Burlington, Northland rural). The 500 m square in central Christchurch is the densest case: 8.1% of its buildings.
3. **Where parts are common, LiDAR or an official model usually gives the shape already.** A building's shape comes from an official model first, then from LiDAR through roofer, and only then from the outline with one height. Parts could only improve the last case.
4. **Some buildings with parts are still one block, even with LiDAR** (the review agent's count on #358). They are drawn as LoD1.2, one block at one height:

   | Site | Buildings with parts drawn as one block | Share of the area of buildings with parts |
   |---|---|---|
   | Auckland | 52 of 154 | 39% |
   | Tucson | 4 of 30 | 56% |
   | Christchurch, whole site | 5 of 90 | 6% |

   Most of this is a rounding fault in our own area check, not missing data (issue #359, fix in draft #360). The fix gives 44 of these 61 buildings their detailed roof: 39 of 52, 1 of 4 (the convention centre, two thirds of that area) and 4 of 5. The other 17 stay one block for now. So the better remedy for these is the fix, not reading the parts.
5. **The v1.0 sites without LiDAR have almost no parts.** Emmendingen has 3 buildings with parts and Musina none. Waipoua is also built once from global data only, but it is forest with no buildings planned.

## Decision

Parked. Building parts are not read now, and `has_parts` stays in `buildings.parquet` as it is. The question comes back for a decision later; it is in the open-decisions register. The owner may want the counts repeated at other sites first.

**The condition for adding them later:** it must not cause any issue for products that exist then. So the parts of a building are extra geometry inside the same building feature:

- the building keeps its feature ID, its one row in the feature table and its fields (plan §5.5); no new ID form and no new feature type;
- a product built without parts stays valid and reads the same way;
- reading parts is a new, optional source entry, so a lock without it builds as it does now.

## What reading them will need (for the later work)

- A `building_part` source entry beside `overture.buildings` in `config/sources/defaults.yml`, in the lock, and in the features stage.
- A rule for which shape wins: parts only where the building has no official model and no LiDAR roof, and only when the parts cover most of the outline.
- Feature IDs (plan §5.5): the parts of one building keep the building's ID (the condition above).
- A count in QA of buildings drawn from parts, and a before-and-after build of a centre without LiDAR.

## Consequences

- No product changes.
- A tower on a podium at a site without LiDAR is still one block at one height. `docs/METHODS.md` already says so under its limits.

## Limits of the spike

- The counts are of `has_parts` on outlines; a few of those outlines lie outside a site's boundary and are never drawn (3 at Basel, 2 at Auckland). The part records themselves were counted only for Musina (none), so the quality of their heights and roofs is not assessed.
- Musina was counted in a 7 km box around the town, because the site's boundary is not set yet.
