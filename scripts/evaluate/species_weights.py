# SPDX-License-Identifier: AGPL-3.0-or-later
"""Style species weights (``tree.species_weights``, ADR 0091) from an inventory's counts.

Each row's name is resolved (``vegetation/taxa.py``). A species is kept as its own key
only where it resolves differently from its genus (``Pinus radiata`` vs ``Pinus``,
``Salix babylonica`` vs ``Salix``), or has another autumn profile (ADR 0092: ``Acer
platanoides`` turns yellow, ``Acer`` red-orange); otherwise it counts towards its genus. Keys that
resolve to no archetype are dropped. The commonest keys up to ``--share`` of the
resolved trees are kept, with weights in trees per thousand (at least 1).

Input: a JSON list of count rows as for ``taxa_coverage.py``. Output: the weights as a
JSON object on stdout, and a one-line summary on stderr.

    pixi run python scripts/evaluate/species_weights.py counts.json [--share 0.95]
"""

from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from pathlib import Path

from three_dgeo_tiles.vegetation import phenology, taxa
from three_dgeo_tiles.vegetation.stage import TREE_MODELS


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("counts", type=Path)
    ap.add_argument("--share", type=float, default=0.95)
    ap.add_argument("--aliases", type=Path)
    a = ap.parse_args(argv)
    table = taxa.load_table()
    index = taxa.model_index(TREE_MODELS)
    shapes = {m["name"]: tuple(m["shapes"]) for m in TREE_MODELS}
    aliases = json.loads(a.aliases.read_text()) if a.aliases else {}

    def key(r: taxa.Resolution) -> tuple[str | None, tuple[str, ...]]:
        """What a draw of this taxon decides: its archetype and candidate models."""
        return r.archetype, (r.model,) if r.model else r.models

    counts: Counter[str] = Counter()
    dropped = 0
    for row in json.loads(a.counts.read_text(encoding="utf-8")):
        if "name" in row:
            name = str(row["name"] or "").strip()
            t = taxa.parse(aliases.get(name, name), fixes=table.fixes)
        else:
            t = taxa.parse(
                genus=row.get("genus"), species=row.get("species"),
                cultivar=row.get("cultivar"), fixes=table.fixes,
            )  # fmt: skip
        r = taxa.resolve(t, table, index, shapes)
        if t is None or r.archetype is None or t.genus.lower() == "unknown":
            dropped += int(row["n"])
            continue
        g = taxa.resolve(taxa.Taxon(t.genus), table, index, shapes)
        # A cultivar rule is not a style key: such trees count towards their species.
        plain = taxa.resolve(taxa.Taxon(t.genus, t.epithet), table, index, shapes)
        autumn = phenology.profile_of(t.species) != phenology.profile_of(t.genus)
        own = key(plain) != key(g) or autumn
        k = t.species if t.epithet and own else t.genus
        if k == t.genus and g.archetype is None:
            dropped += int(row["n"])
            continue
        counts[k] += int(row["n"])
    total = sum(counts.values())
    out: dict[str, int] = {}
    acc = 0
    for k, n in sorted(counts.items(), key=lambda kv: (-kv[1], kv[0])):
        if acc >= a.share * total:
            break
        out[k] = max(1, round(1000 * n / total))
        acc += n
    sys.stdout.write(json.dumps(dict(sorted(out.items())), ensure_ascii=False) + "\n")
    sys.stderr.write(
        f"{len(out)} keys cover {acc / total:.1%} of {total:,} resolved trees; "
        f"{dropped:,} unresolved or blank dropped\n"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
