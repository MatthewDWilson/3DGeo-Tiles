# Release checklist

For maintainers. [VERSIONING.md](../VERSIONING.md) has the rules for version numbers.

## Every version

Each merged pull request is a new version.

- [ ] `main` hasn't moved since the branch was last updated. If it has, merge it again and take the next number.
- [ ] The number is PATCH if default products stay the same, and MINOR if they or the output format change.
- [ ] The number is the same in all seven files. `test_version.py` checks them:
  - `VERSION`
  - `CHANGELOG.md`, with an entry and today's date
  - `README.md`, in two places
  - `packages/core/pyproject.toml`
  - `packages/core/src/three_dgeo_tiles/__init__.py`
  - `packages/eddie-plugin/pyproject.toml`
  - `packages/eddie-plugin/src/eddie_3dgeo_tiles/__init__.py`
- [ ] If the change touches the output format (sections 5.4 to 5.6 of the [implementation plan](IMPLEMENTATION-PLAN.md)), the owner's approval is quoted on the pull request.
- [ ] CI is green on the commit that will be merged.
- [ ] After merging: tag the merge commit `v<version>`, push the tag, and publish the GitHub release with the changelog entry as its notes.
- [ ] For a notable version: post a short summary on [issue #38](https://github.com/MatthewDWilson/3DGeo-Tiles/issues/38), with pictures if products look different.

## A new release of the tree library

The models are in [3DGeo-Flora](https://github.com/MatthewDWilson/3DGeo-Flora/releases). People who build with the season slider download them, so the two repositories must match.

- [ ] Every exported model in `vegetation/library/models.json` is in the release.
- [ ] `scripts/library_build.py`, run on the published download, ends with `0 errors`.
- [ ] [seasons.md](seasons.md) names the new version.

## Release candidate 1.0.0-rc.1

- [ ] Every item in the [plan](V1-PLAN.md) that comes before the contract freeze (V6) is done, or the owner has moved it to a later version.
- [ ] The CLI, the API and the output format are frozen, and VERSIONING.md says what stays stable.
- [ ] The sites were rebuilt with the frozen code. Each has 0 validator errors and passes QA.
- [ ] The full test suite, the viewer tests and `pixi run test-network` pass.
- [ ] A person followed [GETTING-STARTED.md](GETTING-STARTED.md) on a clean machine, exactly as written.
- [ ] The guides match the code: every command in them was run on the release candidate.
- [ ] STATUS.md, METHODS.md and the known limits are up to date.
- [ ] The licences and credits in the products agree with [licences.md](licences.md) and VERSIONING.md.
- [ ] The citation file and the statement on the use of AI are in the repository.
- [ ] The independent review is done, and its findings are fixed or listed as known limits.

## Version 1.0.0

- [ ] The owner approves the release.
- [ ] The Zenodo records are ready ([draft texts](ZENODO.md)), and the owner publishes them: the software, the tree library, the building styles and the example products.
- [ ] The [listings and the notes for the paper](PAPER-NOTES.md) are up to date.
- [ ] Each record states its licence, authors and version, and links to the others.
- [ ] The DOIs are in the README and the citation file.
