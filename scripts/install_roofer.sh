#!/usr/bin/env bash
# SPDX-License-Identifier: AGPL-3.0-or-later
# Install the pinned roofer release binary (plan §6.6, ADR 0016) into tools/.
#
#   scripts/install_roofer.sh            # or: pixi run install-roofer
#
# Downloads the release tarball, verifies its sha256 (GitHub's published asset
# digest), extracts it to tools/roofer-<version>/ and links tools/bin/roofer.
# roofer is GPL-3.0; it runs as a separate program (subprocess) and is not
# redistributed by this repository.
set -euo pipefail

VERSION="v1.1.0-beta.2"
ASSET="roofer-linux-x86_64-${VERSION}.tar.gz"
SHA256="d9535d349c20ec87e2b7525e9bbe48b84a5913d67c65e77005a855eecb1b17a1"
URL="https://github.com/3DBAG/roofer/releases/download/${VERSION}/${ASSET}"

repo="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
dest="${repo}/tools/roofer-${VERSION}"
link="${repo}/tools/bin/roofer"

if [[ -x "${dest}/bin/roofer" ]]; then
  mkdir -p "$(dirname "${link}")"
  ln -sfn "../roofer-${VERSION}/bin/roofer" "${link}"
  echo "roofer ${VERSION} already installed"
  exit 0
fi

tmp="$(mktemp -d)"
trap 'rm -rf "${tmp}"' EXIT
curl -fsSL --retry 5 -o "${tmp}/${ASSET}" "${URL}"
echo "${SHA256}  ${tmp}/${ASSET}" | sha256sum --check --quiet -
mkdir -p "${tmp}/x"
tar -xzf "${tmp}/${ASSET}" -C "${tmp}/x"
rm -rf "${dest}"
mkdir -p "$(dirname "${dest}")" "$(dirname "${link}")"
chmod 0755 "${tmp}/x/bin/roofer"  # the tarball ships it without the execute bit
mv "${tmp}/x" "${dest}"
ln -sfn "../roofer-${VERSION}/bin/roofer" "${link}"
echo "installed roofer ${VERSION} (sha256 verified)"
