#!/usr/bin/env bash
# The experiment's video: plays the tour (recomp/drivers/tour.lua) off-screen, mixes each
# clip's soundtrack from what the engine played, and joins the clips with title cards.
#   recomp/tour.sh            -> .tbd/clips/native-tour.mp4
#   recomp/tour.sh --no-play  reuse the frames of the last run
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"
FRAMES=".tbd/recomp/tour"
OUT=".tbd/clips/tour"
mkdir -p "$OUT"
if [ "${1:-}" != "--no-play" ]; then
  recomp/run.sh tour | grep --extended-regexp "FAIL|failures|USE"
  recomp/run.sh reclamation | grep --extended-regexp "FAIL|failures"
fi

# The grass walks are recorded once per try; the log says which try met the wanted Pokemon.
day="$(grep --only-matching "USE 3-day [^ ]*" "$FRAMES/only.log" | cut -d' ' -f3)"
night="$(grep --only-matching "USE 6-night [^ ]*" "$FRAMES/only.log" | cut -d' ' -f3)"

parts=()
card() { recomp/clip.py title "$2" "$OUT/card-$1" >/dev/null; parts+=("$OUT/card-$1.mp4"); }
clip() {
  recomp/mix.py "$FRAMES/frames-$1" > "$OUT/$1.sound.txt"
  recomp/clip.py clip "$FRAMES/frames-$1" "$OUT/$1" --window >/dev/null
  parts+=("$OUT/$1.mp4")
}
card 0 "PokemonTBD on the native engine|New Bark Town - Route 29 - New Bark Town"
card 1 "1. Out of the door: New Bark Town|its name, its song, a sign, Silver"; clip 1-town
card 2 "2. West onto Route 29|the song changes with the map";             clip 2-onto-route29
card 3 "3. Route 29 at noon|the grass holds daytime Pokemon";             clip "$day"
card 4 "4. The camera pulled back|where the town meets the route";        clip 4-wide
card 5 "5. Evening comes on|16:00 to 22:00 in six seconds";               clip 5-evening
card 6 "6. The same grass at 22:00|night-time Pokemon";                   clip "$night"
card 7 "7. Back east and home";                                           clip 7-home
card 8 "8. The town's song twice|PokemonTBD's arrangement, then HeartGold's"; clip 8-music
card 9 "9. Max, Dori and Andrew|the full pictures in battle";             clip 9a-max; clip 9b-dori; clip 9c-andrew
# The Reclamation's clip comes from its own driver (recomp/run.sh reclamation).
if [ -d .tbd/recomp/reclamation/frames-refusal ]; then
  FRAMES=".tbd/recomp/reclamation"
  card 10 "10. The Reclamation|BLAZE refuses Max, then the PC after the win"; clip refusal
fi
recomp/clip.py join .tbd/clips/native-tour.mp4 "${parts[@]}"
