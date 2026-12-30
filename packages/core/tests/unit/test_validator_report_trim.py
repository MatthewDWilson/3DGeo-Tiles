# SPDX-License-Identifier: AGPL-3.0-or-later
"""The stored validator report keeps errors and warnings and counts the infos."""

from __future__ import annotations

from three_dgeo_tiles.publish import trim_infos


def _info(path: str, message: str, causes: list | None = None) -> dict:
    out = {"type": "CONTENT_VALIDATION_INFO", "path": path, "message": message}
    out["severity"] = "INFO"
    if causes:
        out["causes"] = causes
    return out


def test_info_branches_become_message_counts() -> None:
    unused = "This object may be unused."
    report = {
        "date": "x",
        "numErrors": 0,
        "numWarnings": 1,
        "numInfos": 2,
        "issues": [
            _info("a.json", "a caused infos", [_info("t/1.glb", "t", [_info("/m", unused)])]),
            _info("b.json", "b caused infos", [_info("t/2.glb", "t", [_info("/m", unused)])]),
            {
                "type": "CONTENT_VALIDATION_WARNING",
                "path": "c.json",
                "message": "c caused warnings",
                "severity": "WARNING",
                "causes": [
                    _info("/x", "ext"),
                    {"type": "W", "path": "/y", "message": "bad", "severity": "WARNING"},
                ],
            },
        ],
    }
    out = trim_infos(report)
    assert out["numErrors"] == 0 and out["numWarnings"] == 1 and out["numInfos"] == 2
    assert out["infoMessages"] == {"ext": 1, unused: 2}
    assert len(out["issues"]) == 1
    warning = out["issues"][0]
    assert warning["severity"] == "WARNING"
    assert [c["message"] for c in warning["causes"]] == ["bad"]


def test_a_report_without_issues_is_unchanged_apart_from_the_counts() -> None:
    report = {"numErrors": 0, "numWarnings": 0, "numInfos": 0, "issues": []}
    assert trim_infos(report) == {**report, "infoMessages": {}}
