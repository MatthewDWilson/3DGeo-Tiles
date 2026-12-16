# syntax=docker/dockerfile:1
# SPDX-License-Identifier: AGPL-3.0-or-later
# EDDIE backend / worker image with the 3DGeo-Tiles plugin (plan §7 M12, ADR 0053).
#
# Built by docker/compose.eddie.yml FROM the local EDDIE images (eddie-backend:latest,
# eddie-celery_worker:latest). The build context is this repository (.dockerignore
# sends only what is needed).
#
# - The core runs in its own pixi environment at /opt/3dgeo-tiles (pixi.lock), so
#   its GDAL/PDAL/PROJ stack never meets EDDIE's packed conda environment in /venv.
#   The plugin's task calls it as a subprocess (/opt/3dgeo-tiles/bin/3dgeo-tiles).
# - The plugin itself is pure Python and goes into /venv with no dependencies.
# - The pinned roofer binary (ADR 0016), the Node tools (validator) and the geoid
#   grid are installed with the core.

ARG EDDIE_IMAGE=eddie-backend:latest
ARG CORE_BASE=eddie-backend:latest

# --- The core environment (shared by the backend and worker builds) ---------------
FROM ${CORE_BASE} AS core
USER root
ARG PIXI_VERSION=0.86.0
# The EDDIE runtime image has curl but no CA bundle.
RUN apt-get update && apt-get install -y --no-install-recommends ca-certificates \
 && rm -rf /var/lib/apt/lists/*
RUN curl -fsSL --retry 5 -o /usr/local/bin/pixi \
      "https://github.com/prefix-dev/pixi/releases/download/v${PIXI_VERSION}/pixi-x86_64-unknown-linux-musl" \
 && chmod 0755 /usr/local/bin/pixi
WORKDIR /opt/3dgeo-tiles
ENV PIXI_HOME=/opt/pixi PIXI_CACHE_DIR=/tmp/pixi-cache
COPY pixi.toml pixi.lock aoi.geojson VERSION LICENSE ./
COPY packages/core packages/core
RUN pixi install --locked && rm -rf /tmp/pixi-cache
COPY tools/node/package.json tools/node/package-lock.json tools/node/
COPY scripts/install_roofer.sh scripts/
RUN pixi run --frozen node-install \
 && scripts/install_roofer.sh \
 && THREEDGEO_PROJ_DIR=/opt/3dgeo-tiles/proj pixi run --frozen 3dgeo-tiles fetch-geoid \
 && rm -rf /root/.npm /root/.cache
COPY config config
COPY styles styles
COPY docker/3dgeo-tiles-cli.sh bin/3dgeo-tiles
RUN pixi shell-hook --frozen > activate.sh \
 && echo 'export THREEDGEO_PROJ_DIR="${THREEDGEO_PROJ_DIR:-/opt/3dgeo-tiles/proj}"' >> activate.sh \
 && chmod -R a+rX /opt/3dgeo-tiles

# --- EDDIE + plugin ---------------------------------------------------------------
FROM ${EDDIE_IMAGE}
USER root
COPY --from=core /opt/3dgeo-tiles /opt/3dgeo-tiles
COPY packages/eddie-plugin /tmp/eddie-plugin
# /venv/bin/pip has a broken shebang in the EDDIE images; use the interpreter.
RUN /venv/bin/python -m pip install --no-deps --no-cache-dir /tmp/eddie-plugin \
 && rm -rf /tmp/eddie-plugin
ENV THREEDGEO_CLI=/opt/3dgeo-tiles/bin/3dgeo-tiles
USER nonroot
