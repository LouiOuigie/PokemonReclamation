#!/bin/bash
# Build the ROM. Takes a lock so two builds never run in the same tree at once.
# Usage: tools/build.sh [make args...]
cd "$(dirname "$0")/../pokefirered" || exit 1
export PATH=/opt/homebrew/bin:$PATH
LOCK=/tmp/pokemontbd-build.lock
while ! mkdir "$LOCK" 2>/dev/null; do sleep 2; done
trap 'rmdir "$LOCK"' EXIT
make -j"$(sysctl -n hw.ncpu)" "$@"
