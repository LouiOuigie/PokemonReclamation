#!/bin/bash
# 30 mixed helper commands, timed: 24 in the overworld (ckpt-r2-leg45) and 6 in a battle
# (ckpt-r2-l43-karen-2-stopped). Pass 1: each command is its own call. Pass 2: the same commands as
# ONE call per checkpoint. The difference is the fixed cost of a call (uv, Python, load and save state).
# Run from anywhere, with game/pokefirered.gba built at game commit 5a927b6 (see README.md).
# Works on macOS and Linux (perl for the clock: macOS's date has no nanoseconds).
cd "$(dirname "$0")/../../.." || exit 1
BENCH=docs/playtest-2026-12/bench
OW=(look text bag "goto 3 12" look "goto 13 12" bag text look "goto 7 13" b look "goto 13 12" text bag look "goto 3 12" look text bag "goto 13 12" look b text)
BT=(b "fight 2" b "fight 4" b text)
now() { perl -MTime::HiRes=time -e 'printf "%.3f\n", time'; }
reset() { rm -rf ".reclamation/emu/$1"; mkdir -p ".reclamation/emu/$1"; cp "$BENCH/$2/state.ss" "$BENCH/$2/session.json" ".reclamation/emu/$1/"; }
t() { local s; s=$(now); uv run --quiet --script tools/reclamation.py py tools/play.py "$@" > /dev/null 2>&1; perl -e 'printf "%.3f", $ARGV[0] - $ARGV[1]' "$(now)" "$s"; }
printf 'pass\tcheckpoint\tcommand\tseconds\n'
reset tm ckpt-r2-leg45; for c in "${OW[@]}"; do printf 'separate\tleg45\t%s\t%s\n' "$c" "$(t tm "$c")"; done
reset tm ckpt-r2-l43-karen-2-stopped; for c in "${BT[@]}"; do printf 'separate\tkaren\t%s\t%s\n' "$c" "$(t tm "$c")"; done
reset tm ckpt-r2-leg45; printf 'one-call\tleg45\t(24 commands)\t%s\n' "$(t tm "${OW[@]}")"
reset tm ckpt-r2-l43-karen-2-stopped; printf 'one-call\tkaren\t(6 commands)\t%s\n' "$(t tm "${BT[@]}")"
rm -rf .reclamation/emu/tm
