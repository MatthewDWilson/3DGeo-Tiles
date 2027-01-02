# SPDX-License-Identifier: AGPL-3.0-or-later
"""Regenerate config/sources/schema.json and lock.schema.json from the pydantic models."""

from __future__ import annotations

import json
from pathlib import Path

from three_dgeo_tiles.sources.config import sources_json_schema
from three_dgeo_tiles.sources.lock import lock_json_schema

OUT = Path(__file__).resolve().parents[1] / "config" / "sources"


def main() -> None:
    for name, schema in (
        ("schema.json", sources_json_schema()),
        ("lock.schema.json", lock_json_schema()),
    ):
        (OUT / name).write_text(json.dumps(schema, indent=2, sort_keys=True) + "\n")


if __name__ == "__main__":
    main()
