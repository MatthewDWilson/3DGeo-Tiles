# SPDX-License-Identifier: AGPL-3.0-or-later
"""A second EDDIE plugin for the co-hosting test (plan §7 M12, test 2). It deliberately
uses the same local names as eddie_3dgeo_tiles where EDDIE namespaces them (WPS process
``build``, a ``/products`` route, a task named ``build``) to show they do not collide."""

from eddie.tasks import OnFailureStateTask, app
from flask import Blueprint
from pywps import LiteralOutput, Process

blueprint = Blueprint("eddie_mockplugin", __name__, url_prefix="/mock")


@blueprint.route("/products", methods=["GET"])
def products() -> dict:
    return {"mock": True}


@app.task(base=OnFailureStateTask, name="eddie_mockplugin.build")
def build() -> str:
    return "mock"


def _handler(request, response):
    response.outputs["out"].data = "mock"
    return response


processes = [
    Process(
        _handler,
        identifier="build",
        title="Mock build",
        outputs=[LiteralOutput("out", "Out", data_type="string")],
    )
]


def catalog() -> list[dict]:
    return [{"type": "group", "name": "Mock", "members": []}]
