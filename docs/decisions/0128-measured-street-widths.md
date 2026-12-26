# ADR 0128: Street widths measured from the ground model

- **Status:** accepted (the owner on hub #41, 26 December 2026, answering P2-47: "yes, merge as the default"). It changes every product built on a LiDAR ground model.
- **Date:** 2026-12-26
- **Related:** ADR 0030 (terrain under roads), ADR 0035 (streets win over footprints), ADR 0112 (kerbs and raised footpaths), ADR 0119, 0121 and 0122 (crossings, signs and signals at the road edge); the research notes in `docs/STATUS.md` (workstream H, 26 December 2026)
- **Owner's direction (hub #41, 26 December 2026, 12:50 UTC):** street width should be measured from the LiDAR data, the method should be generic for any site that has LiDAR, and it should be on by default, because it is foundational.

## Context

A road in the map is a centreline. The model gives it a width: the mapped width where there is one, otherwise a fixed width for its class from the style (`road.width_by_class`, for example 7 m for a residential street and 6 m for an unclassified one).

Almost no street has a mapped width. In the cached areas 2.8% of 13,517 street segments carry one, and the source has no lane counts. So nearly every street is drawn at its class width.

Research on 26 December 2026 compared those widths with the LiDAR ground. Residential streets are about right (8.0 m measured against 7 m at Kaiapoi). Unclassified streets and central-city streets are too narrow: about 10 m against 6 m on unclassified streets, and 13.2 m against 8 m on tertiary streets in central Christchurch. Kerbs, raised footpaths, signs, signals, lamps and crossings are all placed at the modelled edge, so they stand inside the real carriageway on those streets.

## Decision

**The terrain stage measures a width for each street from the ground model, and every stage that reads the road features uses it in place of the class width.**

### How a street is measured

A carriageway is crowned. The ground falls from the centreline to a gutter on each side and steps up at the kerb.

1. **Cross-sections.** Along each at-grade part of a street of 30 m or more, the ground model is sampled every 5 m on a line across the street, 11 m to each side, every 0.5 m.
2. **Cross slope.** The slope fitted over the middle 4 m is removed from each cross-section, so a street that leans to one side is read like a level one. A cross-section on a cross slope steeper than 6% is left out.
3. **Median profile.** The cross-sections of the part are combined by their median, which removes parked cars, driveways and single noisy sections.
4. **Gutter.** On each side, going out from the centreline, the gutter is the first low point between 2 m and 10 m out that lies at least 3 cm below the centreline and has the ground rising at least 4 cm within 1.5 m behind it.
5. **Agreement.** The odd-numbered and the even-numbered cross-sections must each place the gutter within 1 m of it. At least four cross-sections are needed.
6. **Width.** The width of the part is the left gutter distance plus the right one. A street's width is the median over its measured parts.

### Limits on a measured width

- **A mapped width wins.** A street with a mapped width is not measured.
- **Never narrower than the class width.** A part that measures narrower is left at the class width. Trees and parked cars hide a gutter more often than a street is that narrow.
- **At most 2.5 times the class width.** This is a guard, not a standard: there is no source for a per-class maximum, and the search stops 10 m from the centreline in any case, which caps a width at 20 m.
- **Public streets only.** Service roads, footpaths, cycleways and tracks keep their class widths. Bridges and tunnels are not measured.

### Where it runs

- **Sites whose ground model can show a kerb.** Every ground model source now states the grid of its own data (`native_res_m` in `config/sources/defaults.yml`). Streets are measured where that is 1 m or finer. The pipeline resamples every ground model to a 1 m grid, so the grid of the working file does not say this.
- **Not on coarse ground models.** The two sites modelled from the 30 m Copernicus model get no measurement, no file and no change.
- **The value travels in the source lock.** Fetching the sources copies `native_res_m` into the ground model's lock entry, so a build stays a function of its lock and configuration. It is left out of the lock file where a source does not declare it, and it is kept out of the stage fingerprints, so no existing lock or fingerprint moves.
- **Locks written before this change** have no value. For those the build looks the source up by its id in the shipped source list, so the existing sites are measured without fetching again. This fallback is the one place where the installation matters: a copy of the software installed without the source list measures nothing from an old lock. Fetching the sources again removes the difference.
- **A source without the field is not measured,** and the log says so.
- **A style can switch it off** with `"measured_width": false` in its `road` section. An object in its place overrides the measuring settings.

### How the width reaches every layer

- The terrain stage writes `street_widths.parquet` and a summary in `terrain_qa.json`. The file is there only where streets are measured. It has one row for each measured street, sorted by `feature_id`, with these columns:
  - `feature_id`: the road feature;
  - `width_m`: the measured width, to 0.01 m;
  - `class_width_m`: the class width it replaces;
  - `parts`: how many parts of the street were measured;
  - `sections`: how many cross-sections they used.
- The description of `width_m` in the product metadata now reads "mapped (OSM/Overture), else measured from the ground model (ADR 0128), else the style's class width".
- One helper, `layout.apply_street_widths`, fills the `width_m` of roads that have none. Every stage that reads the road features calls it at the one place it reads them.

| Reader | How it gets the width |
|---|---|
| Transport stage: road surfaces, markings, kerbs, raised footpaths, bridge decks, the `width_m` in the metadata | through the helper |
| Furniture stage: lamps, signs, signals, parked cars, the move off the carriageway | through the helper |
| Barriers stage: street surfaces for the rule-placed barriers | through the helper |
| Buildings stage: streets that win over a footprint (ADR 0035) | through the helper |
| Vegetation stage: streets that off-street trees keep clear of | through the helper |
| Style calibration command | through the helper |
| Terrain: the strip conditioned for roads on coarse levels (ADR 0030) | fixed 8 m each side, widened to half the measured width plus 1 m under a street measured wider than 16 m |
| Terrain: the mask over roads in the ground texture | fixed 4 m each side. It masks cars out of the photo evidence and draws no road edge, and the road surface lies over it |
| Context stage | reads the transport stage's road polygons, which are already at the measured width |
| Water stage | reads no road width |

### Fingerprints

- The terrain stage's fingerprint gains an entry exactly where the measurement runs. It holds the method version, every setting above, the class widths (they are the floor), the 1 m limit and the corridor margin. A change to any of them rebuilds.
- A site that is not measured, and a style that switches it off, keep the terrain fingerprint they had.
- A changed width reaches the later stages through the terrain stage's output, which they already depend on.

## Results

Three sites, each built twice from the same code: once with the measurement switched off and once with the default. All six builds passed QA and the 3D Tiles validator (0 errors, 0 warnings).

### How many streets are measured

| | Streets | Measured | Share of street length | Median widening |
|---|---|---|---|---|
| Christchurch 500 m | 49 | 5 | 15% (776 m of 5,119 m) | 5.0 m |
| Kaiapoi | 399 | 103 | 31% (20.1 km of 65.5 km) | 3.0 m |
| Porirua | 350 | 53 | 24% (10.1 km of 41.9 km) | 1.0 m |

**Most streets are not measured.** By street length, at Kaiapoi 34% show no gutter on either side, 18% show one on one side only, and on 13% the two halves disagree. Rural roads, roads on embankments, streets that fall to one side and streets with low kerbs are the usual cases. These keep their class width, as today.

### Whether a measured width is right

Checked against the orthophoto on 14 measured streets (`docs/evidence/street-realism/widths/ortho-kaiapoi.jpg`, `ortho-christchurch.jpg`, `ortho-porirua.jpg`). The measured edge lies on the kerb line in the photo, and takes in the parking bays where a street has them. Examples: a Kaiapoi residential street drawn at 7 m measures 12.5 m, Colombo Street in Christchurch drawn at 6 m measures 13.5 m, and a Porirua street drawn at 6 m measures 11.0 m.

Two limits show in the same figures. Where the mapped centreline is not in the middle of the street, the measured width is right but sits off to one side by the same amount (a Kaiapoi street measured at 9.0 m). And measured streets in the margin around the area lie outside the photo, so they could not be checked. One of them is the widest of all, the 19.0 m street at Kaiapoi.

### Five sites outside New Zealand (measured only, not built)

The measuring function was run on the cached ground model and road features of five sites on other providers' data. No product was built from it.

| Site | Ground model grid | Streets measured | Share of street length | Median widening |
|---|---|---|---|---|
| Tucson central (United States) | 1 m | 172 of 1,139 | 14% | 6.0 m |
| Burlington (United States) | 1 m | 24 of 142 | 17% | 0.5 m |
| Ottawa, Rockcliffe (Canada) | 1 m | 17 of 428 | 5% | 2.0 m |
| Zürich central (Switzerland) | 0.5 m | 52 of 846 | 8% | 1.5 m |
| Luxembourg central | 0.5 m | 10 of 705 | 2% | 1.0 m |

Eight measured streets at each site, spread from the narrowest to the widest, were drawn over the site's orthophoto (`docs/evidence/street-realism/widths/ortho-tucson.jpg`, `ortho-burlington.jpg`, `ortho-ottawa.jpg`, `ortho-zurich.jpg`, `ortho-luxembourg.jpg`):

- **Tucson:** the measured edge lies on or close to the edge of the seal on all eight, including residential streets measured at 14.5 m to 16 m against a class width of 7 m.
- **Burlington:** the streets measure at or near their class width, although the seal in the photo is about 2 m wider. The method misses the kerb there, and the street is drawn as before. The median cross-profile of its residential streets explains it: a shallow dish with no kerb step, lowest 3 m to 4 m from the centreline and rising gently from 5 m. The rule places the gutter at the low point, which is inside the edge of the seal.
- **Ottawa, Zürich and Luxembourg:** the measured width lies between the class width and the real one. The widest streets (tram streets in Zürich, a four-lane road in Luxembourg) are still drawn too narrow.
- **On none of the 40 streets does the measured edge lie clearly outside the seal.** Away from New Zealand the method errs towards too narrow, which is the safe side: buildings, fences and trees keep their place.

### What changes in the products

| | Road surface area | Transport layer | Other layers |
|---|---|---|---|
| Christchurch 500 m | not recorded | 888 KB to 896 KB | furniture and barriers unchanged |
| Kaiapoi | 624,977 m² to 667,257 m² (+6.8%) | 9,056 KB to 9,128 KB | barriers −40 KB; furniture −4 KB |
| Porirua | not recorded | 8,408 KB to 8,460 KB | barriers +40 KB; furniture unchanged |

- **Terrain tiles:** byte-identical at Christchurch 500 m (12 tiles) and Porirua (119). At Kaiapoi 6 of 148 tiles change, on the coarse levels under the one street wider than 16 m. (The other Kaiapoi tiles differ only in the version text in the file header, because the baseline terrain came from a cache built at 0.135.0.)
- **A new file in the product:** `layers/terrain/street_widths.parquet`, 4 to 8 KB, beside `terrain_qa.json`. It is part of P2-47, because the product layout is in the output contract.
- **Buildings:** no building was lost or gained at any site. ADR 0035 removes a footprint that lies mostly on a street, and no wider street reached that point.
- **Kaiapoi, features that drop out:** 3 footpaths and 1 cycleway (of 1,123 roads) now lie wholly on a wider street and are left out by the existing overlap rule. 6 barriers of 9,376, 4 furniture objects of 1,951 and 1 tree of 16,761 go with them.
- **Streets wider than 16 m:** one, at Kaiapoi (19.0 m). The terrain strip under it is widened. None at the other two sites.
- **Mean frame time over the 8 fixed views** (software rendering): 321 ms to 327 ms, 1,421 ms to 1,400 ms and 775 ms to 767 ms. That is inside the spread between two runs.
- **Product size:** under 0.1% at every site. Whole-product sizes are not compared, because the buildings layer differs from run to run by more than this.

### What it looks like

Close views along measured streets, without and with: `docs/evidence/street-realism/widths/pairs.jpg`.

## Limitations

- **Coverage.** Between 15% and 31% of street length is measured at the three New Zealand sites, and less elsewhere. The rest keeps the class width, so a town still has streets drawn too narrow. The measurement only ever widens, so a street that is not measured is no worse than before.
- **One width, centred on the mapped centreline.** A street with parking on one side, or a centreline mapped off-centre, is drawn the right width in the wrong place by up to a metre or two. Offsets for each side are the planned second step. They need a change in every stage that draws a road edge, to be agreed with the Phase 2 and M12 agents.
- **One width a street feature.** Where the parts of one mapped street measure differently, the median is used.
- **Kerb to kerb includes parking bays and painted medians.** The carriageway is drawn that wide, and the lane markings spread over it.
- **A footpath mapped inside the real carriageway disappears** under the wider street (3 at Kaiapoi).
- **A 1 m ground model blurs a kerb.** A low or flush kerb, or one under trees, is not found. LiDAR points could find more on dense surveys, at the cost of a second method.
- **Built evidence is three New Zealand sites.** Five sites in four other countries were measured and checked against their photos, but not built. There the share measured is lower (2% to 17% of street length) and the measured width tends to fall short of the real one. Streets with open drains, swales or no kerb are expected not to measure, which leaves them as they are.
- **The settings are first values.** The 3 cm drop, 4 cm rise, 1 m agreement and 30 m minimum part were set on these sites and checked by eye against the photo, not fitted to surveyed kerb lines.

## Alternatives considered

- **Wider class widths in a regional style.** Not taken: residential streets are about right and unclassified ones are not, and both vary street by street. A wider class width would push roads into lanes that really are 6 m.
- **Lane counts from the map.** The source carries none.
- **Kerb steps in the LiDAR points.** Found on 6% to 50% of street sides in the research, and the false-alarm rate on a hilly site was 6.5%. Not a basis for placing an edge.
- **A rule that looks only for the rise at the kerb,** to catch streets that fall to one side. Tried: it measured 2% of street length at Kaiapoi against 31%, because the median profile of a 1 m model rarely rises 5 cm within a metre.
- **An opt-in style key.** This was the first design. The owner asked for it on by default.
