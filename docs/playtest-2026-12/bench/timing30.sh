#!/bin/bash
# 30 mixed commands: 24 in the overworld (ckpt-r2-leg45) + 6 in a battle (ckpt-r2-l43-karen-2-stopped).
# Pass 1: each command is its own ./p call. Pass 2: the same commands as ONE call per checkpoint.
cd /home/user/PokemonTBD
OW=(look text bag "goto 3 12" look "goto 13 12" bag text look "goto 7 13" b look "goto 13 12" text bag look "goto 3 12" look text bag "goto 13 12" look b text)
BT=(b "fight 2" b "fight 4" b text)
reset() { rm --recursive --force .tbd/emu/$1; mkdir --parents .tbd/emu/$1; cp .tbd/playthrough/$2/{state.ss,session.json} .tbd/emu/$1/; }
t() { local s=$(date +%s.%N); uv run --quiet --script tools/tbd.py py tools/play.py "$@" > /tmp/claude-0/s/813019594203/scratchpad/ho/last.txt 2>&1; printf '%.3f' "$(echo "$(date +%s.%N) - $s" | bc)"; }
echo "pass	checkpoint	command	seconds"
reset tm ckpt-r2-leg45; for c in "${OW[@]}"; do echo "separate	leg45	$c	$(t tm "$c")"; done
reset tm ckpt-r2-l43-karen-2-stopped; for c in "${BT[@]}"; do echo "separate	karen	$c	$(t tm "$c")"; done
reset tm ckpt-r2-leg45; echo "one-call	leg45	(24 commands)	$(t tm "${OW[@]}")"
reset tm ckpt-r2-l43-karen-2-stopped; echo "one-call	karen	(6 commands)	$(t tm "${BT[@]}")"
grep --count '^> ' /tmp/claude-0/s/813019594203/scratchpad/ho/last.txt >&2
rm --recursive --force .tbd/emu/tm .tbd/emu/tb
