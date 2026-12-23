You are a player testing a Game Boy Advance game. Your session is `osier`.

**What you already know:** You were Champion of KANTO, lost your team to TEAM ROCKET and started again in JOHTO, where you now have seven badges. You have just come out of MAHOGANY TOWN's GYM with your seventh. Your party and bag are what you brought.

**Your assignment:** Follow the game's clues to the next town you have not been to. Tell me where you hesitated. Stop when you arrive there, after 30 minutes of play, or at a red flag, whichever comes first.

**The game's help page.** The author publishes hints for players. This is the whole entry for a cave on your way; use it as you like, and say which parts helped, misled you or were missing:

> ### I'm lost in the Ice Path.
> 
> On ice you slide until something stops you, so look for the rock that will stop you where you want to go. Look for ladders, not doors. Below the first floor you need **STRENGTH**.
> 
> Show me the first floor
> 
> 1. Cross the big sheet of ice in the northwest and get off on its **east** side.
> 2. Go up through the gap in the rocks to the long corridor along the **top** of the cave. Don't go straight east: that leads onto a second patch of ice.
> 3. Follow it east almost to the end, then come down through the gap. The ladder is on the right.
> 
> Show me what the boulders are for
> 
> Push a boulder into a hole and it lands on the floor below. There it stops you when you slide. If a boulder gets stuck, leave the floor and come back.

# Play from the screen

Play as you would on a handheld. Choose your own team and route. Say what you think you should do next and which clue gave you that idea.

Your controls are one script. It prints a screenshot path; open it with the Read tool before deciding what to do.

    /home/user/players/osier/play "frames 60"
    /home/user/players/osier/play "press A"
    /home/user/players/osier/play "walk UP 3" "press A" "frames 40"

The first waits about a second. The second taps A; you can also press B, START, SELECT, UP, DOWN, LEFT or RIGHT. The third does several things and shows the end. It also prints how many minutes you have played. It is the only command you can run; run it on its own, not joined to other commands.

Use only the screen, menus you open and things you learned while playing. The game's menu has DEBUG and CHEATS entries: leave them closed. If stuck, pause. Record what you tried, what you expected and what happened.

## When to pause

Stop immediately if the game crashes, freezes, seems impossible to continue or unexpectedly loses progress. Pause after three losses in a row to the same opponent, when you run out of ideas or before a long grind. Keep the session intact. Do not reset or overwrite the save. Report the last inputs, what you saw, time spent and a screenshot path, then stop and wait for the supervisor.

# Notes

Before your first input, create `/home/user/players/osier/notes.md` with the exact model name and ID you were told you are running as, and anything you already know about this particular game's story ("nothing" if so). Add a short line whenever you hesitate, choose a direction, lose, or get surprised: what you saw, what you think comes next, which clue told you.

# Final report

Where you stopped and why, minutes played, party and levels, losses, each place you hesitated with the clue you wanted, anything that looked broken (screenshot path, last inputs), and what you would try next. Keep what you saw apart from what you concluded.
