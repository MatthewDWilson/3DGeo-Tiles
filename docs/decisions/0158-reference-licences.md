# ADR 0158: the licences of the plant library's sources

- **Status:** accepted (the owner, hub #65, 30 December 2026: "please always verify against sources, keeping track of those sources (which should only be CC-BY-4.0, CC0, or public domain). Where there are no sources, we can make a judgement call."; the format agreed with the Phase 2 agent, 31 December 2026)
- **Date:** 31 December 2026
- **Workstream:** M12 (the tree library); flora's plants use the same file
- **Related:** ADR 0149 (3DGeo-Flora releases), V1-PLAN V7 (the Zenodo record)

## Context

Each model in `vegetation/library/catalogue.json` lists `references`: the pages its size, form and season were checked against. On 31 December 2026 there were 1,650 of them in 427 models, as plain strings:

| Source | References | Licence |
|---|---:|---|
| Wikimedia Commons | 531 | per file, often CC BY-SA |
| English Wikipedia | 352, in 220 models (13 models cite nothing else) | CC BY-SA 4.0 |
| iNaturalist | 92 | per observation |
| other sites (Trees and Shrubs Online, NZPCN, World Agroforestry, NC State, Pl@ntUse, conifers.org and others) | 515 | mostly not yet checked |
| papers, by `doi:` | 5 | per paper |
| paths in this repository (ADRs) | 150 | our own |

Citing a page for a fact copies none of its text, so no licence is broken. But the owner asked for openly licensed sources, and the Zenodo record (V7) will list them.

## Decision

1. `references` stays a list of strings, so `catalogue.json` does not change shape.
2. `vegetation/library/reference_licences.json` (schema beside it, with a `version`) records:
   - `allowed`: `CC-BY-4.0`, `CC0-1.0` and `public-domain`, and from 31 December the older CC BY versions (see the note below);
   - `hosts`: one licence for every page of a host, with `evidence` (where the host states it);
   - `urls`: one licence for one reference, for hosts that license item by item (Commons, iNaturalist, papers by `doi:`). It wins over the host's;
   - `judgements`: for a model with no open source, the reason for the judgement call;
   - `unchecked`: by model, the references from before the rule, not yet checked.
3. A path in this repository is our own work and needs no entry.
4. **A closed page is never the only source.** A host or item outside `allowed` carries `alongside_only`: it may be cited only beside an allowed source of the same model. Wikipedia is entered this way, so a Wikipedia link may stay where it helps a reader, but only beside an open source.
5. `test_reference_licences.py` fails when:
   - a reference not in `unchecked` has no entry;
   - a reference's licence is outside `allowed` and is not cited beside an allowed one;
   - a model with nothing left in `unchecked` (or not listed there) has neither an open source nor a judgement;
   - an entry is stale.

   So new models and new references must follow the rule now, while the old ones are checked in batches.
6. **Batches:** each one checks a set of models. It removes their `unchecked` entries, replaces closed sources with open ones (GBIF, Commons files under CC BY 4.0 or CC0, open-access papers, government pages in the public domain), records the licences, and adds judgements where nothing open exists. They run beside V5a, after PR #404.

## Consequences

- The `unchecked` list counts the work left: 1,530 references in 444 models at the start (17 of them flora's desert plants, merged in 0.288.0) (92 models have only repository references, and each needs an open source or a judgement).
- One file serves trees and flora's plants.
- The licence of a source is recorded once, with its evidence, and the V7 record can be built from it.

## Note, 31 December 2026: older CC BY versions

The owner asked on hub #65 whether photographs and sources under CC BY 2.0, 2.5 and 3.0 may be used, and answered: "yes, any appropriate licence is fine, which those are". Like 4.0, these versions allow any use with credit and have no share-alike or non-commercial term. `allowed` now lists `CC-BY-2.0`, `CC-BY-2.5`, `CC-BY-3.0` and `CC-BY-3.0-NZ` (the New Zealand port, used by Flora of New Zealand and nzflora.info), and the file's version is 1.1.0. A further ported version is added to `allowed` when a source first needs it. Licences with a share-alike or non-commercial term (CC BY-SA, CC BY-NC) stay outside `allowed`.
