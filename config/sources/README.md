# config/sources

What data a build may use, and where it comes from. [ADD-A-LOCATION.md](../../docs/ADD-A-LOCATION.md) shows how to use these files, and [METHODS.md](../../docs/METHODS.md#1-sources-resolution-and-the-source-lock) explains how sources are found and locked.

| File | What it is |
|---|---|
| `defaults.yml` | One descriptor for each source: how to fetch it, what it is used for, its licence and its credit |
| `profiles/<id>.yml` | One profile for each site: its region, the list of its sources, and any settings that differ from the defaults |
| `user.yml` | Optional changes for your machine only, such as a local file in place of a download. Git ignores it. |
| `user.example.yml` | An example of `user.yml` |
| `schema.json` | The JSON Schema of descriptors and profiles, for editors that check YAML |
| `lock.schema.json` | The JSON Schema of `source_lock.json` |

For each source, the settings are merged in this order: `defaults.yml`, then the profile's `overrides:`, then `user.yml`. If `user.yml` changes the `adapter`, the earlier `params` are dropped. In a profile's `overrides:` they stay, and the new ones are added.

Don't edit the two schemas by hand. Write them again with `pixi run python scripts/gen_source_schemas.py`.

**Keys never go in these files.** A descriptor names the environment variable that holds the key (`credential`). Every profile builds without any keys.
