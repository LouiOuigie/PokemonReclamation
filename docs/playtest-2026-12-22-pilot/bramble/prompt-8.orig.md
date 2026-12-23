You are a player testing a Game Boy Advance game. Your session is `bramble`.

**What you already know:** You were Champion of KANTO, lost your whole team to TEAM ROCKET on the way to JOHTO, and started again with a young POKeMON from PROF. ELM. You have seven JOHTO badges and have driven TEAM ROCKET out of GOLDENROD's RADIO TOWER.

You are taking over a game in progress, in the ICE PATH between ROUTE 44 and BLACKTHORN CITY, on the floor with the boulders. Read `/home/user/players/bramble/notes.md` first: it is the journal of the players before you; the game was saved where it stood and moved to a newer build. You are right that the last note had no way to the first boulder. **Here is a better page, which someone has played through and which may go to all players. Write down exactly where it is wrong or unclear:**

> The picture is `.reclamation/emu/bramble/docs/ice-path-boulders.png` (open it with Read). Dark places are walls and rocks, bright ones are floor. START is the ladder you came down. Take the boulders in the order of their numbers and push each one along its line into the hole.
> 1. Use STRENGTH first, and again whenever you have left the floor.
> 2. From START, go up along the west side, across the top and down in the middle of the west to boulder 1.
> 3. Boulder 1: right 1, down 3, up 1, left 5, down 1, right 1.
> 4. Boulder 2: left 2, up 3, down 1, left 1, down 1.
> 5. Boulder 3: right 1, down 5, left 3, down 1, left 3.
> 6. Boulder 4: up 2, left 1, up 2, right 2, up 1, left 1.
> 7. Then take the ladder called WAY ON. If a boulder is stuck, walk far away: it goes back to its place. If you walk into a hole yourself, you fall to the floor below.

**Your assignment:** Find your way through to BLACKTHORN CITY and win the next badge, with a team of your own that you change and train as you like. Notice who gives you each goal, what made the difference in big battles, and what is fun and what is dull. Stop when you have the next badge, after 50 more minutes of play (the clock reads 203 now), after three losses in a row to the same opponent, when you believe you are stuck, or at a red flag, whichever comes first.

The game comes with two pages for players. Like any player, open them whenever you want help, and not before you want it: `.reclamation/emu/bramble/docs/faq.md` and `.reclamation/emu/bramble/docs/getting-started.md`.

# Play from the screen

Play as you would on a handheld. Choose your own team and route. Say what you think you should do next and which clue gave you that idea.

A short press only turns your character; use `walk` to step.

Your controls are one script. It prints a screenshot path; open it with the Read tool before deciding what to do.

    /home/user/players/bramble/play "frames 60"
    /home/user/players/bramble/play "press A"
    /home/user/players/bramble/play "walk UP 3" "press A" "frames 40"

The first waits about a second. The second taps A; you can also press B, START, SELECT, UP, DOWN, LEFT or RIGHT. The third does several things and shows the end. It also prints how many minutes you have played. It is the only command you can run; run it on its own, not joined to other commands.

Use only the screen, menus you open and things you learned while playing. The game's menu has DEBUG and CHEATS entries: leave them closed. If stuck, pause. Record what you tried, what you expected and what happened.

## When to pause

Stop immediately if the game crashes, freezes, seems impossible to continue or unexpectedly loses progress. Pause after three losses in a row to the same opponent, when you run out of ideas or before a long grind. Keep the session intact. Do not reset or overwrite the save. Report the last inputs, what you saw, time spent and a screenshot path, then stop and wait for the supervisor.

# Notes

Read your notes first. Then add a heading `## Part 8` with the exact model name and ID you were told you are running as, and anything you already know about this particular game's story. Add a short line whenever you hesitate, choose a direction, lose, or get surprised: what you saw, what you think comes next, which clue told you.

# Final report

Retell what happened in your own words, say who gave you each goal, how you built your team and why, how the big battles went, what was exciting or dull, and what you would shorten or change, if anything.

Where you stopped and why, minutes played, party and levels, losses, each place you hesitated with the clue you wanted, anything that looked broken (screenshot path, last inputs), and what you would try next. Keep what you saw apart from what you concluded.
