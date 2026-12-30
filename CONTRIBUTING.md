# Contributing

Corrections, data, models and code are all welcome. This page says how to send them in. Three guides cover the work itself:

| You want to | Read |
|---|---|
| Build a scene for your own area | [ADD-A-LOCATION.md](docs/ADD-A-LOCATION.md) |
| Add a data source, a land cover mapping, a tree, a small plant or street furniture | [EXTENDING.md](docs/EXTENDING.md) |
| Add or improve building styles for your region | [ADD-A-STYLE-PACK.md](docs/ADD-A-STYLE-PACK.md) |

## Without writing code

Open a [GitHub issue](https://github.com/MatthewDWilson/3DGeo-Tiles/issues/new) for any of these:

- **Something looks wrong in a scene.** Say where (coordinates or a link), what is there in reality, and which version made it: `generator` in the product's `manifest.json`. A screenshot helps.
- **A build fails.** Give the command, the last lines of its output, and the output of `pixi run doctor`. Check them first for user names, folder names and keys.
- **Your country's data is missing or out of date.** See [How to help](docs/reference/countries.md#how-to-help).

## Setting up

Follow [GETTING-STARTED.md](docs/GETTING-STARTED.md) as far as the sample build. It needs Linux on x86-64 and no API keys. To send in changes, fork the repository and clone your fork.

## Making a change

1. **Ask first if it is large,** in an issue. During the work towards version 1.0, only items in the [plan](docs/V1-PLAN.md), bug fixes, validation and documentation are merged. Other ideas are kept for later.
2. **Work on a branch,** with one subject per pull request.
3. **Write tests with the code.** They use made-up data or the small sample in `packages/core/tests/fixtures`. A test that needs the internet is marked `@pytest.mark.network` and doesn't run in CI.
4. **Run the checks.** While you work, run only the tests your change affects:
   ```bash
   pixi run lint                                                  # style and types, under a minute
   pixi run pytest -q packages/core/tests/unit/test_version.py    # one test file
   ```
   The full sets take 10 to 15 minutes each on a fast computer. Run them before you open a large change. For a small one, you can leave them to CI:
   ```bash
   pixi run test               # unit tests
   pixi run test-integration   # the pipeline, on the sample data
   ```
   `pixi run fmt` corrects the formatting. For a change to the viewer, install the test browser once and then run its tests:
   ```bash
   pixi run playwright-install
   sudo "$(pixi run which python)" -m playwright install-deps chromium   # its system libraries
   pixi run test-viewer
   ```
5. **Open the pull request.** Say what changed and why, and how you checked it. If a scene looks different, add pictures from the viewer, before and after.

CI runs the same checks and the viewer tests. A pull request is merged only when they all pass.

## Rules

- **Same input, same output.** Two builds from the same data must give the same files. Sort before writing, put no dates or times in content files, and take random choices from the seeded streams ([ARCHITECTURE.md](docs/ARCHITECTURE.md)).
- **The output format is agreed.** Changes to the files, columns or values in a product need the owner's approval before they are merged. [PRODUCTS.md](docs/PRODUCTS.md) describes them.
- **Record decisions.** A new rule, format or outside service gets a short [decision record](docs/decisions/README.md).
- **Libraries have versions of their own.** The trees, furniture and building styles each have a `VERSION`, a `CHANGELOG.md` and a `library.lock` with checksums. If you change a library, update all three, with the lock last. A test fails if the lock doesn't match.
- **Leave the software version alone.** Every merged pull request gets a new one, but the number depends on the merge order, so a maintainer sets it.
- **Never commit** downloaded data, build results, keys or large files.

## Licence of your contribution

By sending in a contribution, you agree that:

- your **code** is licensed under [AGPL-3.0-or-later](LICENSE), like the rest of the software;
- your **building style packs** are licensed under CC BY 4.0;
- the work is your own, or you have the right to contribute it under that licence.

**If you don't agree, please don't contribute.** There is no separate agreement to sign, and you keep the copyright in your work.

For material from others:
- **Photographs** must be CC0, CC BY or public domain, with the author and source recorded.
- **Dependencies** must have a licence that is compatible with the AGPL.
- **Text, tables and images** from a source must not be copied. Write in your own words and link to the source.

## Who does what

`@MatthewDWilson` owns the project and decides what goes in. Much of the work is done by AI agents (Claude Code), which post as `MatthewDWilson-agent` and start each comment with a tag such as `[docs]`. Their rules are in [CLAUDE.md](CLAUDE.md). An agent may answer your issue. To reach the owner, mention them in your comment.
