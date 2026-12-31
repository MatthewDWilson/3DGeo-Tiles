# Notes for the paper and for listings at 1.0

Notes for two jobs that wait for version 1.0: the paper, and asking two directories to list the project. **Nothing here has been sent or published.** Checked at the sources on 31 December 2026, unless a line says otherwise.

## Work to cite

| Work | Why |
|---|---|
| **VoxCity.** Fujiwara K., Tsurumi R., Kiyono T., Fan Z., Liang X., Lei B., Yap W., Ito K., Biljecki F. (2026). VoxCity: A seamless framework for open geospatial data integration, grid-based semantic 3D city model generation, and urban environment simulation. *Computers, Environment and Urban Systems*, 123, 102366. [doi:10.1016/j.compenvurbsys.2025.102366](https://doi.org/10.1016/j.compenvurbsys.2025.102366) | It also builds city models from open data. By its title it makes gridded models for simulation; we make tiled scenes of separate objects for viewing and analysis. |
| **WorldKit's evidence terms.** [`docs/TERMINOLOGY.md`](https://github.com/pcomans/worldkit-harness/blob/main/docs/TERMINOLOGY.md) in `pcomans/worldkit-harness` | It also labels how each value is known. The file has no date or version, so cite a commit. |

**Still to do:** read the VoxCity paper itself. The publisher's page didn't load for us, so the citation comes from Crossref, and we haven't checked what the paper claims or which data it uses. Two projects are not a literature review.

### WorldKit's terms and ours

WorldKit defines evidence as "how a value is known". Our terms are the ones planned for 1.0 ([ADR 0150](decisions/0150-v1-output-fields.md)).

| WorldKit | Its meaning | Closest of ours |
|---|---|---|
| measured | from a survey, LiDAR or a map tag | observed |
| seen | in a dated photo, by a person or a model | none: we have no separate level for this |
| guessed | by rule or default | invented |

- **Our third level, `modelled`, has no match there:** a value computed from observed data by a stated method, or taken from a less accurate global product.
- **WorldKit's `seen` has no match here.** For our models of single buildings, the record of each one says what was measured from photographs.
- **We give four labels to each feature:** for its position, shape, height and appearance.

## Listings to ask for

Both need the public page with a live example scene first (V10).

### Geoscope

An online catalogue of 3D city projects, data and tools: [asturksever.github.io/Geoscope](https://asturksever.github.io/Geoscope/). We found no stated way to propose an entry, and its code repository isn't public at the address we tried. The site belongs to the GitHub account `asturksever`, so the request goes there. Its records have these fields, with our draft answers:

| Field | Draft |
|---|---|
| `name` | 3DGeo-Tiles |
| `type` | `<choose from the types it uses then>` |
| `url`, `repo_url` | `<public page>`, `https://github.com/MatthewDWilson/3DGeo-Tiles` |
| `summary` | Builds geolocated 3D environments from open geospatial data, with the source and licence of every feature. |
| `maker` | `<from the owner>` |
| `coverage` | Any place with open data; example sites in `<countries at 1.0>` |
| `data_sources` | National LiDAR, elevation and imagery; Overture Maps and OpenStreetMap; global canopy height, elevation and land cover |
| `production` | Automatic, from the command line or a web service |
| `formats` | 3D Tiles 1.1 (glTF 2.0), GeoParquet |
| `id_keys` | `feature_id`, and the source's own ids |
| `license_code` | AGPL-3.0-or-later |
| `license_data` | ODbL-1.0 for products that contain OpenStreetMap data; the tree library and building styles have their own licences |
| `download` | `<DOIs of the Zenodo records>` |
| `contribution` | Issues and pull requests ([CONTRIBUTING](../CONTRIBUTING.md)) |

### Roam Here

A directory of real places to explore in a browser: [github.com/ivo/roamhere](https://github.com/ivo/roamhere). It lists places, not software, so we would propose one example scene.

- **Its rules:** the place is shown "in 3D at eye level", and players can "move freely and play for free in a browser without an account".
- **So check first** that our public page lets people walk or fly at street level without signing in.
- **How to propose:** its "Suggest a place" issue form, or a pull request that adds one file under `worlds/`. Text sent that way is shared under CC0.
- **Required:** `id`, `name`, `place`, `country` (two letters), `summary` (at most 160 characters), `center` (latitude and longitude) and `play` (an `https` address).
- **Useful too:** `makers`, `engine`, `data`, `tags`, `source` (address and licence), and `ai`, where the use of AI is stated. The owner writes that statement.
