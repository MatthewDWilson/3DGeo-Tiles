#!/usr/bin/env bash
# SPDX-License-Identifier: AGPL-3.0-or-later
# Install the pinned city-model QA tools (ADR 0053, ADR 0054) into tools/:
#   val3dity 2.7.0 (GPL-3.0)       built from the tagged source (commit checked)
#   cjval 0.10.0 (MIT)             built with cargo --locked from crates.io
#   citygml-tools 2.5.0 (Apache-2.0) the release zip (sha256 checked), on OpenJDK 21
# All three run as separate programs (subprocesses) and are not redistributed.
#
#   scripts/install_citymodel_tools.sh     # or: pixi run install-citymodel-tools
#
# The build environment is tools/citymodel/pixi.toml (its own lock file). The links
# go in tools/bin/; the citymodel stage and `doctor` find them there.
set -euo pipefail

VAL3DITY_TAG="2.7.0"
VAL3DITY_COMMIT="fbe9e4d65376e1c3f63401f15967485783f78c0a"
CJVAL_VERSION="0.10.0"
CGT_VERSION="2.5.0"
CGT_SHA256="bb2949fbc6c3ec44ec85c25a0bcdfe9accde9cbdb9e26ec773889779694710b1"
CGT_URL="https://github.com/citygml4j/citygml-tools/releases/download/v${CGT_VERSION}/citygml-tools-${CGT_VERSION}.zip"

repo="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
tools="${repo}/tools"
envdir="${tools}/citymodel"
bin="${tools}/bin"
mkdir -p "${bin}"
run() { pixi run --manifest-path "${envdir}/pixi.toml" "$@"; }
run true  # solve and install the environment

# val3dity
dest="${tools}/val3dity-${VAL3DITY_TAG}"
if [[ ! -x "${dest}/val3dity" ]]; then
  src="${tools}/src/val3dity-${VAL3DITY_TAG}"
  rm -rf "${src}"
  git clone -q --depth 1 --branch "${VAL3DITY_TAG}" https://github.com/tudelft3d/val3dity.git "${src}"
  got="$(git -C "${src}" rev-parse HEAD)"
  [[ "${got}" == "${VAL3DITY_COMMIT}" ]] || { echo "val3dity ${VAL3DITY_TAG} is ${got}, expected ${VAL3DITY_COMMIT}" >&2; exit 1; }
  mkdir -p "${src}/build"
  # val3dity sets CMAKE_CXX_FLAGS itself, which drops the conda compiler's include flag
  run bash -c "cd '${src}/build' && cmake .. -DCMAKE_BUILD_TYPE=Release -DCMAKE_PREFIX_PATH=\$CONDA_PREFIX -DCMAKE_CXX_STANDARD_INCLUDE_DIRECTORIES=\$CONDA_PREFIX/include >/dev/null && make -j\$(nproc) val3dity >/dev/null"
  mkdir -p "${dest}"
  cp "${src}/build/val3dity" "${dest}/val3dity"
  rm -rf "${src}"
fi
ln -sfn "../val3dity-${VAL3DITY_TAG}/val3dity" "${bin}/val3dity"

# cjval
dest="${tools}/cjval-${CJVAL_VERSION}"
if [[ ! -x "${dest}/bin/cjval" ]]; then
  run bash -c "CARGO_HOME='${tools}/src/cargo' OPENSSL_DIR=\$CONDA_PREFIX PKG_CONFIG_PATH=\$CONDA_PREFIX/lib/pkgconfig cargo install -q --locked cjval --version ${CJVAL_VERSION} --features build-binary --root '${dest}'"
  rm -rf "${tools}/src/cargo"
fi
ln -sfn "../cjval-${CJVAL_VERSION}/bin/cjval" "${bin}/cjval"

# citygml-tools, with a wrapper that runs it on the environment's Java
dest="${tools}/citygml-tools-${CGT_VERSION}"
if [[ ! -x "${dest}/citygml-tools" ]]; then
  tmp="$(mktemp -d)"
  trap 'rm -rf "${tmp}"' EXIT
  curl -fsSL --retry 5 -o "${tmp}/cgt.zip" "${CGT_URL}"
  echo "${CGT_SHA256}  ${tmp}/cgt.zip" | sha256sum --check --quiet -
  (cd "${tmp}" && python3 -m zipfile -e cgt.zip x)
  rm -rf "${dest}"
  mv "${tmp}/x/citygml-tools-${CGT_VERSION}" "${dest}"
  chmod 0755 "${dest}/citygml-tools"
fi
java_home="$(run bash -c 'echo $CONDA_PREFIX')"
cat > "${bin}/citygml-tools" <<WRAP
#!/usr/bin/env bash
# citygml-tools ${CGT_VERSION} on the city-model tools' OpenJDK (scripts/install_citymodel_tools.sh)
export JAVA_HOME="${java_home}"
exec "${dest}/citygml-tools" "\$@"
WRAP
chmod 0755 "${bin}/citygml-tools"

"${bin}/val3dity" --version | head -1
"${bin}/cjval" --version
"${bin}/citygml-tools" --version | head -1
echo "city-model tools installed"
