# OpenStreetMap tags by worldwide use

Which common OpenStreetMap tags 3DGeo-Tiles draws, most used first, and what to add next. [OpenStreetMap coverage](osm-coverage.md) has every tag, with notes.

This page is generated from [`osm-coverage.json`](osm-coverage.json) and [`osm-usage.json`](osm-usage.json) by `scripts/catalogue/osm_coverage.py`. Edit the JSON files, not this page.

- **Use:** the number of objects worldwide with the tag, from [taginfo](https://taginfo.openstreetmap.org/), data to 2026-12-30. © OpenStreetMap contributors, [ODbL 1.0](https://www.openstreetmap.org/copyright).
- **What we draw:** the default style, checked with version 0.276.0.

## What to add next

In the order we suggest. It is a judgement: how often the tag is used, how much it changes the picture, and how much work it needs. A common tag can matter little: a manhole is hard to see, and a pylon is not. Most of it is planned for version 1.0.

|  | What | Tags and their use | What we have | What it needs |
| --- | --- | --- | --- | --- |
| 1 | Objects that have a model but that the coming `detailed` preset (ADR 0155) leaves out | `barrier=gate` 6,928,792, `emergency=fire_hydrant` 2,598,635, `highway=traffic_signals` 2,047,130, `power=minor_line` 1,719,174 | Received, and the models exist. | A size and speed test, then settings in the preset. |
| 2 | Sports pitches with their real surface, and court lines | `leisure=pitch` 2,919,308 | Received, with the sport and often the surface. Every pitch is drawn as grass, even a paved tennis court. | Ground colours by surface first, then lines for the common sports. |
| 3 | Power pylons, with their wires | `power=tower` 18,780,839, `power=portal` 332,732, `power=line` 1,207,534 | Received. We already hang wires between poles, at one height. | A few pylon models, a second height for the wires and a longer sag. They show for kilometres in open country. |
| 4 | Airfields: runways, taxiways and aprons | `aeroway=runway` 67,020, `aeroway=taxiway` 296,882, `aeroway=apron` 49,174 | Received. Today they look like the ground around them. | Paving, from the mapped areas and from lines with a width. |
| 5 | Tanks, silos, water towers, masts and towers | `man_made=storage_tank` 908,963, `man_made=silo` 378,873, `man_made=water_tower` 171,115, `man_made=mast` 541,397, `man_made=tower` 467,181 | Received. | Simple round or lattice shapes, sized from the outline and the height. Those also mapped as buildings must not be drawn twice. Many are mapped as buildings too, and so already drawn: 55 of the 59 tanks in Wellington. |
| 6 | Piers, breakwaters and quays | `man_made=pier` 763,597, `man_made=breakwater` 66,674, `man_made=quay` 8,944 | Received. | A deck over the water, like our bridge decks. Coasts, lakes and rivers gain most. |
| 7 | Station platforms | `railway=platform` 197,821, `highway=platform` 192,508 | Received. | A raised slab from the mapped area or line. Zurich has over 100. |
| 8 | Wind turbines | `generator:method=wind_turbine` 468,441 | Received, as power generators. | One model, sized from the mapped height. Few sites have any, but they stand out there. |
| 9 | Mapped trees, where there is no LiDAR | `natural=tree` 35,590,765, `natural=tree_row` 2,180,863 | Received. With LiDAR, we already use a named tree's species. | A rule for adding a mapped tree where the canopy height model shows none. The largest gain is in cities that map every street tree, such as Paris. |
| 10 | Statues, sculptures and fountains | `tourism=artwork` 379,263, `amenity=fountain` 205,507 | Received. | A few plain models: a figure on a plinth, and a basin. Not the real artwork's shape, which may be in copyright. |
| 11 | Road markings from tags: cycle lanes and turn arrows | `turn:lanes` 1,226,240, `cycleway:both` 2,707,173, `cycleway` 1,334,853 | Not received. Our own OpenStreetMap request can fetch them. | More tags in that request, then new markings. |
| 12 | Roof shape and colour, where there is no LiDAR | `roof:shape` 10,020,356, `roof:colour` 2,819,162, `building:colour` 1,540,935 | Received. The roof shape is stored but not used. | Simple roof forms. The gain depends on the city: 22% of buildings in a Berlin sample have a roof shape, but 1.5% around Emmendingen. |
| 13 | Doors where entrances are mapped | `entrance=yes` 3,098,127, `entrance=main` 1,048,170 | Not received. Doors are placed by rule. | Our own OpenStreetMap request, then a rule that puts the door at the mapped point. |
| 14 | Speed humps, traffic islands and picnic tables | `traffic_calming=bump` 495,585, `traffic_calming=hump` 434,865, `traffic_calming=island` 114,918, `leisure=picnic_table` 516,402 | Not received. | Our own OpenStreetMap request, then small models. Humps can reuse our raised crossing table. |
| 15 | Building parts, where there is no LiDAR | `building:part=*` 5,052,847 | Received, but not read. The whole footprint becomes one shape. | Parts drawn as the geometry of their building, which keeps its ID (ADR 0154). The gain depends on the city: 98% of the parts in a Manhattan sample have a height, but few in Wellington do. |
| 16 | Golf courses, marinas and bus stations in more detail | `golf=pin` 183,549, `leisure=marina` 32,114, `amenity=bus_station` 68,093 | A golf course and a marina are only a ground colour. Bus stations are received, but not drawn. | Raised greens, sunken bunkers and flags; pontoons in marinas; paving for bus stations. |

Common, but not suggested:

- **Solar panels**, most of `power=generator`: small and flat.
- **Kerbs** (`barrier=kerb`): the style can already put kerbs along every street.
- **Manholes, railway switches, survey and pipeline markers:** too small to see.

## Tags with a physical form

The 474 tags with at least 10,000 uses: 134 drawn, 16 shown from other data, 30 partly drawn, 35 optional, off by default, 104 received, not drawn, 155 not received. The last column gives the row of the table above. “Not received” means that Overture, our source, leaves the tag out, or brings it only on an object that has another main tag too.

| Tag | Uses | What we do | Layer | Next |
| --- | --- | --- | --- | --- |
| `building=*` | 718,611,702 | Drawn | Buildings |  |
| `highway=residential` | 70,321,849 | Drawn | Transport |  |
| `highway=service` | 67,079,318 | Drawn | Transport |  |
| `natural=tree` | 35,590,765 | Shown from other data | Vegetation | 9 |
| `highway=footway` | 33,967,900 | Drawn | Transport |  |
| `highway=track` | 30,408,394 | Drawn | Transport |  |
| `waterway=stream` | 29,980,004 | Drawn | Water |  |
| `natural=water` | 24,009,454 | Drawn | Water |  |
| `power=pole` | 21,608,351 | Optional, off by default | Furniture |  |
| `power=tower` | 18,780,839 | Received, not drawn |  | 3 |
| `highway=unclassified` | 18,647,607 | Drawn | Transport |  |
| `highway=path` | 16,791,764 | Drawn | Transport |  |
| `highway=crossing` | 13,971,861 | Optional, off by default | Transport |  |
| `natural=wood` | 12,884,929 | Drawn | Terrain |  |
| `landuse=farmland` | 12,069,131 | Drawn | Terrain |  |
| `landuse=residential` | 10,906,316 | Drawn | Terrain |  |
| `barrier=fence` | 9,909,933 | Drawn | Barriers |  |
| `highway=tertiary` | 9,280,030 | Drawn | Transport |  |
| `footway=sidewalk` | 8,911,621 | Drawn | Transport |  |
| `landuse=grass` | 7,864,655 | Drawn | Terrain |  |
| `amenity=parking` | 7,026,276 | Drawn | Terrain |  |
| `highway=street_lamp` | 6,989,639 | Optional, off by default | Furniture |  |
| `barrier=gate` | 6,928,792 | Optional, off by default | Furniture | 1 |
| `power=generator` | 6,911,551 | Received, not drawn |  |  |
| `footway=crossing` | 6,356,439 | Drawn | Transport |  |
| `barrier=wall` | 6,350,396 | Drawn | Barriers |  |
| `landuse=forest` | 6,214,766 | Drawn | Terrain |  |
| `highway=secondary` | 5,950,229 | Drawn | Transport |  |
| `natural=scrub` | 5,909,844 | Drawn | Terrain |  |
| `landuse=meadow` | 5,700,865 | Drawn | Terrain |  |
| `natural=wetland` | 5,413,179 | Drawn | Terrain |  |
| `amenity=parking_space` | 5,261,126 | Drawn | Terrain |  |
| `waterway=ditch` | 5,085,420 | Drawn | Water |  |
| `building:part=*` | 5,052,847 | Received, not drawn |  | 15 |
| `barrier=hedge` | 4,473,442 | Drawn | Barriers |  |
| `public_transport=platform` | 4,268,781 | Optional, off by default | Furniture |  |
| `highway=bus_stop` | 4,260,260 | Optional, off by default | Furniture |  |
| `highway=primary` | 4,183,440 | Drawn | Transport |  |
| `amenity=bench` | 3,509,364 | Optional, off by default | Furniture |  |
| `barrier=kerb` | 3,310,089 | Received, not drawn |  |  |
| `leisure=swimming_pool` | 3,136,796 | Drawn | Water |  |
| `entrance=yes` | 3,098,127 | Not received |  | 13 |
| `leisure=pitch` | 2,919,308 | Partly drawn | Terrain | 2 |
| `railway=rail` | 2,860,764 | Drawn | Transport |  |
| `emergency=fire_hydrant` | 2,598,635 | Optional, off by default | Furniture | 1 |
| `highway=stop` | 2,591,329 | Optional, off by default | Furniture |  |
| `natural=grassland` | 2,432,549 | Drawn | Terrain |  |
| `highway=living_street` | 2,371,630 | Drawn | Transport |  |
| `highway=cycleway` | 2,296,354 | Drawn | Transport |  |
| `highway=steps` | 2,182,293 | Partly drawn | Transport |  |
| `natural=tree_row` | 2,180,863 | Shown from other data | Vegetation | 9 |
| `waterway=river` | 2,088,676 | Drawn | Water |  |
| `highway=traffic_signals` | 2,047,130 | Optional, off by default | Furniture | 1 |
| `highway=trunk` | 2,033,367 | Drawn | Transport |  |
| `waterway=drain` | 1,930,716 | Drawn | Water |  |
| `landuse=orchard` | 1,926,728 | Drawn | Terrain |  |
| `highway=give_way` | 1,750,055 | Optional, off by default | Furniture |  |
| `power=minor_line` | 1,719,174 | Optional, off by default | Furniture | 1 |
| `landuse=farmyard` | 1,666,873 | Drawn | Terrain |  |
| `public_transport=stop_position` | 1,651,781 | Received, not drawn |  |  |
| `ford=yes` | 1,630,980 | Not received |  |  |
| `leisure=garden` | 1,613,850 | Drawn | Terrain |  |
| `tourism=information` | 1,551,129 | Optional, off by default | Furniture |  |
| `landuse=industrial` | 1,486,998 | Drawn | Terrain |  |
| `amenity=school` | 1,458,508 | Drawn | Terrain |  |
| `highway=motorway` | 1,399,572 | Drawn | Transport |  |
| `natural=bare_rock` | 1,366,803 | Drawn | Terrain |  |
| `leisure=park` | 1,312,637 | Drawn | Terrain |  |
| `natural=coastline` | 1,300,780 | Shown from other data | Terrain |  |
| `amenity=waste_basket` | 1,295,378 | Optional, off by default | Furniture |  |
| `railway=switch` | 1,274,350 | Not received |  |  |
| `power=line` | 1,207,534 | Optional, off by default | Furniture | 3 |
| `indoor=*` | 1,137,658 | Not received |  |  |
| `natural=peak` | 1,123,756 | Shown from other data | Terrain |  |
| `natural=cliff` | 1,067,398 | Shown from other data | Terrain |  |
| `junction=roundabout` | 1,057,957 | Drawn | Transport |  |
| `barrier=bollard` | 1,055,835 | Optional, off by default | Furniture |  |
| `leisure=playground` | 1,029,897 | Drawn | Terrain |  |
| `railway=level_crossing` | 1,008,209 | Not received |  |  |
| `amenity=bicycle_parking` | 973,330 | Optional, off by default | Furniture |  |
| `highway=motorway_link` | 929,929 | Drawn | Transport |  |
| `man_made=storage_tank` | 908,963 | Received, not drawn |  | 5 |
| `power=substation` | 903,700 | Received, not drawn |  |  |
| `highway=pedestrian` | 897,560 | Drawn | Transport |  |
| `landuse=vineyard` | 891,581 | Drawn | Terrain |  |
| `waterway=canal` | 822,943 | Drawn | Water |  |
| `man_made=pier` | 763,597 | Received, not drawn |  | 6 |
| `golf=bunker` | 761,309 | Drawn | Terrain |  |
| `barrier=retaining_wall` | 751,509 | Drawn | Barriers |  |
| `golf=tee` | 741,730 | Drawn | Terrain |  |
| `seamark:type=*` | 728,966 | Not received |  |  |
| `amenity=shelter` | 708,029 | Partly drawn | Buildings |  |
| `natural=heath` | 637,651 | Drawn | Terrain |  |
| `man_made=cutline` | 629,689 | Received, not drawn |  |  |
| `landuse=commercial` | 614,975 | Drawn | Terrain |  |
| `amenity=recycling` | 612,688 | Optional, off by default | Furniture |  |
| `landuse=cemetery` | 609,732 | Drawn | Terrain |  |
| `man_made=surveillance` | 607,903 | Not received |  |  |
| `natural=sand` | 602,482 | Drawn | Terrain |  |
| `barrier=lift_gate` | 598,713 | Optional, off by default | Furniture |  |
| `highway=trunk_link` | 597,633 | Drawn | Transport |  |
| `man_made=manhole` | 543,802 | Received, not drawn |  |  |
| `man_made=mast` | 541,397 | Received, not drawn |  | 5 |
| `railway=signal` | 533,779 | Not received |  |  |
| `amenity=toilets` | 532,855 | Received, not drawn |  |  |
| `historic=memorial` | 529,702 | Not received |  |  |
| `leisure=picnic_table` | 516,402 | Not received |  | 14 |
| `area:highway=*` | 504,529 | Not received |  |  |
| `landuse=allotments` | 503,722 | Drawn | Terrain |  |
| `highway=primary_link` | 502,738 | Drawn | Transport |  |
| `traffic_calming=bump` | 495,585 | Not received |  | 14 |
| `landcover=*` | 488,040 | Not received |  |  |
| `power=catenary_mast` | 476,586 | Received, not drawn |  |  |
| `man_made=utility_pole` | 467,616 | Received, not drawn |  |  |
| `man_made=tower` | 467,181 | Received, not drawn |  | 5 |
| `railway=abandoned` | 445,912 | Received, not drawn | Transport |  |
| `highway=construction` | 441,209 | Received, not drawn | Transport |  |
| `man_made=water_well` | 440,294 | Optional, off by default | Furniture |  |
| `traffic_calming=hump` | 434,865 | Not received |  | 14 |
| `landuse=retail` | 430,825 | Drawn | Terrain |  |
| `amenity=post_box` | 418,126 | Optional, off by default | Furniture |  |
| `natural=scree` | 409,986 | Drawn | Terrain |  |
| `golf=green` | 397,228 | Drawn | Terrain |  |
| `man_made=pipeline` | 390,583 | Received, not drawn |  |  |
| `highway=secondary_link` | 389,423 | Drawn | Transport |  |
| `amenity=vending_machine` | 379,714 | Optional, off by default | Furniture |  |
| `tourism=artwork` | 379,263 | Received, not drawn |  | 10 |
| `man_made=silo` | 378,873 | Received, not drawn |  | 5 |
| `amenity=drinking_water` | 373,986 | Optional, off by default | Furniture |  |
| `playground=*` | 373,026 | Not received |  |  |
| `man_made=embankment` | 371,624 | Not received |  |  |
| `man_made=petroleum_well` | 348,234 | Not received |  |  |
| `piste:type=*` | 347,214 | Received, not drawn |  |  |
| `man_made=bridge` | 346,402 | Partly drawn | Transport |  |
| `amenity=kindergarten` | 343,521 | Drawn | Terrain |  |
| `man_made=street_cabinet` | 341,023 | Optional, off by default | Furniture |  |
| `traffic_calming=table` | 338,964 | Optional, off by default | Transport |  |
| `golf=fairway` | 334,167 | Drawn | Terrain |  |
| `power=portal` | 332,732 | Received, not drawn |  | 3 |
| `amenity=waste_disposal` | 328,823 | Optional, off by default | Furniture |  |
| `natural=shrub` | 322,350 | Received, not drawn |  |  |
| `amenity=hunting_stand` | 315,141 | Not received |  |  |
| `embankment=yes` | 303,889 | Not received |  |  |
| `entrance=home` | 299,499 | Not received |  |  |
| `aeroway=taxiway` | 296,882 | Received, not drawn |  | 4 |
| `amenity=parking_entrance` | 291,541 | Received, not drawn |  |  |
| `natural=spring` | 288,423 | Partly drawn | Water |  |
| `railway=buffer_stop` | 284,376 | Not received |  |  |
| `cycleway=crossing` | 283,055 | Drawn | Transport |  |
| `highway=tertiary_link` | 282,410 | Drawn | Transport |  |
| `landuse=construction` | 279,378 | Drawn | Terrain |  |
| `natural=ridge` | 276,768 | Shown from other data | Terrain |  |
| `landuse=basin` | 275,906 | Drawn | Water |  |
| `waterway=dam` | 275,578 | Received, not drawn |  |  |
| `residential=apartments` | 273,224 | Drawn | Terrain |  |
| `leisure=sports_centre` | 272,316 | Partly drawn | Buildings |  |
| `tourism=viewpoint` | 268,093 | Received, not drawn |  |  |
| `power=transformer` | 267,173 | Received, not drawn |  |  |
| `manhole=drain` | 266,695 | Received, not drawn |  |  |
| `railway=milestone` | 261,593 | Not received |  |  |
| `landuse=quarry` | 256,551 | Drawn | Terrain |  |
| `natural=beach` | 252,064 | Drawn | Terrain |  |
| `natural=rock` | 251,171 | Drawn | Terrain |  |
| `highway=milestone` | 251,068 | Received, not drawn |  |  |
| `aeroway=navigationaid` | 247,377 | Not received |  |  |
| `amenity=atm` | 245,850 | Received, not drawn |  |  |
| `man_made=works` | 245,479 | Drawn | Terrain |  |
| `historic=wayside_cross` | 244,055 | Not received |  |  |
| `barrier=guard_rail` | 243,600 | Drawn | Barriers |  |
| `highway=motorway_junction` | 241,851 | Received, not drawn |  |  |
| `historic=archaeological_site` | 237,586 | Not received |  |  |
| `golf=cartpath` | 237,021 | Drawn | Transport |  |
| `railway=crossing` | 230,563 | Optional, off by default | Transport |  |
| `amenity=clinic` | 226,096 | Drawn | Terrain |  |
| `barrier=block` | 220,362 | Optional, off by default | Furniture |  |
| `amenity=charging_station` | 219,529 | Optional, off by default | Furniture |  |
| `amenity=hospital` | 218,646 | Drawn | Terrain |  |
| `man_made=flagpole` | 216,374 | Not received |  |  |
| `amenity=doctors` | 213,064 | Drawn | Terrain |  |
| `public_transport=station` | 205,622 | Received, not drawn |  |  |
| `amenity=fountain` | 205,507 | Received, not drawn |  | 10 |
| `traffic_sign=maxspeed` | 200,871 | Not received |  |  |
| `railway=platform` | 197,821 | Received, not drawn |  | 7 |
| `railway=disused` | 197,351 | Drawn | Transport |  |
| `landuse=recreation_ground` | 195,809 | Drawn | Terrain |  |
| `power=cable` | 193,736 | Received, not drawn |  |  |
| `highway=platform` | 192,508 | Received, not drawn |  | 7 |
| `historic=ruins` | 192,265 | Not received |  |  |
| `footway=traffic_island` | 185,175 | Drawn | Transport |  |
| `landuse=reservoir` | 183,726 | Drawn | Water |  |
| `emergency=defibrillator` | 183,581 | Not received |  |  |
| `golf=pin` | 183,549 | Not received |  | 16 |
| `historic=wayside_shrine` | 177,197 | Not received |  |  |
| `power=switch` | 176,597 | Received, not drawn |  |  |
| `man_made=water_tower` | 171,115 | Received, not drawn |  | 5 |
| `power=plant` | 171,072 | Received, not drawn |  |  |
| `tourism=picnic_site` | 169,898 | Not received |  |  |
| `entrance=garage` | 169,584 | Not received |  |  |
| `landuse=flowerbed` | 169,360 | Drawn | Terrain |  |
| `leisure=track` | 169,291 | Drawn | Terrain |  |
| `railway=stop` | 167,748 | Received, not drawn |  |  |
| `landuse=religious` | 167,299 | Received, not drawn |  |  |
| `cemetery=grave` | 165,804 | Not received |  |  |
| `landuse=brownfield` | 164,513 | Drawn | Terrain |  |
| `barrier=yes` | 159,782 | Received, not drawn |  |  |
| `amenity=grave_yard` | 159,657 | Drawn | Terrain |  |
| `tourism=camp_site` | 159,492 | Received, not drawn |  |  |
| `waterway=weir` | 157,386 | Received, not drawn |  |  |
| `barrier=cycle_barrier` | 156,259 | Optional, off by default | Furniture |  |
| `leisure=nature_reserve` | 152,469 | Received, not drawn |  |  |
| `footway=link` | 149,272 | Drawn | Transport |  |
| `tourism=camp_pitch` | 148,564 | Not received |  |  |
| `aerialway=pylon` | 147,840 | Received, not drawn |  |  |
| `barrier=swing_gate` | 134,795 | Received, not drawn |  |  |
| `aeroway=parking_position` | 134,097 | Not received |  |  |
| `waterway=rapids` | 128,814 | Not received |  |  |
| `landuse=greenhouse_horticulture` | 127,912 | Drawn | Terrain |  |
| `amenity=car_wash` | 127,729 | Not received |  |  |
| `highway=bridleway` | 124,486 | Drawn | Transport |  |
| `advertising=billboard` | 122,978 | Not received |  |  |
| `man_made=chimney` | 119,949 | Partly drawn | Buildings |  |
| `railway=tram` | 119,481 | Partly drawn | Transport |  |
| `natural=glacier` | 118,523 | Received, not drawn |  |  |
| `traffic_calming=island` | 114,918 | Not received |  | 14 |
| `military=bunker` | 110,621 | Received, not drawn |  |  |
| `natural=shrubbery` | 108,352 | Drawn | Terrain |  |
| `amenity=parcel_locker` | 108,135 | Not received |  |  |
| `natural=reef` | 107,413 | Received, not drawn |  |  |
| `leisure=fitness_station` | 106,679 | Not received |  |  |
| `railway=tram_level_crossing` | 104,803 | Optional, off by default | Transport |  |
| `railway=station` | 104,289 | Received, not drawn |  |  |
| `barrier=entrance` | 104,027 | Received, not drawn |  |  |
| `landuse=aquaculture` | 103,722 | Received, not drawn |  |  |
| `barrier=stile` | 103,542 | Received, not drawn |  |  |
| `landuse=railway` | 102,813 | Drawn | Terrain |  |
| `railway=tram_crossing` | 102,412 | Optional, off by default | Transport |  |
| `attraction=*` | 101,733 | Not received |  |  |
| `railway=subway` | 101,694 | Partly drawn | Transport |  |
| `memorial=plaque` | 99,521 | Not received |  |  |
| `landuse=garages` | 99,296 | Drawn | Terrain |  |
| `historic=boundary_stone` | 98,823 | Not received |  |  |
| `barrier=cattle_grid` | 98,779 | Received, not drawn |  |  |
| `natural=stone` | 97,908 | Drawn | Terrain |  |
| `landuse=military` | 97,456 | Received, not drawn |  |  |
| `landuse=greenfield` | 96,459 | Drawn | Terrain |  |
| `amenity=bicycle_rental` | 95,861 | Received, not drawn |  |  |
| `footway=access_aisle` | 95,157 | Drawn | Transport |  |
| `man_made=wastewater_plant` | 94,000 | Partly drawn | Buildings |  |
| `leisure=outdoor_seating` | 92,880 | Not received |  |  |
| `natural=bay` | 92,578 | Drawn | Water |  |
| `landuse=village_green` | 91,019 | Drawn | Terrain |  |
| `landuse=plant_nursery` | 90,974 | Drawn | Terrain |  |
| `waterway=waterfall` | 90,896 | Partly drawn | Water |  |
| `natural=shingle` | 90,179 | Drawn | Terrain |  |
| `barrier=ditch` | 88,641 | Received, not drawn |  |  |
| `highway=corridor` | 86,454 | Not received |  |  |
| `man_made=clearcut` | 86,063 | Not received |  |  |
| `power=terminal` | 85,416 | Received, not drawn |  |  |
| `memorial=war_memorial` | 85,359 | Not received |  |  |
| `man_made=water_tap` | 83,093 | Optional, off by default | Furniture |  |
| `natural=saddle` | 81,668 | Shown from other data | Terrain |  |
| `highway=speed_camera` | 80,211 | Not received |  |  |
| `entrance=service` | 80,190 | Not received |  |  |
| `golf=rough` | 78,443 | Drawn | Terrain |  |
| `aeroway=hangar` | 77,557 | Partly drawn | Buildings |  |
| `manhole=sewer` | 77,505 | Received, not drawn |  |  |
| `landuse=logging` | 76,787 | Not received |  |  |
| `man_made=bunker_silo` | 76,573 | Not received |  |  |
| `historic=tomb` | 75,661 | Not received |  |  |
| `emergency=phone` | 74,772 | Not received |  |  |
| `amenity=telephone` | 73,872 | Not received |  |  |
| `natural=cave_entrance` | 73,723 | Received, not drawn |  |  |
| `amenity=college` | 72,736 | Drawn | Terrain |  |
| `historic=monument` | 72,373 | Partly drawn | Buildings |  |
| `aeroway=helipad` | 71,935 | Received, not drawn |  |  |
| `traffic_calming=cushion` | 69,811 | Not received |  |  |
| `leisure=slipway` | 69,172 | Not received |  |  |
| `amenity=bus_station` | 68,093 | Received, not drawn |  | 16 |
| `man_made=cairn` | 67,269 | Optional, off by default | Furniture |  |
| `aeroway=runway` | 67,020 | Received, not drawn |  | 4 |
| `man_made=breakwater` | 66,674 | Received, not drawn |  | 6 |
| `man_made=monitoring_station` | 65,620 | Not received |  |  |
| `man_made=reservoir_covered` | 65,375 | Received, not drawn |  |  |
| `power=heliostat` | 65,107 | Not received |  |  |
| `natural=hill` | 64,539 | Shown from other data | Terrain |  |
| `barrier=toll_booth` | 64,386 | Received, not drawn |  |  |
| `natural=valley` | 64,227 | Shown from other data | Terrain |  |
| `leisure=bleachers` | 63,237 | Not received |  |  |
| `barrier=wicket_gate` | 62,773 | Received, not drawn |  |  |
| `barrier=city_wall` | 62,507 | Drawn | Barriers |  |
| `natural=cape` | 61,794 | Shown from other data | Terrain |  |
| `man_made=beehive` | 60,839 | Not received |  |  |
| `highway=elevator` | 60,367 | Not received |  |  |
| `junction=circular` | 60,147 | Drawn | Transport |  |
| `traffic_calming=rumble_strip` | 59,808 | Not received |  |  |
| `landuse=landfill` | 59,188 | Drawn | Terrain |  |
| `amenity=university` | 58,581 | Drawn | Terrain |  |
| `railway=narrow_gauge` | 57,588 | Drawn | Transport |  |
| `memorial=stolperstein` | 57,012 | Not received |  |  |
| `golf=water_hazard` | 56,692 | Drawn | Terrain |  |
| `natural=sinkhole` | 56,380 | Not received |  |  |
| `historic=castle` | 54,988 | Partly drawn | Buildings |  |
| `man_made=antenna` | 54,881 | Received, not drawn |  |  |
| `railway=tram_stop` | 54,876 | Received, not drawn |  |  |
| `railway=subway_entrance` | 54,542 | Not received |  |  |
| `historic=charcoal_pile` | 53,584 | Shown from other data | Terrain |  |
| `man_made=planter` | 53,054 | Not received |  |  |
| `golf=path` | 52,981 | Drawn | Transport |  |
| `man_made=groyne` | 52,662 | Not received |  |  |
| `leisure=stadium` | 52,311 | Drawn | Terrain |  |
| `leisure=firepit` | 52,225 | Not received |  |  |
| `power=insulator` | 50,678 | Received, not drawn |  |  |
| `amenity=letter_box` | 50,020 | Not received |  |  |
| `amenity=public_bookcase` | 49,753 | Not received |  |  |
| `barrier=kissing_gate` | 49,318 | Received, not drawn |  |  |
| `aeroway=apron` | 49,174 | Received, not drawn |  | 4 |
| `barrier=chain` | 48,908 | Received, not drawn |  |  |
| `amenity=motorcycle_parking` | 48,590 | Received, not drawn |  |  |
| `traffic_calming=choker` | 48,551 | Not received |  |  |
| `allotments=plot` | 48,457 | Not received |  |  |
| `amenity=bbq` | 48,449 | Not received |  |  |
| `man_made=charge_point` | 47,446 | Optional, off by default | Furniture |  |
| `path=crossing` | 47,310 | Drawn | Transport |  |
| `man_made=water_works` | 47,107 | Partly drawn | Buildings |  |
| `highway=raceway` | 46,926 | Not received |  |  |
| `barrier=jersey_barrier` | 46,588 | Received, not drawn |  |  |
| `aeroway=aerodrome` | 46,368 | Received, not drawn |  |  |
| `landuse=education` | 46,302 | Drawn | Terrain |  |
| `cemetery=sector` | 45,687 | Drawn | Terrain |  |
| `emergency=water_tank` | 45,561 | Received, not drawn |  |  |
| `railway=light_rail` | 45,369 | Partly drawn | Transport |  |
| `pipeline=substation` | 44,209 | Partly drawn | Buildings |  |
| `railway=construction` | 43,860 | Received, not drawn | Transport |  |
| `aeroway=holding_position` | 43,422 | Not received |  |  |
| `amenity=loading_dock` | 43,280 | Not received |  |  |
| `amenity=water_point` | 43,042 | Not received |  |  |
| `amenity=grit_bin` | 42,287 | Not received |  |  |
| `highway=busway` | 41,111 | Not received |  |  |
| `natural=fell` | 40,695 | Drawn | Terrain |  |
| `highway=traffic_mirror` | 40,050 | Not received |  |  |
| `man_made=cross` | 40,016 | Not received |  |  |
| `leisure=golf_course` | 39,787 | Partly drawn | Terrain |  |
| `man_made=pumping_station` | 39,689 | Partly drawn | Buildings |  |
| `man_made=dyke` | 39,236 | Not received |  |  |
| `memorial=statue` | 39,062 | Not received |  |  |
| `highway=road` | 38,984 | Drawn | Transport |  |
| `amenity=shower` | 38,442 | Not received |  |  |
| `amenity=ferry_terminal` | 37,977 | Received, not drawn |  |  |
| `military=trench` | 37,070 | Received, not drawn |  |  |
| `natural=crevasse` | 36,945 | Shown from other data | Terrain |  |
| `amenity=clock` | 36,496 | Not received |  |  |
| `tourism=caravan_site` | 36,325 | Not received |  |  |
| `aerialway=station` | 36,318 | Received, not drawn |  |  |
| `amenity=driving_school` | 36,148 | Drawn | Terrain |  |
| `man_made=gantry` | 36,000 | Not received |  |  |
| `footway=residential` | 35,861 | Drawn | Transport |  |
| `railway=halt` | 34,559 | Received, not drawn |  |  |
| `landuse=static_caravan` | 33,468 | Drawn | Terrain |  |
| `pipeline=valve` | 32,391 | Not received |  |  |
| `man_made=kiln` | 32,190 | Not received |  |  |
| `leisure=marina` | 32,114 | Partly drawn | Terrain | 16 |
| `memorial=stele` | 31,945 | Not received |  |  |
| `advertising=poster_box` | 31,938 | Not received |  |  |
| `leisure=dog_park` | 31,688 | Drawn | Terrain |  |
| `advertising=column` | 31,591 | Not received |  |  |
| `traffic_calming=chicane` | 31,163 | Not received |  |  |
| `amenity=watering_place` | 31,085 | Not received |  |  |
| `leisure=common` | 30,516 | Not received |  |  |
| `waterway=tidal_channel` | 29,973 | Drawn | Water |  |
| `barrier=height_restrictor` | 29,161 | Received, not drawn |  |  |
| `advertising=board` | 28,826 | Not received |  |  |
| `natural=mud` | 28,751 | Not received |  |  |
| `amenity=trolley_bay` | 28,345 | Not received |  |  |
| `entrance=secondary` | 28,312 | Not received |  |  |
| `telecom=connection_point` | 26,531 | Not received |  |  |
| `emergency=siren` | 26,500 | Received, not drawn |  |  |
| `memorial=stone` | 26,429 | Not received |  |  |
| `leisure=resort` | 26,367 | Drawn | Terrain |  |
| `waterway=lock_gate` | 24,689 | Not received |  |  |
| `man_made=pond` | 24,485 | Not received |  |  |
| `man_made=goods_conveyor` | 24,366 | Received, not drawn |  |  |
| `amenity=bicycle_repair_station` | 24,279 | Not received |  |  |
| `natural=earth_bank` | 23,867 | Shown from other data | Terrain |  |
| `man_made=crane` | 23,756 | Not received |  |  |
| `man_made=adit` | 23,583 | Not received |  |  |
| `natural=gully` | 23,374 | Shown from other data | Terrain |  |
| `pipeline=marker` | 22,137 | Not received |  |  |
| `historic=shieling` | 22,075 | Not received |  |  |
| `footway=path` | 21,874 | Drawn | Transport |  |
| `aeroway=gate` | 21,835 | Received, not drawn |  |  |
| `landuse=salt_pond` | 21,779 | Drawn | Water |  |
| `emergency=fire_extinguisher` | 21,626 | Not received |  |  |
| `footway=alley` | 21,397 | Drawn | Transport |  |
| `historic=manor` | 21,301 | Partly drawn | Buildings |  |
| `historic=citywalls` | 21,208 | Partly drawn | Barriers |  |
| `aeroway=taxilane` | 20,485 | Received, not drawn |  |  |
| `natural=tree_group` | 20,473 | Not received |  |  |
| `historic=bomb_crater` | 20,393 | Shown from other data | Terrain |  |
| `emergency=suction_point` | 20,346 | Not received |  |  |
| `man_made=gasometer` | 19,761 | Received, not drawn |  |  |
| `golf=lateral_water_hazard` | 19,606 | Drawn | Terrain |  |
| `man_made=advertising` | 19,506 | Not received |  |  |
| `railway=derail` | 19,486 | Not received |  |  |
| `amenity=lounger` | 19,302 | Not received |  |  |
| `industrial=depot` | 19,156 | Drawn | Terrain |  |
| `man_made=mineshaft` | 19,089 | Not received |  |  |
| `ford=stepping_stones` | 18,958 | Not received |  |  |
| `advertising=totem` | 18,765 | Not received |  |  |
| `waterway=link` | 18,573 | Not received |  |  |
| `barrier=turnstile` | 17,800 | Received, not drawn |  |  |
| `tourism=wilderness_hut` | 17,275 | Partly drawn | Buildings |  |
| `barrier=sliding_gate` | 17,022 | Received, not drawn |  |  |
| `waterway=drystream` | 16,989 | Not received |  |  |
| `emergency=life_ring` | 16,915 | Not received |  |  |
| `barrier=handrail` | 16,690 | Received, not drawn |  |  |
| `entrance=exit` | 16,674 | Not received |  |  |
| `military=barracks` | 16,502 | Received, not drawn |  |  |
| `barrier=log` | 16,501 | Received, not drawn |  |  |
| `man_made=lamp` | 15,954 | Not received |  |  |
| `amenity=ticket_validator` | 15,664 | Not received |  |  |
| `man_made=avalanche_protection` | 15,655 | Not received |  |  |
| `railway=platform_edge` | 15,651 | Not received |  |  |
| `man_made=lighthouse` | 15,504 | Partly drawn | Buildings |  |
| `leisure=beach_resort` | 15,420 | Drawn | Terrain |  |
| `railway=miniature` | 15,092 | Partly drawn | Transport |  |
| `railway=train_station_entrance` | 15,006 | Not received |  |  |
| `man_made=watermill` | 14,943 | Partly drawn | Buildings |  |
| `manhole=telecom` | 14,656 | Received, not drawn |  |  |
| `residential=trailer_park` | 14,504 | Drawn | Terrain |  |
| `memorial=bust` | 14,310 | Not received |  |  |
| `natural=tree_stump` | 14,294 | Not received |  |  |
| `tourism=alpine_hut` | 14,276 | Partly drawn | Buildings |  |
| `amenity=music_school` | 14,230 | Drawn | Terrain |  |
| `man_made=ceremonial_gate` | 14,175 | Not received |  |  |
| `aeroway=jet_bridge` | 14,117 | Partly drawn | Transport |  |
| `waterway=artificial` | 13,969 | Not received |  |  |
| `amenity=compressed_air` | 13,961 | Not received |  |  |
| `amenity=payment_terminal` | 13,956 | Not received |  |  |
| `traffic_calming=yes` | 13,826 | Not received |  |  |
| `leisure=water_park` | 13,408 | Received, not drawn |  |  |
| `waterway=pressurised` | 13,210 | Received, not drawn |  |  |
| `power=catenary_portal` | 12,905 | Not received |  |  |
| `amenity=weighbridge` | 12,847 | Not received |  |  |
| `man_made=clarifier` | 12,674 | Drawn | Water |  |
| `railway=signal_box` | 12,674 | Partly drawn | Buildings |  |
| `amenity=lavoir` | 12,649 | Not received |  |  |
| `man_made=windmill` | 12,648 | Partly drawn | Buildings |  |
| `industrial=scrap_yard` | 12,346 | Drawn | Terrain |  |
| `man_made=snow_cannon` | 12,185 | Not received |  |  |
| `traffic_calming=dip` | 12,021 | Not received |  |  |
| `man_made=flare` | 12,007 | Not received |  |  |
| `disc_golf=tee` | 11,748 | Not received |  |  |
| `disc_golf=basket` | 11,728 | Not received |  |  |
| `amenity=sanitary_dump_station` | 11,711 | Not received |  |  |
| `landuse=animal_keeping` | 11,615 | Drawn | Terrain |  |
| `advertising=sign` | 11,579 | Not received |  |  |
| `man_made=dolphin` | 11,550 | Not received |  |  |
| `man_made=beacon` | 11,531 | Not received |  |  |
| `aeroway=windsock` | 11,470 | Not received |  |  |
| `ceremonial_gate=torii` | 11,458 | Not received |  |  |
| `tourism=theme_park` | 11,240 | Received, not drawn |  |  |
| `power=compensator` | 11,235 | Not received |  |  |
| `waterway=milestone` | 11,079 | Received, not drawn |  |  |
| `traffic_calming=median` | 11,073 | Not received |  |  |
| `manhole=water` | 11,062 | Received, not drawn |  |  |
| `leisure=miniature_golf` | 11,055 | Not received |  |  |
| `man_made=satellite_dish` | 11,024 | Not received |  |  |
| `roller_coaster=track` | 11,010 | Received, not drawn |  |  |
| `barrier=hampshire_gate` | 10,429 | Received, not drawn |  |  |
| `aeroway=terminal` | 10,412 | Received, not drawn |  |  |
| `natural=volcano` | 10,399 | Shown from other data | Terrain |  |
| `highway=traffic_sign` | 10,335 | Not received |  |  |
| `golf=driving_range` | 10,266 | Drawn | Terrain |  |
| `leisure=ice_rink` | 10,253 | Not received |  |  |

## Tags that describe a feature

| Tag | Uses | What we do | Notes |
| --- | --- | --- | --- |
| `height` | 28,694,471 | Used | Set the height where there is no LiDAR or surface model. |
| `building:levels` | 44,777,236 | Used | Set the height where there is no LiDAR or surface model. |
| `roof:shape` | 10,020,356 | Stored, not used | Stored in the features table, but the roof is built from LiDAR or as a simple block. |
| `roof:height` | 609,805 | Stored, not used | Stored in the features table, but the roof is built from LiDAR or as a simple block. |
| `min_height` | 324,390 | Stored, not used | Stored in the features table, but the roof is built from LiDAR or as a simple block. |
| `building:colour` | 1,540,935 | Not read | Colours and materials come from the aerial photo and the style. |
| `building:material` | 2,614,237 | Not read | Colours and materials come from the aerial photo and the style. |
| `roof:colour` | 2,819,162 | Not read | Colours and materials come from the aerial photo and the style. |
| `roof:material` | 2,579,131 | Not read | Colours and materials come from the aerial photo and the style. |
| `bridge` | 7,446,403 | Used | Bridges get decks. Tunnels are skipped. |
| `tunnel` | 6,113,222 | Used | Bridges get decks. Tunnels are skipped. |
| `layer` | 16,572,461 | Used | Bridges get decks. Tunnels are skipped. |
| `indoor` | 1,137,658 | Used | Indoor, unbuilt and abandoned stretches are left out. A disused railway is drawn. A segment flagged only in its middle is kept whole (ADR 0152). |
| `construction` | 1,025,975 | Used | Indoor, unbuilt and abandoned stretches are left out. A disused railway is drawn. A segment flagged only in its middle is kept whole (ADR 0152). |
| `abandoned` | 175,906 | Used | Indoor, unbuilt and abandoned stretches are left out. A disused railway is drawn. A segment flagged only in its middle is kept whole (ADR 0152). |
| `disused` | 117,519 | Used | Indoor, unbuilt and abandoned stretches are left out. A disused railway is drawn. A segment flagged only in its middle is kept whole (ADR 0152). |
| `width` | 3,981,422 | Used | Overrides the default width of the road type. |
| `surface` | 83,673,756 | Used | Unpaved surfaces get their own colour. |
| `lanes` | 20,420,246 | Used | Used for kerbside parking bays, when the style has them on and the lock has the optional osm.way_tags source (ADR 0131). Lane markings follow the road width. |
| `parking:left` | 228,052 | Used | Used for kerbside parking bays, when the style has them on and the lock has the optional osm.way_tags source (ADR 0131). Lane markings follow the road width. |
| `parking:right` | 226,436 | Used | Used for kerbside parking bays, when the style has them on and the lock has the optional osm.way_tags source (ADR 0131). Lane markings follow the road width. |
| `parking:both` | 616,519 | Used | Used for kerbside parking bays, when the style has them on and the lock has the optional osm.way_tags source (ADR 0131). Lane markings follow the road width. |
| `turn:lanes` | 1,226,240 | Not read | Lane markings follow the road width. Cycle lanes, turn arrows and footpaths beside the road are not drawn from these tags. |
| `lane_markings` | 2,823,823 | Not read | Lane markings follow the road width. Cycle lanes, turn arrows and footpaths beside the road are not drawn from these tags. |
| `cycleway` | 1,334,853 | Not read | Lane markings follow the road width. Cycle lanes, turn arrows and footpaths beside the road are not drawn from these tags. |
| `cycleway:both` | 2,707,173 | Not read | Lane markings follow the road width. Cycle lanes, turn arrows and footpaths beside the road are not drawn from these tags. |
| `cycleway:left` | 665,691 | Not read | Lane markings follow the road width. Cycle lanes, turn arrows and footpaths beside the road are not drawn from these tags. |
| `cycleway:right` | 1,158,899 | Not read | Lane markings follow the road width. Cycle lanes, turn arrows and footpaths beside the road are not drawn from these tags. |
| `sidewalk` | 4,803,681 | Not read | Lane markings follow the road width. Cycle lanes, turn arrows and footpaths beside the road are not drawn from these tags. |
| `crossing:markings` | 12,090,349 | Used | Picks the marking when the crossings option is on. |
| `height` | 28,694,471 | Used | Sets the height of a fence, wall or hedge. |
| `fence_type` | 1,038,017 | Not read | Every fence, and every wall, has the look that the style gives it. |
| `wall` | 12,813,797 | Not read | Every fence, and every wall, has the look that the style gives it. |
| `direction` | 5,626,867 | Used | Turns an object when the furniture option is on. |
| `species` | 2,246,109 | Used | Give a tree its recorded species, with the optional osm.trees source (ADR 0151). |
| `genus` | 1,816,798 | Used | Give a tree its recorded species, with the optional osm.trees source (ADR 0151). |
| `taxon` | 317,310 | Used | Give a tree its recorded species, with the optional osm.trees source (ADR 0151). |
| `leaf_type` | 12,072,124 | Not read | A tree's size and form come from LiDAR or the canopy height model. |
| `leaf_cycle` | 6,687,319 | Not read | A tree's size and form come from LiDAR or the canopy height model. |
| `height` | 28,694,471 | Not read | A tree's size and form come from LiDAR or the canopy height model. |
| `diameter_crown` | 749,943 | Not read | A tree's size and form come from LiDAR or the canopy height model. |
| `historic` | 2,377,261 | Used | Pick a landmark's look, when the style has style packs and the lock has the optional osm.way_tags source (ADR 0133). |
| `castle_type` | 29,505 | Used | Pick a landmark's look, when the style has style packs and the lock has the optional osm.way_tags source (ADR 0133). |
| `start_date` | 19,780,397 | Used | Gives a building's year to the landmark looks when the register has none, with a style pack and the optional osm.way_tags source (locks made from 0.290.3 on). |
| `tower:type` | 913,306 | Not read | Towers are not drawn, and every bridge is a plain deck. |
| `bridge:structure` | 177,912 | Not read | Towers are not drawn, and every bridge is a plain deck. |
| `generator:method` | 6,785,604 | Not read | Generators, such as wind turbines and solar panels, are not drawn. |
| `generator:source` | 6,911,807 | Not read | Generators, such as wind turbines and solar panels, are not drawn. |
| `wetland=mangrove` | 59,973 | Used | Gives mangrove trees their own form. |

## What is left out

- **No physical form:** shops, offices, names, boundaries, routes and traffic rules.
- **Values that only refine another tag,** such as `residential=rural`, `industrial=oil` or `crossing=zebra`, and national sign codes, such as `traffic_sign=DE:240`.
