#!/bin/zsh
# How long an edit takes to see, in the ROM hack and in the native game (about 5 minutes).
# The table in docs/adr/native-experiment-on-gen1recomp.md comes from this, run on 2026-12-22.
#   A  one line of dialogue, seen in its scene
#   B  a battle rule (the refusal odds), tested
#   C  another story point
# Needs the headless emulator (README.md, "Headless playtesting"). It edits two files in game/
# and puts them back, also when stopped with Ctrl-C.
# The two sides are not the same test: the native drivers check the outcome, the ROM's scenario
# only takes pictures. Compare times only from one run, on a quiet Mac: with other work going on
# every number grows, and not evenly.
cd "$(dirname "$0")/.."
zmodload zsh/datetime
TEXT=game/data/maps/TeamRocketBase_B3F/text.inc
RULE=game/src/theft.c
git diff --quiet -- $TEXT $RULE || { echo "measure: $TEXT or $RULE has edits; commit them first"; exit 1 }
KEEP=$(mktemp -d)
cp $TEXT $KEEP/text.inc
cp $RULE $KEEP/theft.c
restore() { cp $KEEP/text.inc $TEXT; cp $KEEP/theft.c $RULE; }
trap restore EXIT
trap 'exit 1' INT TERM

timed() {
  local start=$EPOCHREALTIME
  "$@" > $KEEP/log 2>&1
  local code=$?
  printf "%6.1f s  %s  %s\n" $((EPOCHREALTIME - start)) "$([[ $code = 0 ]] && echo ok || echo "FAILED ($code)")" "$*"
  [[ $code = 0 ]] || tail -5 $KEEP/log
}

echo "first builds (not counted)"
timed tools/reclamation.py build-playtest reclamation
timed tools/native.py import

echo "A: a line of dialogue"
sed -i '' 's/Do not mistake this for kindness/Do not mistake this for a kindness/' $TEXT
git diff --quiet -- $TEXT && { echo "measure: the line to edit has changed in $TEXT"; exit 1 }
echo "- ROM"
timed tools/reclamation.py build-playtest reclamation
timed tools/reclamation.py emu run playtest --script tools/scenarios/reclamation-giovanni.txt --no-save --sheet
echo "- native"
timed tools/native.py import
echo "  (expected to fail one check: the driver compares GIOVANNI's words, and sees the edit)"
timed tools/native.py run scene_reclamation theft reclaim
cp $KEEP/text.inc $TEXT

echo "B: a battle rule"
sed -i '' 's/if (Random() % 100 >= percent)/if (Random() % 101 >= percent)/' $RULE
git diff --quiet -- $RULE && { echo "measure: the rule to edit has changed in $RULE"; exit 1 }
echo "- ROM (then the emulator, as in A)"
timed tools/reclamation.py build-playtest reclamation
cp $KEEP/theft.c $RULE
echo "- native (the mod is read at launch, so nothing is built; the import below only undoes A)"
timed tools/native.py import
timed tools/native.py run scene_reclamation theft reclaim

echo "C: another story point"
echo "- ROM"
timed tools/reclamation.py build-playtest blackthorn
echo "- native"
timed tools/native.py run scene_summons play
