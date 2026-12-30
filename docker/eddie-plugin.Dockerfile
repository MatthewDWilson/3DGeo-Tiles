# syntax=docker/dockerfile:1
# SPDX-License-Identifier: AGPL-3.0-or-later
# EDDIE backend / worker image with the 3DGeo-Tiles plugin (plan §7 M12, ADR 0060).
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

# The pinned roofer release binary needs glibc 2.38 and GLIBCXX 3.4.32 (Ubuntu 24.04);
# the EDDIE images are Ubuntu 22.04 (glibc 2.35). roofer links only libc, libm,
# libstdc++ and libgcc_s, so the image carries those (and the loader) from Ubuntu 24.04
# for roofer alone, and its copy of roofer is pointed at them with patchelf.
FROM ubuntu:24.04 AS noble

# --- The core environment (shared by the backend and worker builds) ---------------
FROM ${CORE_BASE} AS core
USER root
ARG PIXI_VERSION=0.86.0
# The EDDIE runtime image has curl but no CA bundle.
RUN apt-get update && apt-get install -y --no-install-recommends ca-certificates patchelf \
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
COPY --from=noble /usr/lib/x86_64-linux-gnu/ld-linux-x86-64.so.2 \
     /usr/lib/x86_64-linux-gnu/libc.so.6 /usr/lib/x86_64-linux-gnu/libm.so.6 \
     /usr/lib/x86_64-linux-gnu/libstdc++.so.6 /usr/lib/x86_64-linux-gnu/libgcc_s.so.1 \
     /opt/3dgeo-tiles/tools/roofer-runtime/
RUN pixi run --frozen node-install \
 && scripts/install_roofer.sh \
 && patchelf --set-interpreter /opt/3dgeo-tiles/tools/roofer-runtime/ld-linux-x86-64.so.2 \
      --set-rpath /opt/3dgeo-tiles/tools/roofer-runtime tools/roofer-v1.1.0-beta.2/bin/roofer \
 && tools/bin/roofer --version \
 && THREEDGEO_PROJ_DIR=/opt/3dgeo-tiles/proj pixi run --frozen 3dgeo-tiles fetch-geoid --region nz \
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
# The EDDIE runtime image has no system CA bundle. Python's HTTP clients bring their own
# (certifi), but DuckDB's httpfs (the Overture sources) only reads the system paths:
# without this, live Overture reads fail with "Problem with the SSL CA cert".
RUN apt-get update && apt-get install -y --no-install-recommends ca-certificates \
 && rm -rf /var/lib/apt/lists/*
COPY --from=core /opt/3dgeo-tiles /opt/3dgeo-tiles
COPY packages/eddie-plugin /tmp/eddie-plugin
# /venv/bin/pip needs `source /venv/bin/activate` (its shebang is python3.12 on PATH); use
# the interpreter.
RUN /venv/bin/python -m pip install --no-deps --no-cache-dir /tmp/eddie-plugin \
 && rm -rf /tmp/eddie-plugin
ENV THREEDGEO_CLI=/opt/3dgeo-tiles/bin/3dgeo-tiles
USER nonroot
