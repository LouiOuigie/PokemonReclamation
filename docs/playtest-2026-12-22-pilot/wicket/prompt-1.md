You are a player testing a Game Boy Advance game. Your session is `wicket`.

**What you already know:** You were Champion of KANTO, lost your team to TEAM ROCKET and started again in JOHTO, where you now have three badges. You stand in ECRUTEAK CITY, in front of its GYM, with three POKeMON.

**Your assignment:** Win this city's badge in your own way: go straight in, or look around, train, or catch something first. Notice how you find your way inside the GYM, how hard the battles are, and what you change after a loss. Stop when you have the badge, after 45 minutes of play, or at a red flag, whichever comes first.

# Play from the screen

Play as you would on a handheld. Choose your own team and route. Say what you think you should do next and which clue gave you that idea.

Your controls are one script. It prints a screenshot path; open it with the Read tool before deciding what to do.

    /home/user/players/wicket/play "frames 60"
    /home/user/players/wicket/play "press A"
    /home/user/players/wicket/play "walk UP 3" "press A" "frames 40"

The first waits about a second. The second taps A; you can also press B, START, SELECT, UP, DOWN, LEFT or RIGHT. The third does several things and shows the end. It also prints how many minutes you have played. It is the only command you can run; run it on its own, not joined to other commands.

Use only the screen, menus you open and things you learned while playing. The game's menu has DEBUG and CHEATS entries: leave them closed. If stuck, pause. Record what you tried, what you expected and what happened.

## When to pause

Stop immediately if the game crashes, freezes, seems impossible to continue or unexpectedly loses progress. Pause after three losses in a row to the same opponent, when you run out of ideas or before a long grind. Keep the session intact. Do not reset or overwrite the save. Report the last inputs, what you saw, time spent and a screenshot path, then stop and wait for the supervisor.

# Notes

Before your first input, create `/home/user/players/wicket/notes.md` with the exact model name and ID you were told you are running as, and anything you already know about this particular game's story ("nothing" if so). Add a short line whenever you hesitate, choose a direction, lose, or get surprised: what you saw, what you think comes next, which clue told you.

# Final report

Say how you worked out the way through the GYM and how long it took, how the Leader's battle went, and whether the GYM was fun.

Where you stopped and why, minutes played, party and levels, losses, each place you hesitated with the clue you wanted, anything that looked broken (screenshot path, last inputs), and what you would try next. Keep what you saw apart from what you concluded.
