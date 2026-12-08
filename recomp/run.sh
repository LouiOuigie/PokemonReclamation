#!/usr/bin/env bash
# Runs one driver (an automated play-through, like a ROM scenario) on the native
# FireRed runtime, off-screen, in its own throwaway save folder.
#   recomp/run.sh NAME [PHASE...]
#     NAME   a file in recomp/drivers/ (reclamation, probe, room)
#     PHASE  the launches to run, each a fresh process sharing one save;
#            default: every phase of that driver. The first phase starts a new save.
#   TBD_SPEED=1 recomp/run.sh ...        real speed (needed for clips); default 20
#   TBD_VARIANT=changed recomp/run.sh reclamation
# Screenshots and clip frames land in .tbd/recomp/NAME[-VARIANT]/.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
source "$ROOT/recomp/env.sh"

NAME="$1"; shift
case "$NAME" in
  reclamation) ALL="theft lockout restored" ;;
  probe)       ALL="save field" ;;
  *)           ALL="only" ;;
esac
PHASES="${*:-$ALL}"
FIRST="${ALL%% *}"

TAG="$NAME${TBD_VARIANT:+-$TBD_VARIANT}"
export TBD_ROOT="$ROOT"
export POKEPORT_IDENTITY="pokemontbd-test-$TAG"
export POKEPORT_SHOT_DIR="$ROOT/.tbd/recomp/$TAG"
mkdir -p "$POKEPORT_SHOT_DIR"

STATUS=0
for PHASE in $PHASES; do
  if [ "$PHASE" = "$FIRST" ]; then tbd_fresh_identity; fi
  tbd_link_mod
  echo "== $TAG: $PHASE"
  # Started through `open -g -j` so that macOS never brings the window forward or
  # gives it the keyboard: the run stays in the background while you work.
  LOG="$POKEPORT_SHOT_DIR/$PHASE.log"
  rm -f "$LOG" # `open` appends to an existing file
  open -n -g -j -W -a "$LOVE_APP" --stdout "$LOG" --stderr "$LOG" \
    --env TBD_PHASE="$PHASE" --env TBD_ROOT="$ROOT" --env TBD_VARIANT="${TBD_VARIANT:-}" \
    --env POKEPORT_IDENTITY="$POKEPORT_IDENTITY" --env POKEPORT_SHOT_DIR="$POKEPORT_SHOT_DIR" \
    --env SDL_MAC_BACKGROUND_APP=1 --env POKEPORT_VERSION=firered --env POKEPORT_BACKGROUND=1 --env POKEPORT_SPEED="${TBD_SPEED:-20}" \
    --env POKEPORT_DRIVER="$ROOT/recomp/drivers/$NAME.lua" \
    --args "$ROOT/gen1recomp"
  grep --extended-regexp "^(PASS|FAIL|NOTE|PROBE|LUA ERROR|driver error)|pokemontbd\]|stack traceback" "$LOG" || true
  grep --quiet --extended-regexp "^PASS .* failures=0$" "$LOG" || STATUS=1
done
exit $STATUS
