# ADR 0131: OpenStreetMap tags read directly, joined to Overture records by id

- **Status:** accepted (the owner asked for it on hub #41, 26 December 2026: "lanes and parking tags from OpenStreetMap directly would be good"; the shape is agreed with the Phase 2 agent). Accepted: the owner approved the merge on hub #41, 27 December 2026 (decision P2-50), with the source opt-in as recommended.
- **Date:** 27 December 2026
- **Workstream:** H, street-level realism
- **Follows:** ADR 0129 (kerbside parking strips), ADR 0133 (landmark looks)

## Context

The road and building records come from Overture Maps, which is built from OpenStreetMap but passes on only some of its tags. Three things now need tags it drops:

- **Parking strips (ADR 0129)** are drawn by rule, because Overture carries no `parking:` tags. Mapped tags should win where they exist.
- **The lane count** is assumed to be two. OpenStreetMap maps `lanes` on 57% to 86% of streets at the three New Zealand sites.
- **Landmark looks (ADR 0133)** match buildings by tags such as `historic=castle`, which Overture does not carry.

**Each Overture record names its OpenStreetMap object.** Its `sources[].record_id` reads `w1014538528@8`: way 1014538528, version 8. So tags can be joined by id, with no geometry matching.

- Road and path segments: 99.4% at Kaiapoi (1,196 segments), 99.3% at Porirua (1,682) and 97.8% at Christchurch 500 m (457).
- Buildings: 95.5% at Kaiapoi (5,034 buildings), 95.3% at Porirua (2,446) and 82.8% at Christchurch 500 m (221). The others come from Esri Community Maps and have no OpenStreetMap id.

## Decision

Add one optional source, `osm.way_tags` (role `osm_tags`, adapter `overpass`), which fetches tags for the area from the Overpass API at a pinned date, and writes two small side tables in the features stage.

### The fetch

- **Two queries** for the area's bounding box plus the halo:
  - **roads:** ways with a `highway` tag, tags and version only (`out tags meta`);
  - **areas:** ways and relations with a `building`, `historic` or `castle_type` tag, or `barrier=city_wall`, with their outlines (`out geom meta`). Other barriers (fences, hedges) are not fetched.
- **Only allow-listed keys are kept,** one list per table, in the source's `params`:
  - roads: `highway`, `lanes`, `lanes:forward`, `lanes:backward`, `oneway`, `parking:left`, `parking:right`, `parking:both`, and the same three with `:orientation` and `:restriction`;
  - areas: `building`, `historic`, `barrier`, `castle_type`, `ruins`, `name`.
- **The query box** is the bounding box of the area plus the halo plus 100 m (`pad_m`), so that a way crossing the edge is fetched.
- **The date is pinned.** `resolve` takes the current time, rounded down to the minute, as the date and puts it in the query (`[date:"..."]`). That requested date goes in the lock.
  - A dated response still reports the live data time. That value is never written to the lock.
- **Only cleaned content is cached.** Of each element the cache keeps its type, id, version, the allow-listed tags and, for areas, the outline, sorted by type and id.
  - **No contributor details reach the disk.** A response also carries each object's last editor (name and id), changeset and edit time. The OpenStreetMap Foundation treats the names and ids as personal data, and nothing here needs them. A test checks that none is cached.
  - The cleaned file is the same for a given date whenever it is fetched, so its sha256 is the lock's checksum.
- **The lock records** the requested date, the bounding box, the number of elements per query, and the sha256 and size of each cleaned file. A digest of the allow-lists is part of the source's version, so changing them makes a new version.
- **The request** goes through the project's HTTP client, with its existing client name. No personal contact details are sent.

### Replay

- **From the cache:** a build from a lock reuses the cached responses when their sha256 matches. Nothing is fetched.
- **Without the cache:** `acquire` sends the same dated query again, cleans it the same way and compares its sha256 with the lock.
  - A difference, a `remark` in the response (Overpass reports a refused or timed-out query that way), or no elements where the lock recorded some, fails the build with a message naming the date. It never falls back to live data.

### A failed fetch at resolve

The source is optional. If Overpass cannot be reached or refuses the query when the lock is first made, the source is skipped with the reason in the lock report, as for other optional sources. The build then runs as it does today: strips by rule, two lanes assumed, no landmark matches.

### What the features stage writes

Both tables are written only when the lock has the source. A table that is absent means "no lookup"; it is never written empty to stand for a failed fetch.

| Table | Columns | Read by |
|---|---|---|
| `osm_tags.parquet` | `osm_id`, `osm_version`, `tags` (a JSON object as a string, keys sorted) | transport stage |
| `osm_areas` (GeoParquet) | `osm_type` (`w` or `r`), `osm_id`, `osm_version`, `tags` (as above), `geometry` (the outline, in the site's projected CRS) | buildings stage (ADR 0133) |

- Rows are sorted by type and id.
- Multipolygon relations are assembled from their member ways. `site` relations are left out and counted.
- `barrier=city_wall` lines are kept as LineStrings. Nothing draws them yet.

### What the transport stage derives

For each road, from the way named in its Overture record:

- `lanes`: the mapped lane count, where it is a whole number;
- `parking_left` and `parking_right`: from `parking:left`, `parking:right` and `parking:both`. ADR 0129 already reads these two fields, so a mapped "no" removes a strip and a mapped "lane" or "street_side" keeps one.

A road split from one way inherits that way's tags on each part.

**Where the mapped lane count does not fit the measured width** (four lanes on a 6 m road), the width is kept, the lanes are not drawn too narrow, and the mismatch is counted in QA.

The fields are set only where the style has parking strips on, because the strip rule is all that reads them. A product without strips is unchanged by the source.

A mapped lane count that would need lanes narrower than 2.5 m is the mismatch: it is set aside and counted as `lanes_too_many`.

**On a road with a strip,** `reconstruction_method` says "kerbside parking strip where OpenStreetMap maps parking, width by rule" where a side with a strip has mapped parking, and "by rule" otherwise. A road that read a lane count or a parking tag lists `osm.way_tags` in its `licence_refs`.

**This part is a second pull request,** after the parking strips (ADR 0129, PR #233) and the source (PR #234), because it changes the code they add. It waits for the owner's look, because it changes the markings of products that have strips on and a lock with the source.

### QA

The features stage's record gains, under `osm_tags` (roads) and `osm_areas` (buildings):

- the number of records, those with an OpenStreetMap id, and the share of those that found a fetched object;
- records whose Overture version (`@8`) differs from the fetched version, split into fetched newer and fetched older. A newer fetched version means the object was edited after the Overture release.
- areas left out, by reason (`site` and other relation types, a multipolygon whose rings do not close).

### Licence

OpenStreetMap data is under ODbL 1.0, the same as the Overture records built from it. The source's attribution is "© OpenStreetMap contributors (ODbL)", and it joins the product's credits like any other source.

## Why this shape

- **Join by id, not by geometry.** It is exact, cheap, and needs no tolerance.
- **Overpass, not a country extract.** A site needs a few hundred kilobytes, where a Geofabrik country file is hundreds of megabytes. An extract adapter can be added behind the same role for very large areas.
- **A pinned date,** so a lock made today gives the same tags next month.
- **Side tables,** so the Overture feature tables and their checks are unchanged, and a build without the source is byte-identical to today's.

## Verified (plan §8.3)

Spike on 26 December 2026 against the main Overpass instance, for the Kaiapoi bounding box:

- `way["highway"](bbox); out tags meta;` returned 1,575 ways with versions.
- The same query with a date, sent at once and again 7 minutes later after the live data had advanced, returned identical sorted content (same sha256).
- A dated response reports the live data time, not the requested date.

**Not verified:** how far back a dated query is served, and how the instance behaves for an area much larger than a town. Both are covered by the failure rule above, not by an assumption.

## Consequences

- **A new network dependency at lock time,** on a free public service with usage limits. It is optional, and a failure never breaks a build.
- **Replay without the cache depends on Overpass serving an old date.** If it will not, the build fails clearly and the lock must be made again.
- **Default or opt-in is the owner's decision** (see the pull request). The source is listed in no shipped profile until he decides.
- **Tags can disagree with the Overture geometry** where a way was edited after the Overture release. The QA counts say how often.

## Considered later: QLever (27 December 2026)

The owner asked on hub #41 whether QLever (a SPARQL engine from the University of Freiburg, Apache 2.0, with a public copy of the whole of OpenStreetMap at `https://qlever.dev/osm-planet`) is useful.

- **Tried:** all railway stations worldwide, 104,319, in 1.6 seconds; roads with a lane count and their geometry in a few blocks of Christchurch in 1.0 second. No key or account.
- **Used for analysis only:** worldwide and per-country tag counts, finding test sites, and survey statistics for style packs. Overpass times out on these.
- **Not a build source:**
  - **No dated query.** The public copy is rebuilt weekly from the planet file, can be up to two weeks old, and cannot be asked for an earlier date, so the replay this ADR depends on is not possible.
  - **Service level.** A university research service with no guarantee; its notes give a timeout of at least 600 seconds and ask heavy users to run their own copy.
  - **Running our own copy of the planet** needs about 60 GB of memory, 1.5 TB of disk and 20 hours, against 36 GB on the development workstation.
- **Before it could become a second adapter** (the Phase 2 agent's points):
  - a way to pin a snapshot by date or hash;
  - the terms of the hosted endpoint, read in full;
  - the size of a country-sized index;
  - a cached response that holds geometry and tags only, with no contributor metadata.

## Results

Christchurch 500 m, built on 27 December 2026 from a lock with the source added (`3dgeo-tiles sources add osm.way_tags`). The product passes QA and the validator (0 errors, 0 warnings).

| | Fetched | Cached size | Overture records | With an OpenStreetMap id | Found |
|---|---|---|---|---|---|
| Roads and paths | 1,183 ways | 89 KB | 457 | 447 | 431 (96.4%) |
| Buildings and landmark areas | 336 ways and relations | 126 KB | 221 buildings | 183 | 183 (100%) |

- **The 16 records not found are tram tracks.** They name a way, but a tramway has no `highway` tag and is not fetched. Every road and path record with an id found its way.
- **Edited since the Overture release:** 5 of the 183 buildings, none of the roads.
- **Tags there:** `lanes` on 102 of the first 710 ways fetched, a `parking:` tag on 1.
- **Size elsewhere:** for Kaiapoi (16 km²) the cleaned files are 121 KB (1,662 ways) and 1.5 MB (4,827 areas, nearly all building outlines). The raw responses were 0.7 MB and 4.9 MB, and each query took 1 to 3 seconds.
- **Credit:** the product's `ATTRIBUTION.md` lists `osm.way_tags` with "© OpenStreetMap contributors (ODbL)".
- **Without the source:** the features stage of a lock without it keeps the fingerprint it had before this change (the build reused the stage output cached earlier), and writes neither table.

**Two faults found by the first real build and fixed:**

- A road record can name a route relation before its way, and more than one way. Roads now join to the first way they name that was fetched. Before the fix 90.8% joined.
- A way is returned for the nodes it has inside the query box, so a way that only crosses the edge of the area was missed. The box is now 100 m wider than the halo (`pad_m`).

**Not done here:** the comparison of a whole product with and without the source, layer by layer. The two builds on the workstation reused stage outputs cached by different versions of the code, so their difference says nothing. The claim rests on the unchanged fingerprint and on the tests.

### The transport stage reading the tags (second pull request)

Christchurch 500 m, strips on, built without the source and with it. Validator: 0 errors, 0 warnings.

| | Roads with strips | Length with strips | Too narrow |
|---|---|---|---|
| By rule only | 4 | 690 m | 0 m |
| With mapped tags | 3 | 570 m | 120 m |

- **One street lost its strips:** 120 m whose mapped lane count leaves less than 2 m a side.
- **Tags read:** 427 of 437 roads and paths found their way. 51 took a mapped lane count, and 1 a parking tag on each side.
- **Lane counts set aside:** 7, where the count would need lanes narrower than 2.5 m. All are on streets that were not measured, so their width is the class width.
- **Credit:** 28 roads inside the area list `osm.way_tags` in `licence_refs`.
- **Not seen at this site:** a strip removed or kept by a mapped parking tag. Only one road has one. The rule is covered by unit tests.
