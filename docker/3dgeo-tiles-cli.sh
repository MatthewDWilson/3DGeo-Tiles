#!/usr/bin/env bash
# SPDX-License-Identifier: AGPL-3.0-or-later
# The 3DGeo-Tiles CLI in its own pixi environment inside the EDDIE images (ADR 0053).
# The EDDIE plugin's worker task runs this as a subprocess.
set -eo pipefail
# shellcheck disable=SC1091
source /opt/3dgeo-tiles/activate.sh
exec 3dgeo-tiles "$@"
