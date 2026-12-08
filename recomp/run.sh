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

cd "$ROOT/gen1recomp"
STATUS=0
for PHASE in $PHASES; do
  if [ "$PHASE" = "$FIRST" ]; then tbd_fresh_identity; fi
  tbd_link_mod
  echo "== $TAG: $PHASE"
  TBD_PHASE="$PHASE" POKEPORT_VERSION=firered POKEPORT_BACKGROUND=1 POKEPORT_SPEED="${TBD_SPEED:-20}" \
    POKEPORT_DRIVER="$ROOT/recomp/drivers/$NAME.lua" "$LOVE" . 2>&1 \
    | grep --extended-regexp "^(PASS|FAIL|NOTE|PROBE|LUA ERROR)|pokemontbd|rror:|stack traceback|^\s+\S+\.lua:" || true
  [ "${PIPESTATUS[0]}" = "0" ] || STATUS=1
done
exit $STATUS
