# Sources with restricted licences

Most data the pipeline reads (LINZ, OpenStreetMap, Overture, Copernicus, national
mapping agencies) lets you use and share the output freely, with credit. Some data
doesn't: a **non-commercial** licence (CC BY-NC), a **share-alike** one (CC BY-SA) or a
**no-derivatives** one (CC BY-ND) also binds the 3D tiles built from it. ODbL
(OpenStreetMap, Overture) binds only the database, not the tiles, so it is allowed
without asking.

A build that would use a restricted source or user file stops and tells you which data,
which licence and what it restricts (ADR 0105). You choose whether the product may carry
that licence:

- **On a terminal:** type the licence id when asked (Enter refuses).
- **In scripts:** `3dgeo-tiles build ... --accept-licence CC-BY-NC-4.0` (repeat for each
  licence).
- **Through the service:** `"accept_licences": ["CC-BY-NC-4.0"]` in the build request.

An accepted product says so wherever a reader looks: the top of `ATTRIBUTION.md`, the
`output_licence` field in `attribution.json`, `manifest.json` and the QA report, and the
first line of the viewer's attribution panel. Share or use it only on those terms.

## Declaring a licence the gate can't read

Creative Commons ids (`CC-BY-NC-SA-4.0`, `CC BY-NC 4.0`) are read from the id. For any
other licence text, declare what it restricts, on the source descriptor or the user
file's config:

```yaml
vegetation:
  species_areas:
    path: ~/my-areas.geojson
    licence: "Research use only (see the data's terms)"
    licence_terms: {non_commercial: true}
    attribution: "..."
```

Without `licence_terms`, free-text licences are treated as unrestricted, so check
the terms of anything you add.
