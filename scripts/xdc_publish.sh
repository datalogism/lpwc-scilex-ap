#!/usr/bin/env bash
# Publish a snapshot of this working tree to X-DigCheck through a local git mirror.
#
# X-DigCheck only registers git URLs and clones with --depth 1, so it needs a smart
# transport. This script snapshots the working tree (tracked + untracked-but-not-
# ignored files) into a throwaway repo under .xdc/ (gitignored) and refreshes the
# bare repo served by `git daemon`. It never touches this repo's own history.
#
#   scripts/xdc_publish.sh            # snapshot -> .xdc/serve/scilex-lpwc-ap.git
#   scripts/xdc_publish.sh --serve    # same, then run git daemon (foreground)
#
# X-DigCheck (in Docker) clones git://host.docker.internal:9418/scilex-lpwc-ap.git
# Then: curl -X POST localhost:5000/api/repositories/scilex-lpwc-ap-local-mirror-262504/sync
set -euo pipefail
SRC="$(cd "$(dirname "$0")/.." && pwd)"
X="$SRC/.xdc"; W="$X/mirror-work"; BARE="$X/serve/scilex-lpwc-ap.git"
mkdir -p "$W" "$X/serve"
cd "$SRC"
git ls-files -co --exclude-standard -z | tar --null --ignore-failed-read -T - -cf - 2>/dev/null \
  | (cd "$W" && find . -mindepth 1 -maxdepth 1 ! -name .git -exec rm -rf {} + && tar -xf -)
cd "$W"
[ -d .git ] || { git init -q -b main; git config user.name "xdc-mirror"; git config user.email "mirror@localhost"; }
git add -A
git commit -q -m "snapshot $(date -Iseconds)" || echo "(no change)"
rm -rf "$BARE"; git clone -q --bare "$W" "$BARE"
touch "$BARE/git-daemon-export-ok"
git -C "$W" log --oneline -1
if [ "${1:-}" = "--serve" ]; then
  exec git daemon --base-path="$X/serve" --listen=127.0.0.1 --port=9418 --reuseaddr --verbose "$X/serve"
fi
