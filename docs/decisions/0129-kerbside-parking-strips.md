# ADR 0129: kerbside parking strips on measured streets

- **Status:** accepted (the owner asked for it on hub #41, 26 December 2026, and approved the merge there on 27 December 2026, decision P2-49).
- **Date:** 26 December 2026
- **Workstream:** H, street-level realism
- **Follows:** ADR 0128 (street widths measured from the ground model), ADR 0032 (road markings)

## Context

Measured street widths (ADR 0128) draw many streets 3 m to 6 m wider than before. Such a street still carries one centre line, so it reads as two very wide lanes. The owner asked whether the extra width is kerbside parking, and whether parking bays could be marked, ideally from mapped evidence.

**It is parking.** On the streets checked against the orthophotos:

- Christchurch, tertiary, measured 13.0 m: two traffic lanes, with marked bays and parked cars on both sides.
- Kaiapoi, tertiary, measured 13.0 m: two traffic lanes inside painted edge lines, with a strip about 3 m wide on each side.
- Kaiapoi, residential, measured 12.5 m: no markings, with cars parked at the kerb on both sides.

Two lanes of about 3.5 m and a strip of 2.5 m to 3 m on each side make 12 m to 13 m.

**The mapped data hardly shows it.** Counted in OpenStreetMap on 26 December 2026:

| | Streets | With a `parking:` tag | With a `lanes` tag | Street-side parking areas |
|---|---|---|---|---|
| Kaiapoi | 291 | 0 | 216 | 5 |
| Christchurch 500 m | 57 | 1 | 49 | 2 |
| Porirua | 327 | 0 | 186 | 4 |

The road source (Overture) passes on neither lanes nor parking tags.

The owner's decision (hub #41, 26 December 2026): draw the strip by rule, let mapped tags win where they exist, read lanes and parking tags from OpenStreetMap directly, and put parked cars in the strips, in that order. This record covers the first step and prepares the second.

## Decision

A style with `road.markings.parking` gets parking strips on its measured streets.

### Which streets

A street gets strips when all of these hold:

- **It was measured** (ADR 0128). A street at its class width or a mapped width gets none: there is no evidence of spare width.
- **It is a marked class** that is not a divided carriageway. Motorways and their links get none.
- **There is room.** After `lanes` traffic lanes of `lane_m` each (default two of 3.25 m), at least `min_strip_m` (2.0 m) is left on each side. That is a street of 10.5 m or more.
- **The gutters are evenly placed.** The measured left and right gutter offsets differ by at most `max_side_diff_m` (1.0 m). The road is drawn centred on the mapped centreline, so on a lopsided street a strip would be the wrong width on both sides. Those streets wait for a road drawn with a separate offset on each side.
- **It is at grade.** Bridges and tunnels get none.

### What is drawn

- **The strip line:** a line `strip_m` (2.2 m) in from each road edge, dashed by default (1 m marks, 1 m gaps), or solid.
- **Bays:** on the busier classes (`bay_classes`: tertiary and above), a mark across the strip every `bay_m` (6 m). Residential streets get the line only. In reality most have no marking at all, and the line is there to make the two traffic lanes read.
- **Crossings:** a strip stops `end_clear_m` either side of a marked crossing on its road (ADR 0119).
- **Joining streets and bus stops (added 29 December 2026, after the review agent's issue #305):** a strip also keeps `corner_clear_m` (6 m) from the carriageway of a street that joins its road (any at-grade road, marked or not, except the classes of `corner_skip_classes`: service roads, driveways, tracks and paths), measured along the road with the width the transport stage draws that street at. A street that ends on the road part-way clears its own side; one that crosses, or meets an end that is a junction, clears both. A strip keeps `stop_clear_m` (6 m) either way along the kerb from a mapped bus stop on its side. The bays for parked cars (ADR 0134) are set out in what is left, so the paint and the cars stop at the same place.
- **Junctions:** a strip stops `end_clear_m` (6 m) before an end of the road that is a junction, and is cut at the mouths of joining roads, as edge lines are. An end that only continues into the next mapped piece of the same road is not a junction.
- **Lane lines:** an arterial's lane lines are set out on the width left between the strips, so a 15 m secondary street reads as two lanes and two strips, not four lanes.

The marks are road markings like any other (ADR 0032): thin polygons clipped to the road's own surface, in the marking colour.

### Mapped parking wins

The rule reads two optional values on a road record, `parking_left` and `parking_right`:

- `no` or `separate` removes that side's strip.
- `lane`, `street_side` and the like put a strip on that side whatever the road's class, where there is room.

No source sets them yet. The OpenStreetMap tags source (the third step) will.

### What is recorded

- **The gutter offsets.** `street_widths.parquet` gains `left_m` and `right_m`, the measured gutter offsets either side of the mapped centreline. The measuring version goes to 2, so the terrain stage of a LiDAR site rebuilds once.
- **QA.** `transport_qa.json` gains `parking_strips` when the option is on: the number of roads with strips, the street length by outcome (drawn, not measured, narrow, lopsided, class not marked, mapped none), and the share of otherwise eligible length left out as lopsided.
- **In the data.** A road with strips says so in `reconstruction_method`: the strip is a rule, not an observation.

### Opt-in

The key is in no shipped style. Without it nothing in the transport layer changes.

## Results

Three sites, each built twice: without the key, and with `"parking": true` (the second from the final code, after the review and the crossing fix). All six builds pass QA and the validator (0 errors, 0 warnings).

| | Roads with strips | Length with strips | Too narrow | Lopsided | Not measured | Lopsided share |
|---|---|---|---|---|---|---|
| Christchurch 500 m | 4 | 0.7 km | 0 km | 0 km | 4.3 km | 0% |
| Kaiapoi | 34 | 6.3 km | 10.4 km | 1.1 km | 42.1 km | 14% |
| Porirua | 15 | 2.9 km | 7.1 km | 0.1 km | 32.3 km | 3% |

- **Lengths are of marked roads at grade.** "Lopsided share" is the lopsided length as a share of the length that would otherwise get strips.
- **Cost:** the transport layer grows by 12 KB, 162 KB and 76 KB (1.4%, 1.8% and 0.9% of the layer). Marking triangles go from 5,817 to 7,033, from 135,432 to 149,022 and from 102,915 to 109,545.
- **Without the key** the marking area and triangle counts are what they were.
- **The gutter offsets** cost one rebuild of the terrain stage on a LiDAR site. `street_widths.parquet` gains two columns.

**What the close views show** (`docs/evidence/street-realism/parking/pairs.jpg`; 9 streets, each from 1.7 m and from 14 m, without and with the key):

- On the measured streets of 11.5 m to 15 m, a dashed line runs 2.2 m in from each edge, and the centre line is unchanged. The street reads as two traffic lanes with parking at each kerb, where before it read as one very wide lane each way.
- The tertiary street at Porirua (12.0 m) also has the bay marks.
- The 10.0 m street at Porirua is unchanged: too narrow by the rule.
- **A defect found in the first views and fixed:** the strip line and bay marks ran across a zebra crossing at Porirua. Strips now stop either side of a marked crossing; the second set of views shows it.
- **Still visible:** the strip line runs beside the solid edge line the whole way, so the kerb side carries two lines. Bay marks are evenly spaced and take no account of driveways.
- **The note:** in the three products, 3, 13 and 31 roads carry "kerbside parking strip by rule (procedural)" in `reconstruction_method`. The roads with strips number 4, 15 and 34; the others lie in the margin outside the area and have no metadata row.

## Limitations

- **A strip is inferred.** It says that the street has room for parking, not that parking is allowed there. Yellow no-parking lines, bus stops, loading zones and driveways are not known.
- **Only measured streets.** 69% to 85% of street length at the three sites is not measured (ADR 0128), and gets no strip.
- **Lopsided streets get none** until each side has its own offset.
- **Two lanes are assumed.** A street with four traffic lanes and no parking gets strips wrongly. The mapped lane count (the third step) removes that.
- **The strip is one width.** Angle parking, which needs about 5 m, is drawn as a parallel strip.
- **Marks cross driveways.** The strip line and bay marks run past driveways, which are not in the data.
- **New Zealand practice.** The dashed line and bay marks follow what is seen at the three sites. Other countries mark parking differently, or not at all.

## Alternatives considered

- **Only where parking is mapped.** One street in 675 at the three sites has a parking tag. This would draw almost nothing.
- **More traffic lanes on a wide street.** This is what the marking rules did before on arterials. The photos show parking, not lanes.
- **Finding painted bays in the orthophoto or the LiDAR intensity.** Possible on some surveys, but a second method to keep, and residential streets have no paint to find.
- **Measuring each side first.** The two gutters are within 1 m of each other on 79% to 92% of measured street length, so the strip is right on most streets today. A road drawn with a separate offset on each side changes every stage that uses the road edge, and is left as its own piece of work.

**Note, 29 December 2026:** the rule that keeps parking strips out of the wrong place (PR #307) is recorded in ADR 0112, amendment of 29 December 2026.
