# OpenStreetMap coverage

Which OpenStreetMap features 3DGeo-Tiles draws, and which it leaves out. This page is generated from [`osm-coverage.json`](osm-coverage.json) by `scripts/catalogue/osm_coverage.py`. Edit the JSON file, not this page.

Checked on 2026-12-31 with version 0.276.0 (commit `6b45eac`), the default style and Overture release 2026-12-16.0. [OpenStreetMap tags by worldwide use](osm-tag-usage.md) has the common ones, most used first, and what to add next.

## Summary

| Status | Meaning | Tags |
| --- | --- | --- |
| Drawn | Drawn by the default style. | 142 |
| Shown from other data | Present in the model, but built from other data such as LiDAR or the terrain model, not from the mapped feature. | 17 |
| Partly drawn | Drawn in part or in simplified form. | 41 |
| Optional, off by default | Supported, but off in the default style. | 35 |
| Received, not drawn | Received from Overture, but not drawn. | 140 |
| Not received | Not found in the Overture data that the project reads. | 216 |
| No physical form | No physical form of its own, such as a business, a label or a boundary. The building is drawn if one is mapped. | 168 |

OpenStreetMap data reaches the project through Overture Maps. Overture’s places layer has no OpenStreetMap data, so shops, cafés and similar points are never received.

## Share of real features drawn

Overture features whose bounding box meets the area, counted by the status of their class. These are upper bounds: points, tunnels and small pieces inside a drawn class are not taken out.

### Christchurch

| Layer | Drawn | Shown from other data | Partly drawn | Optional, off by default | Received, not drawn |
| --- | --- | --- | --- | --- | --- |
| Buildings | 23,432 | 0 | 0 | 0 | 0 |
| Building parts | 0 | 0 | 0 | 0 | 217 |
| Roads and railways | 9,612 | 0 | 129 | 0 | 0 |
| Water | 291 | 0 | 0 | 0 | 0 |
| Land use | 3,570 | 0 | 0 | 0 | 20 |
| Land cover, trees and landforms | 483 | 5,312 | 0 | 0 | 25 |
| Infrastructure and street objects | 4,480 | 0 | 188 | 6,573 | 1,586 |
| **All** | **41,868 (75%)** | **5,312 (9%)** | **317 (1%)** | **6,573 (12%)** | **1,848 (3%)** |

### Zurich

| Layer | Drawn | Shown from other data | Partly drawn | Optional, off by default | Received, not drawn |
| --- | --- | --- | --- | --- | --- |
| Buildings | 5,100 | 0 | 0 | 0 | 0 |
| Building parts | 0 | 0 | 0 | 0 | 323 |
| Roads and railways | 6,114 | 0 | 1,073 | 0 | 0 |
| Water | 42 | 0 | 0 | 0 | 0 |
| Land use | 415 | 0 | 0 | 0 | 0 |
| Land cover, trees and landforms | 31 | 2,720 | 0 | 0 | 51 |
| Infrastructure and street objects | 1,743 | 0 | 317 | 6,011 | 2,838 |
| **All** | **13,445 (50%)** | **2,720 (10%)** | **1,390 (5%)** | **6,011 (22%)** | **3,212 (12%)** |

## Tags by status

### Drawn

Drawn by the default style.

| Key | Values | Notes |
| --- | --- | --- |
| `amenity` | clinic, college, doctors, driving_school, hospital, kindergarten, music_school, school, university | Areas are drawn as garden ground. Points and lines are skipped. |
| `amenity` | grave_yard | Areas are drawn as grass ground. Points and lines are skipped. |
| `amenity` | parking, parking_space | Ground-level car parks are painted on the ground. Multi-storey, rooftop and underground ones are left out. |
| `barrier` | city_wall, fence, guard_rail, hedge, retaining_wall, wall | Mapped lines and area outlines are drawn. Points are skipped. |
| `building` | any | Every footprint of at least 4 m² that is not underground. The building type guides the facade. |
| `cemetery` | sector | Areas are drawn as grass ground. Points and lines are skipped. |
| `cycleway` | crossing | Tunnels are skipped. |
| `footway` | access_aisle, alley, crossing, link, path, residential, sidewalk, traffic_island | Tunnels are skipped. |
| `golf` | driving_range, fairway, green, lateral_water_hazard, rough, tee, water_hazard | Areas are drawn as grass ground. Points and lines are skipped. |
| `golf` | bunker | Areas are drawn as sand ground. Points and lines are skipped. |
| `golf` | cartpath, path | Tunnels are skipped. |
| `highway` | bridleway, cycleway, footway, living_street, motorway, motorway_link, path, pedestrian, primary, primary_link, residential, road, secondary, secondary_link, service, tertiary, tertiary_link, track, trunk, trunk_link, unclassified | Tunnels are skipped. |
| `industrial` | brewery, depot, scrap_yard, slaughterhouse | Areas are drawn as paved ground. Points and lines are skipped. |
| `junction` | circular, roundabout | Drawn as the road it is part of. |
| `landuse` | basin, reservoir, salt_pond\* | Areas and lines are drawn as water surfaces. Points are skipped. |
| `landuse` | brownfield, construction, farmyard, greenfield, landfill | Areas are drawn as bare ground. Points and lines are skipped. |
| `landuse` | allotments, education, flowerbed, greenhouse_horticulture, plant_nursery, residential, static_caravan | Areas are drawn as garden ground. Points and lines are skipped. |
| `landuse` | cemetery, grass, recreation_ground, village_green | Areas are drawn as grass ground. Points and lines are skipped. |
| `landuse` | quarry, railway | Areas are drawn as gravel ground. Points and lines are skipped. |
| `landuse` | animal_keeping, farmland, meadow, orchard, vineyard | Areas are drawn as pasture ground. Points and lines are skipped. |
| `landuse` | commercial, garages, industrial, retail | Areas are drawn as paved ground. Points and lines are skipped. |
| `landuse` | forest | Areas are drawn as woodland ground. Points and lines are skipped. |
| `leisure` | swimming_pool | Areas and lines are drawn as water surfaces. Points are skipped. |
| `leisure` | track | Areas are drawn as bare ground. Points and lines are skipped. |
| `leisure` | garden, schoolyard | Areas are drawn as garden ground. Points and lines are skipped. |
| `leisure` | beach_resort, dog_park, park, playground, resort, stadium | Areas are drawn as grass ground. Points and lines are skipped. |
| `man_made` | clarifier, tailings_pond | Areas and lines are drawn as water surfaces. Points are skipped. |
| `man_made` | works | Areas are drawn as paved ground. Points and lines are skipped. |
| `natural` | bay, strait, water | Areas and lines are drawn as water surfaces. Points are skipped. |
| `natural` | fell, grassland | Areas are drawn as grass ground. Points and lines are skipped. |
| `natural` | bare_rock, rock, scree, shingle, stone | Areas are drawn as gravel ground. Points and lines are skipped. |
| `natural` | beach, sand | Areas are drawn as sand ground. Points and lines are skipped. |
| `natural` | wetland | Areas are drawn as wetland ground. Points and lines are skipped. |
| `natural` | heath, scrub, shrubbery, wood | Areas are drawn as woodland ground. Points and lines are skipped. |
| `path` | crossing | Tunnels are skipped. |
| `railway` | yard | Areas are drawn as gravel ground. Points and lines are skipped. |
| `railway` | disused | Drawn as track (bed, sleepers and rails), because the track is usually still there. Counted in the features QA (ADR 0152). |
| `railway` | narrow_gauge, rail | Tunnels are skipped. |
| `residential` | apartments, trailer_park | Areas are drawn as garden ground. Points and lines are skipped. |
| `waterway` | canal, ditch, dock, drain, fish_pass, river, stream, tidal_channel | Areas and lines are drawn as water surfaces. Points are skipped. |

### Shown from other data

Present in the model, but built from other data such as LiDAR or the terrain model, not from the mapped feature.

| Key | Values | Notes |
| --- | --- | --- |
| `historic` | bomb_crater, charcoal_pile | The terrain shows the shape where the elevation data is fine enough. The mapped feature itself is not read. |
| `natural` | coastline | Shown as land in the terrain. The mapped outline is not used. |
| `natural` | crevasse, earth_bank, gully | The terrain shows the shape where the elevation data is fine enough. The mapped feature itself is not read. |
| `natural` | cape, cliff, hill, peak, peninsula, ridge, saddle, valley, volcano\* | The terrain shows the shape. The mapped feature itself is not read. |
| `natural` | tree | Trees are drawn from LiDAR, or from a canopy height model where there is no LiDAR. Mapped trees add none. With the optional osm.trees source, a mapped tree that names its species or genus gives it to the tree drawn there (ADR 0151). |
| `natural` | tree_row | Trees are drawn from LiDAR, or from a canopy height model where there is no LiDAR. The mapped line is not read. |

### Partly drawn

Drawn in part or in simplified form.

| Key | Values | Notes |
| --- | --- | --- |
| `aeroway` | hangar | Drawn as an ordinary building if it is also mapped as one. This tag is not received, so nothing marks it out. |
| `aeroway` | jet_bridge | The mapped outline is not used. The deck is built from the road or railway that crosses it, without piers. |
| `amenity` | shelter | Drawn as an ordinary building if it is also mapped as one. This tag is not received, so nothing marks it out. |
| `golf` | clubhouse | Drawn as an ordinary building if it is also mapped as one. This tag is not received, so nothing marks it out. |
| `highway` | steps | Drawn as a sloping strip, without individual steps. |
| `historic` | castle, city_gate, fort, manor, monument | Drawn as an ordinary building if it is also mapped as one. This tag is not received, so nothing marks it out. |
| `historic` | citywalls | Drawn where it is also mapped as a barrier. |
| `leisure` | bandstand, sports_centre | Drawn as an ordinary building if it is also mapped as one. This tag is not received, so nothing marks it out. |
| `leisure` | pitch | Only a ground colour: grass, whatever the real surface. No lines. Points and lines are skipped. |
| `leisure` | marina | Only a ground colour: grass. No pontoons. Points and lines are skipped. |
| `leisure` | golf_course | Only a ground colour: grass. Points and lines are skipped. |
| `man_made` | chimney, dovecote, lighthouse, observatory, pumping_station, wastewater_plant, water_works, watermill, windmill | Drawn as an ordinary building if it is also mapped as one. The optional osm.way_tags source fetches this tag (locks made from 0.290.3 on), but no look uses it yet. |
| `man_made` | bridge | The mapped outline is not used. The deck is built from the road or railway that crosses it, without piers. |
| `natural` | geyser\*, hot_spring, spring | Drawn only where it is mapped as a line or an area. Most are points, which are skipped. |
| `pipeline` | substation | Drawn as an ordinary building if it is also mapped as one. This tag is not received, so nothing marks it out. |
| `railway` | signal_box | Drawn as an ordinary building if it is also mapped as one. This tag is not received, so nothing marks it out. |
| `railway` | funicular, light_rail, miniature, monorail, subway, tram | Drawn as ordinary railway track. Tunnels are skipped. |
| `roller_coaster` | station | Drawn as an ordinary building if it is also mapped as one. This tag is not received, so nothing marks it out. |
| `tourism` | alpine_hut, wilderness_hut | Drawn as an ordinary building if it is also mapped as one. This tag is not received, so nothing marks it out. |
| `waterway` | waterfall | Drawn only where it is mapped as a line or an area. Most are points, which are skipped. |

### Optional, off by default

Supported, but off in the default style.

| Key | Values | Notes |
| --- | --- | --- |
| `amenity` | bench, bicycle_parking, charging_station, drinking_water, post_box, recycling, vending_machine, waste_basket, waste_disposal | A model exists. It is placed only when the style has a furniture section. |
| `barrier` | block, cycle_barrier, gate, lift_gate | A model exists. It is placed across the way only when the style has a furniture.gates section. |
| `barrier` | bollard | A model exists. It is placed only when the style has a furniture section. |
| `emergency` | fire_hydrant | A model exists. It is placed only when the style has a furniture section. |
| `highway` | bus_stop | A model exists. It is placed only when the style has a furniture section. |
| `highway` | street_lamp | A model exists. It is placed only when the style has a furniture section. The same section can also place lamps by rule along streets with no mapped lamp nearby. |
| `highway` | give_way, stop | A model exists. The sign is placed only when the style has a furniture.signs section. |
| `highway` | traffic_signals | A model exists. The signal is placed only when the style has a furniture.signals section. |
| `highway` | crossing | Painted only when the style switches crossings on, and only where the marking type is mapped. |
| `man_made` | charge_point, street_cabinet, water_tap | A model exists. It is placed only when the style has a furniture section. |
| `man_made` | cairn | Overture gives a cairn the class information, so a style with a furniture section that names that class places its information board here. |
| `man_made` | water_well | Overture gives a well the class drinking_water, so a style with a furniture section that names that class places its drinking fountain here. |
| `power` | pole | A model exists. It is placed only when the style has a furniture section. |
| `power` | line, minor_line | Wires are drawn between mapped poles that the furniture layer has placed, only when the style has a furniture.wires section. Pylons are not drawn. |
| `public_transport` | platform | A model exists. It is placed only when the style has a furniture section. |
| `railway` | crossing, tram_crossing, tram_level_crossing | Painted only when the style switches crossings on, and only where the marking type is mapped. |
| `tourism` | information | A model exists. It is placed only when the style has a furniture section. |
| `traffic_calming` | table | Painted only when the style switches crossings on, and only where the marking type is mapped. |

### Received, not drawn

Received from Overture, but not drawn.

| Key | Values | Notes |
| --- | --- | --- |
| `aerialway` | cable_car, chair_lift, drag_lift, gondola, goods, j-bar\*, magic_carpet, mixed_lift, platter, pylon, rope_tow, station, t-bar, zip_line |  |
| `aeroway` | aerodrome, apron, gate, helipad, runway, taxilane, taxiway, terminal\* |  |
| `amenity` | atm, bicycle_rental, bus_station, ferry_terminal, fountain, motorcycle_parking, parking_entrance, toilets |  |
| `barrier` | border_control, bump_gate, bus_trap, cable_barrier, cattle_grid, chain, ditch, entrance, full-height_turnstile, hampshire_gate, handrail, height_restrictor, jersey_barrier, kerb, kissing_gate, log, motorcycle_barrier, planter, rope, sally_port, sliding_gate, spikes, stile, toll_booth, turnstile, wicket_gate, yes |  |
| `barrier` | swing_gate | Not drawn, but it opens a gap in a mapped fence, wall or hedge when the style sets barrier.gate_gap_m. |
| `building:part` | any | Overture supplies building parts, but the project does not read them. The whole footprint is still drawn. |
| `emergency` | siren, water_tank |  |
| `highway` | milestone, motorway_junction, platform |  |
| `highway` | construction | Left out: Overture flags it as under construction (ADR 0152). A road built at one end keeps its built part. |
| `landuse` | aquaculture, military, religious, winter_sports | No ground material is assigned, so the area looks like its surroundings. |
| `leisure` | bird_hide |  |
| `leisure` | nature_reserve, water_park | No ground material is assigned, so the area looks like its surroundings. |
| `man_made` | antenna, breakwater, cutline, gasometer, goods_conveyor, manhole, mast, obelisk, pier, pipeline, quay, reservoir_covered, silo, storage_tank, tower, utility_pole, water_tower |  |
| `manhole` | drain, gas, power, sewer, telecom, water |  |
| `military` | checkpoint |  |
| `military` | airfield, barracks, base, bunker, danger_area, obstacle_course\*, range, training_area, trench | No ground material is assigned, so the area looks like its surroundings. |
| `natural` | glacier, reef | No ground material is assigned, so the area looks like its surroundings. |
| `natural` | cave_entrance, shrub | Only a point in OpenStreetMap, and points are not read from this layer. |
| `piste:type` | any | Ski runs reach the project as land-use areas and have no ground material. |
| `power` | cable, catenary_mast, generator, insulator, plant, portal, substation, switch, terminal, tower, transformer |  |
| `public_transport` | station, stop_position |  |
| `railway` | halt, platform, station, stop, tram_stop |  |
| `railway` | abandoned | Left out: Overture flags it as abandoned, and the track is usually gone (ADR 0152). |
| `railway` | construction | Left out: Overture flags it as under construction (ADR 0152). |
| `roller_coaster` | track |  |
| `tourism` | artwork, viewpoint |  |
| `tourism` | camp_site, theme_park, zoo | No ground material is assigned, so the area looks like its surroundings. |
| `waterway` | dam, milestone\*, pressurised, weir |  |

### Not received

Not found in the Overture data that the project reads.

| Key | Values | Notes |
| --- | --- | --- |
| `advertising` | billboard, board, column, poster_box, sign, totem |  |
| `aeroway` | holding_position, navigationaid, parking_position, spaceport, windsock |  |
| `allotments` | plot |  |
| `amenity` | baking_oven, bbq, bicycle_repair_station, bicycle_wash, binoculars, car_wash, clock, compressed_air, device_charging_station, dog_toilet, give_box, grit_bin, hunting_stand, kitchen, kneipp_water_cure, lavoir, letter_box, library_dropoff, loading_dock, lounger, luggage_locker, parcel_locker, payment_terminal, photo_booth, public_bookcase, sanitary_dump_station, shower, telephone, ticket_validator, traffic_park, trolley_bay, vacuum_cleaner, water_point, watering_place, weighbridge |  |
| `animal` | horse_walker |  |
| `area:highway` | any | The outline of a road's surface. Roads are drawn from their centreline and width. |
| `attraction` | any | Rides and similar objects. Roller coaster tracks are received but not drawn. |
| `cemetery` | grave |  |
| `ceremonial_gate` | paifang, torii |  |
| `disc_golf` | basket, tee |  |
| `embankment` | yes |  |
| `emergency` | defibrillator, fire_alarm_box, fire_extinguisher, fire_hose, fire_service_inlet, first_aid_kit, life_ring, phone, suction_point |  |
| `entrance` | exit, garage, home, secondary, service, yes | Doors are placed by rule, not where they are mapped. |
| `ford` | stepping_stones, yes |  |
| `golf` | pin |  |
| `highway` | bus_guideway, busway, corridor, cyclist_waiting_aid, elevator, escape, ladder, speed_camera, speed_display, toll_gantry, traffic_mirror, traffic_sign |  |
| `highway` | raceway | A few arrive as land-use lines, which are skipped. |
| `historic` | aircraft, archaeological_site, boundary_stone, cannon, memorial, millstone, pillory, ruins, shieling, tomb, wayside_cross, wayside_shrine, wreck |  |
| `indoor` | any | Rooms, corridors and doors inside buildings. |
| `landcover` | any | Received only where the area also has a landuse, leisure or natural tag, which is used. |
| `landuse` | churchyard, harbour, logging |  |
| `leisure` | bathing_place, bleachers, common, disc_golf_course, firepit, fitness_station, hot_tub, ice_rink, miniature_golf, outdoor_seating, picnic_table, slipway |  |
| `man_made` | adit, advertising, beacon, beehive, bunker_silo, carpet_hanger, ceremonial_gate, clearcut, compass_rose, crane, cross, dolphin, dyke, embankment, flagpole, flare, footwear_decontamination, fuel_pump, gantry, geoglyph, groyne, insect_hotel, kiln, lamp, milk_churn_stand, mineshaft, monitoring_station, petroleum_well, planter, pond, satellite_dish, ski_jump, snow_cannon, surveillance, telescope, tunnel, video_wall, windpump |  |
| `man_made` | avalanche_protection | Received only where it is also mapped as a barrier or a fence. A fence is drawn. |
| `memorial` | plaque, stele, stolperstein, stone |  |
| `memorial` | bust, sculpture, statue, war_memorial | Received only where it is also mapped as an artwork, which is not drawn. |
| `natural` | arch, arete, mud, sinkhole, tree_group, tree_stump |  |
| `pipeline` | marker, valve |  |
| `playground` | any | Single pieces of play equipment. The playground area is drawn as grass ground. |
| `police` | checkpoint |  |
| `power` | catenary_portal, compensator, heliostat, switchgear |  |
| `railway` | buffer_stop, derail, level_crossing, milestone, platform_edge, signal, subway_entrance, switch, train_station_entrance, turntable, wash |  |
| `roller_coaster` | support |  |
| `seamark:type` | any | Buoys, beacons and moorings. |
| `telecom` | connection_point | Received only where it is also mapped as a street cabinet, which has a model. |
| `tourism` | camp_pitch, caravan_site, picnic_site |  |
| `traffic_calming` | bump, chicane, choker, cushion, dip, hump, island, median, mini_bumps, rumble_strip, yes |  |
| `traffic_sign` | maxspeed, variable_message |  |
| `waterway` | artificial, drystream, fuel, link, lock_gate, sanitary_dump_station, water_point |  |
| `waterway` | rapids | The river itself is drawn, without white water. |

### No physical form

No physical form of its own, such as a business, a label or a boundary. The building is drawn if one is mapped.

| Key | Values | Notes |
| --- | --- | --- |
| `addr:*` | any | An address. |
| `amenity` | animal_boarding, animal_breeding, animal_shelter, arts_centre, bank, bar, biergarten, boat_rental, boat_storage, bureau_de_change, cafe, car_pooling, car_rental, car_sharing, casino, childcare, cinema, community_centre, conference_centre, courthouse, coworking_space, crematorium, dancing_school, dentist, dive_centre, dojo, dressing_room, driver_training, embassy, events_venue, exhibition_centre, fast_food, fire_station, food_court, fuel, funeral_hall, gambling, hookah_lounge, ice_cream, internet_cafe, karaoke_box, language_school, library, love_hotel, marketplace, monastery, money_transfer, mortuary, motorcycle_rental, nightclub, nursing_home, payment_centre, pharmacy, place_of_worship, planetarium, police, polling_station, post_depot, post_office, prep_school, prison, pub, public_bath, ranger_station, refugee_site, research_institute, restaurant, smoking_area, social_centre, social_facility, stripclub, studio, swingerclub, taxi, theatre, townhall, toy_library, vehicle_inspection, veterinary, veterinary_pharmacy, waste_transfer_station |  |
| `area` | yes |  |
| `boundary` | any | A line on a map only. |
| `climbing` | area, crag, route, route_bottom |  |
| `club` | any | A business or service, not an object. The building is drawn if it is mapped. |
| `community_centre` | chitalishte |  |
| `craft` | any | A business or service, not an object. The building is drawn if it is mapped. |
| `crossing` | informal |  |
| `cycleway` | asl |  |
| `disc_golf` | hole |  |
| `emergency` | ambulance_station, assembly_point, disaster_response, emergency_ward_entrance, landing_site, lifeguard, mountain_rescue, water_rescue |  |
| `entrance` | emergency, main, shop, staircase |  |
| `golf` | hole |  |
| `healthcare` | any | A business or service, not an object. The building is drawn if it is mapped. |
| `highway` | emergency_access_point, emergency_bay, hitchhiking, mini_roundabout, passing_place, rest_area, services, trailhead, turning_circle, turning_loop |  |
| `highway` | proposed | Not built yet. |
| `historic` | building |  |
| `internet_access` | wlan |  |
| `junction` | yes |  |
| `leisure` | adult_gaming_centre, amusement_arcade, bowling_alley, dance, escape_game, fishing, fitness_centre, hackerspace, horse_riding, indoor_play, sauna, sports_hall, summer_camp, swimming_area, trampoline_park |  |
| `man_made` | courtyard, survey_point, yes |  |
| `memorial` | blue_plaque |  |
| `military` | office |  |
| `noexit` | yes |  |
| `office` | any | A business or service, not an object. The building is drawn if it is mapped. |
| `place` | any | A place name. |
| `railway` | railway_crossing |  |
| `railway` | proposed | Not built yet. |
| `railway` | razed | The railway is gone. |
| `shop` | any | A business, not an object. Overture’s places layer has no OpenStreetMap data. The building is drawn if it is mapped. |
| `telecom` | data_center, exchange |  |
| `tourism` | apartment, aquarium, attraction, chalet, gallery, guest_house, hostel, hotel, motel, museum, trail_riding_station |  |
| `traffic_sign` | city_limit |  |
| `type` | route | A route over roads or railways that are drawn themselves. |
| `type` | restriction | A traffic rule. |
| `waterway` | access_point, boatyard |  |
| `waterway` | flowline | A line through a lake or a reservoir, which is drawn itself. |

\* Listed in Overture’s schema, but not seen in the sample.

## Attributes

Tags that describe a feature rather than create one.

| Tags | Use | Notes |
| --- | --- | --- |
| height, building:levels | Used | Set the height where there is no LiDAR or surface model. |
| roof:shape, roof:height, min_height | Stored, not used | Stored in the features table, but the roof is built from LiDAR or as a simple block. |
| building:colour, building:material, roof:colour, roof:material | Not read | Colours and materials come from the aerial photo and the style. |
| bridge, tunnel, layer | Used | Bridges get decks. Tunnels are skipped. |
| indoor, construction, abandoned, disused (roads and railways) | Used | Indoor, unbuilt and abandoned stretches are left out. A disused railway is drawn. A segment flagged only in its middle is kept whole (ADR 0152). |
| width | Used | Overrides the default width of the road type. |
| surface (roads, car parks) | Used | Unpaved surfaces get their own colour. |
| lanes, parking:left, parking:right, parking:both | Used | Used for kerbside parking bays, when the style has them on and the lock has the optional osm.way_tags source (ADR 0131). Lane markings follow the road width. |
| turn:lanes, lane_markings, cycleway, cycleway:both, cycleway:left, cycleway:right, sidewalk | Not read | Lane markings follow the road width. Cycle lanes, turn arrows and footpaths beside the road are not drawn from these tags. |
| crossing:markings | Used | Picks the marking when the crossings option is on. |
| height (barriers) | Used | Sets the height of a fence, wall or hedge. |
| fence_type, wall | Not read | Every fence, and every wall, has the look that the style gives it. |
| direction (street furniture) | Used | Turns an object when the furniture option is on. |
| species, genus, taxon (trees) | Used | Give a tree its recorded species, with the optional osm.trees source (ADR 0151). |
| leaf_type, leaf_cycle, height, diameter_crown (trees) | Not read | A tree's size and form come from LiDAR or the canopy height model. |
| historic, castle_type (buildings) | Used | Pick a landmark's look, when the style has style packs and the lock has the optional osm.way_tags source (ADR 0133). |
| start_date (buildings) | Used | Gives a building's year to the landmark looks when the register has none, with a style pack and the optional osm.way_tags source (locks made from 0.290.3 on). |
| tower:type, bridge:structure | Not read | Towers are not drawn, and every bridge is a plain deck. |
| generator:method, generator:source | Not read | Generators, such as wind turbines and solar panels, are not drawn. |
| wetland=mangrove | Used | Gives mangrove trees their own form. |

## How the list was made

- **Tags:** the main tag of every feature preset in @openstreetmap/id-tagging-schema 7.4.0 (ISC licence), the list behind OpenStreetMap’s own web editor. Large families without a shape of their own, such as `shop`, are one row. Other tags with a physical form and at least 10,000 uses worldwide were added from taginfo. Rare tags are not covered.
- **Received or not:** the original tags that Overture keeps on its land, water, land-use and infrastructure features, sampled in ten areas: Berlin, London, Tokyo, the western Alps, Christchurch, Salt Lake City, Nairobi, Rotterdam, Rio de Janeiro and southern California. “Not received” means that no feature of its own was found there. Roads and railways follow Overture’s documentation.
- **Drawn or not:** read from the code and the default style.

In the JSON file, `evidence` says which of these an entry rests on. `judgement` marks entries sorted by hand.
