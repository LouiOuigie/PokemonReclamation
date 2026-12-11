#!/usr/bin/env bash
# Spike: imports the ROM HACK's own ROM into the native FireRed runtime (symbol-driven
# importer on gen1recomp's branch `pokemontbd`), then runs a driver on that data.
#   recomp/hackimport.sh import          import roms/pokefirered-debug-playtest.gba (once; --force to redo)
#   recomp/hackimport.sh [DRIVER]        run recomp/drivers/DRIVER.lua (default hackimport) on the imported hack
# The data lands in the LOVE identity "pokemontbd-hackimport". Our mod is NOT loaded
# (it assumes vanilla FireRed data). Everything runs off-screen.
#   TBD_HACK_ROM=/path/to/hack.gba (its .sym next to it)   TBD_SPEED=1
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
source "$ROOT/recomp/env.sh"

HACK_ROM="${TBD_HACK_ROM:-$ROOT/roms/pokefirered-debug-playtest.gba}"
HACK_SYM="${HACK_ROM%.gba}.sym"
VANILLA_SYM="$ROOT/.tbd/vanilla.sym"
IDENTITY="pokemontbd-hackimport"
OUT="$ROOT/.tbd/recomp/hackimport"
mkdir -p "$OUT"

# pret's symbol table for clean FireRed 1.0 (the branch `symbols` of pret/pokefirered).
if [ ! -s "$VANILLA_SYM" ]; then
  git -C "$ROOT/pokeTBD" show FETCH_HEAD:pokefirered.sym > "$VANILLA_SYM" 2>/dev/null || {
    git -C "$ROOT/pokeTBD" fetch --depth 1 pret symbols
    git -C "$ROOT/pokeTBD" show FETCH_HEAD:pokefirered.sym > "$VANILLA_SYM"
  }
fi

SYMBOL_ENV=(--env TBD_ROM_SYMBOLS="$HACK_SYM" --env TBD_ROM_VANILLA_SYMBOLS="$VANILLA_SYM" --env TBD_ROM_FILE="$HACK_ROM"
  --env TBD_ROOT="$ROOT" --env POKEPORT_IDENTITY="$IDENTITY" --env POKEPORT_VERSION=firered
  --env SDL_MAC_BACKGROUND_APP=1 --env POKEPORT_BACKGROUND=1)

if [ "${1:-}" = "import" ]; then
  [ "${2:-}" = "--force" ] && rm -rf "$LOVE_DATA/$IDENTITY"
  LOG="$OUT/import.log"
  rm -f "$LOG"
  SECONDS=0
  open -n -g -j -W -a "$LOVE_APP" --stdout "$LOG" --stderr "$LOG" "${SYMBOL_ENV[@]}" \
    --env POKEPORT_IMPORT_ONLY=1 --env POKEPORT_IMPORT_ROM="$HACK_ROM" \
    --args "$ROOT/gen1recomp" || true
  echo "import took ${SECONDS}s; log: $LOG"
  grep --extended-regexp --ignore-case "error|fail|warn|traceback" "$LOG" | head -60 || true
  [ -d "$LOVE_DATA/$IDENTITY/firered/data" ] || { echo "no imported data"; exit 1; }
  exit 0
fi

NAME="${1:-hackimport}"
export POKEPORT_SHOT_DIR="$OUT"
LOG="$OUT/$NAME.log"
rm -f "$LOG"
rm -rf "$LOVE_DATA/$IDENTITY/mods" "$LOVE_DATA/$IDENTITY/firered/saves"
open -n -g -j -W -a "$LOVE_APP" --stdout "$LOG" --stderr "$LOG" "${SYMBOL_ENV[@]}" \
  --env POKEPORT_SHOT_DIR="$OUT" --env POKEPORT_SPEED="${TBD_SPEED:-20}" \
  --env POKEPORT_DRIVER="$ROOT/recomp/drivers/$NAME.lua" \
  --args "$ROOT/gen1recomp" || true
grep --extended-regexp "^(PASS|FAIL|NOTE|PROBE|LUA ERROR|driver error)|stack traceback" "$LOG" || true
grep --quiet --extended-regexp "^PASS .* failures=0$" "$LOG"
