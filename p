#!/bin/bash
# p: play the release ROM in session `play`.  ./p "look" "goto 5 7" "text"   (tools/play.py lists the commands)
cd "$(dirname "$0")" && exec uv run --quiet --script tools/tbd.py py tools/play.py play "$@" 2> >(grep --invert-match UV_NATIVE_TLS >&2)
