# ADR 0149: the plant library in its own repository, and each model's version, hash and credit in the product

- **Status:** accepted. The owner, hub #65, 28 December 2026: at 18:21Z, "Regarding the ADR and contract: agreed, please go ahead"; at 19:26Z, "Approved to proceed", with the licence "AGPL plus CC-BY for the models" and the early release on `3DGeo-Flora` (option a). The repository exists, and `MatthewDWilson-agent` has write access.
- **Date:** 29 December 2026

## Context

The tree and plant library has 345 models plus about 30 small plants on the way. Of these, 265 are exported from EZ-Tree, about 243 MB in all. Today they are read from a folder on the builder's machine (`models_dir`), and only someone who has those files can build a product with detailed trees or the season slider. The library's version changed 32 times in one week.

The owner decided (hub #65, 28 December):
- the library moves to its own repository, **`MatthewDWilson/3DGeo-Flora`**;
- its models are fetched on demand, not checked out with this repository;
- every model carries a version number through to the tile, "important for provenance checking";
- the models are released on Zenodo at 1.0.

**What a product records today:**
- **Trees:** `style_choices.detail_model` names the model. The library has one version (`LIBRARY_VERSION`, for example 1.37.0) and the models have none. The vegetation stage's fingerprint hashes every model file, so the work folder can prove which files were used, but the product cannot.
- **Buildings:** `style_choices` names the pack and look, but not the pack's version. With `--style auto`, the build parameters record the sha256 of the whole style lock.

## Decision

### 1. The library repository (`3DGeo-Flora`)
- **Git holds the text:**
  - the catalogue (`models.json`, `taxa.json`);
  - the settings each model is made from;
  - the credits and licences;
  - the changelog;
  - the library's own checks.
- **Release assets hold the files:**
  - one archive per model and model version, for example `oak_medium-1.2.0.zip`, holding its `.json` and the `.bin` parts it lists;
  - one asset per texture, named by its sha256, shared by every model that uses it;
  - the catalogue itself (`models.json`, `taxa.json`) as an asset of each release.

  A library release lists every model, texture and catalogue asset with its version, sha256 and full download address (`library-lock.json`). It adds assets only for files that changed.
- **A model's digest** (`model_sha256`) is the sha256 of a canonical JSON document (sorted keys, no whitespace) listing:
  - the sha256 of every file the model draws with: its `.json`, the `.bin` parts it lists, and every texture it uses (leaf and bark cards, blossom cards, flowers);
  - its catalogue fields that change what is drawn: `leaf`, `bark`, `blossom_card`, `crown_palette`, `flower`, `foliage_normals`. The schema names this list, and a test checks that every catalogue field is either in it or marked as not drawn.

  For generated models, the files are the generator's output, built deterministically at release time. So a change to a generator's code shows up in the digest too.
- **Model versions.** Every catalogue entry gains a `version` (SemVer):
  - it bumps whenever the model's digest changes, which covers a changed leaf card, a changed drawing field and a changed generator;
  - catalogue fields that don't change what is drawn (taxa, shapes, species) don't bump it;
  - a library check fails if a digest changed and the version didn't.
  - The library's own version stays as the version of the catalogue as a whole.
- **Licences** (the owner, hub #65, 19:26Z: "AGPL plus CC-BY for the models"):
  - models and textures CC BY 4.0, and code AGPL-3.0-or-later;
  - each entry carries `licence` and `credit`, so a model with a different licence is marked rather than blocking the rest;
  - REUSE layout (`LICENSES/`, `REUSE.toml`).
  - **What the library holds** (m12, hub #65, 29 December): nothing is CC BY-SA, NC or ND.

    | What | Count | Licence |
    |---|---|---|
    | Exported models (EZ-Tree) | 264 | MIT (with the jacaranda, 265 entries are `source: exported`) |
    | Generated models | 64 | CC BY 4.0 |
    | jacaranda (from Poly Haven, glTF; listed as `source: exported`) | 1 | CC0 |
    | Texture sources | 309 | 87 public domain, 50 CC0, 172 CC BY 2.0 to 4.0 |

  - **Two things must travel with every release:** each texture source's credit (from `texture_sources.json`), and EZ-Tree's MIT notice.
- **Ownership:** m12 runs the repository and its releases. flora adds small plants there. impl owns the importer, the schema and this repository's side.

### 2. This repository pins a library version
- **`vegetation/library/flora.lock.json`** (checked in) is a copy of the release's `library-lock.json`. It gives the library version; the catalogue asset; for each model its version, digest and archive; and for each texture its sha256. Every asset has its full download address. The lock records the **release** version (the `3DGeo-Flora` tag, for example v1.38.0) separately from the library version: a library change that touches only generated models (1.39.0) needs no new release, because generated models are built locally.
- **A new `3DGeo-Flora` release is due** whenever an exported model or a photo texture changes. The library check in this repository fails if the lock's release doesn't hold every exported model and texture the library names, at the right hash (docs, 29 December). Upgrading it is its own PR, as with the roofer checksum.
- **`acquire` fetches** missing models into `$THREEDGEO_DATA_DIR/libraries/flora/<model>/<version>/` and checks each file against the lock. A file is never overwritten in place: a new version is a new folder.
- **`build` stays offline.** It reads models from that cache, and stops with a clear message naming `acquire` if a model it needs is missing or its hash does not match. `models_dir` stays as an override for library development.
- **Until the first library release,** the lock can point at a local folder, so nothing breaks while the repository is being set up. The early release zip (a GitHub release of the current models, owner, hub #65) works the same way: unzip it and point `models_dir` at it.

### 3. What the product records (output contract)
- **Trees and plants:** the companion and property table gain two columns, next to `style_choices.detail_model`:
  - `model_version`, for example `1.2.0`;
  - `model_sha256`, the model's digest (section 1), which covers its parts, its textures and its drawing fields.

  An empty string means no library model (canopy surface, generic crowns). In the GLB, each instanced model's mesh name carries the version, for example `oak_medium@1.2.0`.
- **Manifest:** a new `models` list, one entry per model used: `name`, `version`, `sha256`, `licence`, `credit`. It is sorted by name, with no timestamps.
- **`ATTRIBUTION.md` and `attribution.json`** list every model used, with its credit and licence. CC BY requires this. They also list the credit of every texture source those models use (from `texture_sources.json`, as today), and include EZ-Tree's MIT notice when an exported model is used.
- **Buildings:** each building's `style_choices` gains `pack_version`, next to the pack and look it already names. Packs stay in this repository (styles, hub #65: about 16 MB of text, tested with the code that reads them). If they ever move out, they use the same lock-and-fetch mechanism.

### 4. Only the models a site uses
- Today every product with detailed trees copies the whole library. The Kaiapoi sample built with the slider is 355 MB, of which 352 MB is the library (docs, 29 December, at 0.246.1). After steps 1–3, the vegetation stage writes only the models its trees use. Generated models are made on demand as now.
- **Fingerprint:** the vegetation stage keeps the lock's entries for the models it can choose from in its fingerprint, not every file of the library. A new model in the library rebuilds only sites that could use it.
- This is the largest part, so it lands last, as its own PR with before-and-after product sizes.

## Order
1. **The early release zip:** m12, after the licence check. No code.
2. **This ADR,** approved by the owner. Then the catalogue `version`, `licence` and `credit` fields (m12) and the product fields of section 3 (impl), with a determinism re-run.
3. **The lock and `acquire` fetching** (impl), once `3DGeo-Flora` has its first release.
4. **Only the models a site uses** (impl).

## Consequences
- Builds need one `acquire` with network access to fill the cache; after that they are offline and repeatable from the lock.
- A tile can be traced to the exact bytes of every model in it: the version for people, the hash for checking.
- The product gains two companion columns, one manifest list and one `style_choices` key. Old products remain valid; readers treat a missing column as unknown.
- Library development no longer bumps this repository's version for every model. Only a lock upgrade does.

## Amendment, 30 December 2026: what the digest covers

`model_sha256` is one function, in `vegetation/library_digest.py`, used by the release files, the build's check and the product (agreed with the coordinator).

- **Drawing fields.** The list in section 1 left out four that change what is drawn: `fruit`, `base` (where the trunk meets the ground), `crown_gain` (a darker crown) and `stretch` (whether the crown widens to the measured one). They are in the digest. Every other `models.json` field is listed in the module with what it is for, and a field in neither list is an error.
- **`digest_version`** is in the digest and at the top of `library-lock.json`, so that a build can refuse a lock it doesn't understand.
- **Generated models** are written in the layout of the exported ones (`<name>.json` and `.bin` files), with their parts named by material.
- **Not covered:** the settings of a material that stand in code, such as a flower's emissive factor. The product's software version records those.

## Amendment, 30 December 2026: the release files

`scripts/library_release.py` packs the library for `3DGeo-Flora` and writes `library-lock.json` (fields agreed with the coordinator and m12).

- **Textures are released as they are drawn.** 17 blossom cards get their colour when the photo textures are loaded, and colouring one twice changes it again. The release holds the finished cards, so a build that reads them from the lock must use them unchanged. `textures_dir` still takes the uncoloured cards.
- **Each texture's entry in the lock** also keeps its source record (title, source, licence, processing and so on), so that a build can write the credits from the lock alone. The title and the credit are the source's own words, from `texture_sources.json`: `textures.json` has no titles, and shortens 53 credits.
- **Each model's zip** also holds a `LICENCE.txt` with the model's licence and credit, and EZ-Tree's notice where it applies. It isn't listed in the lock's `files`, because it isn't part of the digest.
- **An unchanged file** keeps the address of the release that first held it. A model counts as unchanged if its version, digest, licence and credit are the same.
- **Size:** the first release has about 870 files. GitHub allows 1,000 in one release, and the script stops above that.

## Amendment, 30 December 2026: fetching the library

`3dgeo-tiles fetch-library` (`vegetation/flora.py`) replaces the `acquire` step of section 2, as agreed with the coordinator.

- **A command of its own.** The library belongs to the software's version, not to a site, so it is fetched once, not at each site's `acquire`.
- **Where the files go:** `$THREEDGEO_DATA_DIR/library/<release>/`, with a `models/` and a `textures/` folder, as `models_dir` and `textures_dir` are laid out. A new release is a new folder.
- **What is fetched:** the exported models and the photo textures. Generated ones are made by the build, and a test compares them with the lock.
- **A build** uses the fetched library when the config names no `models_dir`. It checks every file once (about a second), and stops with the command to run if one is missing or damaged.
- **Coloured cards:** the fetched `textures.json` says `finished`, and the 17 blossom cards are then drawn as released. In a named `textures_dir` they still get their colour when they are loaded.
- **When a new release is due:** a test fails if the release in `flora.lock.json` doesn't hold every exported model and photo texture as the library here has them. So the release is made from the pull request that changes them, and its lock goes into that same pull request. A change to a generated model needs no release, but must raise the model's version. The steps, agreed with m12, are in the library's `README.md`.
- **Checked on the Kaiapoi sample:** the tiles, models and textures are the same bytes as with the folders the release was made from. Only the credits differ: they now use each source's own wording.

## Amendment, 31 December 2026: only the models a site uses

Section 4 is done for products that hold their own library (`library.mode: bundle`, the default), as agreed with the coordinator.

- **How the set is made:** `instanced_glb` adds a file's name to the set where it writes the link to it, so the set can't differ from the links. Textures that only a season shows, such as blossom, are linked in the tile and so are in it.
- **What comes from the set:** the files copied, `library.json`, and the photo credits in `ATTRIBUTION.md` and `attribution.json`. The library is written after the tiles.
- **What doesn't change:** the choice of model for each tree, the links and the tiles. All models are still read at build time, because the choice compares them.
- **The `sha256` of the library** in the vegetation QA report is now that of the product's own `library.json`.
- **QA** checks that every texture a detail tile links to is there, as it already did for the models.
- **Shared mode** keeps the whole library, because several products use one copy.
- **Not done:** the fingerprint still covers the whole library, so any library change rebuilds the detailed trees of every site. That part waits until after v1.0 (`docs/V1-PLAN.md`, section 7).
- **Kaiapoi seasons sample:** the product went from 409.1 MB to 12.5 MB, and its library from 1,302 files (405.9 MB) to 29 (10.2 MB). Every tile, model and texture is byte-identical, and two separate builds gave the same files. The credits went from 335 photo textures to the 9 in the product.
