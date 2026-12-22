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

## When to pause

Stop immediately if the game crashes, freezes, seems impossible to continue or unexpectedly loses progress. Pause after three losses in a row to the same opponent, when you run out of ideas for where to go or before a long grind. Keep the session intact. Don’t reset or overwrite the save. Send the session name, last inputs, what you saw, time spent and a screenshot if available. Wait for the supervisor.

Use only your assigned session. The `./p` shortcut controls a shared session called `play`. Leave it alone.
