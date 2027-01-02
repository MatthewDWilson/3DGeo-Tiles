# Issue 5: transport roughness (ADR 0052)

Kaiapoi, the rail bridge over the Kaiapoi River (172.64411 E, 43.377539 S), from 40 m and 120 m:
`*-before-0.1.6.png` is product `ee39c4e7434f85ee` (one `transport` material, 0.95), `*-after-0.2.0.png` is product `b8bca13b1aa5af0c` (rails 0.6, sleepers and structures 0.9).

`*-diffmask.png` marks the pixels that differ by more than 2 levels: only the rails and sleepers (40 m: 5,425 px, mean +11.7 levels; 120 m: 3,808 px, mean +7.7), which catch more specular light at the lower roughness. Roads, terrain and the other layers are pixel-identical.
