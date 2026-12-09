#!/usr/bin/env bash
# Play the native Theft and Reclamation:   recomp/play.sh
#   --new   throw the experimental save away and start over in the test room
# The first run imports your FireRed ROM (about 25 s). The game keeps one save of
# its own (LOVE identity "pokemontbd-play"), apart from every other save on this Mac.
# Controls: arrows move, Z = A, X = B, Enter/Esc = START, 1 / 0 = faster / slower.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
source "$ROOT/recomp/env.sh"

export POKEPORT_IDENTITY="pokemontbd-play"
if [ "${1:-}" = "--new" ] || [ ! -d "$LOVE_DATA/$POKEPORT_IDENTITY" ]; then tbd_fresh_identity; fi
tbd_link_mod
# The Johto songs are recorded from the ROM hack once (about a minute; they stay out of Git).
[ -f "$ROOT/recomp/mod/music/route29_loop.wav" ] || "$ROOT/recomp/export_music.py"
exec "$LOVE" "$ROOT/gen1recomp" --game=firered
