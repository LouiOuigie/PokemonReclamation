# Play from the screen

Use the session name and stopping point you were given. Play as you would on a handheld. Choose your own team and route. Say what you think you should do next and which clue gave you that idea.

On a handheld, use the normal controls. In the terminal, replace `river` with your session name. Run one line at a time and open the printed screenshot before deciding what to do.

```sh
tools/reclamation.py emu run river "frames 2" --quiet --shot --no-save
tools/reclamation.py emu run river "frames 60" --quiet --shot
tools/reclamation.py emu run river "press A" --quiet --shot
```

The second line waits about a second. The third taps A. Substitute B, START, SELECT, UP, DOWN, LEFT or RIGHT as needed. Repeat to continue.

Use only the screen, menus you open and things you learned while playing. Leave the code, guides, previous runs, other tools and cheats closed. If stuck, pause before accepting help. Record what you tried, what you expected and what happened. Keep a screenshot. At the stop, report your party and levels, losses, time, any help and what you would try next.
