# Shared by recomp/play.sh and recomp/run.sh: where LOVE, the ROM and the save
# folders are. Source it; it defines LOVE, tbd_fresh_identity and tbd_link_mod.

ROOT="${ROOT:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)}"
LOVE_DATA="$HOME/Library/Application Support/LOVE"
# The identity whose folder holds the imported FireRed data (61 MB, made once).
BASE_IDENTITY="pokemontbd-experiment"

LOVE_APP="$ROOT/.tbd/love/love.app"
[ -d "$LOVE_APP" ] || LOVE_APP="/Applications/love.app"
LOVE="$LOVE_APP/Contents/MacOS/love"
[ -x "$LOVE" ] || { echo "LOVE 11.5 not found: unpack love.app into .tbd/love/ (see recomp/HANDOFF.md)" >&2; exit 1; }

# Imports the FireRed ROM once (about 25 s). The ROM is the clean FireRed 1.0
# dump the ROM hack is built from; pass its path as TBD_ROM if it lives elsewhere.
tbd_import_rom() {
  [ -d "$LOVE_DATA/$BASE_IDENTITY/firered/data" ] && return 0
  local rom="${TBD_ROM:-$HOME/PokemonTBD/Pokemon - FireRed PokemonTBD.gba}"
  [ -f "$rom" ] || { echo "FireRed ROM not found at $rom (set TBD_ROM=/path/to/firered.gba)" >&2; exit 1; }
  echo "Importing FireRed (once, about 25 s)..."
  (cd "$ROOT/gen1recomp" && POKEPORT_IDENTITY="$BASE_IDENTITY" POKEPORT_VERSION=firered \
    POKEPORT_IMPORT_ONLY=1 POKEPORT_IMPORT_ROM="$rom" POKEPORT_BACKGROUND=1 "$LOVE" . >/dev/null)
}

# A test identity starts empty and borrows the imported game data by symlink.
tbd_fresh_identity() {
  tbd_import_rom
  local dir="$LOVE_DATA/$POKEPORT_IDENTITY"
  rm -rf "$dir"
  mkdir -p "$dir"
  ln -s "$LOVE_DATA/$BASE_IDENTITY/firered" "$dir/firered"
}

# The mod lives in the parent repository; the engine finds it through a symlink
# in the save folder's mods/ (the submodule stays untouched).
tbd_link_mod() {
  local dir="$LOVE_DATA/$POKEPORT_IDENTITY/mods"
  mkdir -p "$dir"
  ln -sfn "$ROOT/recomp/mod" "$dir/pokemontbd"
}
