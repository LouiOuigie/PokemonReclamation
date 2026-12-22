#!/bin/bash
# p: play the ROM of emulator session `play`.  ./p "look" "goto 5 7" "text"   (tools/play.py lists the commands)
# Make the session first: tools/reclamation.py emu new play ROM --boot. Calls on one session queue up (tools/play.py locks it).
cd "$(dirname "$0")" && exec uv run --quiet --script tools/reclamation.py py tools/play.py play "$@" 2> >(grep --invert-match UV_NATIVE_TLS >&2)
