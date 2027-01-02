# SPDX-License-Identifier: AGPL-3.0-or-later
"""Write the building style library's ``geography.json`` from the survey tables (P2-57).

Each pack covers the ISO 3166-2 subdivisions listed in its survey region's ``units``
(``docs/reference/building-styles/tables/<ISO3>-regions.csv``); a ``<iso3>-country`` pack
covers its whole country. England's regions have no ISO 3166-2 codes, so its five packs
carry GSS codes: their ONS regions (``E12``) and every local authority, county and
unitary authority in them (``tables/GBR-gss.csv``, from the ONS district-to-region and
district-to-county lookups of 2019 and 2025; Open Government Licence v3). OpenStreetMap
tags those as ``ref:gss`` on its county and district boundaries; it maps few regions.
``--style auto`` reads the file to choose a pack per building; it does not read the survey
tables.

    pixi run python scripts/catalogue/building_geography.py           # write
    pixi run python scripts/catalogue/building_geography.py --check   # compare only
"""

from __future__ import annotations

import argparse
import csv
import json
import sys
from pathlib import Path
from typing import Any

REPO = Path(__file__).resolve().parents[2]
TABLES = REPO / "docs" / "reference" / "building-styles" / "tables"
OUT = (
    REPO
    / "packages"
    / "core"
    / "src"
    / "three_dgeo_tiles"
    / "buildings"
    / "library"
    / "geography.json"
)
VERSION = "0.1.0"

#: ISO 3166-1 alpha-3 to alpha-2 for the surveyed countries (checked against the
#: public-domain datasets/country-codes table, 28 December 2026).
ALPHA2 = {
    "AFG": "AF", "AGO": "AO", "ALB": "AL", "ARE": "AE", "ARG": "AR", "ARM": "AM", "AUS": "AU",
    "AUT": "AT", "AZE": "AZ", "BEL": "BE", "BFA": "BF", "BGD": "BD", "BGR": "BG", "BIH": "BA",
    "BLR": "BY", "BOL": "BO", "BRA": "BR", "BWA": "BW", "CAN": "CA", "CHE": "CH", "CHL": "CL",
    "CHN": "CN", "CIV": "CI", "CMR": "CM", "COD": "CD", "COL": "CO", "CRI": "CR", "CUB": "CU",
    "CYP": "CY", "CZE": "CZ", "DEU": "DE", "DNK": "DK", "DOM": "DO", "DZA": "DZ", "ECU": "EC",
    "EGY": "EG", "ESP": "ES", "EST": "EE", "ETH": "ET", "FIN": "FI", "FJI": "FJ", "FRA": "FR",
    "GBR": "GB", "GEO": "GE", "GHA": "GH", "GRC": "GR", "GTM": "GT", "HND": "HN", "HRV": "HR",
    "HTI": "HT", "HUN": "HU", "IDN": "ID", "IND": "IN", "IRL": "IE", "IRN": "IR", "IRQ": "IQ",
    "ISL": "IS", "ISR": "IL", "ITA": "IT", "JAM": "JM", "JOR": "JO", "JPN": "JP", "KAZ": "KZ",
    "KEN": "KE", "KGZ": "KG", "KHM": "KH", "KOR": "KR", "KWT": "KW", "LAO": "LA", "LBN": "LB",
    "LBY": "LY", "LKA": "LK", "LTU": "LT", "LUX": "LU", "LVA": "LV", "MAR": "MA", "MDA": "MD",
    "MDG": "MG", "MEX": "MX", "MKD": "MK", "MLI": "ML", "MLT": "MT", "MMR": "MM", "MNE": "ME",
    "MNG": "MN", "MOZ": "MZ", "MWI": "MW", "MYS": "MY", "NAM": "NA", "NGA": "NG", "NIC": "NI",
    "NLD": "NL", "NOR": "NO", "NPL": "NP", "NZL": "NZ", "OMN": "OM", "PAK": "PK", "PAN": "PA",
    "PER": "PE", "PHL": "PH", "PNG": "PG", "POL": "PL", "PRT": "PT", "PRY": "PY", "QAT": "QA",
    "ROU": "RO", "RUS": "RU", "RWA": "RW", "SAU": "SA", "SDN": "SD", "SEN": "SN", "SGP": "SG",
    "SLB": "SB", "SLV": "SV", "SRB": "RS", "SVK": "SK", "SVN": "SI", "SWE": "SE", "THA": "TH",
    "TJK": "TJ", "TON": "TO", "TUN": "TN", "TUR": "TR", "TWN": "TW", "TZA": "TZ", "UGA": "UG",
    "UKR": "UA", "URY": "UY", "USA": "US", "UZB": "UZ", "VEN": "VE", "VNM": "VN", "VUT": "VU",
    "WSM": "WS", "YEM": "YE", "ZAF": "ZA", "ZMB": "ZM", "ZWE": "ZW",
}  # fmt: skip

#: England's packs by ONS region (GSS E12): the regions their survey rows name.
REGIONS = {
    "gbr-northern-england": ["E12000001", "E12000002", "E12000003"],  # NE, NW, Yorkshire
    "gbr-midlands": ["E12000004", "E12000005"],  # East and West Midlands
    "gbr-south-east-east": ["E12000006", "E12000008"],  # East of England, South East
    "gbr-london": ["E12000007"],
    "gbr-south-west": ["E12000009"],
}

#: Packs that follow climate or landform rather than boundaries: reached only by name.
NOT_AUTO = {"aus-arid-interior": "follows the arid zone, which cuts across states"}


def gss_codes() -> dict[str, list[str]]:
    """Per English pack, its regions and every authority code in them."""
    with (TABLES / "GBR-gss.csv").open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    return {
        pid: sorted(set(regions) | {r["gss"] for r in rows if r["region_gss"] in regions})
        for pid, regions in REGIONS.items()
    }


def build() -> dict[str, Any]:
    gss = gss_codes()
    packs: dict[str, dict[str, Any]] = {}
    for table in sorted(TABLES.glob("*-regions.csv")):
        with table.open(encoding="utf-8", newline="") as f:
            for row in csv.DictReader(f):
                pid = row["region_id"]
                entry: dict[str, Any] = {"iso3166_1": ALPHA2[row["iso3"]]}
                if pid in gss:
                    entry["gss"] = gss[pid]
                elif pid in NOT_AUTO:
                    entry["auto"] = False
                    entry["note"] = NOT_AUTO[pid]
                elif not pid.endswith("-country"):
                    entry["iso3166_2"] = sorted(
                        {u.strip() for u in row["units"].split(";") if u.strip()}
                    )
                packs[pid] = entry
    return {
        "format": 1,
        "version": VERSION,
        "description": (
            "Where each pack applies, for --style auto (P2-57): per building, a pack whose "
            "gss or iso3166_2 holds the building's subdivision, else the country's "
            "<iso3>-country pack, else the generic looks. Generated from the survey tables "
            "by scripts/catalogue/building_geography.py; do not edit by hand."
        ),
        "packs": dict(sorted(packs.items())),
    }


def text() -> str:
    return json.dumps(build(), indent=1, ensure_ascii=False) + "\n"


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--check", action="store_true", help="compare only; exit 1 if stale")
    args = ap.parse_args(argv)
    if args.check:
        same = OUT.is_file() and OUT.read_text(encoding="utf-8") == text()
        if not same:
            sys.stderr.write(f"{OUT.name} is stale: run {Path(__file__).name}\n")
        return 0 if same else 1
    OUT.write_text(text(), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
