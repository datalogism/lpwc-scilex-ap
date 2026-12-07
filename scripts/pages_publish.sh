#!/usr/bin/env bash
# Publish the AP viewer on Codeberg Pages: the content of ap-viewer/ becomes the single commit of
# the `pages` branch of the origin remote, served at https://<user>.codeberg.page/<repo>/.
#
#   python scripts/ap_viewer.py        # refresh ap-viewer/data.js first
#   bash scripts/pages_publish.sh
#
# The branch is generated: it is rebuilt and force-pushed each time, the working tree and the
# index of this repository are not touched.
set -euo pipefail

root="$(cd "$(dirname "$0")/.." && pwd)"
remote="$(git -C "$root" remote get-url origin)"
[ -f "$root/ap-viewer/index.html" ] && [ -f "$root/ap-viewer/data.js" ] || { echo "ap-viewer/ is incomplete: run python scripts/ap_viewer.py" >&2; exit 1; }

tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT
cp -r "$root/ap-viewer/." "$tmp/"
git -C "$tmp" init -q -b pages
git -C "$tmp" add -A
git -C "$tmp" -c user.name="$(git -C "$root" config user.name)" -c user.email="$(git -C "$root" config user.email)" \
    commit -q -m "AP viewer, from $(git -C "$root" rev-parse --short HEAD)"
git -C "$tmp" push -f "$remote" pages
echo "published: $(echo "$remote" | sed -E 's#https://codeberg.org/([^/]+)/([^/.]+)(\.git)?/?$#https://\1.codeberg.page/\2/#')"
