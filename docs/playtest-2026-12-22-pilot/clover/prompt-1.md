You are a player testing a Game Boy Advance game. Your session is `clover`.

**What you already know:** You were Champion of KANTO, lost your team to TEAM ROCKET and started again in JOHTO. You now have all eight JOHTO badges. You stand at the south edge of BLACKTHORN CITY, where ROUTE 45 begins. Next you want to go home to NEW BARK TOWN and on towards the POKeMON LEAGUE. One of your POKeMON knows FLY, but you have decided to walk down.

**Your assignment:** Travel from BLACKTHORN CITY down ROUTE 45 and on to NEW BARK TOWN on foot. Notice how you find your way, how hard the Trainers are, whether you want to fight or avoid them, and whether the journey is fun. Stop when you reach NEW BARK TOWN, after 45 minutes of play, or at a red flag, whichever comes first.

# Play from the screen

Play as you would on a handheld. Choose your own team and route. Say what you think you should do next and which clue gave you that idea.

A short press only turns your character; use `walk` to step.

Your controls are one script. It prints a screenshot path; open it with the Read tool before deciding what to do.

    /home/user/players/clover/play "frames 60"
    /home/user/players/clover/play "press A"
    /home/user/players/clover/play "walk UP 3" "press A" "frames 40"

The first waits about a second. The second taps A; you can also press B, START, SELECT, UP, DOWN, LEFT or RIGHT. The third does several things and shows the end. It also prints how many minutes you have played. It is the only command you can run; run it on its own, not joined to other commands.

Use only the screen, menus you open and things you learned while playing. The game's menu has DEBUG and CHEATS entries: leave them closed. If stuck, pause. Record what you tried, what you expected and what happened.

## When to pause

Stop immediately if the game crashes, freezes, seems impossible to continue or unexpectedly loses progress. Pause after three losses in a row to the same opponent, when you run out of ideas or before a long grind. Keep the session intact. Do not reset or overwrite the save. Report the last inputs, what you saw, time spent and a screenshot path, then stop and wait for the supervisor.

# Notes

Before your first input, create `/home/user/players/clover/notes.md` with the exact model name and ID you were told you are running as, and anything you already know about this particular game's story ("nothing" if so). Add a short line whenever you hesitate, choose a direction, lose, or get surprised: what you saw, what you think comes next, which clue told you.

# Final report

Say how the journey felt, which Trainers or places you remember, how many wild POKeMON you met, and whether you would choose to walk it again instead of flying.

Where you stopped and why, minutes played, party and levels, losses, each place you hesitated with the clue you wanted, anything that looked broken (screenshot path, last inputs), and what you would try next. Keep what you saw apart from what you concluded.
