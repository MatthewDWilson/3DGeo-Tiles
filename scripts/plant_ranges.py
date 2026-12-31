# SPDX-License-Identifier: AGPL-3.0-or-later
"""Where the library's plants grow, from open data (ADR 0151, amendment of January 2027).

Writes two files beside the plant catalogue:

- ``ranges.json``: for each species and genus the catalogue names, the botanical countries
  where it is native and where it is introduced, and its climate, from the World Checklist
  of Vascular Plants (Royal Botanic Gardens, Kew; CC BY 4.0);
- ``areas.geojson``: those botanical countries (level 3 codes of the TDWG geographical
  scheme) as coarse outlines, dissolved from Natural Earth's states and provinces (public
  domain) with the table below. TDWG's own outlines state no licence, so they aren't used.

    pixi run python scripts/plant_ranges.py --wcvp wcvp.zip --admin1 <folder or .shp>

The downloads are https://sftp.kew.org/pub/data-repositories/WCVP/wcvp.zip and
https://naciscdn.org/naturalearth/10m/cultural/ne_10m_admin_1_states_provinces.zip.
"""

from __future__ import annotations

import argparse
import csv
import io
import json
import re
import sys
import zipfile
from collections import Counter, defaultdict
from collections.abc import Iterator
from pathlib import Path

LIBRARY = (
    Path(__file__).resolve().parents[1] / "packages/core/src/three_dgeo_tiles/vegetation/library"
)
#: Natural Earth's countries whose name isn't the checklist's, or that share an area.
COUNTRIES = """
AIA LEE|ALD FIN|AND SPA|ARE GST|ARM TCS|ASM SAM|ATC WAU|ATG LEE|AZE TCS|BFA BKN|BHR GST
BHS BAH|BIH YUG|BLM LEE|BRB WIN|BRN BOR|BTN EHM|CLP CPI|COD ZAI|COG CON|COK COO|CSI QLD
CUW NLA|CYM CAY|CYN CYP|CZE CZE|DMA WIN|ESB CYP|EST BLT|FLK FAL|FRO FOR|FSM CRL|GEO TCS|GGY FRA
GIB SPA|GNB GNB|GRD WIN|GUM MRN|HKG CHS|HMD HMD|HRV YUG|IMN GRB|IOA XMS CKI|IOT CGS
ISR PAL|JEY FRA|JOR PAL|KAB KAZ|KAS WHM|KGZ KGZ|KIR GIL PHX LIN|KNA LEE|KOR KOR|KOS YUG
LBN LBS|LCA WIN|LIE AUT|LTU BLT|LUX BGM|LVA BLT|MAC CHS|MAF LEE|MCO FRA|MDA UKR|MHL MRS
MKD YUG|MLT SIC|MNE YUG|MNP MRN|MSR LEE|NFK NFK|PAN PAN|PCN PIT|PGA SCS|PLW CRL|PRK KOR
PSX PAL|QAT GST|SDN SUD|SDS SUD|SGP MLY|SGS SGE SSA|SMR ITA|SOL SOM|SPM NFL|SRB YUG
STP GGI|SVK CZE|SVN YUG|SWZ SWZ|SXM LEE|SYR LBS|TCA TCI|TJK TZK|TLS LSI|TTO TRT|TUR TUR
TZA TAN|USG CUB|VAT ITA|VCT WIN|VGB LEE|VIR LEE|WLF WAL|WSB CYP|SHN STH
"""
#: Genera we name that the checklist has split or sunk, and where their species are now. A
#: genus then also takes the range of each species that once had its name: a ``Cyathea``
#: belongs in New Zealand, where they are all ``Alsophila`` and ``Sphaeropteris`` today.
#: The author's list; old misplacements (an ``Abies`` that was a ``Picea``) are not in it.
#: ``Prosopis`` isn't either: the mixes name ``Neltuma`` for America's mesquites.
MOVED = """
Acmena: Syzygium|Ammophila: Calamagrostis|Callistemon: Melaleuca
Casuarina: Allocasuarina Gymnostoma|Cinnamomum: Camphora|Cupressus: Hesperocyparis
Cyathea: Alsophila Gymnosphaera Sphaeropteris
Dypsis: Chrysalidocarpus|Dysoxylum: Didymocheton Epicharis Goniocheton Prasoxylon Pseudocarapa
Eschweilera: Chytroma Imbiriba Scottmoria|Fuscospora: Nothofagus|Gordonia: Polyspora
Lecythis: Chytroma Guaiania Pachylecythis|Leptospermum: Aggreflorum Apectospermum Gaudium
Licania: Hymenopus Leptobalanus Moquilea|Livistona: Saribus|Lomaria: Blechnum
Lophozonia: Nothofagus|Maytenus: Denhamia Gymnosporia|Michelia: Magnolia
Neopanax: Raukaua|Nestegis: Notelaea|Olea: Tetrapilus|Olearia: Macrolearia Shawia
Paraserianthes: Falcataria|Photinia: Pourthiaea Stranvaesia|Pouteria: Lucuma Planchonella
Prumnopitys: Pectinopitys Sundacarpus|Pseudopanax: Neopanax Raukaua|Rhus: Searsia
Shorea: Anthoshorea Doona Richetia Rubroshorea|Sorbus: Aria Hedlundia Micromeles
Tetragastris: Protium|Thevetia: Cascabela|Waterhousea: Syzygium|Weinmannia: Pterophylla
Ziziphus: Sarcomphalus
"""
#: States and provinces, by ISO 3166-2 code, of the countries the scheme splits. A state
#: that two areas share, or that the table's author could not place for sure, names both.
#: Checked against Wikidata's codes (property P11897; CC0), which cover 196 of the states:
#: 193 agree, and the other three are islands. The rest, mostly Russia's, are the author's
#: own. TDWG's own list states no licence, so it was not used.
#: ``*`` is the rest of the country.
STATES = {
    "CHN": "CHC: SC YN GZ HB CQ|CHN: BJ GS HE SD SX SN TJ|CHI: NM NX|CHM: HL JL LN|CHH: HI"
    "|CHQ: QH|CHT: XZ|CHX: XJ|SCS: X01~|CHS: *",
    "RUS": "BLT: KGD|NCS: AD CE DA IN KB KC KDA SE STA|KRY: UA-43 UA-40"
    "|RUN: ARK KR KO MUR NEN VLG|RUW: LEN NGR PSK SPE|RUE: BA ORE PER UD SAM KIR"
    "|RUS: AST KL ROS SAR VGG SAM|ALT: ALT AL|KRA: KYA KK|IRK: IRK|CTA: ZAB|BRY: BU|TVA: TY"
    "|YAK: SA|AMU: AMU|KHA: KHA YEV|PRM: PRI|SAK: SAK|MAG: MAG CHU|KAM: KAM"
    "|WSB: CHE KGN KHM KEM NVS OMS SVE TOM TYU YAN"
    "|RUC: BEL BRY CU IVA KLU KOS KRS LIP ME MO MOW MOS NIZ ORL PNZ RYA SMO TAM TA TUL TVE"
    " ULY VLA VOR YAR KIR",
    "IND": "ASS: AS MN ML MZ NL TR|EHM: AR SK WB|IND: WB|WHM: HP JK LA UT|LDV: LD|AND: AN"
    "|IND: *",
    "BRA": "BZC: DF GO MT MS|BZE: AL BA CE MA PB PE PI RN SE|BZL: ES MG RJ SP|BZS: PR RS SC"
    "|BZN: *",
    "ARG": "AGS: U Q R Z V|AGW: K Y F M A J D G T|AGE: *",
    "CHL": "CLN: AP TA AN AT|CLS: AI LL LR MA|CLC: *",
    "MEX": "MXC: DIF MEX MOR PUE TLA|MXG: VER|MXN: BCN BCS SIN SON"
    "|MXS: COL GRO JAL MIC NAY OAX|MXT: CAM CHP ROO TAB YUC|MXI: COL X01~|MXE: *",
    "ZAF": "CPP: NC EC WC NW|NAT: NL|OFS: FS|TVL: LP MP GT NW",
    "NZL": "NZS: STL MBH NSN TAS WTC OTA CAN X07~|CTM: CIT|KER: X01~|ATP: X04~ X05~ X06~"
    "|TOK: TK-X01~|NZN: *",
    "IDN": "BOR: KI KB KT KS|JAW: JI JT JB JK BT YO|LSI: NT NB BA|MOL: MA MU|NWG: PA PB"
    "|SUL: SN SG ST GO SA SR|SUM: *",
    "MYS": "BOR: 12 13 15|MLY: *",
    "JPN": "NNS: 47|JAP: *",
    "ESP": "CNY: TF GC|BAL: PM|MOR: CE ML|SPA: *",
    "PRT": "MDR: 30|AZO: 20|POR: *",
    "ITA": "SAR: SS NU OT OR CI VS CA OG|SIC: TP ME PA AG CL RG SR CT EN|ITA: *",
    "GRC": "KRI: M|EAI: L K|GRC: *",
    "FRA": "FRG: GF|WIN: MQ|LEE: GP|REU: RE|COM: YT|COR: 2A 2B|FRA: *",
    "VEN": "VNA: O W X01~|VEN: *",
    "ECU": "GAL: W|ECU: *",
    "EGY": "SIN: SIN JS|EGY: *",
    "TUR": "TUE: 22 39 59 34 17|TUR: *",
    "NLD": "NLA: BQ1|LEE: BQ2 BQ3|NET: *",
    "COL": "SWC: SAP|CLM: *",
    "NAM": "CPV: CA|NAM: *",
    "YEM": "YEM: *",
    "AGO": "CAB: CAB|ANG: *",
    "NOR": "SVA: 21|BOU: X01~|NOR: *",
    "GBR": "IRE: DRY STB FER DGN ARM NYM LMV CLR MYL LRN CKF NTA BFS NDN ARD DOW ANT BLA"
    " BLY CGV CKT CSR LSB MFT OMH BNB|GRB: *",
    "PNG": "BIS: WBK EBR NIK MRL|SOL: NSB|NWG: *",
    "PYF": "TUA: X03~|SCI: X01~ X02~|TUB: X04~|MRQ: X05~",
    "AUS": "WAU: WA|NTA: NT|SOA: SA|QLD: QLD|VIC: VIC|TAS: TAS|MAQ: X03~|NSW: *",
    "HND": "SWC: IB|HON: *",
    "GNQ": "GGI: AN|EQG: *",
    "TWN": "CHS: KIN|TAI: *",
    "SLB": "SCZ: TE|SOL: *",
    "KAZ": "KAZ: *",
}  # fmt: skip
#: Islands that belong to a mainland state but are an area of their own: a part of the
#: country inside the box (west, south, east, north; degrees) takes that code alone.
ISLANDS: dict[str, dict[str, tuple[float, float, float, float]]] = {
    "JPN": {"NNS": (122, 23, 131.5, 30.5), "OGA": (139, 26, 144, 30), "KZN": (139, 23, 144, 26),
            "MCS": (150, 20, 156, 28)},
    "CHL": {"EAS": (-112, -30, -104, -24), "JNF": (-82, -35, -78, -32),
            "DSV": (-81, -28, -79, -25)},
    "RUS": {"KUR": (145.3, 43.3, 157, 51)},
    "IND": {"AND": (91, 10.3, 95, 15), "NCB": (91, 6, 95, 10.3)},
    "YEM": {"SOC": (51.5, 11, 55, 13.5)},
    "USA": {"ALU": (-180, 50, -163, 55.5), "WAK": (166, 19, 167, 20)},
    "CAN": {"NFL": (-60, 46, -52, 51.7)},
    "MUS": {"ROD": (62, -21, 65, -18)},
    "SYC": {"ALD": (45, -11, 49, -8)},
    "SHN": {"ASC": (-15, -9, -13, -7), "TDC": (-14, -42, -8, -36)},
    "PRT": {"SEL": (-17, 29.8, -15, 30.4)},
}  # fmt: skip


def _rows(z: zipfile.ZipFile, name: str) -> Iterator[dict[str, str]]:
    f = io.TextIOWrapper(z.open(name), encoding="utf-8")
    head = f.readline().rstrip("\r\n")
    delimiter = "|" if head.count("|") > head.count(",") else ","
    quoting = csv.QUOTE_NONE if delimiter == "|" else csv.QUOTE_MINIMAL
    csv.field_size_limit(10**7)
    yield from csv.DictReader(
        f, fieldnames=head.split(delimiter), delimiter=delimiter, quoting=quoting
    )


def named_taxa(library: Path) -> tuple[list[str], list[str]]:
    """The species and the genera named by the catalogue, by the mixes of trees
    (``mixes/*.yml``) and by ``taxa.json``, sorted."""
    import yaml

    models = json.loads((library / "catalogue.json").read_text(encoding="utf-8"))["models"]
    species: set[str] = set()
    genera: set[str] = set()
    for m in models.values():
        species |= {s for s in m.get("species", []) if " " in s}
        genera |= {s.split()[0] for s in m.get("species", [])}
        if m.get("genus"):
            genera.add(m["genus"])
    taxa = json.loads((library / "taxa.json").read_text(encoding="utf-8"))
    named = set(taxa["species"]) | set(taxa["genera"])
    for f in sorted((library.parent / "mixes").glob("*.yml")):
        for row in yaml.safe_load(f.read_text(encoding="utf-8"))["rows"]:
            named |= set(row.get("trees") or {})
    species |= {s for s in named if " " in s}
    genera |= {s.split()[0] for s in named}
    return sorted(species), sorted(genera)


def common_climates(species: Counter[str]) -> list[str]:
    """The climates of a genus, the commonest first: each that at least a fifth of its
    species grow in. The checklist gives a genus none of its own."""
    least = sum(species.values()) / 5
    ranked = sorted(species.items(), key=lambda kv: (-kv[1], kv[0]))
    return [c for c, n in ranked if n >= least] or [ranked[0][0]]


def ranges(wcvp: Path, library: Path) -> dict[str, object]:
    """``ranges.json``: a doubtful record or an extinct one is left out.

    A genus in :data:`MOVED` takes, besides its own range, only the ranges of the species
    that once carried its name (their synonyms in the checklist), never the whole new
    genus: ``Ammophila`` is marram's coasts, not everywhere ``Calamagrostis`` grows."""
    species, genera = named_taxa(library)
    spelt = {re.sub(r" [x×] ", " × ", s): s for s in species}
    of: dict[str, set[tuple[str, str]]] = defaultdict(set)
    accepted: dict[str, tuple[int, str]] = {}
    climate: dict[str, str] = {}
    moved = {
        g.strip(): set(to.split())
        for g, to in (p.split(":") for p in re.split(r"[|\n]", MOVED) if p.strip())
    }
    once: dict[str, set[str]] = defaultdict(set)
    now: dict[str, tuple[str, str]] = {}
    in_genus: dict[str, Counter[str]] = defaultdict(Counter)
    z = zipfile.ZipFile(wcvp)
    for r in _rows(z, "wcvp_names.csv"):
        ident = r["accepted_plant_name_id"]
        if r["taxon_status"] == "Accepted":
            climate[r["plant_name_id"]] = r["climate_description"]
            now[r["plant_name_id"]] = (r["genus"], r["taxon_rank"])
            if r["genus"] in genera:
                if r["taxon_rank"] == "Species" and r["climate_description"]:
                    in_genus[r["genus"]][r["climate_description"]] += 1
                of[r["plant_name_id"]].add(("genera", r["genus"]))
        elif ident and " " in r["taxon_name"] and r["genus"] in moved and r["genus"] in genera:
            once[ident].add(r["genus"])
        name = spelt.get(r["taxon_name"])
        if name and ident:
            rank = 0 if r["taxon_status"] == "Accepted" else 1
            accepted[name] = min(accepted.get(name, (9, "")), (rank, ident))
    for ident, old in once.items():
        genus, rank = now.get(ident, ("", ""))
        for g in sorted(old):
            if genus in moved[g] and rank != "Genus":
                of[ident].add(("genera", g))
                if rank == "Species" and climate.get(ident):
                    in_genus[g][climate[ident]] += 1
    for name, (_, ident) in accepted.items():
        of[ident].add(("species", name))
    found: dict[str, dict[str, tuple[set[str], set[str]]]] = {"species": {}, "genera": {}}
    for r in _rows(z, "wcvp_distribution.csv"):
        if r["extinct"] == "1" or r["location_doubtful"] == "1" or not r["area_code_l3"]:
            continue
        for kind, name in of.get(r["plant_name_id"], ()):
            native, introduced = found[kind].setdefault(name, (set(), set()))
            (introduced if r["introduced"] == "1" else native).add(r["area_code_l3"])
    out: dict[str, object] = {}
    for kind, names in found.items():
        table = {}
        for name, (native, introduced) in sorted(names.items()):
            row = {"native": " ".join(sorted(native))}
            if introduced - native:
                row["introduced"] = " ".join(sorted(introduced - native))
            if kind == "species" and climate.get(accepted[name][1]):
                row["climate"] = climate[accepted[name][1]]
            if kind == "genera" and in_genus[name]:
                row["climates"] = common_climates(in_genus[name])
            table[name] = row
        out[kind] = table
    out["not_found"] = sorted(set(species) - set(found["species"]))
    return out


def area_codes(country: str, state: str, admin: str, names: dict[str, str]) -> list[str]:
    """The areas of one state or province: by :data:`STATES`, else its country's."""
    if country in STATES:
        rest: list[str] = []
        hit: list[str] = []
        for part in STATES[country].split("|"):
            code, _, members = part.partition(": ")
            wanted = members.split()
            if wanted == ["*"]:
                rest.append(code)
            elif state in wanted or state.partition("-")[2] in wanted:
                hit.append(code)
        return hit or rest
    table = {p.split()[0]: p.split()[1:] for p in re.split(r"[|\n]", COUNTRIES) if p.strip()}
    if country in table:
        return table[country]
    code = names.get(admin.lower())
    return [code] if code else []


def areas(admin1: Path, wcvp: Path, simplify_deg: float) -> dict[str, object]:
    """``areas.geojson``: each area's outline, coarse; a site takes every area near it."""
    import geopandas as gpd
    from shapely import set_precision
    from shapely.geometry import mapping

    names: dict[str, str] = {}
    for r in _rows(zipfile.ZipFile(wcvp), "wcvp_distribution.csv"):
        if r["area_code_l3"]:
            names[r["area_code_l3"]] = r["area"]
    by_name = {v.lower(): k for k, v in names.items()}
    g = gpd.read_file(admin1)
    parts: dict[str, list[object]] = defaultdict(list)
    lost: set[str] = set()
    for r in g.itertuples():
        state = str(r.iso_3166_2)
        if r.adm0_a3 in ("USA", "CAN"):
            codes = [by_name.get(str(r.name).lower(), "")]
            if state == "US-AK":
                codes = ["ASK"]
            elif state == "CA-NL":
                codes = ["LAB"]
            elif state == "US-DC":
                codes = ["WDC"]
            elif not codes[0]:
                codes = [
                    {"US-RI": "RHO", "CA-PE": "PEI", "CA-QC": "QUE", "CA-YT": "YUK"}.get(state, "")
                ]
        else:
            codes = area_codes(r.adm0_a3, state, str(r.admin), by_name)
        codes = [c for c in codes if c]
        if not codes:
            lost.add(f"{r.admin} {state}")
        boxes = ISLANDS.get(r.adm0_a3, {})
        for piece in getattr(r.geometry, "geoms", [r.geometry]):
            at = piece.representative_point()
            inside = [c for c, (w, s, e, n) in boxes.items() if w <= at.x <= e and s <= at.y <= n]
            for c in inside or [c for c in codes if c not in boxes] or codes:
                parts[c].append(piece)
    features = []
    for code in sorted(parts):
        whole = gpd.GeoSeries(parts[code]).make_valid().union_all()
        shape = whole.buffer(simplify_deg / 2).simplify(simplify_deg)
        features.append(
            {
                "type": "Feature",
                "properties": {"code": code, "name": names.get(code, "")},
                "geometry": mapping(set_precision(shape, 0.01)),
            }
        )
    left = {c: n for c, n in names.items() if c not in parts}
    for what, found in (("no area", sorted(lost)), ("no outline", left)):
        sys.stderr.write(f"{what}: {found}\n")
    return {"type": "FeatureCollection", "features": features}


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("--wcvp", type=Path, required=True)
    ap.add_argument("--admin1", type=Path, required=True)
    ap.add_argument("--out", type=Path, default=LIBRARY)
    ap.add_argument("--simplify-deg", type=float, default=0.1)
    a = ap.parse_args()
    a.out.mkdir(parents=True, exist_ok=True)
    released = max(i.date_time[:3] for i in zipfile.ZipFile(a.wcvp).infolist())
    note = {
        "note": "Made by scripts/plant_ranges.py; not edited by hand.",
        "source": "World Checklist of Vascular Plants, Royal Botanic Gardens, Kew",
        "citation": "Govaerts R (2026). The World Checklist of Vascular Plants (WCVP). "
        "Royal Botanic Gardens, Kew. https://doi.org/10.48580/d4nz",
        "licence": "CC-BY-4.0",
        "version": "-".join(f"{n:02d}" for n in released),
    }
    table = note | ranges(a.wcvp, LIBRARY)
    (a.out / "ranges.json").write_text(
        json.dumps(table, indent=0, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    shapes = areas(a.admin1, a.wcvp, a.simplify_deg)
    (a.out / "areas.geojson").write_text(
        json.dumps(shapes, separators=(",", ":"), ensure_ascii=False) + "\n", encoding="utf-8"
    )


if __name__ == "__main__":
    main()
