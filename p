#!/bin/bash
# p: play the release ROM in session `play`.  ./p "look" "goto 5 7" "text"   (tools/play.py lists the commands)
# One call at a time: each call loads the session's state and saves it at the end, so two at once would lose one's play.
cd "$(dirname "$0")" && mkdir --parents .tbd && exec flock .tbd/play.lock \
  uv run --quiet --script tools/tbd.py py tools/play.py play "$@" 2> >(grep --invert-match UV_NATIVE_TLS >&2)
