"""The GUTI add-in (ADR 0105 §5) on a synthetic spreadsheet in GUTI v1.0's layout."""

from __future__ import annotations

import zipfile
from pathlib import Path
from xml.sax.saxutils import escape

import pytest

from three_dgeo_tiles import licences
from three_dgeo_tiles.vegetation import guti


def _xlsx(path: Path, sheets: dict[str, list[dict[str, str | float]]]) -> None:
    strings: list[str] = []

    def cell(ref: str, v: str | float) -> str:
        if isinstance(v, float):
            return f'<c r="{ref}"><v>{v}</v></c>'
        strings.append(v)
        return f'<c r="{ref}" t="s"><v>{len(strings) - 1}</v></c>'

    ns = 'xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"'
    with zipfile.ZipFile(path, "w") as z:
        for name, rows in sheets.items():
            body = "".join(
                f'<row r="{i}">' + "".join(cell(f"{k}{i}", v) for k, v in r.items()) + "</row>"
                for i, r in enumerate(rows, 1)
            )
            z.writestr(name, f"<worksheet {ns}><sheetData>{body}</sheetData></worksheet>")
        si = "".join(f"<si><t>{escape(s)}</t></si>" for s in strings)
        z.writestr("xl/sharedStrings.xml", f"<sst {ns}>{si}</sst>")


@pytest.fixture
def book(tmp_path: Path) -> Path:
    p = tmp_path / "guti.xlsx"
    _xlsx(
        p,
        {
            "xl/worksheets/sheet1.xml": [
                {"A": "Supporting Information, Appendix 3.1."},
                {"A": "Source type", "B": "City", "C": "Country",
                 "E": "Longitude", "F": "Latitude"},
                {"A": "Tree inventory", "B": "Christchurch", "C": "New Zealand",
                 "E": 172.636, "F": -43.532},
                {"A": "Tree inventory", "B": "Vienna", "C": "Austria", "E": 16.369, "F": 48.209},
            ],
            "xl/worksheets/sheet5.xml": [
                {"A": "Supporting Information, Appendix 3.5."},
                {"B": "Country", "C": "New Zealand", "D": "Austria"},
                {"A": "GUTI.binomial", "B": "n.GUTI cities", "C": "Christchurch", "D": "Vienna"},
                {"A": "Quercus robur", "B": 150.0, "C": "1", "D": "1"},
                {"A": "Sophora microphylla", "B": 2.0, "C": "1", "D": "0"},
                {"A": "Notatree imaginaria", "B": 1.0, "C": "1", "D": "0"},
                {"A": "Tilia cordata", "B": 120.0, "C": "0", "D": "1"},
            ],
        },
    )  # fmt: skip
    return p


def test_reads_cities_and_occurrence(book: Path) -> None:
    g = guti.read(book, check_md5=False)
    assert [c.name for c in g.cities] == ["Vienna", "Christchurch"]  # by country
    chc = g.city("christchurch")
    assert g.weights(chc) == {
        "Notatree imaginaria": 1,
        "Quercus robur": 150,
        "Sophora microphylla": 2,
    }
    city, km = g.nearest(172.64, -43.53)
    assert city == chc and km < 1


def test_species_areas_cover_the_aoi_and_need_the_gate(book: Path) -> None:
    g = guti.read(book, check_md5=False)
    aoi = {"type": "Polygon", "coordinates": [[[172.6, -43.5], [172.7, -43.5], [172.7, -43.6],
                                               [172.6, -43.5]]]}  # fmt: skip
    doc, summary = guti.species_areas(g, aoi, (172.65, -43.53), lambda s: "Notatree" not in s)
    props = doc["features"][0]["properties"]
    assert props["species_weights"] == {"Quercus robur": 150, "Sophora microphylla": 2}
    assert doc["features"][0]["geometry"] == aoi
    assert summary["left_out"] == ["Notatree imaginaria"] and summary["used"] == 2
    # The licence it carries is restricted: the gate asks for it.
    found = licences.restrictions([{"source_id": "u", "licence": guti.LICENCE}])
    assert found[0].reasons == ("non-commercial",)


def test_far_city_refused_unless_named(book: Path) -> None:
    g = guti.read(book, check_md5=False)
    aoi = {"type": "Point", "coordinates": [174.84, -41.13]}
    with pytest.raises(guti.GutiError, match=r"Christchurch \(New Zealand\), is 32\d km away"):
        guti.species_areas(g, aoi, (174.84, -41.13), lambda s: True)
    _, summary = guti.species_areas(g, aoi, (174.84, -41.13), lambda s: True, city="Christchurch")
    assert summary["distance_km"] == pytest.approx(322, abs=5)


def test_wrong_file_refused(book: Path) -> None:
    with pytest.raises(guti.GutiError, match="md5"):
        guti.read(book)
