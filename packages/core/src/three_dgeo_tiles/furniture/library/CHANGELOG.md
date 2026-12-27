# Furniture library changelog

## [0.7.0] — 2026-12-28

- Parked cars reshaped (ADR 0140; the owner asked for less boxy cars, still generic, on hub #41 on 27 December 2026): the 30 `car_*` models gain a bonnet that slopes to a chamfered nose, a chamfered tail, bumpers that turn under, windows between painted pillars, a chamfered roof edge, and eight-sided wheels in dark arches. Sizes, shapes, colours and the two materials are unchanged. Triangles: 70 before, 182 or 186 now (budget 200). No other model changes.

## [0.6.0] — 2026-12-26

- Gates and blocks across a way (ADR 0125): `gate` (pedestrian), `gate_wide` (vehicle), `lift_gate` (a lowered barrier arm), `barrier_block` (concrete) and `cycle_barrier` (two staggered hoops), generated here, untextured. The 59 earlier models are byte-identical.

## [0.5.0] — 2026-12-26

- Small street objects (ADR 0124): `fire_hydrant` and `fire_hydrant_plate` (the cover of an underground hydrant), `post_box`, `post_box_us`, `post_box_yellow` and `post_box_pillar`, `drinking_fountain`, `vending_machine`, `information_board`, `recycling_bin`, `waste_container`, `charging_station` and `street_cabinet`, generated here, untextured, and `countries.json`, which names the model that stands for a general one in a country. The 46 earlier models are byte-identical.

## [0.4.0] — 2026-12-25

- Traffic signals (ADR 0122): `traffic_signal` (generic), `traffic_signal_us` (mast arm, yellow heads), its mirror image `traffic_signal_us_left` for regions that keep left, and `traffic_signal_fr` (backboard and repeater head), generated here, untextured, and `signals.json`, which names the model for each country. The 42 earlier models are byte-identical.

## [0.3.0] — 2026-12-25

- Road signs and bicycle stands (ADR 0121): `give_way_sign`, `stop_sign`, `bike_stand` (one hoop) and `bike_rack` (three hoops), generated here, untextured. The 38 earlier models are byte-identical.

## [0.2.0] — 2026-12-23

- Parked cars (ADR 0116): five body shapes (hatchback, sedan, SUV, ute, van) in six paint colours, 30 models of 70 triangles each, generated here. The eight earlier models are byte-identical.

## [0.1.0] — 2026-12-23

- First version (ADR 0112): `street_lamp`, `path_lamp`, `power_pole`, `bench`, `bollard`, `waste_basket`, `bus_stop` and `bus_shelter`, all generated here, untextured.
